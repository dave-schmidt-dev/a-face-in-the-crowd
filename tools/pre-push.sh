#!/usr/bin/env bash
set -euo pipefail

repository_root="$(git rev-parse --show-toplevel)"
cd "$repository_root"

if ! git diff --cached --quiet --exit-code; then
  printf '%s\n' 'pre-push: staged changes are present' >&2
  exit 1
fi
if ! git diff --quiet --exit-code; then
  printf '%s\n' 'pre-push: tracked unstaged changes are present' >&2
  exit 1
fi

git_local_env_vars="$(git rev-parse --local-env-vars)"
while IFS= read -r variable; do
  if [[ -n "$variable" ]]; then
    unset "$variable"
  fi
done <<< "$git_local_env_vars"

export AFITC_SFACE_MODEL_PATH="${AFITC_SFACE_MODEL_PATH:-$PWD/models/face_recognition_sface_2021dec.onnx}"
export AFITC_RUN_SFACE_MODEL_TESTS=1

exec tools/verify.sh phase7 --headless
