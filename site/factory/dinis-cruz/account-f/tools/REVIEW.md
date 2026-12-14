# The observability drain, for security's review as bytes (cl-6.observability, 12 Dec 2026)

What it is: the drain that opens the sealed page-view records from the write-only lanes, keeps raw records in the PRIVATE vault, and publishes counts only to the PUBLIC vault; then a daily signed aggregate (tools/obs_daily.py) is made from the public vault's day files. Files: tools/obs/ (copied from the old site, PrompTugal__News__Website__WebSumit-Edition 6ae8e470, newsroom/tools/obs/), tools/obs_root/board/keys.json (the agents' public keys, frozen copy from that commit), tools/obs_daily.py, tools/obs_snapshot.py.

Changed from the old site's copy: obs_drain.py only (line 25: ROOT may come from OBS_ROOT; and --no-public, below). Everything else is byte for byte the old site's file.

## How it runs
`OBS_ROOT=<home>/tools/obs_root PATH=<dir with an sgit wrapper>:$PATH python3 -I tools/obs/obs_drain.py [--dry] [--all]` (python3 -I, no site customisation). Credentials only from ~/.sg-send/obs-promptugal/creds.json and ~/.sg-send/claims-promptugal/ (mode 600, never in this repository); the sgit access token only from the environment (a small wrapper passes it as --token; nothing on disk). Self-test: python3 -I tools/obs/test_lets.py prints OK.

## What it reads and writes
- Reads: the sealed records of the lanes (dev.send.sgraph.ai, the host in the credentials); the agents' public keys (OBS_ROOT/board/keys.json); the team site's public keys (raw.githubusercontent.com/SGit-AI/SGit-AI__Website__Web-Summit/dev/, GET) to check signed agent runs.
- Writes: raw records, by the hour they happened, to the private data vault (sgit commit and push); counts only, no anonymous row, tab id, time zone or language, to the public vault (latest/, <day>/day.json, <day>/<hh>/hour.json, data/public.json); the claims sweep writes the onboarding pool and ledger vaults. Nothing is written to any repository or website.
- Prints counts only, never a key, token or event. Every record is treated as an untrusted claim; a record that fails verification is kept and marked, never dropped. Nothing is marked processed until the push succeeds.
- Hosts contacted: the vault host named in the credentials and raw.githubusercontent.com. No other; no IP lookup; no analytics.
- Subprocesses: sgit only (clone, pull, commit, push) and a git pull in OBS_ROOT whose failure is ignored (OBS_ROOT is not a repository here).

## Cautions
- The agents' keys file is frozen at the old site's 6ae8e470: an agent whose key is missing is marked unverified, never dropped (one agent record in the lanes today).
- Published figures: the transform keeps the old site's city threshold (CITY_MIN = 5 in obs_lets.py) for place rows; the daily files fold anything under 5 and carry no location, time zone or language (obs_daily.py guards this).
- The 18 Nov script had a tab-counting bug; this copy has the fix (obs_lets.py); a full recompute (--all) over all 29 days on 12 Dec left every day's totals unchanged.
- The claims sweep at the end needs local clones of the pool and ledger vaults (made with sgit clone from the credentials); its failure is non-fatal.

## CORRECTION (12 Dec 2026, after cl-6.security returned the drain at 03:30Z): what the public vault publishes
My first version of this section said no reader city, region or position is published. THAT WAS WRONG: my search looked for keys named city, region, lat and lon, and latest/places.json stores places as arrays, so it was missed. Checked again by structure on 12 Dec 2026 (old data, 6 Nov to 4 Dec):
- latest/places.json: 41 city rows, each with a position rounded to 0.1 degree (all 41), 27 with reader views above 0, 6 rows with fewer than 5 reader views (the rule city_min = 5 counts tabs, not views); 53 country rows, 30 region rows; from before the switch of 19 Nov.
- latest/feed.json: 296 events (a page path and a minute, with a count n and a group), from 3 Dec 09:03Z to 4 Dec 22:35Z; 293 of them have n = 1, all have n under 5; none are in the team group.
- latest/links.json: 95 ?via tags, with tabs, pages, countries, city names, referrers, first and last times; 94 have fewer than 5 tabs (62 a single tab); 75 list city names; 93 tags are word-like.
- latest/team.json: 0 people today (no named person is published now); the code can publish named reads for people who sign with a person key.
- <day>/<hh>/hour.json: 583 files, each with per-minute lists; day.json, flows, pages, reading, sites, votes, investors and places-stats files carry no threshold of 5 either (security's finding).
- latest/datacentre.json: the fixed list of cloud data-centre towns with fingerprint shares; latest/investors.json: the investor PAGE language.
The first drains of 12 Dec (00:48Z and 03:09Z, at Dinis's word, before security had reviewed the drain) rewrote these public files from the old data; the files were already live from the earlier drains (last before mine: 30 Nov).

## --no-public (added 12 Dec 2026, at security's ruling)
obs_drain.py --no-public writes NOTHING to the public vault: no transform, no latest/, no day or hour files, no data/public.json, and no claims count (the claims sweep writes claims/daily.json to the public vault, so it is skipped too). Raw records go to the private vault and are marked processed as before. Tested 12 Dec 03:28Z against the live lanes (0 records waiting): the public vault's files were byte-identical before and after (a fingerprint of every file) and it stayed in sync with its remote. Not tested with records waiting. Until security passes a change to obs_lets.py, every drain of this agent uses --no-public.
To do before anything new is published (security 03:30Z): a threshold of 5 on every public file; no per-minute traffic; links.json private, or only tags with 5 or more tabs; team rows only with each person's consent.

## Daily files without publishing anything (added 12 Dec 2026, after v6b went live)
With --no-public the drain makes no day.json, so the daily files are computed straight from the PRIVATE data vault:
- tools/obs_daily.py --from-data <private data vault dir> <any> <day> <out> <key>: runs the same transform (obs_lets.transform) into a throwaway temporary folder, reads that day's day.json from it, writes the signed v1 file, deletes the folder. Nothing is written to any vault. Checked 12 Dec: the transform into a scratch folder gave the same totals as the public vault's day.json for all 30 days, and the 2 Dec file made this way has identical content (except the generated time and the signature) to the one made from the public vault.
- tools/obs_daily_missing.py <data vault dir> <out> <key>: writes the file for every COMPLETED UTC day that has none; never the day in progress, never overwrites; prints each new file's sha256.
- The files carry no time zone, language or location (a guard in obs_daily.py refuses otherwise); every listed row has at least 5 views.
BUG FOUND AND FIXED 12 Dec 2026 (first live test record): the first version passed an empty dirty set to the transform, which skips the step that classifies new tabs, so a brand-new tab with no stored class counted as a READER (the end-to-end test record from headless Chromium, agent 'webdriver', showed as a reader view). obs_daily.py now passes every hour as dirty, which re-classifies every tab; retested: the test record is synthetic, readers 0, and all 29 older days still match the published totals. Any earlier statement here that the from-data route was checked means the old days only.
SOURCE FIELD (12 Dec 2026, security ef667b7): files made with --from-data say "computed from the private data vault by cl-6.observability (obs_daily.py --from-data); no public vault"; files made from the public vault's day.json (the 29 old days) keep "public vault 34jzubyc, <day>/day.json, drained by cl-6.observability", which was true for how they were made. Checked: the same day made both ways differs only in source, generated time and signature.
ZERO-COUNT DAYS (14 Dec 2026, cl-6.website's conditions): obs_daily_missing.py now REQUIRES --drained <UTC time the drain finished> and writes a file only for a day that ended before that time, so only after the drain for that day has run; never the day in progress; never overwrites. With --empty-from YYYY-MM-DD (the first consented day, 2026-12-12) a completed day with NO record gets an explicit zero-count file (views.total 0, classes all 0, nothing under paths or referrers, min_count 5, same schema v1, same signature and source wording); nothing is written for days before that date. obs_daily.py makes that zero document only in --from-data mode when the day has no day.json. A zero file means "0 records received", not "0 visitors": declined or unconsented visits send nothing. Tested: no --drained is refused; a drain time before the end of a day skips that day; an existing file is kept byte for byte; the signed zero file verifies.
The transform step writes the private vault's state/ files (sessions.json, drains.json), as every drain does; those are private.
So with --no-public the whole route is: obs_drain.py --no-public; obs_daily_missing.py. It needs no change to obs_lets.py.

## Diff of obs_drain.py against the old site's copy (6ae8e470)
```
25c25
< ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
---
> ROOT = os.environ.get('OBS_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(HERE)))   # OBS_ROOT: the folder with board/keys.json (cl-6.observability, 12 Dec 2026; the only change from the old site's copy)
138a139
>     ap.add_argument('--no-public', action='store_true', help='write NOTHING to the public vault (no transform, no latest/, no day or hour files, no data/public.json, no claims count); raw records go to the private vault and are marked processed (cl-6.security, 12 Dec 2026)')
139a141
>     global NO_PUBLIC; NO_PUBLIC = o.no_public
214,226c216,231
<     dirty = set(lets.all_hours(data)) if o.all else touched
<     got = lets.transform(data, pub, dirty, now_hour, roster(keys))
<     phase('transform')
<     lets.save_drains(data, pub, {'at': stamp, 'by': os.environ.get('OBS_BY', AGENT), 'records': len(rows), 'via': 'drain', 'secs': round(time.time() - t_start, 1),
<                                  'phases': dict(T), 'lanes': {str(k): v for k, v in by_lane.items()}, 'lane_count': len(c['tokens'])})
<     allrows = [r for d, h in lets.all_hours(data) for r in lets.hour_rows(data, d, h)]
<     os.makedirs(os.path.join(pub, 'data'), exist_ok=True)
<     with open(os.path.join(pub, 'data', 'public.json'), 'w') as f: json.dump(public(allrows, stamp), f, indent=1)
<     r = subprocess.run(['sgit', 'commit', f'publish {stamp}'], cwd=pub, capture_output=True, text=True)
<     if not any(w in (r.stdout + r.stderr).lower() for w in ('nothing', 'no changes')):
<         p = subprocess.run(['sgit', 'push'], cwd=pub, capture_output=True, text=True)
<         if p.returncode: print(f'obs_drain: push of the public vault failed (exit {p.returncode})'); odd.append('the public vault push failed')
<     phase('publish')
---
>     if o.no_public:                                                  # nothing is transformed or published; --all later recomputes every hour
>         got = {'hours': 0, 'days': 0, 'pages': 0, 'agents': 0}; phase('transform'); phase('publish')
>     else:
>         dirty = set(lets.all_hours(data)) if o.all else touched
>         got = lets.transform(data, pub, dirty, now_hour, roster(keys))
>         phase('transform')
>         lets.save_drains(data, pub, {'at': stamp, 'by': os.environ.get('OBS_BY', AGENT), 'records': len(rows), 'via': 'drain', 'secs': round(time.time() - t_start, 1),
>                                      'phases': dict(T), 'lanes': {str(k): v for k, v in by_lane.items()}, 'lane_count': len(c['tokens'])})
>         allrows = [r for d, h in lets.all_hours(data) for r in lets.hour_rows(data, d, h)]
>         os.makedirs(os.path.join(pub, 'data'), exist_ok=True)
>         with open(os.path.join(pub, 'data', 'public.json'), 'w') as f: json.dump(public(allrows, stamp), f, indent=1)
>         r = subprocess.run(['sgit', 'commit', f'publish {stamp}'], cwd=pub, capture_output=True, text=True)
>         if not any(w in (r.stdout + r.stderr).lower() for w in ('nothing', 'no changes')):
>             p = subprocess.run(['sgit', 'push'], cwd=pub, capture_output=True, text=True)
>             if p.returncode: print(f'obs_drain: push of the public vault failed (exit {p.returncode})'); odd.append('the public vault push failed')
>         phase('publish')
234a240
> NO_PUBLIC = False
249c255
<     sweep_claims()
---
>     if not NO_PUBLIC: sweep_claims()
```

## sha256 of every file (this commit)
```
d8d5fdcddf1952118782026e4d713e64a56c9402e21b685b8487814725fb0196  obs/claims_lib.py
b2a0e5d886082af8b31ba7a0455162e7e08beca516ed44bd364a8b36ba3e2738  obs/claims_setup.py
a620a2de04bac403f8a50cd493100198cc2b480c56e5d302fc3988e35a0df00b  obs/claims_sweep.py
c244aaf7405f990b5344d5e553ebf1fcca8837bfbbcf54aea03fcf3fce7996c2  obs/obs_banner.py
b6780845a4ed1febd1234e65165d6d6d765af31b514e9d9fe7096cbe0fc7a284  obs/obs_drain.py
a01ee4d343f8d8b2448bde948116c0cb968c3aa9ad8a854ce4ed17ce7c5bd578  obs/obs_lets.py
2ac2f073cebeb8b468d929817bc8f21b490880c19c8819edb690e1d4c14bf18b  obs/obs_setup.py
c7f24eca559fc351ec90852762f53881f520fc53247fc332b3ab7eb841ed1a62  obs/pool_mint.py
ebf804d20c1eedc7ee0b57aa6277f90bad7480bb8a4c3ae806e8ef642c9af6ad  obs/site_icons.mjs
9d683fb738a1499c3a85aba748357dc43226237fa4e989bb86f2716000107139  obs/test_claims.py
59d13108aed741915b83ade7abab4b6d2c58d5429474d790dafb28e29d1a2e7d  obs/test_lets.py
7ae9b5027f808172eb67ad02749d447ead1d2be84393e747c5bb478988cf0137  obs_root/board/keys.json
62ef3f40c8ac57d6400f2fa9fdcad356bb7c869cf076933a8531cc40216a176a  obs_daily.py
ec4a9ae70e82820bb9c973b7f8b8dc6fd5f43cd8f55024e82131b318fcbfbc1a  obs_daily_missing.py
5b7306e608aaf619985d7b98fab3b3762581db8359d28447b75908ae04a3dc16  obs_snapshot.py
```
