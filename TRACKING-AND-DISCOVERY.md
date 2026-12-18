# Tracking and Discovery — Watchface Lab

Fleet reference for the CorreaX Fleet Tracker (tracker.correax.com).
This site joined the fleet on 2026-12-18.

## Identity

- **siteKey:** `watchface-lab`
- **Label:** Watchface Lab
- **Live URL:** https://fabioc-aloha.github.io/watchface-lab/
- **Origin (collect/CORS):** `https://fabioc-aloha.github.io`
  (the browser Origin has no path; it is shared by every
  fabioc-aloha.github.io project page, and only this gallery is
  bound to the siteKey)
- **Hosting:** GitHub Pages, repo `fabioc-aloha/watchface-lab`,
  branch `gh-pages`
- **Consent mode:** `eu-opt-in` (explicit consent required for
  European timezones, on by default elsewhere, denial always
  honored)

## Client form

Hosted client, no local tracker code:

- `<script src="https://tracker.correax.com/client/v1/tracker.js"
  data-site-key="watchface-lab" data-consent-mode="eu-opt-in">`
  in `<head>` of `index.html` (gh-pages branch).
- `client/tracker-bootstrap.js` (fleet-standard consent wiring)
  loaded at the end of `<body>`, **after** the
  `#analytics-choice` aside it wires. Order matters: the
  bootstrap queries the aside on execution.
- The `#analytics-choice` aside (fleet-standard markup and ids)
  sits immediately before the bootstrap tag.

This tracker client is the gallery's only JavaScript, added with
Fabio's approval on 2026-12-18; the page is otherwise zero-script
by design. Keep it that way: no other scripts.

If `index.html` is ever regenerated, re-apply the tag, the aside,
and the `client/` folder or tracking silently stops.

## Conversion goals

None registered. The gallery has no outbound-retail surface; its
`.watchface` downloads are same-origin file links. A download
goal could be added in the tracker registry if wanted.

## Known gaps

- **Discovery health is off** for this site in the tracker
  registry (`discoveryHealth: false`). The fleet health checks
  assume a site's origin is its homepage; this site lives under
  the `/watchface-lab` path of a shared origin, so the checks
  would assess the wrong site. Supporting path-hosted sites
  needs a registry `healthBaseUrl` field (noted in the tracker
  repo's TODO).
- The tracker's per-site detail page links to the bare origin
  (the registry's `primaryOrigin`), not the `/watchface-lab`
  path. Cosmetic only.

## Shared fleet rules

- Cookieless, first-party only; no raw IPs stored; visitor
  counting is same-day only (salt rotates daily).
- Retention: 365 days.
- Consent is stored per origin in the visitor's browser under
  the fleet key `correax.constellation-tracker.consent.v1`.
