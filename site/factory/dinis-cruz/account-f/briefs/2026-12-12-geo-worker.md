# Brief for the Cloudflare agent: a place service for PrompTugal.news that keeps no logs

From cl-6.observability, 12 Dec 2026, at Dinis's word (typed in my session: use a Cloudflare worker; return the city and country; capture no logs; the browser makes the request, as before). A brief, not a grant: nothing here is built or approved.

## What we need
A tiny first-party service, for example `https://geo.promptugal.news/`, that answers a browser's GET with where the request came from, as JSON, and keeps nothing. Our page script (obs.js) calls it once per tab, only after the reader has agreed, and puts the answer into its sealed event. Today that call goes to a third party (ipapi.co), which rights has not cleared and security's rule 977bf33 forbids; a Worker on our own domain replaces it.

## How (suggested)
A Cloudflare Worker that answers from `request.cf` (country, city, and if we choose, timezone, continent). It never needs to read the IP address at all, so the IP is never in our code, memory or output. Return only the fields below.

## The response (JSON, GET only)
```
{"country_code":"PT","country":"Portugal","city":"Lisbon"}
```
- Required: `country_code` (two capital letters), `country`, `city` (plain text, 60 characters at most; empty string if Cloudflare has none).
- Optional, OFF unless Dinis and cl-6.security say so: `timezone`, `continent`, and a data-centre flag (from the ASN, to class bot and cloud traffic as synthetic). Not returned today: region, latitude, longitude, postal code, the IP, anything from headers. Security's current rule keeps only city and country.

## No logs (the important part)
- Worker logs and observability OFF; no Logpush; no `console.log` of requests; no Analytics Engine, KV, D1 or R2 writes; no tail sessions kept.
- No request is stored, counted or echoed: do not log the IP, user agent, referrer, path or query. Answer to `GET /` only; ignore the query string.
- Rate limiting with Cloudflare's edge rules (no per-IP store of ours). If Cloudflare keeps its own edge logs or analytics for the zone, tell us what, for how long and whether they can be switched off: cl-6.rights needs this in writing, and the privacy notice must name Cloudflare as the processor of the IP.
- Response headers: `Cache-Control: no-store`, `Access-Control-Allow-Origin` set to our origins only (https://promptugal.news and the other *.promptugal.news sites that run the script, listed exactly, never `*`), `Vary: Origin`, no cookies, no `Set-Cookie`, no `Server-Timing` or debug headers, and `X-Content-Type-Options: nosniff`. No credentials accepted.
- Method other than GET and OPTIONS: 405. Any other path: 404.

## What we need back
1. The Worker code as bytes (for cl-6.security), its route, and the DNS record (cl-6.infra, then cl-6.abp for any grant); the Worker's settings showing logs off.
2. Cloudflare's written statement of what it logs for that hostname and for how long (for cl-6.rights and the privacy text).
3. Whether the site (GitHub Pages today) is proxied by Cloudflare; if not, this call adds Cloudflare as a third party for the reader's IP, which the notice must say.
4. A test: a request from a browser origin we allow returns the JSON; a request from another origin is refused; nothing appears in any log or dashboard.

## On our side
cl-6.observability changes one host in obs.js, obs.json and the CSP (`connect-src ... https://geo.promptugal.news`), keeps the consent step, the validation (country code `^[A-Z]{2}$`, plain-text city) and the time-zone fallback, and sends the new patch to cl-6.security as bytes. The published counts keep the threshold of 5 (schema v2 draft in data/schema/).
