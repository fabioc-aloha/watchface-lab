# Watchface Lab

![Banner](assets/banner-watchface-lab.svg)

Fabio Correa's project for making real Apple Watch faces that install as
`.watchface` files and stay on the watch, with no gallery app, no
App Store face app, and no 1-hour fade.

Started 2026-12-18 after finding the public `.watchface` galleries
(Buddywatch, Watchfacely) broken or dead. If the galleries are gone,
make the faces yourself.

**Live gallery: https://fabioc-aloha.github.io/watchface-lab/** - 27 faces in 7 themes with one-tap .watchface downloads, served from this repo's gh-pages branch. Verified live 2026-12-18; GitHub Pages serves the files as application/octet-stream and iOS installs them anyway (the Apple MIME type turned out not to be required in practice).

## How it works

There are two production paths, both ending in a real `.watchface`:

1. **The official path.** Design artwork around the Photos face's
   Time Size layouts, drop the image into the Photos face in the
   Watch app, then Share > Mail to export a genuine `.watchface`.
   See `docs/PHOTO-FACE-DESIGN.md`.
2. **The reverse-engineered path.** A `.watchface` is a plain ZIP
   with a simple, documented-in-this-repo structure
   (`docs/WATCHFACE-STRUCTURE.md`). `scripts/build_watchface.py`
   clones a real exported template and swaps in new artwork at the
   exact rendered sizes. First build: `faces/AI-Theme.watchface`.
   **Status: built and structurally verified, install test on a real
   iPhone/Watch still pending.**

## Documentation

- `docs/PROCESS.md` - the full story and the exact procedure:
  the problem, the dead galleries, the reverse engineering, the
  A-F test series, the rules, troubleshooting, open questions
- `docs/WATCHFACE-STRUCTURE.md` - the .watchface file anatomy
- `docs/PHOTO-FACE-DESIGN.md` - Time Size layouts, nudging
  Dynamic, and the proportion rules

## Layout

- `artwork/` - source images, composed at the Ultra frame ratio
  (410x502 points, artwork exported at 820x1004 px)
- `faces/` - finished `.watchface` files, ready to tap-install
- `template/` - a real face exported from the Watch app, used as the
  build template (kept local, not in git: it contains a personal photo)
- `scripts/` - the builder
- `docs/` - the reverse-engineering notes and design rules

## Faces so far

| Face | Theme | Path | Status |
| --- | --- | --- | --- |
| AI Theme | Glowing neural network, clean dark top for the time | Reverse-engineered | Installed and working on Fabio's Ultra 4 |
| Bowtie Portrait | Dog portrait, stacked time on empty left | Official (Photos export) | Working on Fabio's Ultra 4 |

## Companion Space

"Popular Faces" (Muse Space) is the visual gallery for this project:
the 12 native face recipes, the photo-face artworks, the Time Size
guide, and the verified download sites (Apple RED and DiscLula live
as of 2026-12-18; Buddywatch down, Watchfacely 404).

## Rules learned the hard way

- Verify a download site live before linking it. A search crawl can
  be 600+ days old; Watchfacely looked alive and was a 404.
- Artwork must be authored at the watch frame ratio. Phone-tall
  images get re-cropped by the Watch app and the composition breaks.
- No scripts in deliverables meant for iPhone Files/Safari. Plain
  HTML and plain links or it does not work on the phone.
