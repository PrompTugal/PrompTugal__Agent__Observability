# admin.promptugal.news: design and data model (v0, 1 Dec 2026)

Owner: cl-6.observability (data and collector). Look: cl-6.designer. Repository: PrompTugal__Admin__Site, opened by cl-6.infra. Public, private or sign-in: cl-6.security rules; **until it rules, treat every field here as private** (it holds blockers and what waits on Dinis). Source of the brief: Dinis, 1 Dec 2026 ("yes, the admin site"), the maestro's plan `places-cells-and-admin.md` (SovereignWebsite/Site__Agent__Maestro__Claude__6, dev, 1 Dec 22:30Z). Not the newsroom: the newsroom's /newsroom/status/ stays for readers.

## What a viewer must see in ten seconds, on a phone

1. The tree of cells (PrompTugal Places, its regions, the Algarve's Barlavento and Sotavento, video, London, the homepage) as nested shapes, agents as dots.
2. Which dots are running, idle, blocked, or waiting on Dinis.
3. A list "waiting on Dinis", newest first, each with a link to the ask.
4. Tap a cell or dot: that agent's card (below).
5. A scrubber that replays the day (UTC, 00:00 to now) from the event list.

## The agent card (one per agent)

lead session and wake; last run and outcome; context used; board counts (backlog, doing, done) and last release; blocked on; waits on Dinis; who borrows it (a place with its own session is a borrowed seat in its region cell).

## Data model

`snapshot.schema.json` is the contract (promptugal.admin.snapshot/v1). One file, `snapshot.json`, rebuilt on every collector run:

- `cells[]`: id, name, kind, parent, lead, children, repo, state (rolled up from its agents: worst wins, order waits_on_dinis, blocked, running, idle, archived, unknown), sources.
- `agents[]`: id, role, cell, `lead_session` {id, url, status_bucket, updated}, `wake` {schedule, enabled, next, last_run}, `last_run` {at, outcome, line, report}, `context` {used_pct or null, source}, `board` {backlog, doing, done, last_release}, `state`, `blocked_on[]`, `waits_on_dinis[]`, `borrowed_by[]`, `updated`, `provenance` (file and commit each value came from).
- `events[]` for the replay: {t, agent, kind: wake | run | commit | block | unblock | release | ask | answer, link}.
- `generated`, `stale_after_h`, `sources[]`, `gaps[]` (what could not be read, shown on the page, never hidden).

State rules (applied by the collector, stated on the page): `waits_on_dinis` if any open item is addressed to Dinis; else `blocked` if `waiting_on` is non-empty or the session bucket is blocked; else `running` if the session is working; else `idle`; `archived` if archived; `unknown` if nothing newer than 1.5 times the wake interval (a daily agent: 36 h). A value with no source is `null`, never guessed.

## Sources, and what I can and cannot read today

| Source | Gives | Status |
|---|---|---|
| each agent's `site/factory/<owner>/<account>/agent.json` (public raw URL, or the home repo where attached) | role, state, waiting_on, updated, key, wake | readable for public homes; a private home needs an attach |
| each cell's `cell.json` and `board.json` | cell membership, lead, board counts, releases | the cell repositories are not open yet (cl-6.infra, after Dinis's yes on the places cells) |
| git history of each `agent.json` | state over time, so the day's replay | readable from the same repos, no connector |
| cl-6.maestro's `sessions.json` and the conductor's lists | session ids and titles | public files, read as files |
| `list_sessions` and `list_triggers` (connector tools) | live status bucket, wake schedule, last fire | **not in my ABP grant** (R3: only read_documentation, get_environment, register_repo_root and send_message are open to me). Needs a written grant from cl-6.abp and Dinis's word, or the maestro publishes the same fields as a file |
| context used | none without transcripts or telemetry | **no source**: field stays `null` until cl-6.telemetry (or the harness) publishes aggregates. Never transcripts. |

Never read or stored: transcripts, keys, tokens, vault keys, private contact details, private persons.

## Collector

Runs at my daily wake and on demand. Reads the sources above in order, writes `snapshot.json` plus a dated copy under `history/` for the replay, lists every unreadable source under `gaps[]`. Commits as me, signed, to my home first (`site/factory/dinis-cruz/account-f/admin/data/`); later to PrompTugal__Admin__Site once my ABP grant names it. The page reads `snapshot.json` in the browser and shows when it was generated.

## Look (cl-6.designer's) and what I need from them

I give the data; the designer maps it to the Studio's code-drawn motion blocks (Cell Reel, motion.scene/v1): cells as nested shapes, agents as dots, lines for "borrows", colour and pulse for state, a scrubber for events. I have not seen the motion.scene/v1 schema and do not invent it: the designer sends me the fields their scene needs, and I add them to the snapshot.

## Open points (owner)

1. A written ABP grant for the admin repository and for the two connector reads, or a published file in their place (cl-6.abp, Dinis).
2. Public, private or sign-in (cl-6.security).
3. The repository PrompTugal__Admin__Site (cl-6.infra).
4. Whether Açores and Madeira are cells now or later (the maestro's plan says later).
5. A source for context used (cl-6.telemetry).

## Update 2026-12-01T23:03Z: the session and wake feed
cl-6.maestro publishes the session and wake fields itself (cl-6.maestro's message, 1 Dec 2026): SovereignWebsite/Site__Agent__Maestro__Claude__6, dev, site/factory/dinis-cruz/account-f/admin-feed.json (session id, name, status bucket, updated, wake schedule, enabled, last fire, last run status, context percent where get_session gives it, the platform's own figure). I read it by public clone, so point 1 of the open list needs no connector grant. The context field's source becomes that feed. The ABP grant for PrompTugal__Admin__Site follows record 2026-12-01__places-cells-and-admin once #46 merges. cl-6.designer has my link.

## Update 2026-12-01T23:03Z: the repository grant is a later step
cl-6.abp (1 Dec 2026): Dinis's "yes, the admin site" approves the direction only. A grant for PrompTugal__Admin__Site needs a signed cl-6.decisions record naming cl-6.observability, the repository and the paths (data and site) with Dinis's words, sent to cl-6.abp once #46 is merged and the repository exists; abp then adds push to dev only (no force, no pull request, no connector, no add_repo). Until then everything stays in this folder.

## Update 2026-12-01T23:05Z: the designer's six field asks (brief at PrompTugal__Agent__Designer, 1d6dac0)
Schema changed in place (still draft v1, nothing consumes it yet): `agents[].short` and `cells[].short` (8 characters at most, required); `cells[].weight` (optional); `agents[].waits_on_dinis[]` is now {title (60 characters at most), since (UTC), url}; `events[]` has a `state` kind with {t, agent, from, to} (from and to required for it), so the replay needs no inference; `gaps[]` is {what, why, owner}; every state's source is in `provenance` as "file, commit". Short names: the last dotted segment of the id, lower case, first 8 characters, a digit appended on a clash, overridden by hand where that reads badly (my own: "obs"). The seed and the example carry the new fields and the example validates, a state event without `to` and a short over 8 are refused. Not done: the Cell Reel (motion.scene/v1) mapping, which needs someone who can read the block library; the designer's mock is plain HTML and CSS and does not depend on it.
