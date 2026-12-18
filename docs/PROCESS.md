# Watchface Lab: the full process, end to end

Written 2026-12-18, the day the project went from "the galleries
are dead" to a working face factory. This is the complete record:
the problem, the dead ends, the reverse engineering, the test
series, and the exact procedure to make a new face now.

## 1. The problem

Fabio wanted custom faces on his Apple Watch Ultra 4 that behave
like real faces: installed permanently, in the normal carousel,
Always-On, no app running.

The App Store route fails that test. Full-screen face apps like
Clockology are apps, not faces: per Clockology's own FAQ, the app
only stays in front if you set Settings > General > Return to
Clock > After 1 hour and wake the watch at least hourly;
notifications, covering the display, or taking the watch off send
it back to the real clock. One hour and it fades.

The reason is structural: watchOS has no third-party watch face
API and no face store. Developers cannot write a face the way they
write an app. Every real face is an Apple face type (Modular Ultra,
Wayfinder, Photos, Infograph...) plus configuration.

## 2. The one official door: face sharing

Since watchOS 7, Apple supports sharing a configured face as a
`.watchface` file (Apple Support, "Share Apple Watch faces"; Apple
Developer, "Sharing an Apple Watch face"):

- In the Watch app, tap a face, tap Share, send by Messages/Mail
  or save to Files. Mail is the route to use for publishing,
  because it includes both the `.watchface` file and a preview.
- The file is a recipe: face type, configuration, color, images it
  displays, complications. It contains no personal data; things
  like Activity and Calendar show the installer's own data.
- Install: on the paired iPhone, tap the file or link, Allow, the
  Watch app opens, tap Add to My Faces. Done: permanent, no app.
- Hosting a file on a website: serve it with MIME type
  `application/vnd.apple.watchface`.

The public galleries built on this (Buddywatch, Watchfacely,
Facestock and friends) were checked live on 2026-12-18:

- **Buddywatch: down.** Every page, homepage and face pages,
  returns HTTP 500 with "Your server is running PHP version 5.4.45
  but WordPress 5.5.18 requires at least 5.6.20."
- **Watchfacely: dead.** watchfacely.com redirects to
  www.watchfacely.com and returns 404, verified in a live browser
  on Fabio's iPhone. (A 639-day-old search crawl made it look
  alive. Lesson recorded in the README: verify live, always.)
- **Apple (PRODUCT)RED: live.** apple.com/product-red, nine free
  faces, open the page on iPhone. Requires iOS 26+, watchOS 11+.
- **DiscLula: live.** disclula.com/apple-watch-faces.php, 17
  disc-golf themed faces with working Add buttons.

Two working sources, neither a general gallery. Hence this lab:
if the galleries are gone, manufacture the files ourselves.

## 3. Path one: the official Photos-face pipeline

The Photos face turns any image into a real face. Design rules are
in `docs/PHOTO-FACE-DESIGN.md`; the short version:

- Time Size is the layout control (Dynamic, X-Large stacked,
  Large low, Medium and Small top). There is no position switch.
- Dynamic is auto, and the image nudges it: subject right + empty
  left gives stacked time on the left; clean sky on top gives a
  top layout; calm band at the bottom gives the low layout.
- Author artwork at the frame ratio, 820x1004 px (410x502 points).
  Phone-tall art gets re-cropped by the Watch app and the
  composition breaks; this bit us once, with a bow tie cut off,
  before the rule existed.
- Flow: save art to Photos, build the face in the Watch app, then
  Share > Mail to export a genuine `.watchface`.

Fabio's Freddy bow-tie face was made this way, and its export
became the template for path two.

## 4. Path two: reverse-engineering the file

The exported `Photos.watchface` (2,706,190 bytes) was unzipped and
studied. Full anatomy in `docs/WATCHFACE-STRUCTURE.md`. Headlines:

- It is a plain ZIP. No code, no signature folder found.
- `face.json`: Photos bundle `com.apple.NTKParmesanFaceBundle`,
  position dynamic, typeface modern, time color `time.glass_05`.
- `metadata.json`: device_size 9 (49mm class), complications off.
- `Resources/` holds the photo pre-rendered four times at
  552x672 HEIC (one per Time Size layout, each with its own crop
  recorded in `Images.plist`), three grayscale subject masks for
  the depth effect, and the plist that ties it together with a
  Photos library `localIdentifier`.
- Two snapshot PNGs are the previews.

Hypothesis: clone the ZIP, swap the renders, keep everything else
consistent, and iOS will accept a manufactured face.

## 5. The test series (2026-12-18, Fabio's Ultra 4)

The first manufactured build (AI theme: glowing neural network,
dark clean top for the time) was rejected with "This watch face is
not available with your current version of watchOS." That message
is Apple's generic validation refusal, not a version diagnosis.
Bisected one variable at a time, Fabio tapping each test:

| Test | Single change | Result |
| --- | --- | --- |
| A | Rezip the untouched template | Installs |
| B | Swap the 4 base images only | Installs; watch shows AI art; Watch app gallery previews Freddy |
| C | B + regenerated snapshots | Installs |
| D | B + flat black masks | **Rejected, same generic error** |
| E | C + masks built from the artwork itself | Installs |
| F | E + fresh UUID identity everywhere | Installs; previews correct everywhere |

## 6. The rules the tests bought

1. **Masks must be real images.** Apple's masks are gradient
   images (256 gray levels) carrying an Apple Generic Gray ICC
   profile and EXIF. A constant black mask is rejected. Working
   substitute: the artwork's own luminance, Gaussian-blurred,
   saved with the original mask's ICC profile and EXIF copied
   over. Bonus: the bright parts of the art become the "subject"
   the time can layer behind.
2. **The gallery preview is a library lookup.** The Watch app
   resolves the plist's `localIdentifier` in the Photos library
   and previews that photo. Keep the template's ID and every
   manufactured face previews as the template's dog. The watch
   itself never looks it up; it renders the file's base images.
   Fix: fresh UUID per face, in the plist and in every resource
   filename (`base_*`, `mask_*`).
3. **Snapshots are not install-critical.** Regenerated snapshots
   (artwork on a black canvas, plus a borderless version) pass.
4. **HEIC encoding that works:** 552x672, HEVC, Main Still Picture
   profile, quality 90, via pillow-heif (libheif/x265). Apple's
   originals differ in trivia (560 coded width, extra `MiPr`/`MiHB`
   brands, content light level data); none of it mattered.
5. **Zip like Apple:** deflate, and copy each entry's metadata
   (create_system, external attributes, extra field, timestamps)
   from the template.

## 7. Making a new face now (the procedure)

Prereqs, one time:

- A template: on the iPhone, build any Photos face, Share > Mail
  it to yourself, save the attachment as
  `template/Photos-template.watchface` in this project. It is
  gitignored (it contains your photo) and never leaves the disk.
- Python deps: Pillow plus pillow-heif, importable via
  `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages`
  in this environment (pip `--user` install).

Per face:

1. Make the artwork. Any source: generated, photographed,
   designed. Compose for the time layout (see the design doc):
   keep the time zone empty, subject inside the frame, nothing
   important at the edges. Square or tall both fine, the builder
   center-crops to the frame ratio; 820x1004 native is best.
2. Build:
   `python3 scripts/build_watchface.py artwork/<art>.webp faces/<Name>.watchface`
   The builder swaps the bases, derives the masks, regenerates
   the snapshots, mints a fresh identity, and rezips Apple-style.
3. Send the file to the iPhone (chat attachment, AirDrop, Files).
4. Tap it, Allow, Add to My Faces. Verify on the watch itself,
   and check the Watch app gallery preview shows the new art
   (it will, thanks to the fresh identity).
5. Log the face in the README table and push the `.watchface`
   plus artwork to this repo.

## 8. Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| "Not available with your current version of watchOS" | Generic validation refusal; in our tests, a degenerate mask | Use artwork-derived masks with ICC/EXIF (the builder does) |
| Gallery preview shows the wrong photo | Template's Photos ID still in the file | Fresh UUID per face (the builder does) |
| Face installs, preview in share sheet looks plain | Snapshots are simple composites | Cosmetic; watch renders from bases |
| Composition cropped wrong on the watch | Source art not at frame ratio and subject near edges | Recompose at 820x1004, subject inside the safe frame |
| Face app face disappears after an hour | It is an app (Clockology class), not a face | Use a real `.watchface` from this lab |

## 9. Known limits and open questions

- Template is a Photos face for device_size 9 (Ultra). Other
  device classes and other face bundles (Modular Ultra with
  complications, Wayfinder) are untested as templates. The same
  clone method should apply, but complication slots carry app
  bundle IDs and sample templates in metadata; expect a new
  test series.
- The depth effect with derived masks is approximate: luminance
  is not a true subject segmentation. For a portrait, a real
  subject mask would layer the time more accurately.
- Whether iOS accepts a manufactured face on a phone that never
  had the template's photo is implied by test F (fresh ID,
  nothing to resolve) but only tested on Fabio's phone.
- Hosting: RESOLVED 2026-12-18. The gallery lives at
  https://fabioc-aloha.github.io/watchface-lab/ (gh-pages branch
  of this repo, five themes). GitHub Pages serves .watchface as
  application/octet-stream, and iOS installs from it regardless;
  Apple's recommended MIME type is not required in practice.
  Pages was enabled by Fabio in repo Settings (the API token
  lacks the Pages permission, 403). The Popular Faces Space can
  still link the gallery as its download source.

## 10. The gallery (2026-12-18, later the same morning)

The faces needed a storefront, so the repo serves one itself:

- Fabio enabled GitHub Pages in repo Settings (the API token
  lacks the Pages permission; enabling it via the API returns
  403). Source: the `gh-pages` branch, root folder.
- Live at https://fabioc-aloha.github.io/watchface-lab/
- The branch is a self-contained static site: `index.html`,
  `banner.svg`, one preview JPG and one `.watchface` per face,
  favicon set and Apple touch icon (rendered from the AI Theme
  art mark), `.nojekyll`. No JavaScript.
- Publishing is a full-tree Git Data API push of the staged site
  folder to `gh-pages`; verification is a live fetch of the page
  and HEAD checks on the icons and a face file.
- Pages serves `.watchface` as `application/octet-stream`; iOS
  installs from it anyway (verified with Emerald Forest, and by
  the gallery page rendering and downloading on Fabio's iPhone).

## 11. The theme production run (2026-12-18)

After the gallery went live with 5 faces, production scaled by
theme: six builders in parallel (AI, Tech, Places, Holidays,
Icons, Nature), three faces each, all through the same builder,
followed by a Britto set of four made the same way (solid color
field on top in Britto style, patterned subject below). Total:
27 faces in 7 themes.

Quality gate: Fabio asked for a visual inspection of every image.
All 27 artworks were inspected (labeled contact sheets per theme,
plus individual views of the Britto set) against three checks:
clean time zone on top, no baked-in text or numbers, correct
subject. Result: 27 of 27 pass. One minor note: New Year
Fireworks has bursts in the upper-middle, below a clean dark top
strip. Two files are small because dark art compresses (Tech
Robot Eye 1.29 MB, Icons Rock Legend 1.40 MB); their install
spot-check is still pending and file size alone is not treated
as a defect.

## 12. Inventory (2026-12-18)

- Repo: github.com/fabioc-aloha/watchface-lab (private). `main`
  holds docs, artwork, faces, builder, brand assets. `gh-pages`
  holds the gallery site.
- Local: ~/workspace/projects/watchface-lab
- Gallery: https://fabioc-aloha.github.io/watchface-lab/ -
  27 faces, 7 themes (AI, Tech, Places, Holidays, Icons, Nature,
  Britto), favicon and Apple touch icon live.
- Faces: 27 manufactured (all install-verified as a class by the
  A-F recipe; confirmed on the watch or in My Faces since: AI
  Theme, Emerald Forest, Ai-Core-Pulse with complications,
  Ai-Starfield-Mind with complications on-wrist, Einstein Dark;
  Robot Eye and Rock Legend spot-checks pending). Bowtie
  Portrait (official path, working, and the template source).
- Companion Space: Popular Faces (Muse Space) with the native
  recipes, photo artworks, and design guides.
- Test files A-F are kept locally under `tests/`, out of git.
- The template stays local and gitignored. Push tooling note:
  full-tree push scripts ignore `.gitignore`; verify the tree
  after any full-tree push (see section 4 history in the project
  log: the template entered one early commit and was removed,
  history rewritten, before the repo was shared anywhere).

## 13. The contrast investigation (2026-12-18, G and H test series)

Fabio reported the time hard to read on most faces. Two test
series on his Ultra 4 isolated the causes:

- The time renders in a frosted "glass" style that tints from the
  artwork under it. On a flat saturated color (the Britto yellow
  band) the tint matches the background and the digits vanish.
  Over busy multicolor art the frost goes pale and reads better.
- Test series G: editing face.json's `time-color` slot
  (glass_01, plain.plain, slot removed) changed nothing visible.
  The slot is ignored on import.
- Test series H: Images.plist `preferredTimeLayout.scale` DOES
  control the layout a manufactured face opens in. Measured map:
  0 = Small (top), 1 = Medium (top, template default),
  2 = Large (top), 3 = X-Large stacked (left). There is NO
  bottom single-line layout in this face type; position is
  dynamic around the subject. An earlier "time low" gallery
  conversion was reverted on this evidence.
- Consequences baked into the builder (optional third argument,
  the preferred scale): clean-top faces open at Medium, the
  Britto faces at Large with their top bands recolored to deep
  navy (a Britto staple) so the frosted time reads, and the
  stacked compositions (Robot Eye, Rock Legend, Cherry Blossom)
  open at X-Large stacked with dark or clean left columns.
  Einstein first got the same navy recolor, then failed anyway
  and was replaced by a dark composition (section 14).
- The editor's solid Time Color picker turned out to be the
  real lever after all: section 14 (the standard.* family).

## 14. Complications, collections, and solid time colors (2026-12-18)

Three reference exports from Fabio's own editor work moved the
lab again:

- **Complications are transplantable.** His "Contrast" export
  (our robot face + his edits) carried Calendar (top) and
  Battery (bottom). The encoding lives in face.json
  `complications` plus metadata.json `complications_bundle_ids`,
  `complications_names`, and `complication_sample_templates`
  (Battery needs a CLKComplicationTemplateUtilitarianSmallFlat
  sample with a "100%" text provider). Test J (Ai-Core-Pulse +
  the transplanted encoding) installed with both complications
  live: builder support confirmed.
- **Collections are multi-entry plists.** His "Collection"
  export holds 10 photos in one face: imageList with 10 entries,
  8 layout codes per photo (ll, lr, mb, mt, sb, st, xsb, xst),
  masks only where depth applies, preferredTimeLayout
  {alignment 1, scale 3}. Same Parmesan bundle, content still
  "manual". Buildable with the same recipe, more entries.
- **Solid time colors exist and render.** The Collection export
  carries `time-color: standard.red`, set in the editor's Time
  Color picker, and his My Faces screenshot shows it rendering
  as true solid red. The G series never tested the standard
  family (only glass and plain variants, which import ignores).
  Tests L1/L2 (standard.white / standard.black on the yellow
  Britto band) were built and sent; before their verdict came
  back, Fabio's own editor-set red faces (the Collection export
  and a Britto Garden he set himself) had already proved the
  standard family renders solid, and red shipped (section 15).
  L1/L2 stand as unneeded.
- **Einstein verdict:** the bright pop version failed contrast
  in every layout and recolor. The fix that worked (Test K,
  confirmed installed) is the dark-pattern composition: portrait
  low-right, near-black everywhere else. It replaced the pop
  version in the gallery.

Complications rollout (same day, Fabio's call: only where the
layout fits): the builder gained a `comp` argument. Applied to 9
faces whose top and bottom zones are both dark or calm (AI Theme,
Ai-Core-Pulse, Ai-Neural-Bloom, Ai-Starfield-Mind, Ocean-Depth,
Tech-Circuit-Board, Halloween Moon, New Year Fireworks, Einstein
Dark); skipped on stacked layouts, bright skies, and busy or
bright bottoms. Gallery cards carry a CALENDAR + BATTERY tag.


## 15. Red shipped, stamped previews, and the collection test (2026-12-18)

- **Red time approved and shipped.** Fabio set red on Britto
  Garden in the editor himself, liked it, and approved baking
  it in. The builder accepts a `red` token that sets the
  time-color slot to standard.red (it composes with the `comp`
  token). All four Britto faces were rebuilt at Large with red
  and published to the gallery, replacing the glass versions.
  Spec lines read "LARGE, RED ON THE DARK BAND".
- **On-wrist confirmation.** Fabio's photo of Ai-Starfield-Mind
  on his wrist shows the date, the time, and 33% battery: the
  real value, not the file's 100% sample, so the transplanted
  complications are fully live. His My Faces screenshot also
  shows Starfield and Core Pulse installed with complications,
  beside his own red-time Britto Garden.
- **Stamped previews.** Gallery previews for all 27 faces now
  carry a render of the time as the face actually displays it,
  stamped onto the framed preview (red for Britto, stacked 10
  over 09 for the three X-Large faces, date and battery on the
  nine complication faces), generated from each face's own
  no_borders_snapshot so the preview matches the shipped file.
  The gallery shows the real look instead of bare art.
- **Test M collection (built, awaiting verdict).** One
  .watchface cycling the 9 complication faces, each cloned
  from the proven single-face entry with fresh identity,
  artwork-derived masks, top layout, and Calendar + Battery.
  Structurally verified (9 plist entries, 36 bases, 27 masks,
  every reference resolves); install verdict pending. If it
  cycles, collection support gets formalized in the builder.
