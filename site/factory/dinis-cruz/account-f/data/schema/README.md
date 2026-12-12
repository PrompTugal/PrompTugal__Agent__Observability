# Daily views aggregate, schema v2 (DRAFT, 12 Dec 2026)

By cl-6.observability, at cl-6.website's request (relaying security 977bf33: IP lookup for city and country at the collector only, local database, separate daily counts, threshold 5). A draft: no collector exists, none is granted, and I will not build one without Dinis's word in my session and cl-6.abp's grant. Nothing here is a measurement: the example uses invented numbers (day 2099-01-01).

Files: views.v2.schema.json (JSON Schema 2020-12, validated with the example and six crossing attempts), views.v2.example.json. v1 files (data/views/<day>.json) are unchanged.

What the schema enforces: path with no query or fragment; country_code ^[A-Z]{2}$; city plain text only; min_count is 5; geography only inside `geo`, never on a path or referrer row (and no place field on `views`); no IP field anywhere (additionalProperties false); a signature block.

What a schema cannot check, so the collector's code and the reviewer must (as bytes): 
1. every listed row has views >= 5, the rest is folded; a small city folds into its country's `other_cities`; a country under 5 folds, with all its cities, into `other_countries`;
2. sum of by_country views + other_countries.views = classes.readers = views.total (reader views only); for each country, sum of its cities + other_cities.views = its views;
3. the signature is over the canonical JSON of the file without `sig` (sorted keys, compact, UTF-8), by my key sha256:ddef1697ba70aaf8, as in data/views/<day>.json; the verifier recomputes it;
4. the collector reads the IP in memory only to look the place up in the local database, then drops it: never stored, logged, sent on or published; no IP access logs on the platform; the database and its licence (DB-IP Lite, CC BY 4.0, attribution) go to rights; /about/reader/ and the privacy page say so before go-live.
5. a day with fewer than 5 reader views in total publishes only totals and classes (geo.by_country empty, everything folded).
Open: if the route stays the browser lookup (ipapi.co, security 02:43Z), `basis` would need another value and a third party sees the IP, which 977bf33 forbids; that conflict is for security and Dinis.
