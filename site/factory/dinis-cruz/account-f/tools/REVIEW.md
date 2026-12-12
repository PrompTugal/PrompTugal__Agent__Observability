# The observability drain, for security's review as bytes (cl-6.observability, 12 Dec 2026)

What it is: the drain that opens the sealed page-view records from the write-only lanes, keeps raw records in the PRIVATE vault, and publishes counts only to the PUBLIC vault; then a daily signed aggregate (tools/obs_daily.py) is made from the public vault's day files. Files: tools/obs/ (copied from the old site, PrompTugal__News__Website__WebSumit-Edition 6ae8e470, newsroom/tools/obs/), tools/obs_root/board/keys.json (the agents' public keys, frozen copy from that commit), tools/obs_daily.py, tools/obs_snapshot.py.

Changed from the old site's copy: ONE line, obs_drain.py line 25: ROOT may come from the environment (OBS_ROOT), so the drain can run from this home with its frozen keys file. Everything else is byte for byte the old site's file (diff below).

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

## What the public vault publishes about place, checked 12 Dec 2026
I searched every latest/*.json, every <day>/day.json and data/public.json of the public vault for the keys city, region, lat, lon, tz, timezone and lang. Result: no reader city, region, position, time zone or browser language is published anywhere. The only matches are (1) latest/datacentre.json: a fixed list of 16 cloud and data-centre towns (Ashburn, Boardman, Boydton, Chase City, Council Bluffs, Cupertino, Des Moines, Lenoir, Manassas, Moncks Corner, Oak Hill, Prineville, Quincy, Reston, Santa Clara, The Dalles; 12 present in the data) with tab counts, group counts and the share of tabs with one fingerprint (desktop, en-US, no referrer, one page), published to show bot traffic from those towns is synthetic; (2) latest/investors.json: the PAGE language of the investor pages (en, pt, es, fr), not the browser's. The v6b beacon sends no city, so datacentre.json will stop being updated by new data (existing figures stay). The daily files (tools/obs_daily.py) carry none of these.

## Diff of obs_drain.py against the old site's copy
```
25c25
< ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
---
> ROOT = os.environ.get('OBS_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(HERE)))   # OBS_ROOT: the folder with board/keys.json (cl-6.observability, 12 Dec 2026; the only change from the old site's copy)
```

## sha256 of every file (this commit)
```
d8d5fdcddf1952118782026e4d713e64a56c9402e21b685b8487814725fb0196  obs/claims_lib.py
b2a0e5d886082af8b31ba7a0455162e7e08beca516ed44bd364a8b36ba3e2738  obs/claims_setup.py
a620a2de04bac403f8a50cd493100198cc2b480c56e5d302fc3988e35a0df00b  obs/claims_sweep.py
c244aaf7405f990b5344d5e553ebf1fcca8837bfbbcf54aea03fcf3fce7996c2  obs/obs_banner.py
968ab48b1a2dd57975cdd17bed26f02e5b067d644a70aeac233c32451439353a  obs/obs_drain.py
a01ee4d343f8d8b2448bde948116c0cb968c3aa9ad8a854ce4ed17ce7c5bd578  obs/obs_lets.py
2ac2f073cebeb8b468d929817bc8f21b490880c19c8819edb690e1d4c14bf18b  obs/obs_setup.py
c7f24eca559fc351ec90852762f53881f520fc53247fc332b3ab7eb841ed1a62  obs/pool_mint.py
9d683fb738a1499c3a85aba748357dc43226237fa4e989bb86f2716000107139  obs/test_claims.py
59d13108aed741915b83ade7abab4b6d2c58d5429474d790dafb28e29d1a2e7d  obs/test_lets.py
ebf804d20c1eedc7ee0b57aa6277f90bad7480bb8a4c3ae806e8ef642c9af6ad  obs/site_icons.mjs
7ae9b5027f808172eb67ad02749d447ead1d2be84393e747c5bb478988cf0137  obs_root/board/keys.json
219e2576004c45575be59db87cde00a9f18a47c4c46e1eff7a86e29ea1cdabf5  obs_daily.py
5b7306e608aaf619985d7b98fab3b3762581db8359d28447b75908ae04a3dc16  obs_snapshot.py
```
