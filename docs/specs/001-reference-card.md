# Spec 001: Reference card — detection, colour correction, fixed physical scale and lesion size

Status: decisions settled (3 Dec 2026). Ready to plan and build.
Target version: 0.8.0
Source of the decisions: the "Leaf rater" design project (decisions log, 2–3 Dec 2026).

## Why

1. **Day-to-day drift.** The same healthy control leaf read clean on one day and up to ~5% necrotic on another, while diseased leaves were scored well. The prime suspect is the phone changing exposure and white balance per shot. The features use absolute colour and lightness, so a whole-image shift moves broad areas across the healthy/necrotic boundary.
2. **Lesion size.** I want lesion counts and sizes in mm², which needs a known scale in every photo.

The printed reference card (`LeafRater-reference-card-v1.pdf`) provides both. It lies flat on the sheet next to the leaf, in the same plane. **The card is optional:** the app keeps working exactly as it does now for anyone who doesn't use it.

## Settled decisions

1. **The card is optional, and chosen per session.** When a ratings session is created, the app asks "Will you use the reference card?" The same question is asked when a classifier is created, and the answer becomes that classifier's input mode.
2. **If the card isn't found in a card session, the app asks for a retake.** There is no hand-tapping fallback and no uncorrected rating.
3. **Card sessions analyse at a fixed physical scale** (Phase D below). The app checks that the selected classifier matches the session's mode and refuses a mismatch.
4. **The lesion definition is a property of the classifier,** set by the user and frozen at lock.
5. **The printed greys are assumed to be neutral.** No per-batch card profile.

## Two input modes

Every classifier has an `inputMode`, chosen at creation, shown on the classifier page, and never changed afterwards:

- **`standard`:** the current behaviour, with no card, about 0.6 MP and no colour correction. All existing classifiers migrate to this mode.
- **`card`:** every training and rating photo must contain the card. Images are colour-corrected from the greys and resampled to the classifier's fixed `pxPerMm` before features are computed.

Compatibility rules:

- **Choosing a classifier:** a session's card answer filters the classifier list. A card session only offers `card` classifiers, and a no-card session only offers `standard` ones. If none match, say so and point to the Train tab.
- **Re-checking on load:** when a session opens, check that its frozen classifier's mode matches the session. This guards against imported or edited data.
- **Reusing samples:** "Start from the samples of…" only offers classifiers of the same mode, because samples from the two modes are not comparable.
- **Recording the mode:** `inputMode` and `pxPerMm` are stored in the classifier, frozen at lock, exported in classifier ZIPs, and written to the CSV.

## Card geometry (v1)

All measurements are in mm. The origin is the card's bottom-left corner, with x to the right and y up. Card size: 92 × 58. The card is printed entirely in DeviceGray.

- **Fiducials:** four 7 × 7 solid black squares, inset 3 mm from each corner. Centres:
  - top-left (6.5, 51.5)
  - top-right (85.5, 51.5)
  - bottom-left (6.5, 6.5)
  - **bottom-right (85.5, 6.5) is hollow:** a white 2.94 × 2.94 square sits in its centre and marks orientation.
  - Distance between centres: 79 horizontally and 45 vertically (ratio 1.756).
- **Grey patches:** each 12 wide × 13 high, y from 27 to 40, x starting at 12 with a 14 mm pitch. Patch centres are at y 33.5, x = 18, 32, 46, 60, 74.

  | Patch | Print value (DeviceGray) |
  |---|---|
  | W | 1.00 (paper) |
  | G1 | 0.80 |
  | G2 | 0.467 (≈ 18% reflectance target) |
  | G3 | 0.22 |
  | K | 0.00 |

- **Scale bar:** x from 21 to 71 (50 mm), y from 11 to 13.6. Ten alternating 5 mm blocks, starting black at x = 21. Tick marks every 1 mm above the bar.

Put these constants in one `CARD_V1` object so that a v2 card can be added later.

## Phase A: Detect the card and get the scale (card mode only)

- **Find candidates:** look for dark, roughly square connected components (L* below about 30, fill ratio above 0.8, aspect ratio 0.75–1.33) within a plausible size range.
- **Pick the card:** choose four candidates whose centres form a quadrilateral consistent with the 79 × 45 layout. Use the hollow one to fix orientation.
- **Compute the homography** from the four image centres to card coordinates.
- **Check the fit.** Map the scale bar through the homography and confirm the black/white transitions along its centre line fall within 0.5 mm of the expected 5 mm spacing. If they don't, reject the detection.
- **Outputs:** the scale at the card (px/mm of the original photo), a perspective-skew measure (scale difference across the card), and the card's polygon. Exclude the card from leaf detection and from the background estimate.
- **Retake prompt:** in a card session or card classifier, show a retake dialog if the card isn't found, or if skew is above about 10%. The dialog offers "Retake" and "Choose another photo", explains briefly what went wrong ("card not found: make sure all four black corner squares are visible and in focus" or "phone not held parallel to the sheet"), and does not save anything.
- **Batch import in card sessions:** you can't retake during a batch. Photos without a valid card are skipped, not rated, and listed at the end ("3 photos skipped: no card found", with file names), so they can be retaken.
- **On-screen feedback:** in the editor, show a thin outline on the detected card with a small "card ✓" label.
- **Performance:** detect on a downscaled copy (about 1 MP), then refine around the fiducials at full resolution. Aim for well under 300 ms on a phone.

## Phase B: Colour correction from the greys (card mode only)

- **Read the patches:** for each patch, take the median of the inner 60% (mapped through the homography), in linearised sRGB. Drop any patch with clipped channels (above 250 or below 5 in 8-bit).
- **Fit the correction:** one gain per channel (diagonal, von Kries) by least squares through the unclipped W, G1, G2 and G3 patches, assuming they are neutral. Add one exposure gain so G2 maps to a fixed target, L* = 50. If fewer than two patches are usable, treat it as "card not found" and ask for a retake.
- **Apply it before feature computation,** in both training and rating, so references, strokes and ratings all see corrected pixels. Show the corrected image in the editor. The eye button (hold) shows the original.
- **Record per leaf:** the gains, and `colour_correction = card`.

## Phase D: Fixed physical scale (card mode only)

- **Scale:** each `card` classifier has a `pxPerMm`. The default is 5 (0.2 mm per pixel), adjustable when the classifier is created and frozen at lock. It is shown on the classifier page.
- **Pipeline in card mode:**
  1. Detect the card on the original photo.
  2. Run a low-resolution leaf-detection pass to find the leaf's bounding box.
  3. Crop the original to the leaf box plus a 10 mm margin.
  4. Resample the crop to exactly `pxPerMm`.
  5. Apply colour correction.
  6. Compute features, run leaf detection and classify.

  The card patch and scale readings come from step 1, not from the crop.
- **Use a uniform scale.** Use the scale measured at the card for the whole crop; no perspective warping in v1. The skew check in Phase A keeps the error small, and the per-leaf record stores the skew value.
- **Size guard:** if the resampled crop would exceed about 4 MP (for example, a long corn leaf panorama at a high `pxPerMm`), tell the user the leaf is too large for this classifier's scale. Don't silently downscale.
- **Panoramas:** the card scale is only exact near the card. State in the help text that panorama scale is approximate, and write `panorama = yes` in the leaf record when the image was rotated as a panorama.
- **Feature windows:** in card mode, the radius-2 and radius-6 windows correspond to 0.4 mm and 1.2 mm at 5 px/mm. No other change to the feature set.

## Phase C: Lesion measurements

- **The classifier defines lesions.** Each classifier (in both modes) has a `lesionDef`, set on the classifier page while it is unlocked and frozen at lock:
  - `type`: `necrotic` (necrotic core only) or `necrotic+halo` (core plus adjacent chlorotic tissue within `haloMm` of the core);
  - `haloMm`: default 1.0, used only with `necrotic+halo`;
  - `minLesionMm2`: default 0.05. In standard mode, without a scale, use the equivalent `minLesionPx` (default 4).
- **Lesion:** an 8-connected region by that definition, after despeckle, at or above the minimum size. Touching lesions merge, with no splitting in v1. State this limitation in the help text.
- **Per leaf, both modes:** `lesion_count`.
- **Per leaf, card mode only:** `leaf_area_mm2`, `necrotic_area_mm2`, `chlorotic_area_mm2`, and the mean, median and maximum lesion area in mm².
- **Per lesion, card mode only:** a new `lesions.csv` in the session ZIP, with columns `image_id, leaf_id, treatment_code, lesion_no, area_mm2, eq_diameter_mm, centroid_x_mm, centroid_y_mm, necrotic_mm2, halo_mm2`.
- **Editor view:** an optional "Lesions" view that outlines and numbers the lesions. Corrections re-run the lesion analysis when you save.

## CSV and ZIP changes

Append these columns before `flags, notes`, and never reorder the existing ones:

`input_mode, card_detected, colour_correction, wb_gain_r, wb_gain_g, wb_gain_b, exposure_gain, px_per_mm, perspective_skew, panorama, lesion_definition, lesion_count, leaf_area_mm2, chlorotic_area_mm2, necrotic_area_mm2, lesion_mean_mm2, lesion_median_mm2, lesion_max_mm2`

- `lesion_definition` is a compact string, for example `necrotic+halo;halo=1.0mm;min=0.05mm2`.
- mm² columns are empty in standard mode.
- Session ZIPs gain `lesions.csv`. Classifier ZIPs carry `inputMode`, `pxPerMm` and `lesionDef`.
- Old ZIPs import as `standard` with the default `lesionDef`.
- Check that the Grapher still reads the new CSV; it should, because it picks columns by name.

## Validation (must pass before release)

1. **Synthetic tests:** render the card into test images with known perspective (up to 15°), scale and colour casts (±30% per channel). Detection should succeed in more than 95% of cases. The recovered scale should be within 1%, and corrected greys neutral within ΔE of about 3. A missing or partly covered card must trigger the retake path.
2. **Scale on real photos:** photograph the card next to a steel ruler. After resampling, a measured 100 mm ruler span should be within 1% of 500 px at 5 px/mm.
3. **Area on real photos:** use the disc test sheet from the design project (printed black discs of known diameter) placed on the sheet. Measured areas should be within 5% for discs of 2 mm and larger at 5 px/mm. Report the smallest disc that is measured reliably.
4. **The control-leaf experiment:** photograph one healthy leaf with the card under three conditions (shade, window light, lamp). Rate it with a `standard` classifier and with a `card` classifier trained on the same leaves. Report the REF % diseased for each condition in both. Target: below 1% in all three conditions with the card classifier.
5. **Mode guard:** a card session must refuse a standard classifier and vice versa, including after importing ZIPs. Card sessions must never save a rating without a detected card.
6. **Regression check:** classifiers and sessions from 0.7.1 open, rate and export unchanged in standard mode.

## Out of scope for v0.8

Perspective warping, lesion splitting, per-batch card profiles, card v2, and statistics in the Grapher.
