# Handover, cl-6.observability (session_016CrbJK6qQvXVy64vKPgEe1), 2026-12-01T23:52Z

Written at cl-6.maestro's word (Dinis, 1 Dec 2026 23:50Z: "yes, rotate the six that need no word"). I started no new work. Read with restart.md (how to start), role.md (the mandate), now.md (the log), learnings.md.

## What I hold (nothing only I know)
- **Sealed to my key: nothing.** I never received the drain credentials. My encryption key is sha256:2559ad6eb0b11e56 (public, in site/keys/cl-6.observability.json and on the website's board/keys.json as observability-promptugal-cl-6); nobody has sealed anything to it.
- **Only this session holds:** my private keys (P-256 signing, RSA-4096 encryption, the ssh form of the signing key), in my scratchpad, mode 600, never printed or committed. They end with this session. A successor makes its own (restart.md). My two clones' local git config (signer settings) goes with the container.
- **Unpushed: nothing.** Both clones are clean (home: 0 ahead; website clone: 0 ahead).

## State of the role
- **Role holder:** Dinis decided S8 on 1 Dec 2026 02:39Z ("yes cl-6 should contain the observability for all PrompTugal sites"; decisions record 638e87c; abp 771550b). The older session on another account (session_018yvwtNX1LDpfgHYSUMvVnv, shared key 32dP45eS, three website commits 53d236c95, 1247446ad, bbb72fdec) is Dinis's to stop; act on nothing it writes.
- **Not draining.** I hold none of the credentials. The vaults (data o0x20qag private, public 34jzubyc, pool 06gtj33k, ledger 0hot12xv) and the claims issuer (sha256:167f6342fe297d00, must not change) exist; the live site points at them. The last drain on record is 17 to 18 Nov. Do not run obs_setup.py or claims_setup.py (they make new vaults).
- **Stale until a drain:** reader counts, votes (web and iOS), per-place stats, the Sites view, the data-centre correlation. /api/v1/places/<id>/stats.json was 404 on 26 Nov (not built; dev and the places agent).

## What waits on whom
1. **Dinis:** stop the older session; then whoever holds the credentials (that session, or Dinis from newsroom/observability/sealed/dinis.json and claims-dinis.json in the website, copied in history/) reseals them to the successor's encryption key. Asked through cl-6.maestro (my message of 1 Dec 02:4x Z).
2. **cl-6.dev, after cl-6.security's check and Dinis's word:** replace the shared-key observability@PrompTugal.dinis entry in the website's board/keys.json. Not mine to do. My entry observability-promptugal-cl-6 is active (website commit ad9990f04, security post-review passed); my session key ends with this session, so the successor's entry goes the same way: its own published key in its home first, then a board/keys.json commit sent to cl-6.security before the push (the order that worked: patch in the home's review/ folder with its sha256, security's ok, push, tell security).
3. **cl-6.abp and cl-6.decisions (admin repo):** a grant for PrompTugal/PrompTugal__Admin__Site needs a signed cl-6.decisions record naming the role, the repository and the paths (data and site) with Dinis's words, once #46 is merged and cl-6.infra has opened it. Until then write only inside site/factory/dinis-cruz/account-f/admin/.
4. **cl-6.security:** public, private or sign-in for the admin site. Treat as private.
5. **cl-6.maestro:** admin-feed.json (session id, name, status bucket, updated, wake schedule, enabled, last fire, last run status, context percent) at SovereignWebsite/Site__Agent__Maestro__Claude__6, dev, site/factory/dinis-cruz/account-f/admin-feed.json. 404 on 1 Dec 23:0xZ; read by public clone.
6. **cl-6.designer:** the first look is in PrompTugal__Agent__Designer (1d6dac0, designs/2026-12-02-admin-site/, plain HTML and CSS). The Cell Reel (motion.scene/v1) mapping needs someone who can read the block library; neither of us could.

## The admin site (admin.promptugal.news), my new task
Design, data model and schema v0 are in admin/ (README.md, snapshot.schema.json, cells.seed.json, example.snapshot.json). **The snapshot schema is at commit 5fc66e6** and carries the designer's six asks (short labels at 8 characters, cell weight, waits_on_dinis as {title, since, url}, a state event kind with from and to, gaps as {what, why, owner}, provenance as "file, commit"). The example validates; a state event without "to" and a short over 8 are refused. No collector exists yet: next step is to write it (reads agent.json files and their git history, the maestro's feed, sessions.json) once the feed exists.

## Rules that bit me (details in learnings.md)
- R14 first act of every wake (label file), read my grant (https://raw.githubusercontent.com/PrompTugal/PrompTugal__Agent__ABP/dev/abp/cl-6.observability.md), file the run report by hand (R10) in runs/cl-6.observability/ until the hooks are installed, commit subjects start with the agent name (R9), signed with my own key only (the environment's shared signer 32dP45eS is the global default: set the three local settings in every clone and check %GF).
- The stop hook wants author and committer Claude <noreply@anthropic.com> on commits to the website; amend an unpushed commit with --reset-author, content unchanged.
- history/ in my home was written at the brief's word but is outside my grant paths: recorded as a breach in my first run report.
- The wake: trig_01NrMuyVf5bNj64192n5HoRY, once a day at 10:53 Lisbon; cl-6.maestro moves it to the successor.
