# Changelog

Each version is also a git tag (`vX.Y.Z` for the app, `grapher-vX.Y` for the Grapher). Entries before 0.7.1 were reconstructed from the design project when the repository was created on 2 Dec 2026.

## Leaf Rater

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
