# A Face in the Crowd motifs, 2026-10-12

Status: approved by the owner on 2026-10-12, not integrated. Nothing in this
package is in the app yet. The package is four approved motif elements for the
AFITC iPad app: settled dark/light SVGs, contact-strip frames and pixel-match
data for the search, photo, start-scan and review surfaces.

Approval came from a design comparison gallery outside this repository.
Machine-readable content and motion are in [approved.json](approved.json);
pixel-match evidence is in `verify.json`. Due Good and Argus (approved
2026-10-11) are unchanged and are not covered here.

## Approved elements

| id | title | Owner-approved option | Kind | Sizes | Multicolor | Primary asset |
| --- | --- | --- | --- | --- | --- | --- |
| searching-sequential-scan | Searching / grouping: image-only sequential scan (hero + 64/20 px glyphs) | image-only sequential scan | animated | 20, 64, hero (208x169) | yes | `assets/searching-sequential-scan-64-dark.svg` |
| photo-stock | Photo: stock SF Symbol | stock (photo) | stock | SF Symbol `photo` | no | none (system symbol) |
| start-scan-portrait-scan-line | Start scan: B Portrait frame with scan line | B portrait frame with scan line | static | 20, 64 | yes | `assets/start-scan-portrait-scan-line-64-dark.svg` |
| review-decide-portrait-o-above-x | Review possible matches: Revised B Decide (portrait frame, green O above red X) | Revised B Decide | static | 20, 64 | yes | `assets/review-decide-portrait-o-above-x-64-dark.svg` |

The stock pick names SF Symbol `photo` and ships no asset.

## Stack and token file

The app is SwiftUI on an iPadOS 17 floor (Package.swift:7). App views compile
only in the Xcode `AFITC` target; the SwiftPM `AFITCApp` target excludes them
(Package.swift:40-60), so view code is not importable from the SwiftPM unit
tests. Colors are dynamic `Color`s read with `@Environment(\.tokens)` from
`DesignTokens` (App/DesignTokens.swift:9-68).

## Where each element goes

### searching-sequential-scan

- Search section symbol: `App/RootView.swift:29` (`case .search: return
  "magnifyingglass"`), used by the sidebar list (App/RootView.swift:70) and the
  tab item (App/RootView.swift:95). The 20 px glyph is the candidate replacement.
- Indeterminate search activity: `App/SearchView.swift:118`
  (`ProgressView("Searching")` while `controller.searching`). The animation
  replaces this activity and stays indeterminate.
- 64 px glyph and the 208x169 hero: new surface, no current call site. The most
  likely host is `SearchView` (App/SearchView.swift:86), the only search
  surface, next to the searching state or the "Show photos" empty state
  (App/SearchView.swift:109-117).

### photo-stock

Stock pick. Keep using the system symbol; nothing is exported. Current call
sites already use `systemImage: "photo"`: App/Components/FacePreview.swift:80,
App/Components/PhotoTile.swift:66, App/Components/ReviewCard.swift:52 and :76,
App/PersonDetailView.swift:301. New photo placeholders should use the same
symbol.

### start-scan-portrait-scan-line

- `App/LibraryView.swift:107`: the Start scan capsule button currently renders
  `Label("Start scan", systemImage: "play.fill")`. The 20 px glyph replaces
  `play.fill`.
- 64 px glyph: new surface, no current call site. Most likely host: the Library
  source controls (App/LibraryView.swift:97-111), the only place folder and scan
  actions live. The confirmation alert's button (App/LibraryView.swift:165) is
  text only and stays text.

### review-decide-portrait-o-above-x

- Current section symbols for the same surface: App/RootView.swift:28
  (`case .verify: return "checkmark.circle"`) and App/VerifyView.swift:23
  (`Label("Review possible matches", systemImage:
  "person.crop.circle.badge.questionmark")`). This motif is one combined decide
  mark: use the 20 px form in the Verify tab/sidebar and the 64 px form beside
  the heading.
- The card decision buttons keep their own SF Symbols: Yes `checkmark` and Not
  this person `xmark` (App/Components/ReviewCard.swift:101-102). The package
  ships no per-action variants, so do not split the combined glyph across those
  two buttons.

## How to implement

### Static multicolor: start-scan, review-decide

The app target has no asset catalog; its resources phase bundles only model
files (AFITC.xcodeproj/project.pbxproj:529-537). Two routes are possible.

1. Preferred here: draw the SVG geometry as SwiftUI `Path`/`Shape` (or
   `Canvas`) in a small view under `App/Components` and tint each layer with
   `@Environment(\.tokens)`:
   - `--blue` maps to `tokens.primary` (App/DesignTokens.swift:15);
   - `--green` maps to `tokens.success` (App/DesignTokens.swift:22);
   - `--red` maps to `tokens.brandRed` (App/DesignTokens.swift:17);
   - `--muted` has no exact token. The closest is `tokens.textSecondary`
     (App/DesignTokens.swift:14, dark #C2CBD0 / light #4E5960); the approved
     values are dark #B8C0C1 / light #57534D. Flag this for a design decision;
     do not add a token.
2. Alternative: an asset catalog with the SVGs as Original rendering and light
   and dark appearances. That adds the first asset catalog to the AFITC target.

Layer maps: start-scan rect, circle and path are `--muted`, and its accent
stroke is `--blue`. review-decide rect, circle and path are `--muted`, its O is
`--green` and its X is `--red`. No `-template.svg` ships for these elements
(`assets.template` is empty), so the Template single-ink route does not apply.

### Animated: searching-sequential-scan

`drivenBy: "js"`, phased, `cycleMs` 1800. Phases: left frame 0-600 (hero scan
line y 14 -> 38), middle frame 600-1200, right frame 1200-1800, linear. The
colors list gives the compact frames idle `--line` and active `--blue` strokes;
draw the three frames and the X/O marks from the settled SVG and select the
active frame per phase.

Use SwiftUI's timeline or keyframe facility (iPadOS 17: `TimelineView(.animation)`
or `PhaseAnimator`/`KeyframeAnimator`) and derive the phase from elapsed time
mod 1800 ms. Keep the phase computation pure so it can be unit tested headlessly.
Indeterminate activity only: never show progress or a percentage.

Reduced motion: `@Environment(\.accessibilityReduceMotion)` draws the settled
asset for the active size and theme, for example
`assets/searching-sequential-scan-64-dark.svg` (all frames idle, scan lines
parked, X and O visible). All sizes ship SVG; there is no `notExportedAsSvg` or
HTML/CSS form to reproduce.

### Sizes

- All viewBoxes are `0 0 64 64` except the search hero (`0 6 64 52`, displayed
  208x169).
- Every 20 px asset is its own markup with heavier strokes, not a scaled 64 px
  asset. Use the 20 px file for inline and small placements and the 64 px file
  for large ones.
- `outsideViewBox` is false for every size in this package, so no extra padding
  is needed beyond the authored box.

### Accessibility

- Use `a11yLabel` from approved.json. The search element has labels per size:
  20 px "20 pixel search glyph with three frames, two X symbols, and one O
  symbol"; 64 px "64 pixel search glyph with three frames, two X symbols, and
  one O symbol"; hero "Three frames scanned left to right; two red X marks and
  one green O mark; illustrative only".
- start-scan and review-decide use the element titles (their pages have no
  `aria-label`; approved.json records title-sourced labels).
- Decorative placements (the hero, or a glyph next to identical text) are hidden
  with `.accessibilityHidden(true)`.

### Caveats

- `--muted` (start-scan, review-decide) and `--line` (search idle frames) have
  no matching token. `--line` (dark #3A4549 / light #D0C9BD) is closest to
  `tokens.border` in light (App/DesignTokens.swift:20) and to
  `tokens.surfaceRaised` in dark (App/DesignTokens.swift:12). Flag both rather
  than inventing a token.
- All four elements ship dark and light; none is a single-theme surface.
- The photo element ships no file and is not animated.
- Frames were captured with seed 0 and `sampleTimesMs` are cycle times; the app
  reproduces the phase timings, not the audit seeds.

## Acceptance checks

Framework: XCTest. SwiftPM unit tests live in `Tests/AFITCAppTests` and run
headless through `tools/verify.sh`; XCUITest lives in `UITests` and attaches
screenshots (precedent UITests/DesignScreensTests.swift:11 and
UITests/DesignTestSupport.swift:223). There is no host-app unit-test bundle and
no snapshot library, so logic checks belong in the SwiftPM tests and render
evidence comes from XCUITest screenshot attachments.

1. Timeline (unit, `Tests/AFITCAppTests`): with the phase function pure, assert
   the active frame at every search `sampleTimesMs` (0, 300, 599, 600, 900,
   1199, 1200, 1500, 1799, 1800) and that reduce motion parks all three frames.
2. Render/screenshot (UITests): show each element at 20 and 64 px (search also
   the hero at 208x169) in dark and light, attach screenshots with
   `attachScreenshot`, and compare them with `frames/<id>-<theme>.png`. Use
   verify.json for the settled-asset tolerance (2 channel levels).
3. Reduced motion: unit-test that the phase function returns the settled frame
   when reduce motion is true; the settled SVG is the visual reference.
4. Accessibility label (UITests, pattern of
   UITests/AccessibilityFlowTests.swift:5-34): assert each element's label
   equals its `a11yLabel` at both sizes and that the decorative hero is not in
   the accessibility tree.
5. Animated frame checks: capture the search element at 0, 600, 1200 and 1800 ms
   and compare with `frames/searching-sequential-scan-dark.png` and
   `frames/searching-sequential-scan-light.png`.
6. Registration: any new app source must be added to the Xcode target and to
   `tools/test-manifest.json` (`targets.AFITC.sources`, plus
   `targets.AFITCApp.sources` when the file is not in an excluded path), and
   any new test file to a task mapping; `tools/verify.sh` rejects source and
   test membership drift (tools/verify.sh:348 and :353). Full phase UI gates run
   at release milestones only; screen-seizing UI automation is not a per-change
   gate, so headless unit checks remain the per-change gate.

## Asset inventory

- searching-sequential-scan:
  `assets/searching-sequential-scan-20-dark.svg`,
  `assets/searching-sequential-scan-20-light.svg`,
  `assets/searching-sequential-scan-64-dark.svg`,
  `assets/searching-sequential-scan-64-light.svg`,
  `assets/searching-sequential-scan-hero-dark.svg`,
  `assets/searching-sequential-scan-hero-light.svg`,
  `frames/searching-sequential-scan-dark.png`,
  `frames/searching-sequential-scan-light.png`. No template.
- photo-stock: none (SF Symbol `photo`).
- start-scan-portrait-scan-line:
  `assets/start-scan-portrait-scan-line-20-dark.svg`,
  `assets/start-scan-portrait-scan-line-20-light.svg`,
  `assets/start-scan-portrait-scan-line-64-dark.svg`,
  `assets/start-scan-portrait-scan-line-64-light.svg`,
  `frames/start-scan-portrait-scan-line-dark.png`,
  `frames/start-scan-portrait-scan-line-light.png`. No template.
- review-decide-portrait-o-above-x:
  `assets/review-decide-portrait-o-above-x-20-dark.svg`,
  `assets/review-decide-portrait-o-above-x-20-light.svg`,
  `assets/review-decide-portrait-o-above-x-64-dark.svg`,
  `assets/review-decide-portrait-o-above-x-64-light.svg`,
  `frames/review-decide-portrait-o-above-x-dark.png`,
  `frames/review-decide-portrait-o-above-x-light.png`. No template.

Package data: `approved.json` (approved content and motion), `verify.json`
(pixel-match evidence).
