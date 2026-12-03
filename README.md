# Leaf Rater

Phone-first web app that measures disease severity on crop leaves as % of leaf area (healthy / chlorotic / necrotic), for researchers, breeders, trial and extension staff, and students. Each rating keeps its mask, classifier version and app version, so every number can be audited.

- **Leaf Rater** — `index.html`. Train a classifier on your own leaves, lock it, rate sessions, correct masks, export CSV and session ZIPs.
- **Leaf Rater Grapher** — `grapher/index.html`. Reads Leaf Rater CSVs and session ZIPs from several dates; disease progress curves, AUDPC and single-date graphs.

## Use it

Once GitHub Pages is on:

- App: `https://<username>.github.io/leaf-rater/`
- Grapher: `https://<username>.github.io/leaf-rater/grapher/`

Both are single HTML files with no server: images and ratings stay in the browser on your device (IndexedDB) and move between devices only by ZIP export and import.

## Status

Current app version: 0.7.1. Development notes and decisions live in a separate design project; feature specs arrive in `docs/specs/`. See `CHANGELOG.md` for the version history.

## Copyright

© 2026 Wim Dejonghe. All rights reserved. The source is visible so the app can be hosted on GitHub Pages; no licence to copy, modify or redistribute it is granted.
