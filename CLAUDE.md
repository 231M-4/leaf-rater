# Leaf Rater — project rules for Claude Code

Leaf Rater measures disease severity on crop leaves as % of leaf area (healthy / chlorotic / necrotic), on a phone, for professional users: researchers, breeders, trial staff, extension staff and students. I am a plant scientist and the domain expert. I learn by building and want honest complexity assessments, not optimistic ones. Tell me when an approach is too complex or should be rethought.

Design discussion and decisions happen in a separate Claude project ("Leaf rater"). Features arrive here as specs in `docs/specs/`. If a spec conflicts with this file, stop and ask.

## Shape of the app

- Single-file, phone-first web app: `index.html` with all CSS and JS inline. No build step, no framework, no server. It must keep working offline once loaded.
- Companion app: **Leaf Rater Grapher**, a separate single file that reads Leaf Rater CSVs and session ZIPs.
- Storage is IndexedDB in the browser (stores: `sessions`, `leaves`, `clfs`), with an in-memory fallback. Data moves between devices only through ZIP export/import.
- Current version: 0.7.1 (`APP_VERSION`). Bump it on every release and add a CHANGELOG entry.

## Rules that must not be broken

1. **Locked classifiers are frozen.** A ratings session copies a locked classifier (tissue model plus leaf-detection model) when it is created and never changes it. Nothing learns during a rating session. Corrections made while rating are queued on the classifier (`pending`, `leafPending`) and are used only when the user unlocks it and trains the next version.
2. **Every rating is auditable.** Each rated leaf keeps its mask PNG, the classifier ID and version, the engine name, the app version, whether it was manually corrected, and the automatic score before correction. Any new processing step that changes the numbers (such as colour correction) must be recorded per leaf and in the CSV.
3. **The mask is the measurement.** Severity = pixel counts from the mask. No model, LLM or heuristic may produce a number that has no mask behind it.
4. **The REF/control leaf is QC only.** It is scored like any leaf and logged under code `REF`. It raises a warning above 2% diseased. It must not influence the scoring of other leaves.
5. **Do not break the CSV contract.** The Grapher and my analyses depend on these column names. Add new columns only at the end, before `flags, notes`, and never rename or remove existing ones:
   `session, crop, rater, datetime, treatment_code, leaf_no, leaf_id, image_id, leaf_px, healthy_px, chlorotic_px, necrotic_px, pct_chlorotic, pct_necrotic, pct_diseased, auto_pct_diseased, manually_corrected, classifier_id, engine, app_version, analysis_width_px, analysis_height_px, working_image_kept, original_kept, leaf_detection, flags, notes`
6. **Mask legend (exports):** background `#000000`, healthy `#00A651`, chlorotic `#FFD400`, necrotic `#D7263D`. On-screen tints are different on purpose, chosen to contrast with leaf colours: healthy blue, chlorotic purple, necrotic red.
7. **Input modes never mix (from v0.8).** A classifier is either `standard` (no card) or `card` (colour-corrected and resampled to a fixed px/mm from the reference card). Sessions and classifiers must match, and a card session never saves a rating without a detected card; the user is asked to retake. The lesion definition belongs to the classifier and is frozen with it.
8. **ZIPs stay backward compatible.** Older classifier and session ZIPs must still import. New fields are optional with sensible defaults.
9. **Migrations are explicit.** When the stored data shape changes, migrate existing records on load. Never silently drop a user's classifiers or sessions.

## Engine (`rf-pixel-16f`)

- Images are scaled to about 0.6 MP (`MAXPX = 600000`, max side 1400). Images wider than 1.6:1, such as panoramas, are rotated upright.
- Per-pixel features (`F = 16`): R, G, B, CIELAB L/a/b, saturation, excess green, box means of L/a/b at radius 2 and 6, local SD of L (radius 2), gradient of L.
- Leaf detection, default: colour distance from the frame-border background, Otsu threshold, opening, keep large components, fill holes.
- Leaf detection, learned (`LF = 19`): the 16 features plus L/a/b difference from a background reference. The reference is the dominant colour bin of the frame border, or a tapped pixel.
- Tissue classifier: random forest of 24 extra-trees-style trees, depth 14, class-balanced bootstrap, 3×3 despeckle.
- Sample pools are capped at 6,000 per class with random thinning.

## Lessons learned (do not undo)

- **Background strokes belong on the sheet only.** Painting Background on canopy leaves teaches the model that dark green can be background and degrades it. Other leaves in the frame are removed with "Keep tapped part", and those regions are excluded from training samples.
- **Touch gestures:** one finger paints, two fingers move and pinch-zoom. There is no Move tool and there are no zoom buttons.
- **Embedded viewer storage:** the app also runs inside the Claude app's embedded viewer on iPhone, where storage may be limited. Keep the error reporting and the "Storage details" panel.
- **Shading:** shaded healthy tissue can read as necrotic because the features use absolute lightness. Treat any change to colour handling as something to validate on real photos, not only synthetic ones.

## Working style

- Start in plan mode for anything beyond a small fix. Prompt for outcomes, not steps.
- Commit at meaningful milestones with clear messages.
- Test in a headless browser at phone width (about 400 px), including touch. Test on the real sample photos in `samples/` when the change touches image processing, not only on synthetic images.
- After each release, write a short CHANGELOG entry: what changed, why, what was tested, and what is still open. I paste it back into the design project.

## Repository and hosting

- Repository: `leaf-rater` on GitHub, public, no licence file (all rights reserved). Do not add an open-source licence without asking.
- Layout:
  - `index.html` — the Leaf Rater app (served at the site root)
  - `grapher/index.html` — Leaf Rater Grapher (served at `/grapher/`)
  - `docs/specs/` — feature specs from the design project, numbered `NNN-name.md`
  - `docs/reference-card/` — printable reference card
  - `CHANGELOG.md`, `README.md`, `.nojekyll` (Pages serves files as-is)
  - `samples/` — real sample photos, **local only** (git-ignored). Never commit photos or exported ZIPs.
- Hosting: GitHub Pages from `main`, root folder. Whatever is on `main` is live on phones, so only merge finished, tested work into `main`; do larger work on a branch.
- Releases: bump `APP_VERSION`, add a CHANGELOG entry, commit, then tag `vX.Y.Z` (app) or `grapher-vX.Y` (Grapher) and push the tag. Earlier versions are recoverable from their tags; do not keep copies such as `LeafRater-v0.6.html` in the repo.
- Next step on the timeline: installable PWA (manifest, icon, service worker offline cache) and a check that IndexedDB data survives updates. A service worker cache must be versioned with `APP_VERSION` so phones pick up new releases.
