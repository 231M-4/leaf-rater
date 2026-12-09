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

**Real photos, fourth set (6 Dec 2026): disc sheet reprint, test leaves under three lights**
- **Disc sheet, printed with a fine black-and-white setting** (card 19.8 px/mm, skew 2.2%). Through the pipeline at 5 px/mm: 10 mm +0.9%, 6 mm +4.3%, 4 mm +6.3%, 3 mm +8.2%, 2 mm +9.8% (first print: −0.6, +4.4, +8.5, +11.5, +16%). Measured directly at 20 px/mm with a threshold midway between paper and ink, every disc still has a dark rim of 0.07–0.08 mm, so the oversize is ink spread in the print. Discs of 2–4 mm still miss the 5% target; this is a property of the print, not the pipeline.
- **Test leaves (`Light_d`, `Natural light_d`, `Shade_d`):** card found in all three (15–18 px/mm, skew 1.2–3.3%). Each photo was cropped to the sheet, as a user would frame it (with the table in the frame border, the colour leaf detection takes the whole sheet as leaf). Ground-truth labels came from the PDF geometry, fitted to each photo from the lesion centres (residual ≤ 0.14 mm rms). For each mode, a throwaway classifier was trained on one photo (3,000 pixels per class, 0.3 mm away from every boundary) and rated all three; 5 repeats.
- **Colour.** The same printed green, as median L*/a*/b* of leaf H:
  - standard: 32.8/−9.6/14.4 (`Light`), 45.3/−14.0/23.0 (`Natural light`), 32.2/−12.2/24.8 (`Shade`);
  - card: 51.4/−14.0/19.1, 63.3/−18.3/30.3, 47.9/−16.4/31.8.
  The correction brightens everything (exposure gains 2.2–2.6) but does not bring the three photos together: the L* spread is 13 without the card and 15 with it. As with the control leaf, the card and the leaf do not get the same tone curve.
- **Scores across lights** (true: H 0%, D 5.70% = necrotic 1.86 + chlorotic 3.84; mean of 5 repeats, cross-light cases only):

  | Trained on | Mode | H, worst | D % diseased, range |
  |---|---|---|---|
  | `Light` | standard | 0.00 | 5.41–5.48 |
  | `Light` | card | 0.01 | 5.30–5.44 (in `Shade` the necrotic/chlorotic split is off: 2.70/2.61) |
  | `Natural light` | standard | **5.78** (`Light`) | 6.93–**19.28** |
  | `Natural light` | card | 0.56 | 5.63–6.12 |
  | `Shade` | standard | 0.72 | 5.65–6.74 |
  | `Shade` | card | 1.57 | 5.86–7.04 |

  On the same photo it was trained on, every classifier reads D within 0.6 pp and H ≤ 0.4%.
- **Reading.** The card removed the one large failure: a classifier trained on the brightest photo read the darker `Light` photo's healthy leaf as necrotic (H 5.8%, D 19%), the shading problem in the lessons above. With the card the worst case is H 1.6% and D 7.0%. The other cases are about as good without the card. The card's grey-patch correction does not equalise the leaf colour, so it narrows the problem but does not solve it.
- **Card geometry.** In all three photos the card's right-hand edge (hollow square side) is 0.8–1.6% longer than its left-hand edge. The fiducial centres match the fit, and the right-hand squares are not larger, so the card is not tilted towards the camera. The printed card is slightly trapezoidal, or bowed. The homography reads this as a tilt and carries it across the sheet: leaf D, about 15 cm from the card, measures 4,821–4,956 mm² instead of 5,281 (−6 to −9%), and H, beside the card, −2 to −3%. In the raw photos H and D have the same size (ratio 0.99–1.00). The sheet's own scale is also 1.5–2% smaller than the card's, so the test-leaf sheet may have printed at about 98%. To check: the 100 mm line on the printed sheet, and the left and right fiducial spacing on the card (both should be 45.0 mm between square centres).
- **Card geometry, resolved: lens distortion, not the print.** The user measured the printed card (both 45 mm fiducial spacings) and the sheet's 100 mm line: both correct. In all three photos the card sits in the lower left of the frame (centre at 0.32, 0.67–0.72 of the frame), with its right edge nearer the frame centre; the longer right edge is what barrel distortion does. Test: one radial term, r_u = r_d (1 + k r_d²) with r normalised to the half-diagonal, undistorting the fiducials and the leaf pixels before the homography. Choosing k only so that leaves H and D come out the same size gives k = 0.075 (Light), 0.115 (Natural light), 0.085 (Shade), and at that same k, independently, the card's right/left edge ratio goes from 1.010 / 1.018 / 1.014 to 0.995 / 1.001 / 0.997. Leaf areas become 5,333–5,390 mm² (+1 to +2%, the same bias for H and D, partly ink spread and the leaf-mask threshold). The 98% sheet scale was the same effect. The homography can't model this from four points on a small card, so areas far from the card in an off-centre photo are wrong by up to 9%.
- **Framing rule (chosen over per-phone calibration for now).** Simulated with the measured distortion (k = 0.09, cross-checked: it reproduces the test-leaf photos at H −3.4% and D −8.3%, measured −2.4 to −2.8% and −6.5 to −8.6%). Most of the error is the false tilt the homography takes from the four distorted card points, extrapolated to the leaf, so centring the scene in the frame does not help much. What matters is the gap between the card and the leaf and how much of the frame they fill. Leaf-area error for a 70 × 110 mm leaf with the card beside it, card and leaf centred in the frame together:

  | Frame width on the sheet | gap 5 mm | gap 20 mm | gap 50 mm | 30 × 40 mm leaf, gap 5 mm |
  |---|---|---|---|---|
  | 180 mm | −7.9% | −10.6% | −16.7% | −3.6% |
  | 220 mm | −5.5% | −7.4% | −11.9% | −2.4% |
  | 268 mm (these photos) | −3.8% | −5.2% | −8.4% | −1.7% |
  | 320 mm | −2.7% | −3.7% | −6.1% | −1.2% |
  | 400 mm | −1.8% | −2.4% | −4.0% | −0.8% |

  Proposed rule for the help text and the design project: **the card touches the leaf, and card plus leaf fill at most about half of the frame width** (frame about 3× the card's width or more). Use the 1× lens, not 0.5×. At 24 MP a 400 mm frame is still about 11 px/mm, above the 5 px/mm work scale. Possible app check: warn when the card spans more than about a quarter of the photo width, or when the leaf box is more than about 10 mm from the card. Percent diseased and lesion counts are barely affected, since leaf and lesions are scaled alike; the error is in absolute mm² (leaf area, lesion sizes). A least-squares affine fit instead of the homography was tried on the real photos: H and D then agree (D/H 0.99–1.00), but the absolute scale is off by −3.6%, +7.3% and −2.2%, because the Natural light photo really is slightly tilted, so it's no fix. Correcting distortion properly needs per-phone calibration (the test-leaf sheet works as the target); k varied from 0.075 to 0.115 across the three photos, so a stored value needs more calibration photos first.
- **Framing rule in the app.** The rule is shown in card-mode sessions, in card classifiers and on the retake screen. Each card-mode rating now measures how far the leaf reaches from the card centre, as a fraction of the distance to the photo corner (`card.extent` in the leaf record and ZIP). Above 0.5 (about 3–4% area error at the measured distortion) the leaf gets a "Framing" flag: shown as "check" and written to the `flags` column. The rating is still saved, and the CSV columns are unchanged. Tested: a synthetic 300 mm frame with the card touching the leaf reads extent 0.48, no flag, leaf area 6,044 mm² (true 6,048). With a 60 mm gap it reads 0.70 and is flagged. All real card photos so far are flagged (0.86–1.33): the control-leaf photos were taken close up, and in the test-leaf photos D is far from the card. card-synthetic and card-scale both still pass.
- Test hook: `#selftest` also exposes `computeFeatures`, `trainRF`, `classify`, `analyze`, `segmentAuto` and `F`, to train and rate from a test page.

**Phone test fix (9 Dec 2026): black picture with a green card outline.** Reported on the test artifact: after taking a photo, the editor often showed a black image with only the card outline. Cause, most likely iOS canvas memory: iOS caps the memory of all canvases together and frees them only at garbage collection. Past the cap, a new canvas stays empty without any error, so the photo crop read back as black, while card detection, which runs first on small canvases, still worked. Each card-mode photo used up to a 16 MP (64 MB) temporary canvas, and the editor keeps four canvases the size of the work image. Changes:
- The first resampling pass draws at most 2× the output scale and 8 MP (was 4× and 16 MP). Measured on the real disc-sheet photo, old against new: dark area −0.8%, mean pixel difference 0.7 grey levels.
- Temporary canvases are released right after they are read: detection regions, the leaf-box copy, the resampling steps, batch results, and the editor's canvases when leaving it or opening the next photo.
- Photo pixels are checked: a decoded photo is opaque, so a read-back with alpha 0 means the canvas failed. The app then says it ran out of image memory and saves nothing, instead of showing or rating a black image. Simulated by blanking all reads, and only the work image's reads: both stop with the message.
- Card classifiers' healthy-reference text now follows the framing rule instead of "filling most of the frame".

Tested: card-synthetic, card-scale and lesions pages pass. In the app at phone width, a card classifier opens two real card photos one after the other with normal pictures, with no console errors. Not tested: an actual iPhone (the memory cap can't be reproduced on the desktop).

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
