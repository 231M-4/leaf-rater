# Changelog

Each version is also a git tag (`vX.Y.Z` for the app, `grapher-vX.Y` for the Grapher). Entries before 0.7.1 were reconstructed from the design project when the repository was created on 2 Dec 2026.

## Leaf Rater

### 0.8.0-dev — 3 Dec 2026 (branch `v0.8-reference-card`, not released)
Spec 001: reference card, colour correction, fixed physical scale, lesion measurements.

**What changed**
- **Input modes.** A classifier is either *standard* (as before) or *card* (chosen when it is created, cannot change). Sessions ask "Will you use the reference card?" and only offer matching classifiers. A session whose classifier doesn't match is blocked from rating. Existing classifiers and sessions are migrated to *standard*; old ZIPs import as *standard*.
- **Card detection (card mode).** Finds the four corner squares, uses the hollow one for orientation, fits a homography and checks the scale bar. A photo without a usable card is not rated: the retake screen says why (no card, skew, unreadable greys, too far away, leaf too large). In a batch such photos are skipped, listed, and use no leaf ID.
- **Colour correction (card mode).** Red and blue gains are fitted to the four greys, and an exposure gain brings G2 to L* 50. The working image is stored uncorrected, with the gains, so a reopened leaf reproduces exactly. The eye button shows the uncorrected photo.
- **Fixed scale (card mode).** The perspective is removed with the card's homography: the sheet plane is resampled as if seen from straight above, at exactly the classifier's px/mm (default 5) everywhere in the image, not only at the card. The leaf keeps the orientation it has in the photo, and is never mirrored (the card's coordinates are y-up; the first warp build mirrored the image, which left areas unchanged; the scale test now checks orientation). The full-resolution photo is never drawn whole. This assumes the leaf lies flat in the plane of the card. Each leaf records the homography and plane offset, so the warp can be reproduced.
- **Lesions (both modes).** Lesions are counted on the mask at every save (single, batch, corrections). Definition per classifier: necrotic only, or necrotic plus chlorotic halo; minimum size. Touching lesions merge. The editor has a "Show lesions" view that outlines and numbers them.
- **CSV.** 18 columns added before `flags, notes`, as in the spec. The mm² columns are empty in standard mode. Session ZIPs gain `lesions.csv` (card leaves only). Leaves rated before 0.8 get `lesion_count` computed from the stored mask at export; their row is flagged `lesions computed at export`.
- **Grapher.** Skips the new text columns. "Exclude flagged leaves" ignores the `lesions computed at export` note.

**Decisions taken in the build plan (differ from or add to the spec)**
- `minLesionMm2` defaults to 0.25 (spec: 0.05, about one pixel at 5 px/mm, already removed by despeckle).
- In standard mode the halo is in pixels (`haloPx`, default 3).
- Lesion mean, median and max include the halo; `lesions.csv` splits necrotic and halo.
- A photo with fewer px/mm at the card than the classifier uses is a retake ("too far"); the app does not upsample.

**Tested (synthetic and in the app, at 400 px width)**
- `tests/card-synthetic.html`: 100/100 cards found on two seeds, with tilt up to 15° and ±30% casts. Maximum scale error 0.04%, grey ΔE ≤ 1.1, G2 within 0.02 L*.
- `tests/card-scale.html`: 100 mm bar and discs of 1–10 mm through the whole pipeline, at tilts of 0–12°, with the sheet rotated 30° and 90°. With perspective warping the bar is within 0.15% at every tilt (it was +3.6% at 8° with one uniform scale), and discs of 2 mm and up are within 3%.
- In the app at 400 px width: a synthetic leaf (ellipse of 3,958 mm²) photographed at 8° tilt with the sheet rotated 10° measured 3,957 mm² (−0.03%); the leaf saves, reopens and shows the card outline.
- `tests/lesions.html`: disc areas within 2% from 2 mm up (1 mm: −18%, about 20 px), merging, 8-connectivity, minimum size, halo, definition strings; 15 ms on a 0.6 MP leaf.
- Regression against v0.7.1, same origin and same database: two real sample photos batch-rated in a standard session with both versions. Masks and working images are identical byte for byte, and the first 25 CSV columns are identical apart from `app_version`. The tissue code (`computeFeatures`, `classify`, `trainRF`, `despeckle`) is unchanged.
- Card session ZIP round trip (card data, gains, lesions, mode) and the mode guard after import.

**Real photos (5 Dec 2026, iPhone, six photos)**
- Card found in all six; greys readable in all six.
- **Ruler (`Flat`):** 163 tape millimetre ticks fitted in card coordinates read 0.990 mm each: 100 mm on the tape reads 99.0 mm (−1.0%).
- **Disc sheet:** disc centres match the PDF layout to within 0.3 mm over the whole sheet, but at a scale of 0.991 (−0.9%), equally in both directions. Together with the ruler this points to a card printed about 1% too large; to be confirmed by measuring the printed card.
- **Disc areas** at 5 px/mm: 10 mm −0.6%, 6 mm +4.4%, 4 mm +8.5%, 3 mm +11.5%, 2 mm +16%. Measuring the same photo directly at 20 px/mm gives the same pattern, a dark rim of about 0.09 mm around every small disc, so it is in the print or the photo, not the pipeline (the 5 px/mm result is within 3% of the 20 px/mm one for every size).
- **`Tilted`:** +4.0%, because the card rests on the Petri dish rim and is not in the plane of the tape (skew 9.2%). Needs a retake.
- **Colour correction on the control leaf:** the linear contrast between the W and G2 patches, which a fixed print should keep constant, varied from 4.7 to 8.7 between photos. The phone applies a different tone curve per photo, which one exposure and white-balance gain cannot undo. The `shaded` photo got an exposure gain of 2.96 and its leaf went from L* 37 to 61; the other two stayed at 36–40. The diagonal-gain model of spec 001 is not enough on these photos.
- Printed K and G3 patches are almost equally dark (L* 29–34), so the print has little range at the dark end.

**Real photos, second set (5 Dec 2026)**
- The printed card measures correctly, and the card PDF matches the app's geometry (corner-square centres 79 × 45 mm apart). So the −1% of the first set came from the setup. The camera was only 11–14 cm from the table, where a height difference of 1 mm changes the scale by about 1% (a curled card corner, a cupped tape).
- **Ruler, new `Flat`** (skew 0.7%): the tape's millimetre period, from a frequency fit over 129 mm, reads 0.994 mm, so 100 mm reads 99.4 mm (**−0.6%, within the 1% target**). Checked against the card's own printed millimetre scale, which reads within ±0.3% of 1 mm in every photo.
- **New `Tilted`:** skew 15%, over the 10% limit, so the app asks for a retake. Measured anyway: −1.35%. A moderate tilt (skew under 10%) is still to be photographed.
- **Card detection fix:** in `Light` the card was not found. Its corner squares photographed at L* 24–44 (weak printer black, bright light), lighter than every dark threshold tried (22, 30, 40). Thresholds 50 and 60 are now tried last. The synthetic tests still pass, including the retake when a corner square is covered.
- **Control leaf (agar, card raised to leaf height):** the median leaf colour (L*, a*, b*) was 37.2/−21.7/23.0 under `Light`, 39.2/−19.7/31.8 under `Natural light` and 13.7/−11.3/15.1 under `Shade`. After correction: 34.0/−20.4/21.0, 36.7/−19.1/29.7 and 51.2/−27.7/36.2.
  - The phone's own white balance was already close (card gains R 0.97–0.99, B 1.05). The correction barely changes `Light` and `Natural light`, and their 9-unit difference in b* remains.
  - `Shade` is badly underexposed (card white at L* 47; exposure gain 11.8). The correction makes its leaf much too light. A tone curve fitted through all five greys does no better (L* 53), so in that photo the card and the leaf did not get the same light or the same processing.
- Contrast between W and G2 grows as the photo gets darker (linear ratio 3.8 in bright photos, 9.8 in `Shade`): the phone's tone curve depends on the scene.

**Real photos, third set (5 Dec 2026): ruler passes (spec item 2)**
- New `Flat` (12 MP, about 15 cm away, skew 0.9%): 100 mm on the tape reads 100.2 mm (+0.17%).
- New `Tilted` (skew 7.1%, accepted): 100 mm reads 100.0 mm (+0.01 to +0.07%). The perspective correction holds on a real photo.
- The card's own printed millimetre scale reads −0.3% in both, the precision of the method over 48 mm.

**Test leaves for the colour test**
- `docs/reference-card/LeafRater-test-leaves-v1.pdf` (made by `make-test-leaves.py`; expected values also in `LeafRater-test-leaves-v1.json`): a healthy leaf H and a diseased leaf D with the same outline, 5,281 mm² each. D: necrotic 98.4 mm² (1.86%), chlorotic 202.6 mm² (3.84%), 5.70% diseased, 9 lesions (7 with a 1 mm halo).
- A render of the PDF at 28 px/mm counts D at 1.86% necrotic and 3.83% chlorotic.
- Printed colours are not leaf tissue, so this tests whether the score stays the same across lights, not how well tissue is classified.

**Still open**
- **Tilt** is now corrected by perspective warping (decided after the build; the spec listed it as out of scope). The 10% skew limit stays. Not covered by the synthetic tests: lens distortion, and leaves that curl up out of the sheet plane.
- **Halo width** is quantised to whole pixels (0.2 mm at 5 px/mm); a 1 mm halo area reads within ±6%.
- **Real-photo validation (spec items 2–4)** needs a printed card: ruler at 0°/tilted, disc test sheet, and the control leaf under three lights. The synthetic tests have no lens distortion, glare or real paper.
- The regression test classifier rated both samples 0% diseased. So tissue classification was checked through the unchanged code, not on diseased leaves.

### 0.7.1 — 2 Dec 2026
- Latest pre-repository build. Repository created; no code changes.

### 0.7.0 — 24 Nov 2026
- Fixes from the real-world trial run.
- Leaf ID field per leaf, exported in the CSV (`leaf_id`), so repeated ratings of the same leaf no longer depend on rating order.

### 0.6.1 — 9 Nov 2026
- Trainable leaf detection: Leaf + / Background strokes train a second random forest, frozen into sessions, carried in ZIPs and logged per CSV row.

### 0.5.0 — 19 Sep 2026
- One finger paints; two fingers move and pinch-zoom.
- Panorama input rotated upright; analysis resolution raised to ~0.6 MP.

### 0.4.1 — 18 Sep 2026
- ZIP import with samples and metadata; floating tint slider, peek, undo.

### 0.3.1 — 18 Sep 2026
- Train and Rate split; frozen classifier per session; control leaf (REF); batch import; contrast tints; Tap background / Keep tapped part.

### 0.2.1 — 18 Sep 2026
- First MVP: sessions, reference leaf, teach symptoms, rating, corrections, CSV/ZIP export.

## Leaf Rater Grapher

### 0.5 — 24 Nov 2026
- Tracked-leaf mode matches leaves on leaf ID.

### 0.4 — 16 Nov 2026
- White-background PNG/SVG export.

### 0.3 — 15 Nov 2026
- Horizontal/vertical bars; colour-blind-safe palettes.

### 0.2 — 14 Nov 2026
- Session ZIP input; same-leaves-every-date mode.

### 0.1 — 14 Nov 2026
- CSV input, disease progress curve, AUDPC, single-date graph, exports.
