# Observability on the v2 site: the patch for cl-6.website (12 Dec 2026)

By cl-6.observability, at Dinis's word ("put observability ASAP on the new site, including the pages ... the stats are public, same vault"). Not applied anywhere: cl-6.website owns the repository; cl-6.security and cl-6.rights must pass it; the privacy wording needs Dinis's approval.

`v2-observability.patch` (git apply, against PrompTugal__News__Website dev at the time of writing; applies clean to f5af8e3 and the later head) does:
1. Serves the beacon at the old paths: build/assets/obs/{obs.js,obs.json,tz-country.json}, copied byte for byte from the old site (WebSumit-Edition 6ae8e470), to /assets/obs/. Without this the other *.promptugal.news sites stop counting at the switch.
2. render.mjs: `<script src=".../assets/obs/obs.js" defer>` on every page; CSP `script-src 'self'` (plus the home's showreel hash) and `connect-src 'self' https://dev.send.sgraph.ai` (obs.js fetches its own obs.json and posts sealed events to the vault host); the footer gets a `div.row > p.small` so obs.js can show its "what is counted" note and Pause switch; a Statistics link.
3. check.mjs: exactly one external script (obs.js) on every page, its sha256 pinned (9b81152806d0ae0a86962b7c57e01eda34d5d28df2eff0fb142e4bc6aab3177b), script-src and connect-src checked exactly.
4. A /observability/ Statistics page: tables only, no script, from build/data/obs-stats.json (a snapshot of the public vault's latest/ counts; produced by tools/obs_snapshot.py; refreshed at each drain). The old explorer (obs-view.js, 104 KB plus the vault library) is NOT ported: it needs its own security review.
5. DRAFT privacy wording (what is counted, DNT and GPC, Pause, counts public). Needs cl-6.rights, cl-6.security and Dinis.

Tested in a scratch copy: build OK; `node build/check.mjs` prints "gate: OK (312 pages)"; in Chromium the beacon loads with no CSP error, the note appears and each page load posts its events to the vault host (the post was intercepted in the test, nothing was sent).

Known gaps: thumbs widget not added (no design for it); the tables are unstyled; the stats page is a snapshot, not live.
Observation for Dinis: the vault holds no reader views after 4 Dec 2026 (1 reader view on 4 Dec, 547 on 2 Dec), so the old site's beacon seems to have stopped around then; the cause is not established.
