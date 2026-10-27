#!/usr/bin/env python3
"""Synthetic regression coverage for the local pre-push hook."""
from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


PROJECT = Path(__file__).resolve().parents[1]
DEFAULT_HOOK = PROJECT / "tools" / "pre-push.sh"
HOOK_SOURCE = Path(os.environ.get("AFITC_HOOK_SCRIPT", DEFAULT_HOOK)).expanduser().resolve()
FIXTURE_GIT_CONFIG = (
    "-c", "core.hooksPath=/dev/null",
    "-c", "user.name=Fixture",
    "-c", "user.email=fixture@example.invalid",
    "-c", "commit.gpgsign=false",
)
TIMEOUT_SECONDS = 15


class GitHookTests(unittest.TestCase):
    def setUp(self):
        session_root = Path(tempfile.gettempdir()) / "health-hooks-20261019"
        session_root.mkdir(parents=True, exist_ok=True)
        self.temporary = tempfile.TemporaryDirectory(prefix="case-", dir=session_root)
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name).resolve()
        self.repo = self.root / "parent"
        self.repo.mkdir()
        self.base_env = os.environ.copy()
        for name in tuple(self.base_env):
            if name.startswith("GIT_"):
                self.base_env.pop(name)
        self._run_checked(["git", *FIXTURE_GIT_CONFIG, "-C", str(self.repo), "init", "-q"])
        self.record = self.root / "runner-record.json"
        self.nested = self.repo / "nested"
        self._create_fixture_files(self.repo)
        self._run_checked(["git", *FIXTURE_GIT_CONFIG, "-C", str(self.repo), "add", "tracked.txt",
                           "tools/pre-push.sh", "tools/verify.sh"])
        self._run_checked(["git", *FIXTURE_GIT_CONFIG, "-C", str(self.repo), "commit", "-m", "fixture"])
        self.local_env_vars = self._git_output(self.repo, "rev-parse", "--local-env-vars").split()
        self._init_nested_repo(self.nested)

    def _run(self, command, *, cwd=None, env=None):
        return subprocess.run(command, cwd=cwd, env=env or self.base_env, timeout=TIMEOUT_SECONDS,
                              capture_output=True, text=True, check=False)

    def _run_checked(self, command, *, cwd=None, env=None):
        result = self._run(command, cwd=cwd, env=env)
        self.assertEqual(result.returncode, 0, f"{command!r}\n{result.stdout}\n{result.stderr}")
        return result

    def _git_output(self, repository, *arguments, env=None):
        result = self._run_checked(["git", *FIXTURE_GIT_CONFIG, "-C", str(repository), *arguments], env=env)
        return result.stdout.strip()

    def _create_fixture_files(self, repository):
        tools = repository / "tools"
        tools.mkdir(parents=True)
        (repository / "tracked.txt").write_text("fixture\n", encoding="utf-8")
        shutil.copyfile(HOOK_SOURCE, tools / "pre-push.sh")
        runner = tools / "verify.sh"
        runner.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, subprocess, sys\n"
            "nested = subprocess.run(['git', '-C', os.environ['AFITC_NESTED_REPO'], 'rev-parse', '--show-toplevel'], "
            "capture_output=True, text=True, timeout=5, check=True).stdout.strip()\n"
            "record = {'args': sys.argv[1:], 'model': os.environ.get('AFITC_SFACE_MODEL_PATH'), "
            "'run_model_tests': os.environ.get('AFITC_RUN_SFACE_MODEL_TESTS'), 'nested_root': nested, "
            "'git_dir': os.environ.get('GIT_DIR'), 'git_work_tree': os.environ.get('GIT_WORK_TREE'), "
            "'git_index_file': os.environ.get('GIT_INDEX_FILE')}\n"
            "with open(os.environ['AFITC_TEST_RECORD'], 'w', encoding='utf-8') as stream: "
            "json.dump(record, stream)\n"
            "raise SystemExit(int(os.environ.get('AFITC_TEST_RUNNER_STATUS', '0')))\n",
            encoding="utf-8",
        )
        runner.chmod(0o755)

    def _init_nested_repo(self, repository):
        repository.mkdir(parents=True)
        self._run_checked(["git", *FIXTURE_GIT_CONFIG, "-C", str(repository), "init", "-q"])

    def _hook_env(self, **extra):
        env = self.base_env.copy()
        for name in self.local_env_vars:
            env.pop(name, None)
        for name in ("AFITC_SFACE_MODEL_PATH", "AFITC_RUN_SFACE_MODEL_TESTS", "AFITC_TEST_RUNNER_STATUS"):
            env.pop(name, None)
        env.update({
            "AFITC_TEST_RECORD": str(self.record),
            "AFITC_NESTED_REPO": str(self.nested),
        })
        env.update(extra)
        return env

    def _invoke(self, *, env=None, cwd=None):
        return self._run(["/bin/bash", str(self.repo / "tools" / "pre-push.sh")],
                         cwd=cwd or self.repo, env=env or self._hook_env())

    def _record(self):
        return json.loads(self.record.read_text(encoding="utf-8"))

    def test_clean_uses_phase7_and_default_model_environment(self):
        result = self._invoke()
        self.assertEqual(result.returncode, 0, f"{result.stdout}\n{result.stderr}")
        record = self._record()
        self.assertEqual(record["args"], ["phase7", "--headless"])
        self.assertEqual(record["model"], str(self.repo / "models" / "face_recognition_sface_2021dec.onnx"))
        self.assertEqual(record["run_model_tests"], "1")
        self.assertEqual(record["nested_root"], str(self.nested))

    def test_model_override_is_preserved_and_model_tests_are_forced(self):
        override = str(self.root / "provided-model.onnx")
        result = self._invoke(env=self._hook_env(AFITC_SFACE_MODEL_PATH=override,
                                                  AFITC_RUN_SFACE_MODEL_TESTS="0"))
        self.assertEqual(result.returncode, 0, f"{result.stdout}\n{result.stderr}")
        record = self._record()
        self.assertEqual(record["model"], override)
        self.assertEqual(record["run_model_tests"], "1")

    def test_staged_changes_stop_before_runner(self):
        (self.repo / "tracked.txt").write_text("staged\n", encoding="utf-8")
        self._run_checked(["git", *FIXTURE_GIT_CONFIG, "-C", str(self.repo), "add", "tracked.txt"])
        result = self._invoke()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.record.exists())

    def test_tracked_unstaged_changes_stop_before_runner(self):
        (self.repo / "tracked.txt").write_text("unstaged\n", encoding="utf-8")
        result = self._invoke()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.record.exists())

    def test_runner_failure_propagates(self):
        result = self._invoke(env=self._hook_env(AFITC_TEST_RUNNER_STATUS="17"))
        self.assertEqual(result.returncode, 17, f"{result.stdout}\n{result.stderr}")

    def test_linked_worktree_git_environment_is_cleared_for_nested_repository(self):
        linked = self.root / "linked-worktree"
        self._run_checked(["git", *FIXTURE_GIT_CONFIG, "-C", str(self.repo), "worktree", "add", "-q",
                           "-b", "linked-fixture", str(linked)])
        self.nested = linked / "nested"
        self._init_nested_repo(self.nested)
        git_dir = self._git_output(linked, "rev-parse", "--absolute-git-dir")
        work_tree = self._git_output(linked, "rev-parse", "--show-toplevel")
        index_file = Path(self._git_output(linked, "rev-parse", "--git-path", "index"))
        if not index_file.is_absolute():
            index_file = (Path(git_dir) / index_file).resolve()
        env = self._hook_env(GIT_DIR=git_dir, GIT_WORK_TREE=work_tree, GIT_INDEX_FILE=str(index_file))
        result = self._invoke(env=env, cwd=self.repo)
        self.assertEqual(result.returncode, 0, f"{result.stdout}\n{result.stderr}")
        record = self._record()
        self.assertEqual(record["nested_root"], str(self.nested))
        self.assertIsNone(record["git_dir"])
        self.assertIsNone(record["git_work_tree"])
        self.assertIsNone(record["git_index_file"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
