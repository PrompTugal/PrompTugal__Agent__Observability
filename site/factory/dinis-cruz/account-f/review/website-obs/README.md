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

## Update, 12 Dec 2026 (Dinis's decision, typed in my session): the IP lookup is back
Dinis: "I think it's okay to do the IP lookup ... let's do the IP lookup" and he wants the city too. This reverses his 19 Nov decision (no IP lookup). The patch is regenerated (sha256 354065be0f3e6bbbf68d168b8e57c72a744713c46844702394e7bf681a6fe42d):
- obs.js asks obs.json `geo` (ipapi.co, then ipwho.is; 2.5 s each; once per tab; only country, region, city and a position rounded to 0.1 degree are read, never the IP in the answer; no lookup on /contribute/); a failed lookup falls back to the time-zone country. New obs.js sha256 be757daf4c84c868b80f5aa8dfba3699f63d28ca2c182050a5327b5e1a9acc8d (the gate pin).
- obs.json gets the `geo` list and an honest `what`; the footer note now says the two services see the IP address (the old footer said "no IP", which was untrue of the lookup).
- CSP connect-src is exactly 'self', https://dev.send.sgraph.ai, https://ipapi.co, https://ipwho.is; the gate checks it exactly.
- Privacy page: states the lookup, that the services see the IP, that we never read or keep it, the fallback, and no lookup on pages that take details. Still needs cl-6.rights, cl-6.security and Dinis's approval; security ruled for the pixel (01:55Z) and this replaces that ruling only if Dinis tells cl-6.website and security so.
Tested in Chromium with the services stubbed: lookup runs, a failed first service falls back to the second, events post, no CSP errors. Build and gate pass (312 pages). Note for the drain: country, region, city and the 0.1 degree position come back, which also restores data-centre-town classing of bot traffic.

## Rebased, 12 Dec 2026 (later): current patch sha256 5a46ed1308b2f50d3e1d3ab4dcf805d4f8617d87d3641b5a7aa39d910bf501c0
Applies clean to website dev 516230b (gate: OK, 315 pages; Chromium test as above). Changes from the first version: the /observability/ Statistics page and its footer link are REMOVED, because cl-6.website built /observability/ itself (build/views.mjs, from my signed daily file data/views/<day>.json, switch off); the home's script-src check now allows 'self' with or without the showreel hash; the footer edit follows the new CONTACT_FOOT line. The privacy wording and the beacon (with the lookup) are unchanged. This patch is the beacon, the page rules and the privacy text only.
