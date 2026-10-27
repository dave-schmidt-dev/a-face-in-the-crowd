# 0.1.0 walkthrough checklist (iPad)

Owner walkthrough for the first baseline release, under the release freeze. Basic function first; record anything wrong as a one-line finding. Findings are fixed as one batch with headless gates, and a feature that fails with no small fix is pulled from 0.1.0.

**Build:** the iPad has 876cb25 installed (2026-10-09). Its app code matches the 0.1.0 candidate; later commits change only verification tooling and docs, so no reinstall is needed. A fresh install with `tools/device_delivery.py` runs only on David's go.

**Not covered here:** the screen-seizing gates (`phase6` UI, `phase-release-ui`, device suite). They run once, after this walkthrough, when David is away from the Mac.

## Library

1. [ ] Choose a photo folder on the external drive (Files, external-drive source; TASKS 9). The scan shows previews while it runs, progress counts, and can be cancelled.
2. [ ] Close and reopen the app mid-scan: the scan resumes and does not reread unchanged photos.
3. [ ] Unplug the drive and reopen: the Library keeps its photos and says the source is unavailable.
4. [ ] Is the app useful with your own photos? (TASKS 9, open owner question.)

## People

5. [ ] Saved face groups appear; name one group and confirm every member moves to that person in one step. Undo restores it.
6. [ ] "Not in this group" removes only the chosen face.
7. [ ] Long-press a person card: Rename, Merge duplicate person and Delete person each work; Delete asks for confirmation on this screen.
8. [ ] Merge two people: the preview shows both photo counts; Apply merge, then Undo last decision.
9. [ ] Finish face analysis (TASKS 12): the 6 unfinished photos clear, and Finish completes quickly. If any remain, note the count; the live probe captures safe categories later.

## Person

10. [ ] The name shows once; Edit renames it; confirmed faces and the photo count are correct.
11. [ ] Undo last decision in the toolbar reverts the last change.

## Verify

12. [ ] In landscape on the iPad 6th gen, all five decision buttons (Yes, Not this person, Unsure, Not a person, Skip) fit without scrolling (TASKS 7).
13. [ ] With Suggestions on, after Find face details, a suggestion never confirms itself; answer a few and check People updates.
14. [ ] Physical failure categories and recognition acceptance (TASKS 11): do the failure reasons shown match what you see, and are suggestions good enough to keep in 0.1.0? A "no" pulls Suggestions from this release.

## Search

15. [ ] Pick two confirmed people: Together, Any selected and Only selected each give sensible photos, ordered by date taken.
16. [ ] Changing people or mode updates the results at once; pull to refresh reruns the search.
17. [ ] Possible matches are shown apart from confirmed ones.

## Settings and backup

18. [ ] Backup and restore: Prepare catalog backup, Choose backup destination, Export unencrypted catalog; the unencrypted warning shows first.
19. [ ] Failed-then-retried export cleanup (TASKS 5): after an export, unplug the destination drive and relaunch. If Settings shows Retry privacy action, reconnect the drive and tap it; pass is a completed cleanup without another relaunch. Do not use Delete local catalog for this check unless you are ready to lose the catalog.
20. [ ] Choose catalog to restore with the backup from step 18: names and decisions come back; face analysis is recomputed.

## Photo viewer

21. [ ] Open a photo from Library, Search and a group crop: full screen, pinch to zoom, date taken in the caption, info button for the read-only note.
22. [ ] Closing a photo opened from a group returns to the same group.

## Decisions and milestone gates

23. [ ] Approved motifs (MOTIFS-2026-10-12): in 0.1.0 or the next release? Default: next.
24. [ ] TASKS 1 and 3 stay open milestone gates after the walkthrough: CLEAR rerun, iOS 17.7 device suite, HTML report, and iPad 6th gen qualification, source/drive, rollout, Apple and owner acceptance. Set a time box or confirm they wait.
25. [ ] Release go: after the walkthrough fixes and the screen-seizing gates, tag 0.1.0 locally. Push and TestFlight need a separate go.
