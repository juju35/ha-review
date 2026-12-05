Make the screenshot captures reproducible, so the Screenshots bot stops committing captures that did not change on screen (the comparison stays exact).

- Collect the animations to pause and step from the document and every shadow root (`getAnimations()` on the roots), which includes the animations of `::before` / `::after` pseudo-elements: per-element `getAnimations()` leaves them out, so they kept running during the capture.
- Launch Chromium with `--disable-partial-raster`: with partial raster, a repainted tile is only redrawn where it changed, over its previous content, so the anti-aliased edges of elements moving by a fraction of a pixel depended on the frames drawn before (CI timing).

No change to what the card ships: no version bump, no CHANGELOG entry. The Screenshots bot may refresh the captures once on this PR.
