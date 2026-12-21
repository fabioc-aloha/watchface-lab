# Watchface Lab

![Banner](assets/banner-watchface-lab.svg)

Fabio Correa's project for making real Apple Watch faces that install as
`.watchface` files and stay on the watch, with no gallery app, no
App Store face app, and no 1-hour fade.

Started 2026-12-18 after finding the public `.watchface` galleries
(Buddywatch, Watchfacely) broken or dead. If the galleries are gone,
make the faces yourself.

**Live gallery: https://fabioc-aloha.github.io/watchface-lab/** - 27 faces in 7 themes with one-tap .watchface downloads, served from this repo's gh-pages branch. Verified live 2026-12-18; GitHub Pages serves the files as application/octet-stream and iOS installs them anyway (the Apple MIME type turned out not to be required in practice).

<img src="assets/preview-ai-theme-framed.jpg" alt="AI Theme face in a real Apple Watch Ultra frame" width="240">

*The AI Theme face in a real Ultra frame. The gallery uses the same
framed preview for every face (frame mockup: CityPNG, keyed and
composited by `scripts/` tooling; the keyed frame lives in
`assets/frame-ultra-starlight.png`).*

## Install a face on your watch

1. On your iPhone, open the live gallery
   (https://fabioc-aloha.github.io/watchface-lab/) or download any
   `.watchface` file from `faces/` in this repo.
2. Tap the file (in Safari downloads, Files, or Mail). The Watch app
   opens with the face previewed.
3. Tap **Add to My Faces**. The face installs on the paired watch as
   a Photos face with the complications noted in the table below.
   No app, account, or gallery service is involved, and the face
   stays on the watch permanently.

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
   exact rendered sizes, with artwork-derived masks and a fresh
   identity per face. **Status: SOLVED and install-verified
   2026-12-18** (test series A-F, see `docs/PROCESS.md`). Every
   gallery face below was made this way. Builder options: a
   preferred scale (0 Small, 1 Medium, 2 Large, 3 X-Large
   stacked), a `comp` token (Calendar top + Battery bottom,
   on the 9 faces whose layout fits), and a `red` token (solid
   standard.red time, on the Britto faces).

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
  build template (its base image is a portrait of Fabio's dog Freddy)
- `scripts/` - the builder
- `docs/` - the reverse-engineering notes and design rules

## Faces so far

| Face | File | Notes |
| --- | --- | --- |
| **AI** | | |
| AI Theme | `faces/AI-Theme.watchface` | Glowing neural network, clean dark top. The first manufactured face. Calendar + Battery |
| Neural Bloom | `faces/Ai-Neural-Bloom.watchface` | Luminous neural-network flower, cyan and violet on black. Calendar + Battery |
| Core Pulse | `faces/Ai-Core-Pulse.watchface` | Glowing processor core with orbiting data rings. Calendar + Battery |
| Starfield Mind | `faces/Ai-Starfield-Mind.watchface` | Brain-shaped constellation over deep space. Calendar + Battery; confirmed on-wrist with live battery |
| **Tech** | | |
| Circuit Board | `faces/Tech-Circuit-Board.watchface` | Macro board, glowing cyan traces, gold chip. Calendar + Battery |
| Data Stream | `faces/Tech-Data-Stream.watchface` | Fiber-optic light streams flowing upward |
| Robot Eye | `faces/Tech-Robot-Eye.watchface` | Android profile, brushed metal, one cyan eye. Smaller file (dark art); install spot-check pending |
| Neon Nights | `faces/Neon-Nights.watchface` | Rain-slick neon street, abstract light only |
| **Places** | | |
| Lisbon Golden Hour | `faces/Lisbon-Golden-Hour.watchface` | Rooftops, yellow tram, Tagus at sunset |
| Paris Dusk | `faces/Places-Paris-Dusk.watchface` | Eiffel Tower and rooftops under lavender sky |
| Santorini Blue | `faces/Places-Santorini-Blue.watchface` | White buildings, blue domes, Aegean light |
| Rio Carnival | `faces/Places-Rio-Carnival.watchface` | Sugarloaf and the bay, warm carnival color |
| **Holidays** | | |
| Christmas Glow | `faces/Holidays-Christmas-Glow.watchface` | Cozy tree, warm lights, snow, dark blue night |
| Halloween Moon | `faces/Holidays-Halloween-Moon.watchface` | Full moon, haunted house, bats, dark purple. Calendar + Battery |
| New Year Fireworks | `faces/Holidays-NewYear-Fireworks.watchface` | Gold and magenta bursts over a skyline. Calendar + Battery |
| **Icons** | | |
| Einstein Pop | `faces/Icons-Einstein-Pop.watchface` | Pop-art Einstein low on the right over near-black (the bright yellow version failed contrast and was replaced). Calendar + Battery |
| Rock Legend | `faces/Icons-Rock-Legend.watchface` | Guitarist silhouette in stage smoke. Smaller file (dark art); install spot-check pending |
| Golden Age Star | `faces/Icons-Golden-Age-Star.watchface` | 1950s Hollywood glamour illustration |
| **Nature** | | |
| Ocean Depth | `faces/Ocean-Depth.watchface` | Luminous teal wave, dark calm top. Calendar + Battery |
| Emerald Forest | `faces/Emerald-Forest.watchface` | Misty canopy, god rays, glowing stream. Downloaded from the gallery and installed 2026-12-18 |
| Desert Dunes | `faces/Nature-Desert-Dunes.watchface` | Golden wind-curved dunes, clean warm sky |
| Alpine Peak | `faces/Nature-Alpine-Peak.watchface` | Snowy peak and pine slopes at dawn |
| Cherry Blossom | `faces/Nature-Cherry-Blossom.watchface` | Blossom branches and petals over a calm pond |
| **Britto** | | |
| Britto Heart | `faces/Britto-Heart.watchface` | Patterned pop heart under a deep navy band, solid red time at Large |
| Britto Cat | `faces/Britto-Cat.watchface` | Patchwork cat under a deep navy band, solid red time at Large |
| Britto Butterfly | `faces/Britto-Butterfly.watchface` | Checkerboard wings under a deep navy band, solid red time at Large |
| Britto Garden | `faces/Britto-Garden.watchface` | Smiling flowers and striped fish under a deep navy band, solid red time at Large |
| **Official path** | | |
| Bowtie Portrait | (Fabio's own export) | Dog portrait, stacked time on the empty left. Working on Fabio's Ultra 4, and the template source |

All 27 artworks were visually inspected on 2026-12-18 (contact
sheets plus individual views): clean time zone on top, no baked-in
text, subjects correct. 27 of 27 pass.

## The gallery site

- Source: the `gh-pages` branch of this repo (static HTML, no
  build step, `.nojekyll`). The site files are assembled in a
  staging folder: `index.html`, `banner.svg`, `previews/<Face>.jpg`
  (the face's own snapshot composited into a real Ultra frame,
  stamped with the time as the face renders it: red on Britto,
  stacked on the X-Large faces, date and battery on the
  complication faces), `faces/<Face>.watchface`, icons.
- Icons: `favicon.ico` (16/32/48), `favicon-16x16.png`,
  `favicon-32x32.png`, `apple-touch-icon.png` (180x180) and
  `icon-192.png`, all rendered from `assets/mark-watch.png` (a crop
  of the AI Theme artwork). Copies live in `assets/`.
- To publish changes: edit the staged site, then push the branch
  with the Git Data API push tooling (see `docs/PROCESS.md`).
  Pages itself was enabled by Fabio in repo Settings; the API
  token has no Pages permission (403).
- Adding a face to the gallery: build it, generate its preview,
  add a card under its theme section, bump the face/theme counts
  in the intro and meta description, push `gh-pages`, and add the
  face and artwork to `main` in the same round.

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
- A manufactured face needs real gradient masks and a fresh
  identity per face, or Apple rejects it or previews the wrong
  photo. The full recipe is in `docs/PROCESS.md` section 6.
- The glass time tint vanishes on flat saturated art. Fixes that
  work: dark art under the time, a navy band, or a solid
  `standard.*` time color (the glass and plain slot values are
  ignored on import). Details in `docs/PROCESS.md` sections
  13-15.
- File size is a weak health signal only: dark artwork compresses
  small (Robot Eye 1.29 MB, Rock Legend 1.40 MB) without being
  broken.

## License

MIT (see `LICENSE`), copyright Fabio Correa, for the builder code,
documentation, and artwork in this repo.
