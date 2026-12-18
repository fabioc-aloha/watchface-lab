# The .watchface file format, as reverse-engineered

Studied 2026-12-18 from `Photos.watchface` (2,706,190 bytes), a Photos
face exported from the Watch app on an Apple Watch Ultra 4 and mailed
via Share > Mail. A `.watchface` is a plain ZIP archive, deflate
compressed. No code, and no signature folder was found in this export.

## Contents of the studied file

| Entry | Size | What it is |
| --- | --- | --- |
| `face.json` | 473 B | The face recipe (see below) |
| `metadata.json` | 243 B | Device class + complication slots |
| `snapshot.png` | 811x949 | Preview with illustrated bezel |
| `no_borders_snapshot.png` | 633x771 | Preview, display area only |
| `Resources/Images.plist` | 4,816 B | Photo layout data (binary plist, version 2) |
| `Resources/base_*.heic` x4 | 552x672 each | The photo, pre-rendered per Time Size layout |
| `Resources/mask_*.png` x3 | ~552x672, grayscale | Subject (depth) masks |

## face.json (Photos face example)

- `bundle id`: `com.apple.NTKParmesanFaceBundle` (the Photos face)
- `face type`: `bundle`, `version`: 4, `resource directory`: true
- `customization`: content = manual, position = dynamic,
  typeface = modern, style = natural, numerals = style 1,
  time color slot = `time.glass_05`
- Time color families (measured 2026-12-18): `time.glass_*` and
  `plain.*` are ignored on import (the glass tint always wins).
  The `standard.*` family (e.g. `standard.red`, from the editor's
  Time Color picker) renders as a true solid color. The builder's
  `red` token writes `standard.red`.
- Complications (optional, transplantable): a `complications`
  block in face.json (top/bottom app + descriptor) plus
  metadata.json `complications_bundle_ids`,
  `complications_names`, and `complication_sample_templates`
  (Battery needs a UtilitarianSmallFlat sample with a "100%"
  text provider). The builder's `comp` token writes the proven
  Calendar-top + Battery-bottom pair.
- Collections: multiple imageList entries in one file (one per
  photo, 8 layout codes each) cycle on the watch; same bundle.
- `customData`: per-slot style entries (plain / tritone / standard.red)

## metadata.json

- `device_size`: 9 (49mm Ultra class)
- `complications_bundle_ids`: top and bottom both
  `com.apple.nanotimekit.off` (Photos faces carry no complications)
- `version`: 2

## Images.plist: the important part

One image entry, with **four layouts, one per Time Size**, each with
its own `originalCrop` into the source photo and its own rendered
base file:

- xst, st layouts: crop ~833x1015 at origin x~447 (tight center zoom)
- mt layout: crop ~808x983 at origin (458, 136), no mask
- ll layout: crop ~1211x1475 at origin x=3 (zoomed out, shifted left)

Source photo was 1280x1664. All crops have aspect 0.8214, matching
the 552x672 renders and the Ultra's 410x502 frame.

The plist also carries `preferredTimeLayout` per face: `scale`
selects the layout the face opens in. Measured map (test series
H): 0 = Small (top), 1 = Medium (top), 2 = Large (top),
3 = X-Large stacked (left). No bottom single-line layout exists
in this face type. The builder's third argument sets it.

Conclusions:

1. Time Size does not just change the font. The system re-crops the
   photo per size, and Dynamic's chosen crop is stored in the file.
2. The masks drive the depth effect (time layered behind the
   subject). A black mask means no foreground subject, time in front.
3. Because the bases are pre-rendered at 552x672, a rebuilt file can
   control framing exactly by rendering artwork at that size.

## Hosting / installing

- Apple documents the MIME type `application/vnd.apple.watchface`
  ("Sharing an Apple Watch face"). In practice GitHub Pages
  serves the files as application/octet-stream and iOS installs
  them anyway (verified 2026-12-18).
- On the paired iPhone: tap the file/link, Allow, Watch app opens,
  Add to My Faces. The face then lives in the normal carousel,
  permanently, with no app running.

## Open questions (updated after the A-F series)

- Validation beyond structure: yes, in effect. Degenerate masks
  are rejected and the plist identity steers the gallery preview
  (see the rebuild recipe below). No checksum or signature has
  been observed.
- Snapshots are preview-only; regenerated ones install fine.
- Still open: whether a top-only complication encodes cleanly
  (both-off and both-on are the only observed states), and the
  full standard.* color vocabulary beyond red, white, black.

## The rebuild recipe (solved 2026-12-18, test series A-F)

Install tests on Fabio's Ultra 4, one variable at a time:

| Test | Change vs template | Result |
| --- | --- | --- |
| A | Rezip only, contents byte-identical | Installs |
| B | Base images swapped only | Installs, watch shows new art, Watch app gallery preview still shows the template photo |
| C | B + regenerated snapshots | Installs |
| D | B + flat black masks | **Rejected**: "not available with your current version of watchOS" |
| E | C + masks derived from the artwork (luminance, blurred, original ICC + EXIF) | Installs |
| F | E + fresh UUID identity (filenames + plist localIdentifier) | Installs, gallery preview correct everywhere |

Rules that fall out of the series:

1. **Masks must be real images.** Apple's masks carry 256 gray
   levels plus an Apple gray ICC profile and EXIF. A constant-value
   mask is rejected with the generic watchOS version error, which
   is Apple's catch-all validation message, not a version problem.
2. **The Watch app gallery preview resolves the plist
   localIdentifier against the Photos library.** Keep the
   template's ID and the gallery previews the template's photo,
   while the watch itself renders the file's base images
   correctly. Give every manufactured face a fresh UUID.
3. Snapshots are not install-critical; regenerated ones pass.
4. Zip packaging should mimic the template's per-entry metadata.
   (Test A cleared the rezip path; the first failed build differed
   in packaging AND masks, and D isolated masks as the cause.)
