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

Conclusions:

1. Time Size does not just change the font. The system re-crops the
   photo per size, and Dynamic's chosen crop is stored in the file.
2. The masks drive the depth effect (time layered behind the
   subject). A black mask means no foreground subject, time in front.
3. Because the bases are pre-rendered at 552x672, a rebuilt file can
   control framing exactly by rendering artwork at that size.

## Hosting / installing

- Serve with MIME type `application/vnd.apple.watchface`
  (per Apple developer documentation, "Sharing an Apple Watch face").
- On the paired iPhone: tap the file/link, Allow, Watch app opens,
  Add to My Faces. The face then lives in the normal carousel,
  permanently, with no app running.

## Open questions

- Does iOS validate anything beyond structure (checksums, the
  plist's localIdentifier, crop consistency) on install? Unknown
  until the first rebuilt file is install-tested.
- Do the snapshot PNGs need to match the bases for install, or are
  they preview-only? Assumed preview-only, regenerated anyway.
