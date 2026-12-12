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

## Reworked to cl-6.security's conditions (3975d6f, 12 Dec 02:43Z); patch sha256 1f9e0ae3a1ae423d267895e4daa6ad6a464b0beea7c8ad19d1a8441d573f8bad
Applies clean to website dev 516230b; build and gate OK (315 pages). obs.js sha256 71302ab4ef7d6ac452129053a33bd2bf46d9f7be116a30ce5082994af3a3a63f (the gate pin); a plain copy is obs.js.v3 here.
1. City and country only: region and position are never read from the answer; the event carries region '' and no lat/lon.
2. One provider, no fallback provider: obs.json `geo` is one address, ipapi.co; connect-src is exactly 'self', https://dev.send.sgraph.ai, https://ipapi.co; no key in the page. If the lookup fails the country comes from the browser's time zone (no network call). The provider's terms are NOT checked by me (no web access): cl-6.rights must. ipwho.is would be a one-line swap (obs.json plus CSP plus the gate string).
3. Consent first: obs.js only runs the footer notice until the reader presses "Yes, count it"; before that no obs.json fetch, no lookup, no event (tested). The answer is kept in localStorage (pt.obs.consent). "No" and Global Privacy Control / Do Not Track send nothing; Pause and "Stop counting me" stay in the footer. A vote widget calling window.PTObs.vote before consent counts nothing.
4. Threshold of 5: this is the drain and the signed daily files (tools/obs_daily.py folds under 5). Raw rows go only to the internal private vault, sealed. The public vault's city rows: the drain's CITY_MIN is 5 (obs_lets.py); I will check what latest/ publishes by city before anything is turned on.
5. Bytes for security: the patch file above; privacy wording changed to name ipapi.co, say it receives the IP, and say we keep only city and country, with consent first.
Not changed: /about/reader/ (security's own grant wording P49 to P67; security asked that it name the provider, so cl-6.website or security must make that edit).
Tested in Chromium: no request before consent; Yes -> one lookup (ipapi.co only), events post; No -> nothing; GPC -> nothing; remembered yes -> runs; lookup failure -> time-zone country, no second host.

## v4: security's five fixes (Security c8668b9, 12 Dec 02:48Z); patch sha256 56e3a7b0852a50c1d942aba13f0aed754580178af337b8f1c564c093dbda5545
obs.js sha256 f8362e421df94f2221f9d94e84e6f23c98e44f9789f5026db2aa767e777fa00d (obs.js.v3 is its plain copy); obs.json sha256 00ae76e4cb6594ebf4fbd32e6648c6f585aaa5b68e88400496746e115296298c, now pinned by the gate too.
1. obs.json pinned in check.mjs (the geo host and the recipient key); tested: a changed geo host fails the gate.
2. Privacy: "anonymously" dropped, the ",," fixed, and "only counts at or above a minimum of 5 are published" added.
3. obs.js header comment rewritten to describe the code as it is (consent, one lookup host, what is read, fallback).
4. The footer link goes to /privacy/ (resolved against the script's own origin).
5. The lookup answer is validated: country_code must match ^[A-Z]{2}$ (else the time-zone country); city and country name as plain text (letters, marks, space . ' -). Tested with an HTML city and a bad code.
Route still open (Dinis): rights found ipapi.co's free plan not for production, 24-hour retention terms, and the IP going to Kloudend, Inc.; the patch is ready for whichever provider or route he picks. Applies clean to website dev 0ba2f22; gate OK (315 pages).
