# Changelog

All notable changes to this project will be documented here.

The format follows Keep a Changelog 1.1.0, and functional releases will follow Semantic Versioning 2.0.0.

## [Unreleased]

Planned as 0.1.0, the first baseline release; these notes move under `## [0.1.0] - <date>` when it is released. No functional app release exists yet. Face recognition is not qualified: the app never confirms an identity by itself, and match suggestions are an evaluation feature that is off by default.

### Added
- Library: choose one photo folder, including nested folders on an external drive, and scan its JPEGs read-only on an iPad running iPadOS 17 or later. Previews appear while the scan runs, with progress, cancellation and resume after interruption; unchanged photos are not reread, and a missing drive keeps the catalog intact. Originals are never changed.
- On-device face analysis with bundled YuNet and SFace models. Each photo is analyzed once and the result is reused across rescans and relaunches; photos that fail can be retried, and a face box that runs past the photo edge no longer blocks a photo.
- People: name faces, correct or undo decisions, mark a detection as not a person, and merge duplicate people with a preview and undo. Saved face groups can be named in one undoable step, and "Not in this group" removes one member. Long-press a person card to rename, merge or delete. "Finish face analysis" reruns only the photos that are missing analysis or failed and can be retried.
- Person: confirmed faces and photo count, with Edit to rename.
- Verify: review one face at a time with Yes, Not this person, Unsure, Not a person or Skip. Optional evaluation suggestions compare unidentified faces with faces you confirmed; close calls are not shown, and an answer on a card that changed elsewhere is refused until you choose Show latest.
- Search: find photos of confirmed people with Together, Any selected or Only selected, ordered by date taken. Results update as you change people or mode; pull to refresh reruns the search. Possible matches are shown separately from confirmed ones.
- Photo viewer: full screen with pinch to zoom and date taken. It checks that the original is unchanged before showing it and labels cached or missing previews honestly.
- Settings: local catalog backup and validated restore with an unencrypted-content warning, an explicit destination folder and Retry for failed cleanup; delete the whole local catalog.
- Undo last decision on People, Person and Verify.
- The approved design system across all screens: brand palette, one plain-language status per screen, destructive actions last, and layouts that stay reachable at the largest text size on 9.7-inch iPads.

### Security
- The catalog, previews and face details stay in the protected app container and are never uploaded. Backups keep human decisions and omit derived face vectors.
- The catalog database uses SQLite `secure_delete`, so deleted names and decisions are overwritten in the file.
- Diagnostics record fixed event categories and counts only: no names, paths, images or face data.
- Backup copies left in Caches by an interrupted restore check are removed at the next launch; a check still in progress is never touched.
- Inspecting an untrusted backup checks for malformed database pages and avoids memory-mapped reads.
