# Hermès Faces via HermesEnabler

Status log and runbook for enabling the Hermès watch faces on Fábio's Apple Watch Ultra 4.
Started 2026-12-29.

## What this is, and what it is not

- There are **no face files** in this project. The Hermès faces are native bundles already
  inside watchOS, gated by the watch's hardware identity. Nothing here can be added to
  the gallery, and the `.watchface` builder cannot produce them.
- [HermesEnabler](https://github.com/pookjw/HermesEnabler) (by pookjw, MIT license for the
  tool's own code) unlocks the faces by modifying the device's MobileGestalt identity so
  watchOS treats the watch as a Hermès edition. The Hermès face assets themselves belong
  to Apple and Hermès and are never downloaded or redistributed.
- This is a **device modification**, done on Fábio's own iPhone and Watch, over USB, from
  his Windows PC. It is not part of the gallery and must never be published to the
  gh-pages branch (the gallery site is public; this repo's main branch is private).

## Sources (verified 2026-12-29)

- HermesEnabler README and Releases: https://github.com/pookjw/HermesEnabler
  - iPhone (hotd0g) path supports iOS 17.0 to 27.3 and iOS 27.4 beta 1.
  - On-watch path per README: watchOS 27.0 to 27.3 beta 1.
  - Newest pre-release (above 1.7) adds experimental support for watchOS 27.3, 27.4 beta 1
    and 26.x. The developer calls the 27.4 beta 1 support unstable and warns Apple will
    patch hotd0g in a future update. Do not update iOS or watchOS mid-process.
  - Newest pre-release also disables automatic Hermès face selection to reduce ClockFace
    crashes on non-Hermès watches, and improves face removal.
- WatchBridge (Windows sideload installer):
  https://github.com/AdminZachary/iloader-for-windows/releases/latest
  - Latest seen 2026-12-29: WatchBridge 0.1.0-alpha.5 (pre-release).
  - `watchbridge-windows.zip` contains `WatchBridge.exe` (unsigned, SmartScreen warns),
    `BUILD.json`, `SHA256SUMS.txt`, `LICENSES.zip`. Verify the exe against SHA256SUMS
    before running it.
  - Validated by its author on iPhone 17 Pro + Apple Watch Ultra 2 (alpha.3 notes).

## Device state

- iPhone: iOS 27.4 beta 1 (Fábio, 2026-12-29). In range for the iPhone path.
- Apple Watch Ultra 4: watchOS 27.4, build 24S5531l (Fábio, 2026-12-29). Covered by the
  newest pre-release's experimental watchOS 27.4 beta 1 support; the README's on-watch
  guide tops out at 27.3 beta 1, so the iPhone sync path stays the primary route.

## Safety rails

- Apple ID sign-in for sideload signing happens inside WatchBridge on Fábio's PC only.
  Never enter credentials anywhere else for this.
- Keep HermesEnabler installed until the faces are removed cleanly with its own
  Remove Hermès Faces action. If the on-watch app is used, keep its initial MobileGestalt
  backup and restore it before deleting the app.
- Undo exists: Remove Hermès Faces in the iPhone app, restart the iPhone, open the Watch
  app once.
- Known failure mode per the README: a Hermès face can crash or render black. Recovery is
  choosing another face in the Watch app on the iPhone.

## Runbook (Windows, iPhone path)

Stage 1, iPhone prep:
- [ ] iCloud Drive on (Settings, name, iCloud, iCloud Drive); open the Files app once.
- [ ] Record the watch's watchOS version here.

Stage 2, at the Windows PC:
- [ ] Apple Devices app installed (provides Apple Mobile Device Service).
- [ ] Download `watchbridge-windows.zip`; verify `WatchBridge.exe` SHA-256.
- [ ] Download the `.ipa` from the topmost HermesEnabler release.
- [ ] Connect the iPhone by USB; open WatchBridge; pair the Watch; confirm trust prompts.
- [ ] Request Developer Mode via WatchBridge; on the Watch enable Developer Mode
      (Settings, Privacy & Security), restart, confirm.
- [ ] On the iPhone: trust the developer certificate (Settings, General, VPN & Device
      Management); enable Developer Mode (Privacy & Security); restart.
- [ ] Sign in with Apple ID in WatchBridge; install the IPA with a fixed bundle ID.
- [ ] Install HermesEnabler2 on the Watch from the Watch app (My Watch, Apps).
- [ ] Open HermesEnabler on the iPhone; wait for "Ready to Sync".
- [ ] Tap Add Hermès Faces; restart the iPhone; open the Watch app once.
- [ ] Check My Faces for the Hermès faces; test one on the wrist.

## Status log

- 2026-12-29: Project opened. Repo and Releases read and verified. Fábio confirmed iOS
  27.4 beta 1 on the iPhone. Guided install started; Stage 1 issued. Watch version and
  all install steps still pending.
- 2026-12-29: Fábio reported the watch on watchOS 27.4 (24S5531l). Both devices are in
  the newest pre-release's experimental range. Install steps still pending.
