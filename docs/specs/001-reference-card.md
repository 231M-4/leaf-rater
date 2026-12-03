# Spec 001: Reference card — detection, colour correction, scale and lesion size

Status: ready to plan (open decisions at the end; implement phases A–C, and treat D as a proposal).
Target version: 0.8.0
Source of the decisions behind this spec: the "Leaf rater" design project (decisions log, 2 Dec 2026).

## Why

1. **Day-to-day drift.** The same healthy control leaf read clean on one day and up to ~5% necrotic on another, while diseased leaves were scored well. The prime suspect is the phone changing exposure and white balance per shot. The features use absolute colour and lightness, so a whole-image shift moves broad areas across the healthy/necrotic boundary.
2. **Lesion size.** I want lesion counts and sizes in mm², which needs a known scale in every photo.

The printed reference card (`LeafRater-reference-card-v1.pdf`) provides both. It lies flat on the sheet next to the leaf, in the same plane.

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

## Phase A: Detect the card and get the scale

- **Find candidates:** look for dark, roughly square connected components (L* below about 30, fill ratio above 0.8, aspect ratio 0.75–1.33) within a plausible size range.
- **Pick the card:** choose four candidates whose centres form a quadrilateral consistent with the 79 × 45 layout. Use the hollow one to fix orientation.
- **Compute the homography** from the four image centres to card coordinates.
- **Check the fit.** Map the scale bar through the homography and confirm the black/white transitions along its centre line fall within 0.5 mm of the expected 5 mm spacing. If they don't, reject the detection.
- **Outputs:**
  - `px_per_mm`, as the local scale at the leaf centroid (Jacobian of the homography), because the leaf is in the card's plane;
  - a perspective-skew measure, flagged above about 10% scale difference across the card;
  - the card's polygon. Exclude the card from leaf detection and from the background estimate.
- **On-screen feedback:** in the editor, show a thin outline on the detected card with a small "card ✓ 4.92 px/mm" label. If detection fails, show "no card found" and continue, depending on decision 2 below.
- **Performance:** detection at analysis resolution should take well under 200 ms on a phone. If not, detect on a downscaled copy and refine around the fiducials.

## Phase B: Colour correction from the greys

- **Read the patches:** for each patch, take the median of the inner 60% (mapped through the homography), in linearised sRGB. Drop any patch with clipped channels (above 250 or below 5 in 8-bit).
- **Fit the correction:** one gain per channel (diagonal, von Kries) by least squares through the unclipped W, G1, G2 and G3 patches, so the greys become neutral. Add one exposure gain so G2 maps to a fixed target, L* = 50.
- **Apply it before feature computation:** correct the image, then compute features and classify. The mask and stats then refer to the corrected image. Show the corrected image in the editor, with a "show original" option on the eye button.
- **Classifiers must declare their input.** Add `colourNorm: 'card' | 'none'` to the classifier, frozen at lock.
  - A classifier trained with card-corrected images must only be applied to card-corrected images, and vice versa.
  - Training mode uses the same correction, so references and strokes are learned from corrected pixels.
  - Existing classifiers migrate to `colourNorm: 'none'`.
- **Record per leaf:** `card_detected`, `colour_correction` (`card` or `none`), the gains, `px_per_mm` and the skew flag.

## Phase C: Lesion measurements

- **Lesion definition (v1):** an 8-connected region of necrotic pixels in the final mask, after despeckle, that is at least `MIN_LESION_MM2` in area (default 0.05 mm², configurable and stored with the session). Chlorotic regions are reported as area only, not as lesions, in v1.
- **Per leaf, without a card:** necrotic lesion count. It's still useful, but unitless.
- **Per leaf, with a card:** `leaf_area_mm2`, `necrotic_area_mm2`, `chlorotic_area_mm2`, `necrotic_lesion_count`, and the mean, median and maximum necrotic lesion area in mm².
- **Per lesion:** a new `lesions.csv` in the session ZIP, with columns `image_id, leaf_id, treatment_code, lesion_no, area_mm2, eq_diameter_mm, centroid_x_mm, centroid_y_mm`.
- **Editor view:** an optional "Lesions" view that outlines and numbers the lesions. Corrections re-run the lesion analysis when you save.
- **Known limitation, to be stated in the UI help:** touching lesions merge into one. No splitting in v1.

## CSV and ZIP changes

Append these columns before `flags, notes`, and never reorder the existing ones:

`card_detected, colour_correction, wb_gain_r, wb_gain_g, wb_gain_b, exposure_gain, px_per_mm, perspective_flag, leaf_area_mm2, chlorotic_area_mm2, necrotic_area_mm2, necrotic_lesion_count, necrotic_lesion_mean_mm2, necrotic_lesion_median_mm2, necrotic_lesion_max_mm2`

Leave mm² columns empty when there is no card.

Session ZIPs gain `lesions.csv`. Classifier ZIPs carry `colourNorm`. Old ZIPs import with defaults (`none`, no card). Check that the Grapher still reads the new CSV; it should, because it picks columns by name.

## Validation (must pass before release)

1. **Synthetic tests:** render the card into test images with known perspective (up to 15°), scale and colour casts (±30% per channel). Detection should succeed in more than 95% of cases. Recovered `px_per_mm` should be within 1%, and corrected greys neutral within ΔE of about 3.
2. **Scale on real photos:** photograph the card next to a steel ruler. The measured 50 mm bar and a measured 100 mm ruler span should agree within 1%.
3. **Area on real photos:** a test sheet with printed black discs of known diameter (2, 4, 6 and 10 mm) placed on the sheet and treated as lesions. Measured areas should be within 5% for discs of 4 mm and larger. Report the smallest disc that is measured reliably. I will provide this sheet from the design project.
4. **The control-leaf experiment:** photograph one healthy leaf with the card under three conditions (shade, window light, lamp). Rate it with a classifier trained without correction and with one trained with correction. Report the REF % diseased for each condition in both. Target: below 1% in all three conditions with correction.
5. **Regression check:** classifiers and sessions from 0.7.1 open, rate and export unchanged when no card is used.

## Phase D (proposal, decide before building): scale-normalised analysis

When a card is present, resample every image to a fixed scale (for example 5 px/mm, so one pixel is 0.2 mm) instead of a fixed pixel count. The texture and neighbourhood features then mean the same physical size in every photo, regardless of camera distance. Small lesions also get enough pixels to be measured: a 1 mm lesion becomes about 5 px across, compared with about 2.5 px at the current 0.6 MP for a typical framing. The cost is that the analysis scale must be part of the classifier and frozen at lock, so classifiers trained this way require the card. A typical 250 × 190 mm field of view becomes about 1.2 MP, roughly twice today's processing time.

## Open decisions (for the design project, not to be guessed)

1. **Is the card required?** Should it be required for a classifier that uses colour correction, or optional per photo?
2. **Missing card:** if the card isn't found in a card-corrected session, should the app ask for a retake, let you tap the four fiducials by hand, or rate uncorrected with a flag?
3. **Phase D:** go ahead or not, and at which px/mm?
4. **Lesion definition:** necrotic core only, or core plus chlorotic halo, and the default minimum lesion size.
5. **Print-batch profile:** should a print batch's measured patch values be stored as a "card profile", instead of assuming the printed greys are neutral?
