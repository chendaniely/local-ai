---
title: "Phase 2a — implementation plan"
description: "The gate: a front on 127.0.0.1:9100 and a gate on two Unix sockets in front of llama-swap, admission with refusals in Dan's words, make-room with its hold, the brake's release, a stack that runs without ntfy until the NAS phase sets it up, and Qwen3.8-27B as the coder."
date: 2026-10-07
---

# Phase 2a — The gate — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (Dan's
> choice) to implement this plan task by task. Steps use checkbox (`- [ ]`) syntax. Every task is
> labelled **[Spark]**, **[Mac]** or **[Dan]**; a step that Dan runs, or that runs elsewhere, names
> it in bold (**[Dan, on the Spark]**, **[Dan, on the Mac]**, **[Dan, as `agent`]**, **[Dan, on the
> phone]**). ⇄ marks a push or a machine switch (one session at a time). Phase 1 is done and merged;
> this plan's branch is `phase-2a`, cut from `main` at `a7b14ca`, and holds the approved design
> (`2e8b3f5`).

> **How this plan differs from Phase 1's.** It carries contracts, not code (the controller's
> ruling, 2026-10-07): each code task gives its files, its interfaces (names, signatures, types,
> formats), every test by name with what it asserts, and its steps. The implementer writes the
> code test first, and each task gets its reviews as in Phase 1. Phase 1's complete listings meant
> writing the code twice; `CLAUDE.md`'s rule that a plan holds no untested code still holds, since
> this one holds none. Every command block in it was run before it went in, on stand-ins wherever
> the real thing would change the box: [*How the command blocks were checked*](#how-the-command-blocks-were-checked),
> at the foot, says which and how.

> **Progress (2026-10-07).** The design is approved (Dan, 2026-10-07), and this plan is written,
> reviewed, and revised after a forward-and-back council, whose fourteen decisions Dan accepted the
> same day: the *Global Constraints* and the tasks carry them. ~~No task has started. **Next: Task
> 1.**~~ **Done (2026-10-07 to 16):** Tasks 1 and 3–40, each reviewed (Task 36, Dan's bootstrap re-run and 2a's secret files, run on the box 2026-10-15; Task 37, the web containers' `cap_drop` and the coder's full context deployed from `main` on 2026-10-15, and `main` merged into `phase-2a` at `c97bd82`, pushed from the Mac; Task 38, the cutover, on 2026-10-16: the front, the gate and llama-swap on 900 serving since 10:18, every check of Steps 6 and 7 passed, recorded at `25b953a`; Task 39, a cold boot the same day: udev loads `nvidia-uvm` at boot and the engines start on the GPU under llama-swap's sandbox, recorded at `1c44144`; Task 40, the drills' memory hog, twice reviewed, and `agent`'s OOM score held when tested as `agent`, recorded at `9d3e1aa`; between them, Qwen3.6 back on demand, Dan's decision, deployed at 13:17). **Done 2026-12-07:** Task 41, the CUDA-allocatable ceiling, at least 98.25 GiB, run twice by Dan, the second down to the reserve, 17, by his decision; recorded as its Step 4 says, his decision too (its dated note). Task 42, the coder swap, which the early swap of 2026-10-08 had done: its note records each step, and the coder's test came then. ~~**Task 2 [Dan]** runs side by
> side with the Spark tasks: no task before Task 27 reads what it makes, and it has to be done
> before Task 27 starts.~~ ~~**Next: Task 38, the cutover.**~~ ~~**Next: Task 39, a cold boot under
> llama-swap's sandbox.**~~ ~~**Next: Task 40, the drills' memory hog, and `agent`'s OOM score.**~~ ~~**Next: Task 41, the CUDA-allocatable ceiling, carefully.**~~ ~~**Next: Task 42, the coder swap.**~~ **Next: Task 43, the page-cache drill.** Until the cutover (Task 38), nothing deploys from `phase-2a` (*Deploys during 2a*, below);
> an urgent fix goes from `main`. *(2026-10-16, Dan's decision, at the cutover: from the cutover
> until 2a merges, the other way round. Deploys, urgent fixes included, go from the `phase-2a`
> clone, and from `main` only Task 38's rollback; *Deploys during 2a* has it.)*
>
> **ntfy is optional, and Task 2 leaves 2a** *(2026-10-14, Dan's decision: ntfy optional, moving
> with the NAS phase; Phases 4 and 5 swapped, the NAS phase now 5)*. ntfy needs a Synology homelab
> setup Dan isn't ready for yet, so Task 2 moves to Phase 5, NAS and backups, when he sets that
> up, and Phase 2a finishes without it: no task in 2a waits for it, Task 27 included. The stack
> runs without ntfy until then, and whenever ntfy is away later. *ntfy is optional until Task 2*,
> under *Global Constraints*, says how, and each task it touches carries the same dated note.
> Task 2's text stays below, as Phase 5's starting point.

> **The usage meter's counter is Tasks 44a–44l** *(added 2026-11-09, Task 44k)*, in a plan of their
> own, [the usage meter's counter](usage-meter-counter.md). They run after Task 44 and are finished,
> deploy included, before Task 45 starts, because nothing deploys during the soak. The code came
> first: 44a–44j were written on the Mac on 2026-10-23 and merged into this branch on 2026-11-09
> (#32, `6df98b9`), ahead of Tasks 41–44, and 44k was made the same day. Nothing of it is deployed
> until Task 44l, which waits for Task 44.

> **The usage meter's first numbers are Tasks U1–U14** *(added 2026-11-12, their Task U12)*, in a
> plan of their own, [the first numbers](usage-meter-now-plan.md): `spark usage` with its price
> files and summary, the Mac's harvest of the by-hand engines' rows, and spark-menu's usage section.
> They come between Tasks 44k and 44l. U1–U8 were built on the Mac and merged into this branch on
> 2026-11-12 (`24f53f3`); U9–U11 are spark-menu's, in Dan's dotfiles; U13 deploys with Task 44l,
> whose steps gain its own. Nothing of it is deployed until then.

**Goal:** Requests reach a new front on 127.0.0.1:9100, which checks the same client keys (held
only as digests), counts the requests in flight and forwards to llama-swap on 127.0.0.1:900 with an
internal key. For a model that isn't loaded it asks a gate on two Unix sockets, which admits one
load at a time on rule 9's formula, Dan's keys first, holds the request for its key's wait, and
otherwise returns a refusal in Dan's words. The gate idle-unloads at 60 minutes, pins, keeps
`agent`'s sessions, runs make-room with its hold, lifts the brake's hold within bounds and reloads
the residents, and sends every notification to Dan's phone through ntfy on the Synology *(from
Phase 5: 2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5
swapped, the NAS phase now 5. Until then no notification leaves the box, and what one would say
shows in `spark status` and `make doctor`, on the Spark)*. The brake
stays its own unit, unloading idle models first and acting on the rate of fall. `make apply` waits
for a quiet minute and restarts llama-swap under loaded models. Qwen3.8-27B becomes the coder, and
the soak, the CUDA ceiling and the brake's timings are measured.

**Architecture:** Four services and a notifier, each a system unit that root runs from its own
copy. `local-ai-front.service` (`spark-front`) is about 200 lines of raw ASGI on uvicorn, on
127.0.0.1:9100, held by `local-ai-front.socket`. `local-ai-gate.service` (`spark`) is a Starlette
app on uvicorn, on `local-ai-gate-status.socket` (group `spark-users`) and
`local-ai-gate-control.socket` (group `spark-admin`), each caller known by its uid through a
uvicorn protocol subclass that reads `SO_PEERCRED`. `local-ai-brake.service` stays a synchronous
loop of its own. llama-swap v257 moves to 127.0.0.1:900 and its engines to 800 and up, with
`CAP_NET_BIND_SERVICE`, internal keys only and a sandbox; every engine still starts through
`spark launch`, which now needs the gate's admission ticket. `local-ai-notify@.service` runs
Ubuntu's `/usr/bin/curl` when any of the four fails *(and, until ntfy is set up, sends nothing and
says so in the journal: 2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase;
Phases 4 and 5 swapped, the NAS phase now 5)*. The registry (`stack/models.yaml`) gains each
model's label, ~~the client keys and their groups~~ the key groups, the notification list and the
gate's settings (the keys themselves are in the private `/etc/local-ai/keys.yaml`, by Dan's decision
after the forward-and-back council; *corrected 2026-10-07, at Task 4*);
`spark render` writes every unit from it, and `make install-units` installs root's copies. The CLI
reaches the gate with the standard library only.

**Tech Stack:** Python 3.12 via uv · PyYAML · huggingface_hub · **uvicorn 0.54.0** (pinned
exactly, no `[standard]` extras) · **Starlette 1.x** · **httpx 0.28** (already locked) · anyio's
pytest plugin · the standard library's `http.client`, `socket` and `ctypes` · pytest · llama-swap
v257 · llama.cpp b11146 · whisper.cpp v1.9.4 · Open WebUI v0.11.4 · SearXNG · ntfy v2.28.0 (on the
Synology; set up in Phase 5 since 2026-10-14) · systemd 255 (socket activation, `LoadCredential=`
with `SetCredential=` as its default, `OnFailure=`, `Type=notify` watchdogs) · polkit · pi 0.85.1
(`agent`'s).

**Spec:** [`website/design/plan.md`](plan.md) — Phase 2a; *The front and the gate (Phase 2a)*;
*Admission and memory rules* 1–9; *Components* (the front, spark-gate, llama-swap, Host, ntfy +
watchdog, Open WebUI, SearXNG, Mac and agent clients); *Users, access and security*; *Visibility
and notifications* with *What you see in Phase 2a*; *Deploy workflow*; *Testing*; *Open items and
risks*. The design's five commits are `git diff a7b14ca..2e8b3f5`.

**Why the design is what it is:** [Phase 2a — questions and answers](phase-2a-qa.md), the
brainstorm's scenario questions and the council's decisions, as questions and answers.

## Global Constraints

- Everything in Phase 0's and Phase 1's Global Constraints still applies (public repo, private
  context, secrets by reference, uv only, make 3.81, commits with 🤖 and the trailer, a checkpoint
  commit per task on branch `phase-2a`, push only with Dan's explicit OK, the docs-must-be-true sync
  rule, a key never on a command line, root never writes through a path `spark` or `agent`
  controls), except where a line below changes one of Phase 1's values (ports, budget, units,
  keys).
- **Trailer, on every commit this plan makes:**
  `Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>`.
- **Deploys during 2a** (Dan's decision, 2026-10-07, after the forward-and-back council): until
  the cutover (Task 38), nothing runs `make apply`, `make apply-now` or `make install-units` from
  the `phase-2a` clone. From Task 10 its brake would restart onto llama-swap's new port, where
  nothing listens yet, and from Task 11 its `spark launch` would start no model without a ticket.
  Task 36's `make bootstrap` is the one planned exception, and leaves Phase 1's stack serving. An
  urgent fix is committed on `main`, deployed from a `main` worktree (`git worktree add`, as Task
  38's rollback does), pushed with Dan's OK and merged into `phase-2a`; Task 37's `cap_drop`, which
  comes before the cutover, goes the same way. Until the cutover, read the box with the deployed
  app (*How a code task runs*). *(2026-10-16, Dan's decision, at the cutover: what this says holds
  until the cutover. From then the same rule runs the other way: the box runs `phase-2a`'s stack,
  and `main` renders Phase 1's layout, llama-swap on 9100 with `llama-swap.env`, which is the
  rollback. So until `phase-2a` merges into `main`, nothing runs `make apply`, `make apply-now` or
  `make install-units` from `main` or a `main` worktree. Every deploy, an urgent fix's included, is
  committed on `phase-2a`, deployed from the `phase-2a` clone, pushed with Dan's OK, and reaches
  `main` with the phase's merge. Only Task 38's rollback (its Step 1) deploys from `main`.)*
- **Dependabot during 2a** (Dan's decision, the same day): its `spark/` bumps, `huggingface-hub`
  2.0.0 among them, wait unmerged until 2a merges, since Task 3 pins the lock's package list. A
  security fix that can't wait goes to `main` as an urgent fix. *(From the cutover, 2026-10-16,
  Dan's decision: to `phase-2a` as an urgent fix, deployed from its clone, as *Deploys during 2a*
  now says.)*
- **Values the box decides** (Dan's decision, the same day): a value a task sets from a
  measurement or a reading — Gemma's `--slot-prompt-similarity` (Task 24), the engines' OOM scores
  (Task 28), the brake's constants (Task 47) — is the controller's ruling, and Dan is told. Where a
  step says to stop and ask, Dan decides.
- **The front:** "`local-ai-front.service`, new, a system unit running as **`spark-front`**, a
  system user of its own … It serves **127.0.0.1:9100** with the **same client keys** … but holds
  only their **SHA-256 digests**, compared in constant time."
- **llama-swap and its engines:** "llama-swap v257 moves to **127.0.0.1:900**, and the engines from
  5800 to **800 and up**, below 1024 … Only llama-swap's unit gets `CAP_NET_BIND_SERVICE`, through
  `AmbientCapabilities=` and `CapabilityBoundingSet=`."
- **Unchanged ports:** Open WebUI `127.0.0.1:3000` · SearXNG `127.0.0.1:8888` · `tailscale serve`
  maps HTTPS 443 → 127.0.0.1:3000.
- **Sockets from systemd:** "`local-ai-front.socket` holds 127.0.0.1:9100, and
  `local-ai-gate-status.socket` and `local-ai-gate-control.socket` hold the gate's two, each with
  its `SocketUser=`, `SocketGroup=` and `SocketMode=0660`." The status socket's group is
  `spark-users` and the control socket's `spark-admin`; their paths are
  `/run/local-ai/gate-status.sock` and `/run/local-ai/gate-control.sock` (this plan's).
- **Taking the sockets:** "Each service takes its sockets from `LISTEN_FDS` as
  `socket.socket(fileno=…)` and hands them to uvicorn's `Server.run(sockets=…)`; never `--uds` …
  or `--fd`." *(Corrected 2026-10-07, after the forward-and-back council:* `Server.serve(sockets=…)`,
  in the one event loop of Task 9's `run_servers`, since `run` starts a loop of its own, and
  uvicorn's `Server` takes SIGINT and SIGTERM for itself, which Task 9's subclass hands back.)
- **Never giving up:** "the three socket units set `TriggerLimitIntervalSec=0`, and the front, the
  gate and the brake set `StartLimitIntervalSec=0` with `RestartSec=2`."
- **The units:** "The front and the gate run `Restart=always` and `OOMScoreAdjust=-900`, like the
  brake, as `spark front` and `spark gate`, so their process name stays `spark`." "A hang becomes a
  failure through `Type=notify` and `WatchdogSec=` on the front and the gate." "The front has only
  `Wants=` and `After=` on llama-swap, never `Requires=`, `BindsTo=` or `PartOf=`." "The front gets
  `IPAddressDeny=any` with `IPAddressAllow=localhost`." The gate gets neither `PrivateDevices=` nor
  `ProtectProc=invisible`. "uvicorn's graceful shutdown is bounded below each unit's
  `TimeoutStopSec=`."
- **llama-swap's unit:** `Restart=always` (`RestartSec=5`); "`NoNewPrivileges=`,
  `ProtectSystem=strict` with `ReadWritePaths=` for whisper's `--tmp-dir` and the caches,
  `ProtectHome=`, `PrivateTmp=`, `InaccessiblePaths=/etc/local-ai/secrets`, `RestrictSUIDSGID=`,
  `ProtectKernelTunables=` and `ProtectControlGroups=`, but not `PrivateDevices=` or
  `MemoryDenyWriteExecute=`"; the tickets' folder is the only state its `ReadWritePaths=` opens,
  and "the brake's hold folder is read-only there". *(2026-11-09, Task 44k: the usage meter's Task
  44f adds its two folders, `-/var/lib/local-ai/usage` and `-/var/lib/local-ai/gate-ledger`, to
  `InaccessiblePaths=`, so neither llama-swap nor an engine can read them; `ReadWritePaths=` doesn't
  change. Task 44l deploys it.)*
- **llama-swap's config:** v257 stays (no upgrade in 2a); "`healthCheckTimeout` goes from 600 s to
  **180 s**"; "`ttl: 0` stays, so the gate is the only thing that unloads"; `logToStdout: proxy`
  stays (the journal question is 2b's); every `cmd` is `spark launch <model> -- …`.
- **The stack:** "**uvicorn** serves both. The front is about 200 lines of raw ASGI with no
  framework …; the gate is a small **Starlette** app. Both talk to llama-swap with **httpx**. That
  adds two packages to `spark/uv.lock`, uvicorn and Starlette." "httpx runs with
  `trust_env=False`, follows no redirect, and sets no read timeout on a forwarded request." "The CLI
  talks to the gate with the standard library (`http.client` over a Unix socket), so
  `spark status --json` … and `spark launch` never import uvicorn or httpx. It stays one uv project
  and one lock, deployed to `/opt/local-ai/app`." Nor does `cli.build_parser()`, which every `spark`
  command runs: `spark front` and `spark gate` import their modules inside their handlers, and Task
  3's test runs that path. uvicorn is pinned, "and a test, run again at each bump, checks that the
  caller's uid arrives".
- **The gate's load call:** it "waits at least `healthCheckTimeout` plus the 5 s llama-swap takes to
  kill a stuck start, plus a margin … on any timeout or error it keeps the load counted as starting
  until `/running` shows it ready or gone". It loads through `GET /upstream/<model>/health` "after
  issuing that load an **admission ticket**", and unloads with `POST /api/models/unload/<model>`,
  "only once the front has drained it". "A ticket expires at its load's deadline."
- **Users:** Dan's account `chendaniely` (`spark-admin`, `spark-users`, `adm`) · `spark` (the gate,
  the brake, llama-swap and every engine; reads the Hugging Face cache through its group) ·
  `spark-front` (the front; a member of `spark-users`) · `spark-pull` (the model pull; owns the
  Hugging Face cache, "with a setgid group so that `spark` reads the model files") · `agent` (the
  status socket only) · the notifier, `DynamicUser=yes`. "The polkit rule's list grows to six: the
  front and the gate join the four. The socket units and the failure notifier aren't on it." Seven
  since this plan's re-check (the controller's ruling, 2026-10-07; plan.md corrected): the S05
  drill's oneshot, `local-ai-brake-drill.service`, which Dan starts.
- **The keys:** client keys reach the front only as digests "through `LoadCredential=`, and
  `llama-swap.env` drops the keys"; internal keys, "one per caller of llama-swap, the front, the
  gate and the brake: each reaches its caller through `LoadCredential=` … and llama-swap reads all
  three from its `EnvironmentFile=` … Their names carry the `LLAMASWAP_KEY_` prefix";
  "`LLAMASWAP_KEY_SPARK` retires"; "**Dan's commands need no key**", but `make doctor`'s end-to-end
  checks through the front "still use Dan's client key, `SPARK_API_KEY` on the Spark".
- **The key list and the key groups** (Dan's decision, 2026-10-07, after the forward-and-back
  council): each key's name, label, group and Unix account live in a private file,
  `/etc/local-ai/keys.yaml`, never in the repo; the front and the gate get it through
  `LoadCredential=`, and `stack/keys.example.yaml` shows its shape with placeholder names. The
  registry keeps only the key groups. Each group carries, apart, the five things the design's one
  `dan` flag decided: `queue` (lower goes first), `uses_hold` (may load into make-room's hold),
  `reloads_marked` (may load the model the brake marked), `words` (`dan` or `agent`: whose wording
  its refusals use) and `names_processes` (whether its refusals and status name Dan's processes).
  Today's two groups, `dan` and `agent`, give 2a's behaviour exactly.
- **The secret files** "become `0600 root:root`, in a folder only root reads". Phase 1's
  `llama-swap.env`, with the client keys and `LLAMASWAP_KEY_SPARK`, stays `0600 root:root` for the
  rollback until the close, Task 51 (the controller's ruling, 2026-10-07).
- **The private values file** (the controller's ruling, 2026-10-07): `/etc/local-ai/values.env`,
  never in the repo, `KEY=value` lines that systemd's `EnvironmentFile=` reads: `NTFY_URL`,
  `NTFY_TOPIC_GATE`, `NTFY_TOPIC_NOTIFY`, `NTFY_TOPIC_BRAKE`. The topic names are private too.
  *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5. The file and its `NTFY_*` lines are optional until Task 2, in Phase 5: the
  units read it as `EnvironmentFile=-`, so a missing file starts them (Task 25), and an unset
  `NTFY_URL` is what "ntfy isn't set up" means.)*
- **ntfy:** "pinned at **v2.28.0** by its index digest,
  `sha256:6ef4b819f722fccdc036af611c4774cfdc2de821ab74fdd48bbf4c9d6f8973da`"; "the server sets no
  `upstream-base-url` and no Firebase key"; "each publisher has a publish-only token of its own" (the
  gate, the failure notifier, the brake), "and only to its own topic"; "reached over the tailnet or
  the home LAN only, with no public relay"; "**Quiet hours run 00:00–05:00**", set on the phone:
  "Android's Do Not Disturb … and the ntfy app's high and max priority channels are allowed through
  it"; alerts reach "**The phone only, in 2a**". *(2026-10-14, Dan's decision: ntfy optional,
  moving with the NAS phase; Phases 4 and 5 swapped, the NAS phase now 5. All of this holds once
  Task 2 sets ntfy up, in Phase 5; no alert reaches the phone in 2a.)*
- **ntfy's deploy** (Dan, 2026-10-07): a Docker Compose file, `stack/synology/ntfy/compose.yaml`,
  that deploys with any Compose helper (Portainer's stacks today, from the web editor or this repo
  as a Git-repository stack), with plain `docker compose up -d`, or with another helper; nothing
  depends on Portainer. It holds no secret and no private value: the NAS's address, the topic
  names and the tokens arrive as variables the file names. Phase 2b's watchdog follows the same
  pattern. *(Dan's decision, 2026-10-08: the private values moved from those variables into ntfy's
  own `server.yml` on the NAS, Marius Hosting's way, which `ntfy.md` §3 writes and §4 uploads. The
  Compose file still holds nothing private, and now no variable either: it pastes as it is, and
  keeps the settings that aren't private, the login's two switches among them, which ntfy takes over
  `server.yml`. `server.yml` keeps the hashes and the tokens in the NAS's `docker` folder.)*
  *(2026-10-14: the file and its runbook, built in Task 1, deploy in Phase 5, with Task 2.)*
- **ntfy is optional until Task 2** *(2026-10-14, Dan's decision: ntfy optional, moving with the
  NAS phase; Phases 4 and 5 swapped, the NAS phase now 5)*. ntfy needs a Synology homelab setup Dan
  isn't ready for yet, so Task 2 moves to Phase 5, NAS and backups, when he sets that up, and 2a
  finishes without it. "Task 2" stays this plan's name for that work, which Phase 5's plan takes
  over. The stack runs without ntfy until then, and keeps running whenever ntfy is away later:
  - **The gate** already does (Task 19, as built): without `NTFY_URL`, `NTFY_TOPIC_GATE` or its
    token it serves, says once that ntfy isn't set up, and each notification then fails as ntfy out
    of reach does. `spark status` shows *ntfy not set up (Task 2, Phase 5)* rather than *failing*
    (Task 29), and `make doctor`'s ntfy line says the same as a WARN, never a FAIL (Task 33).
  - **The units start without ntfy's files:** the values file as `EnvironmentFile=-`, and each ntfy
    header by `LoadCredential=` with a `SetCredential=` placeholder as its default (Task 25, its
    behaviour checked on the box's systemd 255: *How the command blocks were checked*).
  - **The failure notifier and the brake's own alert** send nothing, successfully, and say so in the
    journal (Tasks 23 and 26).
  - **Bootstrap, the secret files and the cutover** treat ntfy's three headers and the values file
    as optional: their checks report *ntfy not set up (Task 2, Phase 5)* rather than failing
    (Tasks 27, 35, 36 and 38).
  - **The drills** check what pi, the web UI, `spark status`, `make doctor` and the journal show.
    Their notification checks move to Phase 5's ntfy work (Tasks 48–50), and Phase 2a closes
    without ntfy (Task 51, *Phase 2a is done when*).
  - **Two built texts still name the phone:** the `gate_down` and `llama_swap_down` refusals'
    *Your phone has the alert* (`messages._ALERT`, from plan.md's refusal table), and the
    notifications page's opening, which says the alerts go to the phone *once they are deployed
    (Task 38 …)* (`docs.py`). Neither is true until Phase 5. The controller rules their words, and
    Task 29 changes them, with their tests, and regenerates the page. *(Done the same day, ahead of
    Task 29, Dan's decision: the two refusals end "On the Spark, `make doctor` shows what's wrong."
    and, for `agent`, "`make doctor` on the Spark shows Dan what's wrong.", and the page's opening
    says the notifications reach the phone once ntfy is set up, in Phase 5, and until then show in
    `spark status` and `make doctor`. The phone clause returns with ntfy: plan.md's Phase 5.)*
  - Until Phase 5, what a notification would say shows only in `spark status` and `make doctor`,
    on the Spark, and, from 2b, in the Mac's menu bar, which reads `spark status --json`.
- **The failure notifier:** "`local-ai-notify@.service`, a template unit that `OnFailure=` starts
  for the front, the gate, the brake and llama-swap … runs Ubuntu's `/usr/bin/curl`, outside the
  app's venv, with `--max-time` and `--fail`, as a user of its own (`DynamicUser=yes`) … token …
  through `LoadCredential=` as a header file, which curl reads with `-H @file` … It sends the unit,
  its result and the time, never a journal line, and at most one alert per unit in a set interval."
  *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5. Until ntfy is set up it sends nothing, exits 0 and writes one line of its
  own to the journal saying so: Tasks 25 and 26.)*
- **The front's routes:** "only `GET /v1/models` and `POST` to `/v1/chat/completions`,
  `/v1/completions`, `/v1/responses`, `/v1/messages`, `/v1/embeddings` and
  `/v1/audio/transcriptions`, and answers its own `GET /health`. Every other path gets a 404 that
  says why."
- **The front's limits:** "`MemoryMax=` on its unit … bodies up to about 200 MB … uploads spooled to
  disk under its `PrivateTmp=`, not tmpfs, never held in memory, and deleted when the request ends;
  per-key caps on waiting requests and open connections, low for `agent`'s and below llama-swap's
  own limit of 10 per model; a timeout for reading headers; a 400 for a request it can't parse,
  never a crash." "one with both `Content-Length` and `Transfer-Encoding` is refused,
  `Authorization`, `x-api-key`, `Cookie` and `Proxy-Authorization` are stripped … no upstream
  connection is shared between keys"; "a JSON body goes on re-serialized … a form with two `model`
  fields is refused".
- **The front's journal lines** "name the key, the model, the status and the duration, never a key,
  a digest, a body, a header or an upload's file name."
- **The key's wait:** "**30 s for Dan's keys** (pi on the Mac, the web UI) and **10 minutes for
  `agent`'s** … It runs from when the front receives the request … A load, once started, is always
  waited for, bounded by its deadline." `agent`'s pi: "`spark clients` writes **about 15 minutes,
  900,000,** into `agent`'s pi settings".
- **Gate down:** the front "counts the gate as down once its long-lived call to the status socket has
  dropped and a new one hasn't been answered within 5 s, and only then refuses new loads with
  `gate_down`." "At boot, or after a restart that stopped every engine, a gate that is down means
  nothing loads."
- **The front's model list** (Dan's decision, 2026-10-07, after the forward-and-back council): the
  front reads the deployed registry's names and roles at start, as its first list, and from then on
  takes the list from the gate's `hello` and `state` events, keeping the last one while the gate is
  down. A change to the registry's names or roles then reaches it without a restart.
- **The residents** reload one at a time, through admission: at boot, after a hold ends, after
  apply's restart, and (Dan's decision, 2026-10-07, after the forward-and-back council) after an
  unplanned llama-swap restart, or when a resident leaves `/running` without the gate or the brake
  unloading it (an earlyoom kill, a crash). *(Added 2026-10-08, the controller's ruling, at Task 17:
  after a crash, a start the gate aborted, or an unload after damage, a resident reloads by itself
  at most once an hour; a second within the hour waits for Dan's `spark load`, and
  `resident_waiting` says so.)*
- **Draining:** ~~"A drain the gate doesn't finish within~~ ~~30 s~~ ~~90 s goes back to serving, and
  so does every drain if the front's call to the gate drops"; "the~~ ~~30 s~~ ~~90 s run from the
  front's 'drained'".~~ *(Corrected 2026-10-08, at Task 12's re-review, the controller's ruling,
  plan.md with it: v257 never takes back an unload it has taken, and a stopping model never returns
  to ready. So `DRAIN_GRACE_S`, 90 s, bounds only a drain whose unload was never sent. Once it is
  sent, the drain ends only when `/running` shows the model gone, and the gate never sends it back
  to serving. A drop of the front's call ends, on the gate's side, only a drain whose unload wasn't
  sent; ~~the front still undrains on its own (Task 22)~~. Task 16 has the rule.)* *(Corrected again
  2026-10-08, the controller's rulings, at Task 12's second re-review, the quoted clauses struck
  above, since no ruling made them true; plan.md with it:)* what holds instead:
  - A drain waits, however long, for the model's requests in flight, then the gate unloads it.
  - `DRAIN_GRACE_S`, 90 s, runs from the front's "drained" to the moment the unload call begins.
    A drain whose call hasn't begun by then goes back to serving.
  - From the call's start, the drain ends only when `/running` shows the model gone, or, for an
    unload llama-swap never took, with `undrain` (Task 16).
  - If the front's call to the gate drops, a drain the front hasn't yet reported "drained" goes
    back to serving. One it has reported "drained" stays held until the gate, back again, says
    `unloaded` or `undrain`, its requests getting `gate_down` at their deadlines (Task 22).
- **Idle:** "an on-demand model unloads after **60 minutes** with no request and no active session,
  and resident models never unload for being idle." Pins are `spark pin <model> [duration]`, Dan's
  only, on the control socket. `spark` and `spark-front` hold no sessions (the controller's ruling,
  2026-10-07: every engine runs as `spark`).
- **The budget:** reserve "**≥24 GiB**" · warn 28 GiB · brake 20 GiB · earlyoom 12/9 GiB · poll
  250 ms · the CUDA-allocatable ceiling "reported near 102 GiB; to be measured" · idle
  `MemAvailable` 117 GiB · "`footprint ≤ min(MemAvailable − reserve − owed, ceiling − committed) −
  starting − held`" · "the growth read is the engine's anonymous RSS, `RssAnon`" · the set "~84 of
  the 102".
- **The brake's release:** "once memory has stayed above the warn line for 5 minutes … and only if
  the models it would reload fit"; "**At most one automatic release an hour.**"; "**A hold found
  after a reboot waits for Dan**"; "**The model that was loading when the brake fired doesn't
  reload by itself**". The brake's order: "a loading engine, then idle models of any class, then
  the least recently used", from the in-flight record the gate writes "every second", falling back
  to Phase 1's order when it is missing or stale. `make brake-release` goes through the gate, and
  falls back to Phase 1's direct release of the hold file when the gate doesn't answer (the
  controller's ruling, 2026-10-07).
- **`make apply`:** "waits until no request has been in flight for ~60 s on any engine, by the
  front's counts"; "**The wait has a deadline:** up to 15 minutes … then apply offers 'drain now' …
  and then `make apply-now`"; "**Nothing is written until the drain is done**" *(but the app's
  sync, which now comes before the drain: 2026-10-15, the controller's ruling on Task 35's finding,
  Task 32's note)*; the front restarts
  "only when its own modules change", ~~or the registry's model names and roles,~~ or the key
  digests (or, since Dan's decision of 2026-10-07, the key list; the registry's names and roles
  reach it through the gate). *(Added 2026-10-15, at Task 31's review: and for the app's
  environment and the registry's key groups; Task 31's notes.)*
- **Apply's hold** (the controller's rulings, 2026-10-07, after this plan's final check): from
  `drain-all` to its end, `make apply` renews the hold every **15 s** (`APPLY_RENEW_S`), and the
  gate ends a hold not renewed for **60 s** (`APPLY_LAPSE_S`), before `begin` as after. Every end
  — `apply/end`, `undrain-all`, llama-swap answering again after its restart, a lapse — does the
  same work, once: the hold released, then the residents' reload queued ahead of anything else.
  `make apply` ends on SIGHUP and SIGTERM as on Ctrl-C, with the same cleanup. The front drops the
  hold once the gate has been gone longer than `APPLY_LAPSE_S`, so a gate that doesn't come back
  never takes the API down with it (rule 8).
- **The coder:** "`unsloth/Qwen3.8-27B-GGUF`, at revision
  `4ca720788d1e01f1bff70c033e0d0028fd02e502` … the file `Qwen3.8-27B-UD-Q4_K_XL.gguf` (17.6 GB)";
  "`--spec-type draft-mtp`"; a native context of 262,144 with an f16 KV cache; "estimated at
  ~41 GiB"; "sets `--ctx-checkpoints 8` and the 2 GiB prompt cache explicitly". Its swap:
  "`make apply` … then `make pull` … then `make clients`."
- **Refusals** (the controller's rulings, 2026-10-07, from *Before Task 1*, correcting the design's
  "a `503` … and `x-should-retry: false`"; and Dan's decision the same day, after the
  forward-and-back council): every refusal is a **`409`**, which pi shows at once and never
  retries — `no_fit` · `loading` · `held_by_brake` · `footprint_suspect` · `load_failed` ·
  `not_downloaded` · `restarting` · `llama_swap_down` · `draining`. pi retries any "503" three
  times, each retry a new request with its own key's wait, so a `503` would reach Dan after about
  2¼ minutes and `agent` after about 40. Only **`gate_down`**, which the front answers at once while
  the gate itself is down, stays a **`503`**, which pi retries: the gate restarts within seconds.
  Every `409` and `503` carries `x-should-retry: false`, since OpenAI's SDKs retry both by
  default. The front's own: `model_not_found` (404); `too_many_requests` (429);
  `route_not_served` (404); llama-swap's own
  `429` `concurrency_limit` "the front passes … on, worded". Each message word for word as *What
  you see in Phase 2a* gives it. The body is OpenAI's error shape, `{"error": {"message": <the
  sentence>, "code": <the code>}, "retry_after_s": <n>}`, with no `detail` key (Task 6 says why).
- **`retry_after_s`, and the `Retry-After` header with it** (the controller's ruling, 2026-10-07):
  `no_fit` 30 · `held_by_brake` 300 · `gate_down` 30 · `restarting` 60 · `draining` 60 ·
  `llama_swap_down` 30 · `too_many_requests` 10; none for the rest, which then carry no
  `Retry-After` (plan.md's dated correction, 2026-10-07).
- **The front's `401`**, for a key it doesn't know (the controller's ruling): "That API key isn't
  one the Spark knows. ~~Check SPARK_API_KEY on this machine.~~ Check the API key this client
  sends." *(Changed by the usage meter's Task 44h, 2026-10-23, since OpenCode and Hermes Agent have
  keys of their own, so the words name no one variable; recorded here 2026-11-09, Task 44k.)*
- **The values the spec left open** (the controller's ruling, 2026-10-07; recorded, changeable):
  waiting requests per key, 8 for each of Dan's keys and 4 for `agent`'s · open connections per
  key, 32 · sessions per uid, 8, each gone 12 h after its last heartbeat or when its process exits
  · the front's `MemoryMax=512M` · bodies up to 200 MiB, spooled to disk above 1 MiB (*added
  2026-10-08, the controller's rulings, at Task 20's review:* 1 MiB of a form's file parts in
  memory, in all; the front's body budget, 192 MiB, for every body it holds in memory; a JSON body's
  parts, 1,000,000) ·
  reading a request's headers, 10 s · the gate's request size cap, 64 KiB, and its per-request
  timeout, 5 s, but for the routes that wait: an admission call is held for its key's wait,
  `/v1/load` and `/v1/pin` for the load call's 200 s, and `/v1/unload` and `/v1/make-room` for as
  long as their drains take *(added 2026-10-08, the controller's rulings, at Task 19's review:
  `/v1/apply/end` and `/v1/undrain-all` are bounded at 15 s, `gateproto.APPLY_END_TIMEOUT_S`, past
  their `/running` read's `LLAMA_SWAP_HUNG_S`, 10 s, and every other bounded route keeps 5 s; one
  that does pass its bound answers a 503 that says its work is still going on, and its work goes on
  (Task 19). `/v1/load` and `/v1/pin` hold, as built, for admission's `LOAD_CALL_TIMEOUT_S`, 200 s,
  then for a load that started by then to its own 200 s: up to about 400 s, each gap between
  their lines at most 200 s, inside the CLI's 210 s a gap, Task 30)* · `WatchdogSec=30` · the
  gate's load call, 200 s (180 + 20) · the gate's unload call, 60 s (`UNLOAD_CALL_TIMEOUT_S`; the
  controller's ruling at Task 12's review, 2026-10-08: v257 answers once the engine has stopped, a
  stuck one after its 10 s `unloadTimeout` and its kill, and its one run loop queues the stops, so
  room for four) · the notifier, at most one alert per unit per 5 minutes ·
  the activity record, written every second, stale after 3 s · ntfy's publish timeout, 5 s ·
  `TimeoutStopSec=30`, with uvicorn's graceful shutdown at 20 s · the refusal history, 50 entries.
- **Notification types and priorities, all on by default:** `brake_fired` high ·
  `brake_needs_release` high · `gate_down` high · `front_down` high · `llama_swap_down` high ·
  `brake_down` high · `back_up` default · `refused` default · `footprint_suspect` default ·
  `load_failed` default · `brake_released` default · `room_hold_ended` default · `resident_waiting`
  default · `apply_restarted` default · `load_started` low · `loaded` low · `unloaded` low ·
  `waiting` low · `pin_ended` low · `memory_warning` low. "**One notification per event.**" "A burst
  of identical refusals … the first goes at once, and the repeats within 10 minutes go as one."
  `back_up` after "60 s". The generated table is `website/reference/notifications.md` (the
  controller's ruling).
- **Plain words:** "*Available* is always `MemAvailable` … *Free for a load* is always the admission
  figure … No message, notification or status line says 'free' alone." "*Paused* is the brake's
  word … *held* is make-room's" (and the status `held` row also carries pins, sessions and apply's
  hold, each by name). "Sizes in whole GiB, times in his local time on a 24-hour clock,
  never a stack trace." "**Nothing is injected into a reply stream.**"
- **Not in 2a:** the weekday preload (the controller's ruling, 2026-10-07: to the Backlog until Dan
  asks for it); the engines' own user; a private network namespace.
- **`make doctor`'s heavy checks** — the 170 MB upload and the privacy canary through the front —
  run only with `spark doctor --full` (the controller's ruling).
- **Test runs are capped** *(added 2026-10-15, Dan's decision, after the brake's three events that
  day, each a build session's test run: Task 47's note)*. On the Spark, `make test` runs pytest in a
  user scope capped at 4 GiB with no swap, so the kernel kills only a runaway run, and the tests'
  `conftest.py` refuses any uncapped run there before a test starts, a bare `uv run --frozen
  --project spark pytest …` among them, for every account. So a task's own runs are `make test
  ARGS="<its test files>"`, from the repo's root, with pytest's flags after the files (`-k …`, `-x`)
  where needed (*How a code task runs*, step 2); `make test lint` stays as it is. A session whose
  user manager doesn't answer gets a line from `make test` saying to log in again, never an
  uncapped run. The size is `spark/tests/memory_cap.py`'s `CAP_GIB`, which says why.

## Review Focus

1. **A client that goes away, or a gate that restarts, while its request waits or streams** —
   expected: the request leaves the gate's queue at once and no load is admitted for it; a load
   already started finishes, and the model stays until its idle time; the front's count for the
   model goes down on every way out (finished, client gone, upstream error, cancelled); a gate
   restart re-asks each held admission with its original deadline, so no key's wait starts over;
   `spark status` shows each model's oldest request, so a leaked count would show. *(Tasks 15, 18,
   19, 21, 22.)*
2. **A long, silent request under `make apply`, make-room or an idle unload** — a 250K-token prefill
   that sends nothing for minutes. Expected: no read timeout cuts it; apply waits for 60 s of quiet
   for up to 15 minutes, then offers "drain now", which holds new requests and lets this one finish;
   Ctrl-C leaves nothing changed; a change elsewhere in the app never restarts the front; make-room
   and idle unloads wait for it, however long, and never cut it off; only the brake may. *(Tasks 16,
   17, 21, 31, 32.)*
3. **A cold boot under the new sandbox** — `NoNewPrivileges=` and `CapabilityBoundingSet=` on
   llama-swap's unit strip `nvidia-modprobe`'s setuid powers, so the first engine may fail to load
   `nvidia-uvm`; the engines must bind 800 and up with the capability they inherit; the gate must
   preload the residents one at a time; a gate that's down at boot means no model at all. Expected:
   every resident loads after a cold boot, or bootstrap loads `nvidia-uvm` at boot. *(Tasks 24, 27,
   39.)*
4. **Memory the gate reads wrong** — growth that doesn't show in `RssAnon` (GPU allocations), the
   embeddings engine's file-backed RSS (page cache), an outside allocation during a load that
   inflates its fall, the coder's 41 GiB loads against a full page cache, a GPU job of `agent`'s.
   Expected: *owed* errs safe (the gate subtracts RSS growth only once the soak has shown it counts,
   a registry flag), a load's fall is capped and flagged when other memory moved, the page-cache
   drill settles rule 1 while Qwen3.6's way back is still written down (Task 42), and the brake and
   earlyoom stay the backstops. *(Tasks 8, 15, 28, 40, 43, 45.)*
5. **The first deploy fails, or the front crash-loops at start** — PID 1 holds 9100 with nothing
   behind it, so every client hangs in the backlog. Expected: the rollback to Phase 1's layout
   (llama-swap on 9100 with the client keys) is written and its render checked before anything
   moves; the crash-loop check as `agent` shows 9100 never answers as anyone else, and binding it
   always fails; the notifier pages once per 5 minutes, not every 2 s. *(Tasks 25, 26, 38, 49.)*
   *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
   the NAS phase now 5. Until Phase 5 sets ntfy up, the notifier pages nobody: each run sends
   nothing, exits 0 and says so in the journal, and the once-per-5-minutes check moves to Phase 5.)*
6. **A refusal in pi** — pi 0.85.1 (and 0.87.1) retries a failed turn by itself, up to three times,
   2, 4 and 8 s apart, whenever the error's text matches its list, which holds "503" and "429" but
   not "409"; it reads neither `x-should-retry` nor `Retry-After` at that level (*Before Task 1*).
   Expected: every refusal but `gate_down` is a `409`, which pi shows at once, its sentence after
   the status, and doesn't retry, so Dan's 30 s refusal arrives after 30 s, not about 2¼ minutes;
   `gate_down`'s `503`, answered at once while the gate is down, is retried, as is sensible there;
   the S03 drill confirms it on the box.
   *(Tasks 6, 22, 50.)*

***

## File structure

| Path | Responsibility |
|---|---|
| `stack/synology/ntfy/compose.yaml` (new) | ntfy on the Synology as a Compose file, pinned by its index digest; ~~every private value a named variable~~ nothing private and no variable, its private values in ntfy's `server.yml` on the NAS *(Dan's decision, 2026-10-08)* |
| ~~`stack/synology/ntfy/variables.example` (new)~~ | The ~~six~~ seven variables by name, with placeholders, never values *(corrected 2026-10-08: Marius Hosting's style added `NTFY_TZ`; Task 1. Replaced the same day by `server.example.yml`, Dan's decision)* |
| `stack/synology/ntfy/server.example.yml` (new, 2026-10-08) | The shape of ntfy's private `server.yml` on the NAS, with a placeholder for every value |
| `stack/models.yaml` | The registry: gains each model's `label`, the `key_groups`, `notifications`, `gate` settings and the budget's measured values; whisper's tmp-dir moves; the coder becomes Qwen3.8-27B (Task 42) |
| `stack/keys.example.yaml` (new) | The private key list's shape, with placeholder names; the real one is `/etc/local-ai/keys.yaml`, never in the repo |
| `stack/versions.yaml` | Gains ntfy's row (`where: [synology]`) |
| `stack/llama-swap/config-schema.v257.json` (new) | llama-swap v257's own config schema, vendored from its tag, for the rendered-config check |
| `stack/templates/local-ai-front.socket` (new) | Holds 127.0.0.1:9100 from boot; never gives up |
| `stack/templates/local-ai-front.service` (new) | The front as `spark-front`: sandbox, limits, watchdog, credentials, `OnFailure=` |
| `stack/templates/local-ai-gate-status.socket`, `local-ai-gate-control.socket` (new) | The gate's two Unix sockets, 0660, groups `spark-users` and `spark-admin` |
| `stack/templates/local-ai-gate.service` (new) | The gate as `spark`: sandbox, watchdog, credentials, the values file, `OnFailure=` |
| `stack/templates/local-ai-notify@.service` (new) | The failure notifier: a dynamic user running Ubuntu's curl, with the registry's priorities |
| `stack/templates/local-ai-llama-swap.service` | 127.0.0.1:900, `CAP_NET_BIND_SERVICE`, internal keys only, `Restart=always`, sandboxed |
| `stack/templates/local-ai-brake.service` | Its key and ntfy token by `LoadCredential=`, the values file, never-give-up limits, `OnFailure=` |
| `stack/templates/local-ai-brake-drill.service` (new) | The S05 drill's oneshot: the brake's unit, but `spark brake --once` on a drill copy of the registry that Dan writes |
| `stack/templates/local-ai-pull.service` | Runs as `spark-pull`, `UMask=0027`, its cache in a folder of its own |
| `stack/templates/compose.yaml`, `searxng-settings.yml` | `cap_drop: [ALL]`, only what each needs added back; SearXNG's request timeout |
| `stack/host/local-ai-notify` (new) | The notifier's script: unit, result and time only; once per unit per 5 minutes; token by header file |
| `stack/host/local-ai-agent-oom`, `stack/host/agent-oom.conf` (new) | Root sets `agent`'s `oom_score_adj` at login, for sshd and its user manager |
| `stack/host/earlyoom.default` | No `--prefer` *(Task 28, the controller's ruling, 2026-10-14)* |
| `stack/host/bootstrap.sh` | 2a's users, root-only secrets, the new folders, the cache moved to `spark-pull`, the notifier's script, `agent`'s OOM hook, install-units' new units *(and, Task 28: the hook's line before sshd's first session line, the drop-in, `/etc/cron.deny`)* |
| `stack/host/50-local-ai.rules` | The polkit rule: seven services (the six, and the S05 drill's oneshot), no sockets, no notifier |
| `stack/measure/cuda_ceiling.py` (new) | PEP 723, standard library: allocates and touches 0.25 GiB steps at the hog's pace, each confirmed in `MemAvailable`, and stops at `MemAvailable` less the reserve |
| `stack/measure/hog.py` (new) | PEP 723, standard library: the drills' one memory hog, sized from `MemAvailable` at the time (`--leave`), paced under the brake's rate watch, each step confirmed, never under its floor |
| `stack/measure/sample_memory.py` (new) | PEP 723: `MemAvailable`, `MemFree`, `Cached`, each engine's `RssAnon` and `nvidia-smi`'s figure, 10×/s, to a CSV outside the repo |
| `spark/pyproject.toml`, `spark/uv.lock` | uvicorn (exact), Starlette, httpx explicit; anyio in the dev group |
| `spark/src/spark/paths.py` | The private key list, the sockets, the gate's and launch's folders, whisper's tmp-dir, the values file, llama-swap's new URL |
| `spark/src/spark/versions.py` | `tested_against_problems`: version assumptions against `versions.yaml` and the lock |
| `spark/src/spark/registry.py` | Loads and checks the new sections |
| `spark/src/spark/budget.py` (new) | Rule 9: the gate's formula, *owed*, the hold's draw, make-room's plan, render's three checks |
| `spark/src/spark/messages.py` (new) | Every refusal, notification and confirmation, word for word |
| `spark/src/spark/procs.py` (new) | Engines' pids by port, `RssAnon`, `nvidia-smi`'s list, the top holders named by rule 7 |
| `spark/src/spark/memory.py` | Gains `MemFree` and the boot id |
| `spark/src/spark/sockets.py` (new) | systemd's named sockets from `LISTEN_FDS` |
| `spark/src/spark/protocols.py` (new) | uvicorn's h11 protocol, subclassed: the caller's uid in the scope, a header-read timeout |
| `spark/src/spark/sdnotify.py` (new) | `READY=1`, `STOPPING=1` and the watchdog, standard library only |
| `spark/src/spark/credentials.py` (new) | Credentials from `$CREDENTIALS_DIRECTORY`, the digests file, constant-time key matching |
| `spark/src/spark/serve.py` (new) | Runs uvicorn servers on given sockets, with the watchdog and a bounded shutdown |
| `spark/src/spark/gateproto.py` (new) | The gate's routes and message shapes, shared by the gate, the front and the CLI |
| `spark/src/spark/gateclient.py` (new) | The CLI's client: `http.client` over a Unix socket |
| `spark/src/spark/tickets.py` (new) | Admission tickets: issued by the gate, used up by `spark launch`, kept under `launch/started/` while the load runs, for the brake |
| `spark/src/spark/launch.py` | Starts a model only with a ticket; keeps the hold check and a zero-wait fit check; `not_downloaded`; refusal records per model |
| `spark/src/spark/admission.py` | Phase 1's static fit, kept as launch's zero-wait backstop |
| `spark/src/spark/llamaswap.py` | `TESTED_AGAINST`; its default URL 127.0.0.1:900 |
| `spark/src/spark/llamaswap_async.py` (new) | The gate's httpx client for llama-swap: running, load, unload, an engine's last lines |
| `spark/src/spark/gate/` (new) | `state.py` (kept across restarts) · `notify.py` (ntfy, one per event) · `units.py` (the four units' restarts) · `admission.py` (the queue, one load at a time, tickets, refusals) · `policy.py` (drain, idle, pins, sessions) · `room.py` (make-room, release, load and unload, preload, the brake's release) · `core.py` (the loops, the activity record, apply's hold, the bypass check) · `app.py` (the two sockets' routes, and who may call each) · `main.py` (`spark gate`) |
| `spark/src/spark/front/` (new) | `__init__.py` (`FRONT_MODULES`, importing nothing) · `parse.py` (routes, keys, bodies, caps, the model list) · `app.py` (the ASGI app) · `upstream.py` (forwarding, counting) · `gatelink.py` (admission, drain, gate down, the gate's model list) · `main.py` (`spark front`) |
| `spark/src/spark/hold.py` | The hold gains the boot id, the episode and the model that was loading |
| `spark/src/spark/brakeevents.py` (new) | The brake's steps for the gate, keyed by boot id and sequence number, so a reset file or a new boot never hides an event |
| `spark/src/spark/brake.py` | Idle-first order from the gate's record, the rate-of-fall watch less the fall of admitted loads, its steps recorded for the gate, its own alert while the gate is down, its key by credential |
| `spark/src/spark/schema.py` (new) | A small JSON-schema check of the rendered llama-swap config |
| `spark/src/spark/render.py` | llama-swap at 900, engines from 800, 180 s, internal keys, `--alias`, the new units, the notifier's priorities |
| `spark/src/spark/status.py` | `spark status` through the gate, in the plan's layout; `--json` |
| `spark/src/spark/commands.py` (new) | `spark load`, `unload`, `pin`, `unpin`, `make-room`, `logs`, `session` |
| `spark/src/spark/apply.py` | The diff, the restart plan, the quiet wait, drain now, apply-now, telling the gate |
| `spark/src/spark/doctor.py` | The front, the gate, the brake, ntfy, the sockets, version drift, the schema, a check per 2a scenario, `--full` |
| `spark/src/spark/clients.py` | `agent`'s pi `httpIdleTimeoutMs` |
| `spark/src/spark/models.py` | The pull no longer makes whisper's tmp-dir |
| `spark/src/spark/docs.py` | `spark docs notifications` |
| `spark/src/spark/cli.py` | Registers `front`, `gate` and the new commands |
| `spark/tests/fake_llamaswap.py` (new) | A llama-swap v257 stand-in that behaves as its source does, for the async tests |
| `spark/tests/test_*.py` | One file per new module, named in each task; the existing files change with their modules |
| `Makefile` | `logs` gains `front`, `gate`, `notify`; `restart-front`; help texts; `test` runs capped on the Spark, and takes `ARGS` *(2026-10-15, Dan's decision)* |
| `spark/tests/memory_cap.py`, `spark/tests/conftest.py` (2026-10-15) | The cap's size, `CAP_GIB`, and the check by which the tests refuse an uncapped run on the Spark *(Global Constraints, Test runs are capped)* |
| `website/how-to/ntfy.md` (new) | Dan's runbook: ntfy, the phone, the tokens, the values file; Phase 5's since 2026-10-14, when Task 2 moved there |
| `website/reference/notifications.md` (new, generated) | Every notification type with its priority, from the registry |
| `website/how-to/deploy.md`, `secret-files.md`, `pi.md`, `bootstrap.md`, `updates.md`, `index.qmd` | Runbooks for 2a |
| `website/architecture.qmd` | Parts turn solid as each is deployed |
| `website/scenarios/s01`, `s02`, `s03`, `s05`, `s14`, `s17` | Statuses and dated notes as each is verified |
| `website/design/plan.md` | Resolved items, Revisions, the measured numbers |
| `README.md`, `changelog.md`, `CLAUDE.md`, `cosmicbboy-local-ai.md` | The box's state, its history, the rules; `[verified]` only with a measurement |

### How a code task runs

Every **[Spark]** task that changes code follows the same steps, given in each task as checkboxes:

1. Write the task's tests, as its **Tests** list says, in the files it names.
2. **On the Spark**, run them with ~~`uv run --frozen --project spark pytest <its test files>`~~
   `make test ARGS="<its test files>"` *(corrected 2026-10-15: on the Spark the tests refuse a run
   that isn't capped, Global Constraints' *Test runs are capped*)*, and see
   each fail for the reason expected: a module or name that doesn't exist yet, or the assertion
   the test exists for. A test that passes before the code is written is wrong.
3. Implement to the task's **Interfaces**, nothing more.
4. Run the task's tests again, then `make test lint`: everything passes.
5. Change the docs the task names, in the same commit (`CLAUDE.md`, *Docs must be true*).
6. Commit, staging each path by name, with the message the task gives and the trailer.

From Task 4 on, the clone's registry needs sections the deployed one lacks, and from Task 10 its
`paths.LLAMASWAP_URL` is 127.0.0.1:900, so the clone's own `make status` and `make doctor` misread
the box, which still runs Phase 1's layout. Until the cutover (Task 38), read the box with the
deployed app: `/opt/local-ai/app/.venv/bin/spark status` and `…/spark doctor`; and deploy nothing
from the clone (*Deploys during 2a*). *(Added 2026-10-15: from Task 33 until its correction that
day, the clone's doctor did worse than misread. Its front line sent `GET /unload` with Dan's key to
9100, where Phase 1's llama-swap obeys it: every model would have unloaded. Since the correction,
it sends 9100 nothing after `/health` unless that answers exactly as the front's does. Task 33's
last note has it.)*

Tests run in the environment `spark/tests/conftest.py` builds (no secret, an empty `HOME`), and on
the Spark only under the cap (*Test runs are capped*, added 2026-10-15). Unix
sockets in tests live under a short `mkdtemp(dir="/tmp")`, since macOS caps an `AF_UNIX` path at
104 bytes. Async tests use anyio's pytest plugin (`@pytest.mark.anyio`, backend `asyncio`), each
bounded by `anyio.fail_after`, and inject a clock so that waits of minutes run in milliseconds.
Streams, holds and disconnects are tested against a real uvicorn on an ephemeral socket, never
httpx's `ASGITransport`, which collects whole responses.

***

## Before Task 1: how pi and Open WebUI show a refusal (checked 2026-10-07)

plan.md requires that "pi's and Open WebUI's handling of the status, the retry and the text is
checked before `website/design/phase-2a.md` fixes them" (the controller's ruling: from their source
now, and on the box in the S03 drill). Read on the Spark on 2026-10-07: pi 0.85.1 and 0.87.1 from
npm, with the `@earendil-works/pi-ai` they lock (0.85.1 and 0.87.1) and `openai` 6.40.0; Open WebUI
at tag `v0.11.4` (`backend/open_webui/routers/openai.py`, `backend/open_webui/utils/middleware.py`,
`src/lib/components/chat/Messages/Error.svelte`).

- **pi, the text.** The OpenAI SDK turns a non-2xx answer into an error whose message is
  `<status> <error.message>`, and keeps the body's `error` object (`openai` 6.40.0,
  `core/error.js`). pi-ai then shows `<status>: <that object as JSON>` (`utils/error-body.js`,
  `formatProviderError`), so a refusal reads in pi as `409: {"message":"The coder didn't load: …",
  "code":"no_fit"}`. The sentence is there, with the code beside it. A body with more keys in
  `error` shows them all, so it carries only `message` and `code`.
- **pi, the retry.** pi-ai's own retry around the SDK honours `x-should-retry: false` and is off
  unless set (`utils/provider-retry.js`; `retry.provider.maxRetries` unset). But pi's agent-level
  auto-retry is on by default (`retry.enabled` true, `maxRetries` 3, `baseDelayMs` 2000:
  `core/settings-manager.js`) and retries whenever the error text matches a list that holds "503",
  "429", "service unavailable" and "timeout" (`utils/retry.js`), whatever the headers. So a refusal
  as first designed, a `503`, would be retried three times, 2, 4 and 8 s apart, each a new request
  with its own key's wait (`auto_retry_start`). The list holds neither "409" nor any word of the
  refusals' sentences (checked against plan.md's table), so the controller ruled, the same day,
  that a refusal after a wait is a `409` (*Global Constraints*), as are a failed load and a model
  not yet downloaded, which no retry changes; and Dan decided, after the forward-and-back council,
  that `restarting`, `llama_swap_down` and `draining` are `409`s too, since they also come after
  the key's wait. Only `gate_down` stays a `503`, which pi retries. The
  OpenAI SDK retries a 409 too, unless `x-should-retry: false` says not to (`openai` 6.40.0,
  `client.js`, `shouldRetry`), so every refusal keeps that header. The S03 drill
  (Task 50) confirms it on the box.
- **Open WebUI v0.11.4.** It passes the front's status and JSON body on unchanged, with no retry
  (`routers/openai.py`, the non-streaming branch, since a refusal isn't `text/event-stream`); its
  chat handler takes the body's `error`, then its `detail` if it has one
  (`utils/middleware.py`, `non_streaming_chat_response_handler`), and the chat shows that object's
  `message` (`Error.svelte`). So the error object must have no `detail` key, and the chat then
  shows the sentence alone.

***

### Task 1 [Spark]: ntfy's Compose file and its runbook

ntfy is deployed on the Synology as a Docker Compose file, as Dan deploys every app on the Synology
and his other homelab machines (Dan, 2026-10-07). Portainer's stacks are today's helper, and he may
move to another, so nothing here depends on Portainer: the same file deploys as a Portainer stack
(from its web editor, or from this public repo as a Git-repository stack), with plain
`docker compose up -d`, and with any other Compose helper. Phase 2b's watchdog on the Synology
follows the same pattern, under `stack/synology/watchdog/`.

*(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped, the
NAS phase now 5. This task is done and stays done: its records and its runbook wait for Task 2,
which moves to Phase 5, and the watchdog moves there with it, from 2b.)*

**Files:**

- Create: `stack/synology/ntfy/compose.yaml`, `stack/synology/ntfy/variables.example`,
  `spark/tests/test_ntfy_records.py`, `website/how-to/ntfy.md`
- Modify: `stack/versions.yaml` (an `ntfy` row), `website/reference/stack.md` (regenerated),
  `website/how-to/updates.md` (a row), `website/how-to/index.qmd` (ntfy in *In order*, after
  *Secret files*)

**Interfaces:**

- `stack/synology/ntfy/compose.yaml`: one service, `ntfy`, with `image:
  docker.io/binwiederhier/ntfy:v2.28.0@sha256:6ef4b819f722fccdc036af611c4774cfdc2de821ab74fdd48bbf4c9d6f8973da`
  (the `versions.yaml` row's `image`, `version` and `pin`, in render's `_image` form),
  `command: serve`, `restart: unless-stopped`. It holds no secret and no private value. Its fixed
  environment: `NTFY_AUTH_DEFAULT_ACCESS: deny-all`, `NTFY_AUTH_FILE: /var/lib/ntfy/user.db`,
  ~~`NTFY_CACHE_FILE: /var/lib/ntfy/cache.db`~~ `NTFY_CACHE_FILE: /var/cache/ntfy/cache.db` (see
  the 2026-10-08 note below), `NTFY_BEHIND_PROXY: "false"`. What is private arrives
  as a variable, each required with Compose's `${NAME:?set NAME}` so a missing one stops the
  deploy with its name: `NTFY_BASE_URL` (the NAS's address as the phone and the Spark reach it),
  `NTFY_AUTH_USERS`, `NTFY_AUTH_ACCESS` and `NTFY_AUTH_TOKENS` (ntfy v2.28.0's declarative users,
  access and tokens, which hold the topic names and the tokens: `docs/config.md` at that tag),
  `NTFY_DATA_DIR` (the host folder, bound to `/var/lib/ntfy`) and `NTFY_PORT` (published to the
  container's 80). No `NTFY_UPSTREAM_BASE_URL`, no Firebase key, no web push.
  *(Dan's decision, 2026-10-08: Marius Hosting's Synology style, keeping the login, the
  tailnet-only path and the pin; the controller kept `unless-stopped`.)* From his ntfy guide the
  file takes `container_name: ntfy`; the folder `NTFY_DATA_DIR` names (`/volume1/docker/ntfy`,
  suggested) bound to `/var/lib/ntfy`, where the auth database stays, and its `cache` subfolder
  bound to `/var/cache/ntfy`, which holds the message cache, `NTFY_CACHE_FILE:
  /var/cache/ntfy/cache.db`; his healthcheck, which is also ntfy v2.28.0's
  `docs/install.md`'s (`wget -q --tries=1 http://localhost:80/v1/health -O - | grep -Eo
  '"healthy"\s*:\s*true' || exit 1`, every 60 s, timeout 10 s, 3 retries, a 40 s start period),
  checked in the pinned image; `TZ` as a seventh required variable, `NTFY_TZ`, so no timezone is
  written in the repo; and port 6741, suggested in the runbook, with `NTFY_PORT` still a variable.
  Nothing is mounted at `/etc/ntfy`, where his guide keeps a `server.yml`: there is none, and
  attachments stay off. His `restart: on-failure:5` isn't taken: Docker doesn't restart an
  `on-failure` container when its daemon restarts, so a NAS reboot or a DSM update would leave
  ntfy down.
- `stack/synology/ntfy/variables.example`: each of the ~~six~~ seven variables *(corrected
  2026-10-08: `NTFY_TZ`, from Marius Hosting's style)*, one per line, as
  `NAME=<what goes here>`, with no value; a comment says the values live in the helper (in
  Portainer, the stack's environment variables) or in a `.env` beside the file, never in the repo,
  and that a value holding a `$` (a bcrypt hash) is single-quoted in a `.env`. (Not
  `.env.example`: the sessions' secrets guard refuses every `.env.*` file, so none could read it.)
- `stack/versions.yaml`, a new `ntfy` component: `version: v2.28.0`, `image:
  docker.io/binwiederhier/ntfy`, `where: [synology]`, `pin: sha256:6ef4…73da` (in full),
  `deployed: true`, `docs: https://docs.ntfy.sh/`, `context7: null`, `changelog:
  https://github.com/binwiederhier/ntfy/releases`, `advisories:
  https://github.com/binwiederhier/ntfy/security/advisories`.
- `website/how-to/ntfy.md`, Dan's runbook for Task 2, written for "any Compose helper; Portainer
  today", its sections in this order, each step naming where it runs (the Synology's DSM,
  Portainer, Tailscale's admin console, the phone, the Spark):
  1. *The NAS on the tailnet*, if it isn't: DSM's Tailscale package, and a tag for the NAS so a
     grant can name it.
  2. *The grant*: the Spark's tag and Dan's phone may reach ntfy's port on the NAS, and nothing else
     is widened; written in the vault's ACL policy, then shown to the session (Task 2).
  3. *The values*: three topic names, one per publisher; a user for each publisher (`spark-gate`,
     `spark-notify`, `spark-brake`) and one for the phone, each password hashed with
     `ntfy user hash`; a token for each publisher from `ntfy token generate`; how each variable is
     written (ntfy's comma-separated `user:hash:role`, `user:topic:permission` and `user:token`
     forms), with publishers write-only to their own topic and the phone read-only to the three.
     Where each value is kept: the helper's variables ~~and the vault~~, never the repo or a chat;
     the address, the port, the folder and the topic names also in the vault, and the hashes and
     tokens never there, only in the helper and (the tokens) the Spark's root-only header files,
     the vault recording where. *(Corrected 2026-10-07, after Task 1's review: `CLAUDE.md` keeps
     credentials in the vault by reference only, and its rule wins.)*
  4. *Deploy it — Portainer today*: a stack from the web editor (the file pasted in) or from a Git
     repository (this repo's URL, its branch, the compose path `stack/synology/ntfy/compose.yaml`;
     the branch is `main` once 2a merges, since `phase-2a` goes away), the ~~six~~ seven variables
     in the stack's environment, then deploy. *(Dan's decision, 2026-10-08: Marius Hosting's
     Synology style, keeping the login, the tailnet-only path and the pin; the controller kept
     `unless-stopped`.)* File Station makes both folders first, `/volume1/docker/ntfy` and its
     `cache` subfolder, and the Expected gains the container's health. The page's opening says, in
     one sentence for readers who know his guides, what is the same, what differs (the login, no
     internet path, the pin) and why the restart policy differs.
  5. *Deploy it — any other Compose helper*: the file beside a `.env` holding the ~~six~~ seven
     variables, then `docker compose up -d`; any helper that reads a Compose file and its variables
     works the same way.
  6. *Moving the pin, and rolling back*: the digest changes in `compose.yaml` and
     `versions.yaml` in one commit, a week after the release (`CLAUDE.md`'s seven-day rule), then
     a redeploy (Portainer's *Pull and redeploy*, or `docker compose pull && docker compose up -d`);
     a rollback redeploys the previous commit's digest; ntfy's data folder is kept through both.
  7. *The phone*: the ntfy app, the NAS as its default server, the phone's user, instant delivery,
     the three topics; Android's Do Not Disturb from 00:00 to 05:00, with the ntfy app's high and
     max channels allowed through it.
  8. *On the Spark*: `/etc/local-ai/values.env` (`NTFY_URL`, `NTFY_TOPIC_GATE`,
     `NTFY_TOPIC_NOTIFY`, `NTFY_TOPIC_BRAKE`; `0600 root:root`) and the three header files,
     `/etc/local-ai/secrets/ntfy-gate.header`, `ntfy-notify.header` and `ntfy-brake.header`, each one
     line, `Authorization: Bearer <token>`, `0600 root:root`, written without the token appearing
     on a screen or a command line.
  9. *A test publish*: as root on the Spark, one message per header file, at `high` and at `low`,
     with curl's `--config -` on stdin, as the notifier does, so neither the address nor the topic
     is on a command line.
  10. *Record it*: the vault's entry note names the values file, the three tokens and where each
      lives, never a value.
- `website/how-to/updates.md`, a row in its table: ntfy, "its container image on the Synology,
  pinned by digest", moved "by hand on upgrade day, in its Compose helper", as `ntfy.md` §6 says.

**Tests** (`spark/tests/test_ntfy_records.py`):

- `test_ntfy_compose_pins_the_versions_digest` — `services.ntfy.image` equals
  `f"{c.image}:{c.version}@{c.pin}"` for `c = load_versions("stack/versions.yaml")["ntfy"]`, and
  that is `docker.io/binwiederhier/ntfy:v2.28.0@sha256:6ef4…73da`.
- `test_ntfy_compose_holds_no_private_value` — `spark.leakcheck.scan_text` over each of the two
  files, with an empty denylist, finds nothing; neither holds `tk_` or `$2a$`; and every one of
  the six variables appears in `compose.yaml` only as `${NAME:?set NAME}`.
- `test_every_variable_is_named_in_the_example` — the set of `${…}` names in `compose.yaml`
  equals the set of names in `variables.example`, which has no value after any `=` but a
  placeholder in angle brackets.
- `test_ntfy_denies_by_default_and_reaches_no_relay` — `NTFY_AUTH_DEFAULT_ACCESS` is `deny-all`,
  and no key holds `UPSTREAM`, `FIREBASE` or `WEB_PUSH`.
- `test_docker_compose_reads_the_file` — skipped where `docker compose` is missing:
  `docker compose -f stack/synology/ntfy/compose.yaml --env-file <stand-ins> config` exits 0, the
  stand-ins written to `tmp_path` (`NTFY_BASE_URL=http://nas.example.invalid:8090`, a
  single-quoted bcrypt-shaped hash holding `$`, a `tk_` stand-in, `NTFY_DATA_DIR=/volume1/docker/ntfy`,
  `NTFY_PORT=8090`), and its output keeps the hash's `$` (as `$$`); with no values it exits
  non-zero, naming ~~`NTFY_BASE_URL`~~ one of the six, and with each one left out in turn it
  names that one. *(Corrected 2026-10-07, in Task 1: Compose names whichever missing variable it
  reaches first, which varies from run to run.)*

*(Dan's decision, 2026-10-08: Marius Hosting's Synology style, keeping the login, the tailnet-only
path and the pin; the controller kept `unless-stopped`.)* The tests follow the new file: the six
are seven, `NTFY_TZ` among them, and the stand-ins add `NTFY_TZ=Etc/UTC`, a timezone that names no
place, with port ~~8090~~ 6741; `test_ntfy_denies_by_default_and_reaches_no_relay` also refuses an
`ATTACHMENT` key and any volume at `/etc/ntfy`, and pins `restart: unless-stopped` with its reason;
`test_docker_compose_reads_the_file` also checks the folder and its `cache` subfolder and the
healthcheck as Compose resolves them; and a new test,
`test_ntfy_follows_marius_hostings_synology_layout`, pins `container_name: ntfy`, the two volumes,
the auth and cache files' paths, `TZ: "${NTFY_TZ:?set NTFY_TZ}"`, his healthcheck byte for byte
and the port as a variable.

*(Dan's decision, 2026-10-08, after the Marius Hosting style: the full `server.yml`. Every private value moved out of the Compose variables into ntfy's `server.yml` in `/volume1/docker/ntfy` on the NAS, which `ntfy.md` §3 writes on the Spark and §4 uploads, as Marius Hosting's guide keeps it; `stack/synology/ntfy/server.example.yml` shows its shape, and replaces `variables.example`.)* The Compose file has no variable and no `TZ`; it names the folder, bound to `/etc/ntfy`
(where `server.yml` and `user.db` are) with its `cache` subfolder at `/var/cache/ntfy`, and port
`6741:80`; its command is `serve --config /etc/ntfy/server.yml`, so ntfy v2.28.0 refuses to start
without the file; and its environment keeps the settings that aren't private, `NTFY_AUTH_FILE:
/etc/ntfy/user.db` and `NTFY_AUTH_DEFAULT_ACCESS: deny-all` among them, which ntfy takes over
`server.yml`. `server.yml` holds only `base-url`, `auth-users`, `auth-access` and `auth-tokens`. The
tests follow: no variable in the Compose file; `test_every_variable_is_named_in_the_example` became
`test_server_example_holds_only_the_private_settings`; a new
`test_the_runbook_writes_server_yml_in_the_examples_shape` runs §3's step 5 on stand-ins;
`test_docker_compose_reads_the_file` reads the file with an empty `--env-file`; and the runbook has
18 command blocks.

**Steps:**

- [ ] **Step 1: Confirm the digest.** **On the Spark** (an anonymous token for Docker Hub's public
  registry; nothing secret):

```bash
t=$(curl -fsS "https://auth.docker.io/token?service=registry.docker.io&scope=repository:binwiederhier/ntfy:pull" | python3 -c 'import json,sys; print(json.load(sys.stdin)["token"])')
curl -fsSI -H "Authorization: Bearer $t" -H 'Accept: application/vnd.oci.image.index.v1+json' -H 'Accept: application/vnd.docker.distribution.manifest.list.v2+json' https://registry-1.docker.io/v2/binwiederhier/ntfy/manifests/v2.28.0 | grep -i '^docker-content-digest'
```

  Expected: `docker-content-digest: sha256:6ef4b819f722fccdc036af611c4774cfdc2de821ab74fdd48bbf4c9d6f8973da`.
  Anything else: stop, and tell the controller. (ntfy v2.29.0 came out on 2026-10-07, with fixes
  but no security advisory, so v2.28.0 stays under the seven-day rule; the task's report says so,
  and `ntfy.md` §6 moves the pin later.)

- [ ] **Step 2: The failing tests**, then run them: they fail, the files and the `ntfy` component
  missing.
- [ ] **Step 3: The records**: `compose.yaml`, `variables.example`, the `versions.yaml` row; **on
  the Spark**, `uv run --frozen --project spark spark docs stack --write`.
- [ ] **Step 4:** the tests pass, `test_docker_compose_reads_the_file` among them (Docker's CLI
  reads the file without the daemon, so it runs as you); `make test lint`.
- [ ] **Step 5: The runbook**, `updates.md`'s row and `index.qmd`. Run every command block in
  `ntfy.md` before it goes in: `ntfy user hash`, `ntfy token generate` and a server with the six
  variables, against ntfy v2.28.0's own `linux_arm64` release binary (its checksum checked against
  the release's `checksums.txt`) with stand-in values and a temporary data folder; `docker compose
  config` with stand-ins, as the test does; the Spark's steps against a temporary folder standing
  in for `/etc/local-ai`; the test publish against that binary's `ntfy serve` on 127.0.0.1.
  Portainer's steps are written from Portainer's documentation, since it isn't on the Spark: say
  so in the runbook, and Task 2 checks them. Say in the task's report which ran, and how.
- [ ] **Step 6: Commit.** **On the Spark:**

```bash
git add stack/synology/ntfy/compose.yaml stack/synology/ntfy/variables.example stack/versions.yaml \
  website/reference/stack.md spark/tests/test_ntfy_records.py website/how-to/ntfy.md \
  website/how-to/updates.md website/how-to/index.qmd
git commit -m "build(stack): 🤖 ntfy v2.28.0 as a Compose file for the Synology, with its runbook" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 2 [Dan]: ntfy on the Synology, the phone, the tokens and the private values file — moved to Phase 5

*(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped, the
NAS phase now 5.)* **This task no longer runs in 2a.** ntfy needs a Synology homelab setup Dan isn't
ready for yet, so it runs in Phase 5, NAS and backups, when he sets that up, and Phase 2a finishes
without it. Its text stays here as written, for Phase 5's plan to take up, with these changes for
when it runs:

- **By then the stack is running** without ntfy (*ntfy is optional until Task 2*). Step 5's files
  reach it only at a start: once they are written, **on the Spark**, `systemctl restart
  local-ai-gate.service local-ai-brake.service`, which the polkit rule allows; the failure notifier
  reads them at each run. A high alert the gate kept while ntfy wasn't set up, under 6 hours old,
  may then arrive marked *sent late* (Task 14). Once the gate's next notification goes through,
  `spark status` shows *ntfy ok* and `make doctor`'s ntfy line passes; until then they may show
  ntfy failing since the first notification the gate couldn't send, a time it keeps across a
  restart (Task 13).
- **Step 3's Repository stack** follows `refs/heads/main`, since 2a will have merged.
- **Step 5's rate-limit check** takes in Task 38's: whether ntfy's per-visitor limit on the NAS
  would clip the gate's queue flushing after an outage.
- **The drills' notification checks** join it, from Tasks 48–50: each alert those drills name,
  word for word on the phone, at its priority, once; quiet hours; and the failure notifier's one
  alert per unit per 5 minutes.
- **Step 8's record** also makes the edges from the gate, the brake and the failure notifier to
  `ntfy` solid on the architecture page, since those publishers are built by then.

**Files (the session's record, once Dan's steps are done):**

- Modify: `CLAUDE.md` (*Where that material goes instead*: the values file, and that ntfy's
  values live in ~~its Compose helper~~ its `server.yml` on the NAS *(Dan's decision, 2026-10-08)*
  ~~and the vault~~, its address, port, folder and topic names
  also in the vault, and its hashes and tokens never there, only in the helper and (the tokens)
  the Spark's root-only header files, the vault recording where; *corrected 2026-10-07, after
  Task 1's review: `CLAUDE.md` keeps credentials in the vault by reference only*), `README.md`
  (§My environment: the values file; §Current state: ntfy on the Synology, its version, its
  helper), `changelog.md`,
  `website/architecture.qmd` (`ntfy` and `ntfy_phone` solid; the edges into `ntfy` stay dashed
  until each publisher is built), `website/how-to/ntfy.md` (only what Dan's run corrects,
  Portainer's steps above all)

**What later tasks read** (values never in the repo): `/etc/local-ai/values.env` and the three
header files, as `ntfy.md` §8 writes them. *(2026-10-14: what the running stack reads once Task 2
has run, in Phase 5; until then no task needs them.)*

- [ ] **Step 1 [Dan, on the Synology and in Tailscale's console]:** `ntfy.md` §1 and §3.
- [ ] **Step 2: The grant, reviewed in this task** (`CLAUDE.md`, *Review permissions … in the task
  that changes them*). **[Dan]** adds the grant of `ntfy.md` §2, then shows it to the session in
  the chat, never in a file. The session checks that it lets ~~exactly the Spark's tag and Dan's
  phone reach ntfy's port on the NAS~~ the Spark's tag reach ntfy's port on the NAS and nothing
  else there, that the members' access to the NAS (the phone's among it) is unchanged from before
  the NAS was tagged, that it widens nothing else, and that the NAS's own node reaches nothing
  new, and says so. The policy stays in the vault. *(Corrected 2026-10-07, after Task 1's review:
  §2's first grant keeps every member device's access to the tagged NAS, which is how the phone
  reaches ntfy's port.)*
- [ ] **Step 3 [Dan, in Portainer on the Synology]:** `ntfy.md` §4, ~~from the web editor: Task 1's
  file reaches GitHub only with the push after Task 35, and a Git-repository stack can follow it
  from then on~~ from the web editor or a Repository stack on `refs/heads/phase-2a`, switched to
  `main` once 2a merges *(corrected 2026-10-08: `phase-2a` was pushed early, so the runbook could
  be read on another machine)*. Expected: the stack runs, and ntfy's web page answers on the NAS's address
  from the phone, ~~asking for a login~~ loading (`200`), and only a topic there asks for a login.
  *(Corrected 2026-10-07, after Task 1's review: the Compose file sets no `NTFY_ENABLE_LOGIN` or
  `NTFY_REQUIRE_LOGIN`, so the page itself loads; `deny-all` refuses a topic without one.)*
  *(Dan's decision, 2026-10-08: Marius Hosting's Synology style, keeping the login, the
  tailnet-only path and the pin; the controller kept `unless-stopped`.)* File Station makes both
  folders first, `/volume1/docker/ntfy` (or the folder Dan picks) and its `cache` subfolder, and
  the stack gets seven variables, `NTFY_TZ` among them. *(Dan's decision, 2026-10-08, later the
  same day: no variables and no `TZ`; `server.yml`, which `ntfy.md` §3 writes, is uploaded to the
  folder before the stack deploys, §4's step 2, and the log's times are UTC.)* Expected also: the container's health reads
  `healthy` within about two minutes, which Task 1 checked only outside Docker, with the image's
  own files; `user.db` is in the folder and `cache.db` in its `cache` subfolder; and the log's
  times are local if `TZ` took effect, as on an amd64 NAS, or UTC on an arm64 one, whose image has
  no timezone data. The session records which, and corrects `ntfy.md` if the health or the folders
  differ.
- [ ] **Step 4 [Dan, on the phone]:** `ntfy.md` §7.
- [ ] **Step 5 [Dan, on the Spark]:** `ntfy.md` §8 and §9. Expected: each test message arrives;
  `high` sounds and `low` arrives silently; with Do Not Disturb switched on by hand, only `high`
  breaks through. *(Added 2026-10-08, the controller's ruling, at Task 14's re-review:)* and the session checks ntfy's per-visitor request
  limit as the NAS's ntfy has it: ntfy's docs (docs.ntfy.sh/config, read 2026-10-08, the latest, not
  pinned to v2.28.0) give `visitor-request-limit-burst` 60 and `visitor-request-limit-replenish` 5 s
  by default. The gate's queue holds up to 100, so its flush after an outage could draw 429s past
  the burst (Task 38 checks it).
- [ ] **Step 6 [Dan]:** `ntfy.md` §10, in the vault.
- [ ] **Step 7: The record.** The session writes the files above: what was set up, where, the
  version, the helper; never an address, a topic or a token.
- [ ] **Step 8: Commit.** **On the Spark:**

```bash
git add CLAUDE.md README.md changelog.md website/architecture.qmd website/how-to/ntfy.md
git commit -m "docs(machine): 🤖 record ntfy on the Synology, the phone, and the private values file" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 3 [Spark]: the lock — uvicorn and Starlette, and version assumptions tied to versions.yaml

**Files:**

- Create: `spark/tests/test_tested_against.py`
- Modify: `spark/pyproject.toml`, `spark/uv.lock`, `spark/src/spark/versions.py`,
  `spark/src/spark/llamaswap.py`, `spark/src/spark/render.py`, `website/how-to/updates.md`

**Interfaces:**

- `pyproject.toml`'s `dependencies` gain `"uvicorn==0.54.0"` (exact, no extras),
  `"starlette>=1.3.1,<2"` (1.3.1 fixed the last of the advisories against 1.x) and
  `"httpx>=0.28,<1"` (explicit; it is already locked through
  huggingface_hub); the `dev` group gains `"anyio>=4"` for its pytest plugin.
- `TESTED_AGAINST: dict[str, str]` — a module-level constant in each module whose code relies on a
  component's version. A key is a `versions.yaml` component name, or `pypi:<distribution>`. This
  task adds `llamaswap.TESTED_AGAINST = {"llama-swap": "v257"}` and `render.TESTED_AGAINST =
  {"llama-swap": "v257", "llama.cpp": "b11146", "whisper.cpp": "v1.9.4"}`; later tasks add
  `protocols`, `llamaswap_async`, `gate.main`, `front.main` and `tests/fake_llamaswap.py`.
- `versions.tested_against_problems(modules: Iterable[ModuleType], components: dict[str,
  Component], installed: Callable[[str], str] = importlib.metadata.version) -> list[str]` — one
  line per entry that disagrees: `"<module>: TESTED_AGAINST <key> <value>, but <where> has
  <actual>"`; a key that is neither a component nor `pypi:` is a problem too.

**Tests** (`spark/tests/test_tested_against.py`):

- `test_every_tested_against_matches_versions_yaml_or_the_lock` — every module under `spark`
  (found with `pkgutil.walk_packages`) and `tests/fake_llamaswap.py` once it exists, given to
  `tested_against_problems` with `stack/versions.yaml`'s components: the result is `[]`.
- `test_a_wrong_assumption_is_named` — a stand-in module with `TESTED_AGAINST = {"llama-swap":
  "v999"}` gives one problem, naming the module, `llama-swap`, `v999` and `v257`; one with
  `{"pypi:uvicorn": "0.1.0"}` gives one naming `0.1.0` and the installed version; one with
  `{"nonesuch": "1"}` gives one naming `nonesuch`.
- `test_uvicorn_is_pinned_exactly` — `pyproject.toml`'s dependencies hold exactly one entry for
  uvicorn, and it is `uvicorn==0.54.0`.
- `test_the_lock_adds_only_uvicorn_and_starlette` — the lock's package names are exactly
  `anyio certifi click colorama filelock fsspec h11 hf-xet httpcore httpx huggingface-hub idna
  iniconfig packaging pluggy pygments pytest pyyaml spark tqdm typing-extensions` plus `starlette`
  and `uvicorn`.
- `test_the_cli_status_and_launch_import_neither_uvicorn_nor_httpx` — a subprocess that runs the
  real path, `from spark import cli; p = cli.build_parser()`, then `p.parse_args(["launch", "m",
  "--", "/bin/x"])` and `p.parse_args(["status", "--json"])`, leaves no module named `uvicorn`,
  `starlette` or `httpx` (or under them) in `sys.modules`. `build_parser()` imports every
  command's module, so every command registers with its heavy imports inside its handler: Tasks
  19, 21 and 30 say so for `gate`, `front` and the commands, and this test holds them to it.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (`tested_against_problems` and the
  constants missing; uvicorn not in `pyproject.toml`).
- [ ] **Step 2:** the dependencies; **on the Spark**, `uv lock --project spark`. Expected: the lock
  gains uvicorn 0.54.0 (uploaded 2026-09-25) and a starlette 1.x at least seven days old (1.7.0,
  uploaded 2026-09-23, on 2026-10-07; a newer 1.x by the day Task 3 runs is as good), and nothing
  else new. Read both packages' security advisories
  and the changelogs of the locked versions, and say what they found in the task's report.
- [ ] **Step 3:** `tested_against_problems` and the two constants; the tests pass; `make test lint`.
- [ ] **Step 4: Docs.** `updates.md`: uvicorn is pinned exactly, since `protocols.py` subclasses
  its internals; a bump changes the pin and `protocols.TESTED_AGAINST` together, and runs
  `test_protocols.py` before anything else.
- [ ] **Step 5: Commit.** **On the Spark:**

```bash
git add spark/pyproject.toml spark/uv.lock spark/src/spark/versions.py spark/src/spark/llamaswap.py \
  spark/src/spark/render.py spark/tests/test_tested_against.py website/how-to/updates.md
git commit -m "build(spark): 🤖 add uvicorn and Starlette, and tie version assumptions to versions.yaml" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 4 [Spark]: the registry for 2a, and the private key list

**Files:**

- Create: `stack/keys.example.yaml`, `spark/tests/fixtures/keys.yaml`
- Modify: `spark/src/spark/registry.py`, `spark/src/spark/paths.py` (`KEYS`), `stack/models.yaml`,
  `spark/tests/fixtures/models.yaml`, `spark/tests/test_registry.py`,
  `spark/tests/test_stack_registry.py`

**Interfaces:**

- `Model` gains `label: str` — the plain-words name messages use (*the coder*, *Gemma*, *the
  embeddings*, *whisper*); required and non-empty. `used_by: str | None` — what make-room's list
  says uses a resident (Gemma: `the web UI and photos use it`); optional. `needs_room: bool =
  False` — a model that loads only after make-room frees room for it, which Task 5's check reads
  (Dan's decision, 2026-10-07, after the forward-and-back council); only an on-demand model may
  set it.
- `Budget(allocatable_gib, reserve_gib, idle_available_gib: float, allocatable_measured: bool)` —
  `idle_available_gib` required; `allocatable_measured` defaults to false.
- `KeyGroup(name: str, wait_s: int, queue: int, uses_hold: bool, reloads_marked: bool, words:
  "dan" | "agent", names_processes: bool, max_waiting: int, max_open: int)` — the five things the
  design's one `dan` flag decided, apart (Dan's decision, 2026-10-07): `queue`, lower goes first;
  `uses_hold`, may load into make-room's hold; `reloads_marked`, may load the model the brake
  marked; `words`, whose wording its refusals use; `names_processes`, whether its refusals and
  status name Dan's processes.
- `ClientKey(name: str, group: str, label: str, account: str | None)` — `label` as messages name
  the asker (*pi on the Mac*, *the web UI*, *agent*); `account`, the Unix user whose own refusals
  this key's are, for Task 19's status filter (`agent`'s key: `agent`; None for a key no account
  owns).
- `load_keys(path: Path, groups: dict[str, KeyGroup]) -> dict[str, ClientKey]` — the private key
  list at `paths.KEYS` (`/etc/local-ai/keys.yaml`, or `SPARK_KEYS`), `keys: {<name>: {group, label,
  account}}`; a `RegistryError` naming what's wrong for an unknown group, an empty label, a name
  not `[a-z0-9-]+`, or an unknown field. The real list is never in the repo: Task 36 writes it on
  the box, and `stack/keys.example.yaml` shows its shape with placeholder names, saying where the
  real one lives.
- `GateSettings(idle_unload_min: int, owed_reads_rss: dict[str, bool])` — `owed_reads_rss` per
  engine kind (`llama.cpp`, `whisper.cpp`), since the soak may show `RssAnon` following one engine's
  growth and not another's.
- `NOTIFICATION_TYPES: tuple[str, ...]` — in this order: `brake_fired`, `brake_needs_release`,
  `gate_down`, `front_down`, `llama_swap_down`, `brake_down`, `back_up`, `refused`,
  `footprint_suspect`, `load_failed`, `brake_released`, `room_hold_ended`, `resident_waiting`,
  `apply_restarted`, `load_started`, `loaded`, `unloaded`, `waiting`, `pin_ended`,
  `memory_warning`. `PRIORITIES = ("high", "default", "low", "off")`.
- `Registry` gains `key_groups: dict[str, KeyGroup]`, `notifications: dict[str, str]`, `gate:
  GateSettings`; `SECTIONS` gains `key_groups`, `notifications` and `gate`, each required. A `keys`
  section in the registry is refused, naming `/etc/local-ai/keys.yaml`.
- Checks, each a `RegistryError` naming what's wrong: `queue` a whole number from 0; `words` `dan`
  or `agent`; `wait_s` a positive whole number; `max_waiting` from 1 to 9 (below llama-swap's 10
  per model); `max_open ≥ max_waiting`; every type in `NOTIFICATION_TYPES` listed once, with a
  priority in `PRIORITIES`, and no other key; `idle_available_gib > reserve_gib`;
  `idle_unload_min` positive; `owed_reads_rss` naming exactly the registry's engine kinds;
  `needs_room` only on an on-demand model.
- `stack/models.yaml` gains: `budget.idle_available_gib: 117`, `budget.allocatable_measured: false`;
  `key_groups: {dan: {wait_s: 30, queue: 0, uses_hold: true, reloads_marked: true, words: dan,
  names_processes: true, max_waiting: 8, max_open: 32}, agent: {wait_s: 600, queue: 1, uses_hold:
  false, reloads_marked: false, words: agent, names_processes: false, max_waiting: 4, max_open:
  32}}`; `notifications:` the twenty types at the Global Constraints' priorities; `gate:
  {idle_unload_min: 60, owed_reads_rss: {llama.cpp: false, whisper.cpp: false}}`; each model's
  `label` (`Gemma`, `the embeddings`, `whisper`, `the coder`), and Gemma's `used_by: the web UI and
  photos use it`. The file's head comment says what each new section is for, and that the keys
  live in `/etc/local-ai/keys.yaml`.
- `stack/keys.example.yaml`: `example-mac` (group `dan`, label `pi on the Mac`), `example-web-ui`
  (`dan`, `the web UI`) and `example-agent` (`agent`, `agent`, account `agent`), and a head comment:
  the real list's path and owner (`root:spark-admin 0640`), that its names must be the digests
  file's, and that it never goes in the repo.
- The fixtures: `models.yaml` gains the same sections, with labels `the vision model`, `the
  embeddings`, `whisper` and `the coder` for `vision-chat`, `embed`, `stt` and `coder`;
  `fixtures/keys.yaml` holds `dan-mac`, `open-webui` and `agent` as the example does.

**Tests:**

`spark/tests/test_registry.py`:

- `test_the_fixture_loads_its_2a_sections` — `key_groups["agent"] == KeyGroup("agent", 600, 1,
  False, False, "agent", False, 4, 32)`; `gate == GateSettings(60, {"llama.cpp": False,
  "whisper.cpp": False})`; `budget.idle_available_gib == 117`; `notifications["brake_fired"] ==
  "high"`; `models["coder"].label == "the coder"`; `models["coder"].needs_room is False`.
- `test_the_key_list_loads_from_its_own_file` — `load_keys(fixtures/keys.yaml, …)["dan-mac"] ==
  ClientKey("dan-mac", "dan", "pi on the Mac", None)`; `["agent"].account == "agent"`.
- `test_a_key_must_name_a_group_that_exists` — `agent`'s group `robots`: refused, naming `agent`
  and `robots`.
- `test_the_registry_holds_no_key_list` — a `keys:` section in the registry: refused, naming
  `/etc/local-ai/keys.yaml`.
- `test_every_model_needs_a_plain_words_label` — the coder without `label`, and with `label: ""`:
  each refused, naming `coder` and `label`.
- `test_a_groups_words_are_dan_or_agent` — `words: guest`: refused, naming the two.
- `test_a_groups_queue_is_a_whole_number` — `queue: -1` and `queue: "0"`: refused.
- `test_waiting_caps_stay_below_llama_swaps_ten` — `agent`'s `max_waiting` 10 and 0: refused, the
  message naming `max_waiting` and 10; 9 loads.
- `test_open_connections_cover_the_waiting_ones` — `max_open: 3` with `max_waiting: 4`: refused.
- `test_a_wait_must_be_positive` — `wait_s: 0`, and `wait_s: "30"`: refused.
- `test_the_notification_list_names_every_type_once` — `waiting` removed: refused, naming
  `waiting`; `coffee: low` added: refused, naming `coffee`; `refused: loud`: refused, naming `loud`
  and the four priorities.
- `test_notification_types_are_the_twenty_in_the_plans_order` — `NOTIFICATION_TYPES` is the tuple
  above.
- `test_idle_available_must_exceed_the_reserve` — `idle_available_gib: 24` with `reserve_gib: 24`:
  refused.
- `test_used_by_is_optional_text` — absent → None; `used_by: 3` → refused, naming `used_by`.
- `test_needs_room_is_for_on_demand_models_only` — `needs_room: true` on the vision model, a
  resident: refused; on the coder: loads.
- `test_owed_reads_rss_names_each_engine_kind` — `whisper.cpp` missing, or a kind no model uses:
  refused, naming it.
- `test_a_new_section_may_not_be_missing` — each of `key_groups`, `notifications`, `gate` removed
  in turn: refused, naming it.

`spark/tests/test_stack_registry.py`:

- `test_the_stack_registrys_waits_are_30s_for_dan_and_10_minutes_for_agent` — `dan.wait_s == 30`,
  `agent.wait_s == 600`.
- `test_the_stack_registrys_groups_give_2as_behaviour` — `dan`: `queue` 0, `uses_hold`,
  `reloads_marked`, `words` `dan`, `names_processes`; `agent`: `queue` 1, none of the three, `words`
  `agent`.
- `test_the_stack_registrys_caps_are_the_rulings` — `dan`: 8 and 32; `agent`: 4 and 32.
- `test_on_demand_models_idle_unload_after_60_minutes` — `gate.idle_unload_min == 60`.
- `test_owed_reads_rss_stays_off_until_the_soak` — every engine kind `False`. (Task 45 changes this
  test, with the soak's evidence.)
- `test_every_notification_is_on_at_the_plans_priority` — `notifications` equals the twenty types
  at the Global Constraints' priorities; none is `off`.
- `test_the_stack_registrys_labels_are_the_plans_words` — `Gemma`, `the embeddings`, `whisper`,
  `the coder`, by model.
- `test_the_budget_records_idle_memavailable` — `idle_available_gib == 117`,
  `allocatable_measured is False`.
- `test_the_example_key_list_loads_and_names_no_real_key` — `stack/keys.example.yaml` loads
  against the stack's groups, and its names all start `example-`.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (no `label`, no new sections, no
  `load_keys`).
- [ ] **Step 2:** `registry.py`, `paths.KEYS`, the fixtures, `stack/models.yaml` and
  `stack/keys.example.yaml`; the tests pass; `make test lint`, including
  `test_the_real_registry_renders`. From here the clone's registry is one the deployed app can't
  read: deploy nothing (*Deploys during 2a*).
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/registry.py spark/src/spark/paths.py stack/models.yaml stack/keys.example.yaml \
  spark/tests/fixtures/models.yaml spark/tests/fixtures/keys.yaml spark/tests/test_registry.py \
  spark/tests/test_stack_registry.py
git commit -m "feat(spark): 🤖 the registry gains labels, key groups, notifications and the gate's settings; the key list goes private" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 5 [Spark]: the budget — rule 9's formulas, and render's corrected check

**Files:**

- Create: `spark/src/spark/budget.py`, `spark/tests/test_budget.py`
- Modify: `spark/src/spark/render.py` (`check_budget` uses `budget.check_set`; `run` prints the
  warnings), `spark/tests/test_render.py`, `CLAUDE.md` (the reserve gotcha's dated note)

**Interfaces** (exact `Decimal` arithmetic throughout, from `Decimal(repr(x))`, as
`admission._gib` does; each public function sets its own precision, 400 digits, on a copy of
its caller's decimal context, whatever the caller's precision, *added 2026-10-07, at Task 5's
review; worded at its re-review*):

- `Loaded(name: str, footprint_gib: float, held_now_gib: float)` — `held_now` is what the model's
  load took (the fall in `MemAvailable` across it), plus its engine's `RssAnon` growth since, when
  the registry's `gate.owed_reads_rss` is on.
- `owed_gib(loaded: Iterable[Loaded]) -> Decimal` — Σ max(0, footprint − held_now).
- `free_for_a_load(*, available, reserve, owed, ceiling, committed, starting, held) -> Decimal` —
  `min(available − reserve − owed, ceiling − committed) − starting − held`.
- `hold_after_dans_load(*, free_outside_hold, hold, footprint) -> Decimal` — ~~`max(0, hold −
  max(0, footprint − free_outside_hold))`~~ `max(0, hold − max(0, footprint − max(0,
  free_outside_hold)))`: the hold shrinks only by the part of the load the room outside it
  couldn't cover (rule 4), and that room, below 0 once Dan's job has taken it, counts as none, so
  the hold keeps counting what his job allocated *(corrected 2026-10-07, at Task 5's review: the
  first formula shrank a 70 GiB hold to 7 for a 5 GiB load with −58 outside it, the controller's
  ruling)*.
- `ALL` — a sentinel for make-room's `--all`.
- `Candidate(model: str, label: str, gib: float, resident: bool, pinned: bool, session: str |
  None, inflight: int, oldest_s: float | None, idle_min: float | None)`.
- `RoomPlan(candidates: list[Candidate], unload: list[str], free_after_gib: Decimal, enough: bool,
  most_gib: Decimal)`; `make_room_plan(target: Decimal | ALL, free_now_gib, candidates) ->
  RoomPlan` — candidates sorted largest first (ties by name); `unload` is the shortest prefix of
  that order after which `free_now + Σ gib ≥ target` (every candidate for `ALL`); when even all of
  them fall short, `enough` is false and `unload` is all of them; `most_gib` is `free_now + Σ` of
  every candidate.
- `StaticCheck(errors: list[str], warnings: list[str])`; `check_set(registry) -> StaticCheck` —
  errors: ~~residents + reserve > `idle_available_gib`~~ residents >
  `free_for_a_load(available=idle_available, reserve=reserve, owed=0, ceiling=allocatable,
  committed=0, starting=0, held=0)`, that is `min(idle_available − reserve, allocatable)`, 93 for
  the 2a set, since the residents load together at boot and have to fit under both, worded with
  no negative number *(corrected 2026-10-07, at Task 5's review: the first check had no ceiling
  term, the controller's ruling)*; an on-demand model without `needs_room` whose footprint
  exceeds `free_for_a_load(available=idle_available − residents, reserve=reserve, owed=0,
  ceiling=allocatable, committed=residents, starting=0, held=0)` — the gate's formula at idle with
  the residents loaded, `min(117 − 43 − 24, 102 − 43)`, 50 for the 2a set; a `needs_room` model
  whose footprint exceeds `min(idle_available − reserve, allocatable)` (the residents' call, with
  nothing loaded, *since Task 5's review*), 93 for the 2a set, since it loads only after
  make-room has freed room, residents included. Warnings: Σ footprints >
  `allocatable_gib` (Dan's decision, 2026-10-07, after the forward-and-back council: the gate
  admits each load against live memory, so the whole registry needn't fit at once, and later
  phases' registries won't); `idle_available − Σ footprints < brake.warn_gib`, which says by how
  much Σ passes idle when it does, never a negative number (*added 2026-10-07, at Task 5's
  review*). Each line names its numbers to one decimal, the need rounded up and the room down;
  a room that rounds down to 0 (below 0.1 GiB) reads *nothing is free for a load* (*added
  2026-10-07, at Task 5's review; at its re-review the controller ruled that a room under 0.1
  reads as nothing, not "0.0 GiB is free"*).
- `render.check_budget(registry) -> list[str]` raises `RenderError` on the first error and returns
  the warnings; `spark render` prints each as `render: warning — <text>` and still exits 0.

**Tests** (`spark/tests/test_budget.py`, unless named):

- `test_free_for_a_load_is_18_at_the_refusal_examples_moment` — available 48, reserve 24, owed 6,
  ceiling 102, committed 43, starting 0, held 0 → `Decimal("18")`.
- `test_owed_counts_rss_growth_once` — Gemma 32 holding 27, the embeddings 8 holding 7, whisper 3
  holding 3 → owed 6; Gemma then holding 31 → owed 2.
- `test_owed_is_never_negative` — footprint 8 holding 9 → 0.
- `test_the_ceiling_term_binds_only_below_idle_less_the_reserve` — available 117, reserve 24,
  owed 0, committed 0, starting 0, held 0: ceiling 102 → 93; ceiling 90 → 90.
- `test_starting_and_held_are_subtracted` — available 117, reserve 24, owed 0, ceiling 102,
  committed 43, starting 41, held 10 → 8.
- `test_dans_load_draws_the_room_outside_the_hold_first` — `free_outside_hold` 9, hold 41:
  footprint 41 → 9; footprint 5 → 41; footprint 50 → 0.
- `test_dans_load_takes_from_the_hold_only_what_the_room_outside_it_cant_cover` — −58, 70, 5 → 65
  (*added 2026-10-07, at Task 5's review*).
- `test_make_room_40_unloads_the_coder_and_leaves_50` — candidates the coder 41 (on demand),
  Gemma 32, the embeddings 8, whisper 3 (resident); free now 9; target 40 → `unload ==
  ["coder"]`, `free_after_gib == 50`, `enough`.
- `test_make_room_70_unloads_the_coder_and_gemma` — the same, target 70 → `["coder", "gemma"]`,
  82.
- `test_make_room_asked_for_70_with_the_python_job_reports_61` — Gemma 32, the embeddings 8,
  whisper 3; free now 18; target 70 → all three, `enough` false, `most_gib == 61`.
- `test_make_room_all_unloads_everything` — target `ALL` → every candidate, `enough`.
- `test_the_2a_set_passes_with_no_warning` — residents 32, 8, 3, the coder 41; ceiling 102,
  reserve 24, idle 117, warn 28 → no error, no warning.
- `test_a_set_over_the_ceiling_is_a_warning` — the same plus a 20 GiB on-demand model → no error,
  and a warning holding `104.0` and `102.0`.
- `test_residents_and_the_reserve_must_fit_idle_memavailable` — residents 32, 8, 3 and a 60 GiB
  resident, reserve 24, idle 117 → an error holding ~~`127.0` and `117.0`~~ `103.0` and `93.0`
  *(corrected 2026-10-07, at Task 5's review)*.
- `test_the_residents_must_fit_under_the_ceiling_too` — residents 43, ceiling 40, with no on-demand
  model, a `needs_room` one or a plain one → the first error is the residents', holding `43.0` and
  `40.0`, and no line holds a negative number (*added 2026-10-07, at Task 5's review*).
- `test_an_on_demand_model_that_cant_load_beside_the_residents_is_refused` — residents 43 in all,
  an on-demand model of 57 (Σ 100) → an error naming that model, `57.0` and `50.0`.
- `test_a_model_that_needs_room_is_checked_against_the_box_less_the_reserve` — the same model with
  `needs_room: true` → no error; at 95 → an error naming it, `95.0` and `93.0`.
- `test_a_model_that_needs_room_fits_under_the_ceiling_too` — ceiling 85, a `needs_room` model of
  90 → an error naming it, `90.0` and `85.0` (*added 2026-10-07, at Task 5's review*).
- `test_render_warns_when_everything_loaded_sits_under_the_warn_line` — residents 43, the coder 41
  and a 10 GiB on-demand model → no error; one warning holding `23.0` and ~~`28`~~ `28.0`.
- `test_a_set_past_idle_memory_says_by_how_much_never_a_negative` — residents 43, the coder 41 and
  a 45 GiB on-demand model (Σ 129) → no error; a warning holding `12.0` and `117.0`, and none a
  negative number (*added 2026-10-07, at Task 5's review*).
- `test_render_and_the_gate_share_one_formula` — `free_for_a_load` replaced with a spy:
  `check_set` calls it ~~once per on-demand model without `needs_room`, with available = idle less
  the residents' sum,
  owed 0, committed = the residents' sum, starting 0, held 0~~ once for the residents and once per
  on-demand model, in the registry's order: with nothing loaded (available = idle, committed 0) for
  the residents and a `needs_room` model, beside the residents (available = idle less their sum,
  committed = their sum) for any other, owed, starting and held 0 throughout; each check's room is
  the spy's answer *(corrected 2026-10-07, at Task 5's review: all three checks share the
  formula)*.
- `test_the_numbers_add_up_exactly` — available 52.3, reserve 24, owed 0, ceiling 102, committed
  0, starting 0, held 0 → exactly `28.3`.
- `test_each_formula_is_exact_on_its_own` — under the caller's default 28 digits, 1e30 less 0.1
  stays exact in `free_for_a_load`, `owed_gib` and `hold_after_dans_load`, and 1e30 plus 0.1 in
  `make_room_plan`, which adds (*added 2026-10-07, at Task 5's review; "plus" for
  `make_room_plan` at its re-review*).
- `test_residents_exactly_at_the_room_pass` — Gemma 32, the embeddings 8.1 and whisper 3.2, 43.3
  in all, against a ceiling of 43.3, and against an idle of 67.3 less the 24 reserve → no error;
  binary floats would sum them to 43.300000000000004 (*added 2026-10-07, at Task 5's re-review*).
- `test_a_room_under_a_tenth_reads_nothing_is_free` — residents 43, idle 67.05, a 1 GiB
  on-demand model → its error reads *nothing is free for a load*, not "0.0 GiB" (*added
  2026-10-07, at Task 5's re-review*).
- In `test_render.py`: Phase 1's budget tests rewritten to the new checks;
  `test_spark_render_prints_its_warnings` — a registry that warns: `spark render` prints
  `render: warning — …` and returns 0.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (`spark.budget` missing; the old check
  refuses the 2a set).
- [ ] **Step 2:** `budget.py` and render's check; the tests pass; `make test lint`.
- [ ] **Step 3: Docs.** `CLAUDE.md`'s reserve gotcha: its dated note says the design is approved
  and render's corrected check is built (this task's date), the gate's half still to come.
- [ ] **Step 4: Commit.** **On the Spark:**

```bash
git add spark/src/spark/budget.py spark/tests/test_budget.py spark/src/spark/render.py spark/tests/test_render.py CLAUDE.md
git commit -m "feat(spark): 🤖 rule 9: render checks each model against the residents at idle, and warns on the set" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 6 [Spark]: the words, 1 — every refusal, its status and its headers

**Files:**

- Create: `spark/src/spark/messages.py`, `spark/tests/test_messages.py`
- Modify: `spark/src/spark/render.py`, `spark/tests/test_render.py` (*added 2026-10-07, at Task 6's
  fix round 1, the controller's rulings: render refuses registry text that pi's retry list matches*)

**Interfaces:**

- `messages.py` imports nothing of `spark` at module level but `spark.registry`, and names
  `budget.Candidate` only under `TYPE_CHECKING`, so the front, which imports it (Task 21's
  `FRONT_MODULES`), never pulls in the budget and never restarts for a change there.
- `CODES_409 = ("no_fit", "loading", "held_by_brake", "footprint_suspect", "load_failed",
  "not_downloaded", "restarting", "llama_swap_down", "draining")` — every refusal the gate or the
  front gives after a wait, or that no retry soon changes (Dan's decision, 2026-10-07, after the
  forward-and-back council, added the last three); `CODES_503 = ("gate_down",)` — the front's
  answer at once while the gate is down; `FRONT_CODES = {"model_not_found": 404,
  "too_many_requests": 429, "route_not_served": 404, "concurrency_limit": 429}`; `RETRY_AFTER_S =
  {"no_fit": 30, "held_by_brake": 300, "gate_down": 30, "restarting": 60, "draining": 60,
  "llama_swap_down": 30, "too_many_requests": 10}`; ~~`UNKNOWN_KEY = "That API key isn't one the
  Spark knows. Check SPARK_API_KEY on this machine."`~~ `UNKNOWN_KEY = "That API key isn't one the
  Spark knows. Check the API key this client sends."` *(2026-11-09, Task 44k; the usage meter's Task
  44h changed the words on 2026-10-23)*
- `Refusal(code: str, status: int, message: str, retry_after_s: int | None)`:
  - `body() -> dict` — `{"error": {"message": message, "code": code}}`, plus `"retry_after_s": n`
    at the top level when there is one. No other key in `error`, and never `detail` (*Before
    Task 1*: pi shows every key, and Open WebUI shows `detail` in place of `message`).
  - `headers() -> list[tuple[bytes, bytes]]` — `content-type: application/json`; for a 409 or a
    503, `x-should-retry: false`, and `retry-after: <n>` when there is one; for a 429,
    `retry-after: <n>` when there is one; for a 404, neither.
- `PI_RETRY_PATTERNS: tuple[str, ...]` — in `messages.py`, since `load_failed`'s text uses it, and
  the tests read it from there: pi-ai 0.85.1's `RETRYABLE_PROVIDER_ERROR_PATTERN` list
  (`dist/utils/retry.js`, joined with `|`, matched case-insensitively), one pattern per line, word
  for word, then 0.87.1's two additions (the last two lines):

```text
overloaded
rate.?limit
too many requests
429
500
502
503
504
524
service.?unavailable
server.?error
internal.?error
provider.?returned.?error
exceeded request buffer limit while retrying upstream
network.?error
connection.?error
connection.?refused
connection.?lost
other side closed
fetch failed
getaddrinfo
ENOTFOUND
EAI_AGAIN
upstream.?connect
reset before headers
socket hang up
socket connection was closed
timed? out
timeout
terminated
websocket.?closed
websocket.?error
ended without
stream ended before message_stop
stream ended before a terminal response event
http2 request did not get a response
retry delay
you can retry your request
try your request again
please retry your request
ResourceExhausted
currently experiencing high demand
520
```

- `load_failed`'s refusal quotes `engine_said` only when it matches none of `PI_RETRY_PATTERNS`;
  otherwise it reads *The coder started loading but failed: the engine stopped. On the Spark, `spark
  logs coder` shows the engine's last lines.* (*corrected 2026-10-07, at Task 6's fix round 2, the
  controller's ruling: it named `spark status`, which shows no engine lines; Task 30's `spark logs
  <model>` does, so `load_failed` needs `model_command`*), so an engine's `timeout` or `terminated`
  never makes pi repeat a full load. Its notification (Task 7), which pi never sees, quotes the line
  either way. *(Added 2026-10-07, at Task 6, the controller's ruling: the same guard covers every
  text from outside the registry and the key list. A holder's process name, from `/proc`, that pi's
  list matches is named only as *a process of Dan's, <n> GiB* or *a process, <n> GiB*. An asked name
  that it matches reads *There's no model by that name here.* Each is put on one line first.
  Registry labels are Dan's own text.)*
- `Holder(name: str, gib: float, dans: bool)` — a memory holder as messages name it, defined
  here; Task 8's `procs.top_holders` builds them.
- `Moment` — what a message needs, every field with a default, since the front builds its own
  refusals (`draining`, `model_not_found`, `restarting`, `concurrency_limit`, `gate_down`) with
  none of the memory numbers: `needed_gib`, `available_gib`, `reserve_gib`, `owed_gib`, `held_gib`,
  `hold_counted: bool`, `holders: list[Holder]`, `wait_s`, `model_label`, `model_command` (the name
  `spark load` takes: the model's first role, else its name), `key_label`, `words: "dan" |
  "agent"` and `names_processes: bool` (the asking key's group's, Task 4), and per code:
  `loading_label`, `brake_at: datetime`, `brake_available_gib`, `release_waits_for_dan: bool`,
  `engine_said: str | None`, `deadline_s`, `download_gib`, `inflight`, `drain_for: "make-room" |
  "unload" | "idle"`, `asked_name`, `models: list[tuple[label, name]]`. *(Added 2026-10-07, at
  Task 6, the controller's rulings:*
  - *`free_gib: float | None`, `no_fit`'s figure for free for a load. It is the gate's own,
    what `budget.free_for_a_load` returned for the request, so its ceiling term counts. The words
    never work it out, and `no_fit` without it is a `ValueError`. `available_gib`, `reserve_gib`,
    `owed_gib` and `held_gib` only make up the breakdown in the parenthesis.*
  - *`warn_gib` (28) and `release_after_s` (300), `held_by_brake`'s warn line and release time:
    the registry's `brake.warn_gib` and `RELEASE_AFTER_S`, so the words stay true when either
    changes.*
  - *`words` also picks `model_not_found`'s next step, so the front passes it there too.)*

  *(Added 2026-10-07, at Task 6's fix round 1, the controller's rulings:*
  - *`ceiling_gib: float | None` and `committed_gib`, which the gate fills only when `ceiling −
    committed` was the smaller term of rule 9's `min()`, and `starting_gib`, a model still
    starting. The breakdown is then the term that gave `free_gib`, so it adds up: *(the 102 GiB
    the GPU can allocate, less the 92 GiB the loaded models may grow to)*, and *… and the 27 GiB
    the model still starting may take*. The words still compute nothing.*
  - *Each code's words refuse a `Moment` that lacks a field they use, a `ValueError` naming the
    code and the field (*`no_fit`'s words need free_gib*). So `needed_gib`, `available_gib`,
    `reserve_gib`, `wait_s`, `words`, `drain_for` and `asked_name` default to None. `asked_name`
    may be empty, since a client can send that, and then reads *There's no model by that name
    here.* The front's own refusals need only what the front fills: `words` for `draining`,
    `model_not_found` and `gate_down`, and `key_label` for `agent`'s `draining` for make-room.*
  - *`duration(seconds)` and `pi_retry_match(text)` are public, for render's check.)*
- `refusal(code: str, m: Moment) -> Refusal` — one sentence a person reads, then the numbers, then
  one next step. The rules every message keeps:
  - a model by its label, and its label's first letter capitalised at the start of a sentence when
    it starts with "the " (*The coder*, *Gemma*, *whisper*); a key by its label as is (*pi on the
    Mac*, *agent*, *The web UI* at a sentence's start);
  - *available* only for `MemAvailable`, *free for a load* only for the admission figure, never
    "free" alone;
  - *free for a load* ~~at 0 or below~~ that rounds down to 0 as shown (below 1 GiB in whole GiB,
    below 0.1 GiB at one decimal) reads *nothing is free for a load*, never a negative number or
    a zero (*corrected 2026-10-07, at Task 5's re-review, after the controller's ruling on
    render's words*);
    with a make-room hold counted, *nothing is free for a load while make-room holds <n> GiB for
    Dan*, and the parenthesis then lists the available memory and what else is taken from it (the
    docs reviewer's I-4: once Dan's job runs in his hold, `agent`'s figure is 36 − 24 − 70); the
    figure is `free_gib`, the gate's own, rounded down (*added 2026-10-07, at Task 6*);
  - sizes in whole GiB (a need rounded up; *available* and *free for a load* rounded down; the
    rest to the nearest), but a reading near a line (the brake's, the warn line's) to one decimal
    (*19.6 GiB*);
  - a time as the local 24-hour `HH:MM` of an aware `datetime`;
  - a wait as `<n> s` under a minute~~, else `<n> minutes` (`1 minute`)~~ (*corrected 2026-10-07, at
    Task 6's fix round 1, the controller's ruling: every duration, a deadline included, from a
    minute on, in minutes and seconds, `1 minute 30 s`, `3 minutes`, and from an hour, hours too, so
    none prints as a bare 5xx*);
  - *no_fit*'s parenthesis lists the reserve, then the growth owed when it isn't 0, then the hold
    when it is counted, joined "A and B" or "A, B and C". Where the ceiling binds, it starts from
    the ceiling less the loaded models' footprints instead, and a model still starting comes
    before the hold (*added 2026-10-07, at Task 6's fix round 1*);
  - the wording follows `words`: `dan`'s rows for `dan`, `agent`'s for `agent`; and unless
    `names_processes`, a process of Dan's is named *a process of Dan's, <n> GiB*;
  - in `agent`'s words, a step only Dan can take says it is Dan's, and `agent` is never told to
    run a command only Dan can run (*added 2026-10-07, at Task 6's fix round 1, the controller's
    rulings*). ~~The plan's own *On the Spark, `spark make-room --done` ends the hold.*, in
    `agent`'s `no_fit`, is the one exception~~: there is none, since `agent`'s `no_fit` now ends
    *The hold ends when Dan runs `spark make-room --done` on the Spark.* (*corrected 2026-10-07, at
    Task 6's fix round 2, the controller's ruling*) (*and, corrected at Task 7's review the same day,
    the controller's ruling: only when ending the hold would let the load fit; otherwise "Only Dan
    can free memory for it, on the Spark; try again after that."*);
  - no refusal makes pi retry it. ~~A size pi's list would match (429 GiB and up, past this box's
    memory) moves a GiB or two against the load: a need up, a room down.~~ A size over 400 GiB
    reads *more than 400 GiB*, and a `no_fit` that needs that much ends *The Spark can never free
    that much.* No number a message shows is altered, and none of that size can occur on this box
    (*corrected 2026-10-07, at Task 6's fix round 2, the controller's ruling*). The one exception is
    `concurrency_limit`'s own *Too many requests*, a `429`, which pi retries by its status, as the
    plan intends (*added 2026-10-07, at Task 6's fix round 1, the controller's rulings*);
  - a breakdown adds up as shown: its terms in whole GiB when those add up to the figure shown, else
    to one decimal, or two if one still doesn't. The start rounds down, as *available* does, and the
    rest to the nearest. The figure stays whole, rounded down (*added 2026-10-07, at Task 6's fix
    round 3, the controller's ruling*).

**The refusals, word for word.** Each test's expected text is plan.md's (*What you see in Phase
2a*, the refusal table), its italics' asterisks dropped and its backticks kept, with these inputs
(the examples' moment: the residents loaded, the coder not, a 32 GiB python job of Dan's; times in
the test's own time zone):

| Code | Inputs |
|---|---|
| `no_fit` (Dan) | needed 41, free for a load 18 (the gate's `free_gib`, *added 2026-10-07, at Task 6*), available 48, reserve 24, owed 6, hold not counted, holders `python3 (chendaniely)` 32 and Gemma 27, key *pi on the Mac*, command `coder` |
| `no_fit` (`agent`) | needed 41, free for a load 12 (*added 2026-10-07, at Task 6*), available 106, reserve 24, owed 0, hold 70 counted, holders the embeddings 8 and whisper 3, key *agent*: *The coder didn't load: it needs 41 GiB, and 12 GiB is free for a load (106 GiB available, less the 24 GiB reserve and the 70 GiB make-room holds for Dan). Using memory now: the embeddings 8 GiB, whisper 3 GiB. The hold ends when Dan runs `spark make-room --done` on the Spark.* (*Corrected 2026-10-07, at Task 6's fix round 2, the controller's ruling: it ended "On the Spark, `spark make-room --done` ends the hold."*) |
| `no_fit` (`agent`, Dan's job running in the hold) | needed 41, free for a load −58 (*added 2026-10-07, at Task 6*), available 36, reserve 24, owed 0, hold 70 counted, holders a process of Dan's 70 and the embeddings 8, key *agent*: *The coder didn't load: it needs 41 GiB, and nothing is free for a load while make-room holds 70 GiB for Dan (36 GiB available, less the 24 GiB reserve). Using memory now: a process of Dan's, 70 GiB, the embeddings 8 GiB. ~~The hold ends when Dan runs `spark make-room --done` on the Spark.~~ Only Dan can free memory for it, on the Spark; try again after that.* (*Corrected 2026-10-07, at Task 6's fix round 2, the controller's ruling, as above.*) (*Corrected again at Task 7's review, the same day, the controller's ruling: ending the hold would leave 36 − 24 = 12 GiB, short of 41, so its end isn't the step.*) |
| `loading` | loading Gemma, wait 30 s |
| `held_by_brake` | brake at 03:12, 19.6 available, release automatic |
| `held_by_brake` (waits for Dan) | the same, waiting for Dan: *Not loading the coder now: memory ran low at 03:12 (19.6 GiB available), and new loads stay paused until you release them: on the Spark, `make brake-release`.* |
| `gate_down` | key *pi on the Mac* (Dan's words; ~~none~~, *added 2026-10-07, at Task 6's fix round 1, the controller's rulings: `words` picks its last sentence*) |
| `load_failed` | the engine said `failed to load model`, command `coder` (*added 2026-10-07, at Task 6's fix round 2, the controller's ruling: the next step names `spark logs coder`*) |
| `load_failed` (deadline) | no engine text, deadline 180: *The coder started loading but didn't finish within 3 minutes. On the Spark, `spark logs coder` shows the engine's last lines.* (*Corrected 2026-10-07, at Task 6's fix round 1: it read "within 180 s". Corrected at fix round 2: it named `spark status`.*) |
| `load_failed` (stopped before ready) | `start_ended`: *The coder's start stopped before it was ready: `spark logs coder` on the Spark shows why.* (*Added 2026-10-08, the controller's ruling, at Task 15.*) |
| `load_failed` (llama-swap refused) | `swap_status` 404: *llama-swap refused to load the coder (HTTP 404): its config may not match the registry. On the Spark, `make logs s=llama-swap` shows why.*; with `swap_kept`, a 429, wait 30 s: *llama-swap kept refusing to load the coder, and your 30 s ran out. On the Spark, `make logs s=llama-swap` shows why.*, no status pi's retry list matches (*Added 2026-10-08, the controller's ruling, at Task 15.*) |
| `held_by_brake` (as seen) | no `brake_at` or no `brake_available_gib`; `brake_seen_at` 09:12, `brake_hold_before_gate`, waits for Dan: *Not loading the coder now: new loads are paused by a brake hold from before the gate started (seen at 09:12); they stay paused until you release them: on the Spark, `make brake-release`.* (*Added 2026-10-08, the controller's ruling, at Task 15.*) |
| `not_downloaded` | download 16 |
| `restarting` | wait 30 s |
| `llama_swap_down` | wait 30 s |
| `draining` (Dan) | 1 in flight, for make-room, wait 30 s |
| `draining` (`agent`) | 1 in flight, for make-room, wait 600 s: *The coder is being unloaded for make-room once its 1 request in flight finishes, and your 10 minutes ran out. It won't load for agent while make-room's hold stands. The hold ends when Dan runs `spark make-room --done` on the Spark.* (*The last sentence added 2026-10-07, at Task 6's fix round 1, the controller's rulings.*) |
| `footprint_suspect` | brake at 03:12, command `coder` |
| `model_not_found` | asked `qwen3.6-35b-a3b`; models the coder (`qwen3.8-27b`), Gemma, the embeddings, whisper — on-demand first, then residents, each in registry order; key *pi on the Mac* (Dan's words) |
| `model_not_found` (`agent`) | the same, key *agent*: *There's no model called qwen3.6-35b-a3b here. The models are the coder (qwen3.8-27b), Gemma (gemma-4-26b-a4b), the embeddings (qwen3-embedding-0.6b) and whisper (whisper-large-v3-turbo). On the Spark, as `agent`, `/opt/local-ai/app/.venv/bin/spark clients pi --write --registry /opt/local-ai/etc/models.yaml` updates pi's list.* (*Added 2026-10-07, at Task 6, the controller's ruling: `agent`'s pi is on the Spark. Corrected at Task 6's fix round 1: the first correction named the procedure before 2a, pulling `agent`'s clone and running `spark clients pi --write`. After the cutover `agent` has no clone and runs Task 34's deployed CLI. The command is Task 34's, and the coder swap's (Task 42, Step 6), byte for byte, without `--http-idle-timeout-ms`, so pi's settings stay as they are.*) |
| `too_many_requests` | key *agent* |
| `route_not_served` | none |
| `draining` (not make-room) | 1 in flight, for an unload, wait 30 s: *The coder is being unloaded once its 1 request in flight finishes, and your 30 s ran out. Try again in a minute.* |
| `concurrency_limit` | model the coder, the only `Moment` field the front fills: *Too many requests for the coder at once; try again in a moment.* |

**Tests** (`spark/tests/test_messages.py`):

- `test_each_refusal_reads_word_for_word` — parametrized over the table's ~~twenty~~ twenty-one rows
  (*`model_not_found` for `agent` added 2026-10-07, at Task 6*):
  `refusal(code, moment).message` equals the expected text exactly.
- `test_every_code_has_its_status` — each of `CODES_409` gives 409, `gate_down` 503;
  `model_not_found` and `route_not_served` 404; `too_many_requests` and `concurrency_limit` 429,
  each with its headers.
- `test_pi_wont_retry_a_refusal` — for each of `CODES_409`, at each of the table's inputs, the
  text pi would show, `"409: " + json.dumps(body["error"])`, matches none of `PI_RETRY_PATTERNS`
  (case-insensitive); the same text with `503` matches, so the test can fail.
- `test_a_load_failed_never_quotes_words_pi_would_retry` — `engine_said` `CUDA error: operation
  timed out` → the variant without the quote, matching none of `PI_RETRY_PATTERNS`; `failed to
  load model` → quoted, as the table's row.
- `test_retry_after_follows_the_ruling` — `retry_after_s` is `RETRY_AFTER_S.get(code)` for every
  code; `headers()` holds `retry-after` exactly when it is set.
- `test_409s_and_503s_say_dont_retry` — every 409's and 503's `headers()` holds
  `x-should-retry: false`; no 404 or 429 holds it.
- `test_the_body_is_openais_error_shape_with_no_detail` — `body()` for `no_fit` is
  `{"error": {"message": <its sentence>, "code": "no_fit"}, "retry_after_s": 30}`; for `loading`,
  the same with no `retry_after_s`.
- `test_nothing_free_for_a_load_never_reads_negative` — the clamp row's inputs give its text, and
  no refusal built from any `free for a load` below 0 holds a minus sign.
- `test_agent_names_dans_processes_only_as_a_process_of_dans` — `no_fit` for `agent` at the Dan
  moment's holders: *Using memory now: a process of Dan's, 32 GiB, Gemma 27 GiB.*
- `test_the_wording_follows_the_groups_words` — the `no_fit` moment with `words: "agent"` and
  `names_processes: True` → `agent`'s sentence with `python3 (chendaniely)` named; with `words:
  "dan"` and `names_processes: False` → Dan's sentence with *a process of Dan's*.
- `test_sizes_round_against_the_load` — needed 40.2 shows *41 GiB*; available 47.9 shows *47 GiB*;
  a holder of 26.6 shows *27 GiB*; a brake reading of 19.64 shows *19.6 GiB*.
- `test_times_are_the_local_24_hour_clock` — 15:07 local, from an aware `datetime` in another
  zone, shows *15:07*.
- `test_the_front_builds_its_own_refusals_with_defaults` — `refusal("restarting",
  Moment(model_label="the coder", wait_s=30))` and the other four front-built codes need no other
  field. (*Corrected 2026-10-07, at Task 6's fix round 1: no field but those the front fills.
  For `draining`, `model_not_found` and `gate_down` that includes `words`, the asking key's
  group's, which picks `agent`'s forms.*)
- `test_messages_imports_no_more_than_the_registry` — a subprocess importing `spark.messages`
  leaves `spark.budget` out of `sys.modules`.
- `test_the_unknown_key_text_is_the_rulings` — `UNKNOWN_KEY` is the ruling's sentence.
- *Added 2026-10-07, at Task 6, with the controller's rulings:*
  - `test_free_for_a_load_is_the_gates_own_figure` — ~~where the ceiling binds, `free_gib` 10 is
    below the breakdown's 48 − 24 − 6, and the message shows 10;~~ 17.99 shows 17~~; `no_fit`
    without `free_gib` is a `ValueError`~~ (*corrected 2026-10-07, at Task 6's fix round 3: the
    ceiling's case is `test_the_breakdown_is_the_term_that_gave_the_figure`'s, its breakdown the
    ceiling's, and the missing field is
    `test_each_code_refuses_a_moment_without_the_fields_its_words_use`'s*).
  - `test_no_outside_text_makes_pi_retry_a_refusal` — holders named `timeout (chendaniely)` and
    `terminated (agent)` read *a process of Dan's, 32 GiB* and *a process, 8 GiB*, and pi's text
    matches nothing. An asked name `gpt-timeout` reads *There's no model by that name here.*
- *Added 2026-10-07, at Task 6's fix round 1, with the controller's rulings:*
  - `test_agents_words_read_word_for_word` — `agent`'s forms in plan.md's table, each from its
    Dan row's inputs with `agent`'s key: `no_fit` with no hold counted, `held_by_brake` (both
    forms), `gate_down`, `load_failed`, `not_downloaded` and `llama_swap_down`;
    `test_pi_wont_retry_a_refusal` covers them too.
  - `test_the_breakdown_is_the_term_that_gave_the_figure` — the ceiling binding (10 GiB, *the 102
    GiB the GPU can allocate, less the 92 GiB …*), a model starting (*… and the 27 GiB the model
    still starting may take*), both, and `agent`'s counted hold under the ceiling, with its clamp.
  - `test_agent_is_never_told_to_run_what_only_dan_can` — every refusal in `agent`'s words: a
    sentence naming `spark make-room`, `make brake-release`, `spark load`, `make pull`, `make
    doctor` or `make clients` names Dan, ~~but the plan's own *On the Spark, `spark make-room
    --done` ends the hold.*~~ every one, `spark logs` among them (*corrected 2026-10-07, at Task 6's
    fix round 2, the controller's ruling*)
  - `test_no_refusal_makes_pi_retry_at_any_boundary` — every row, in both words, at sizes of 429
    to 524 GiB, deadlines and waits of 500, 503, 520 and 529 s and of 500 to 520 minutes, and
    names ending in `-500m`: no message matches pi's list, but `concurrency_limit`'s own *Too many
    requests*, a `429`. ~~`test_a_size_pi_would_match_moves_against_the_load` shows how each
    moves.~~ `test_a_size_over_400_gib_reads_more_than_400_gib` shows each size over 400 GiB as
    *more than 400 GiB*, and each up to it as itself, 400 included (*corrected 2026-10-07, at Task
    6's fix round 2, the controller's ruling*).
  - `test_a_breakdown_adds_up_as_shown` (*added 2026-10-07, at Task 6's fix round 3, the
    controller's ruling*): 48.3 − 24 − 6.2 reads whole, 48 − 24 − 6; 48.9 − 24 − 6.6 reads to one
    decimal, since 48 − 24 − 7 is 17, not the 18 shown; the ceiling's 101.9 − 91.6 the same way;
    48.95 − 24 − 6.95 to two decimals.
  - `test_each_code_refuses_a_moment_without_the_fields_its_words_use` — for each code, each field
    its words use, left at its default → a `ValueError` naming the code and the field;
    `test_some_fields_are_needed_only_where_the_words_use_them` and
    `test_the_front_builds_its_own_refusals_with_defaults` cover the rest.
  - `test_durations_read_in_seconds_under_a_minute_then_in_minutes_and_seconds` — 59 → *59 s*, 90
    → *1 minute 30 s*, 180 → *3 minutes*, 500 → *8 minutes 20 s*.
  - In `test_render.py`: `test_registry_text_pi_would_retry_on_is_refused` — a label holding `500`,
    a role `timeout`, a model named `coder-500m`, a key group named `agent-503`, and a wait that
    reads *429 hours*: each refused by `render.check_words`, naming the field.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (`spark.messages` missing).
- [ ] **Step 2:** `messages.py`'s refusals; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/messages.py spark/tests/test_messages.py
git commit -m "feat(spark): 🤖 every refusal in Dan's words, with its status and headers" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 7 [Spark]: the words, 2 — every notification and confirmation, and the notifications page

**Files:**

- Create: `website/reference/notifications.md` (generated)
- Modify: `spark/src/spark/messages.py`, `spark/tests/test_messages.py`, `spark/src/spark/docs.py`,
  `spark/tests/test_scenarios.py` (the docs command's tests), `website/design/plan.md` (dated notes
  under *What you see in Phase 2a*, and a Revisions line)

**Interfaces:**

- `Notification(type: str, priority: str, message: str)`; `notification(type: str, registry,
  **fields) -> Notification | None` — None when the registry has the type `off`; its fields, by
  type, are the table *The notifications' fields* below, and every gate module passes exactly
  those. *(Added 2026-10-07, at Task 7, the controller's ruling: a field the type doesn't take,
  or one its words use left out, is a `ValueError` naming it, even for a type that is `off`; a
  time is an aware datetime or Unix seconds, as the gate keeps them; the host the alerts name is
  the box's short host name, read when each is built.)*
- `REFUSAL_NOTIFICATION = {"footprint_suspect": "footprint_suspect", "load_failed":
  "load_failed"}`, every other refusal code → `refused`: each refusal sends exactly one
  notification (plan.md, *What you see in Phase 2a*, 2026-10-07). The front's own refusals,
  `model_not_found`, `too_many_requests`, `route_not_served` and `draining`, reach the gate through
  `POST /v1/front/refused` (Task 10) and are sent the same way; a `401` and a `gate_down` aren't (the
  front's journal has the first, the notifier's alert the second). *(Added 2026-10-07, at Task 7,
  the controller's ruling: `refused` refuses `footprint_suspect`, `load_failed` and `gate_down`,
  naming where each goes, so no refusal is sent twice. A burst goes as one on the refusal's own
  type, `refused`, `footprint_suspect` or `load_failed`, so it keeps that type's priority and its
  `off`: each of the three takes the burst's fields, `model_label`, `key_label`, `count`, `since`
  and `code`, in place of its own when `count` is given; `load_failed`'s burst takes no
  `key_label`, below. A burst's model passes the single form's gate: on one line, and a client's
  name for `model_not_found` only when it reads as a model's, never a web address; without one it
  reads *Refused a request from agent 4 more times since 09:12: same reason.*)* *(Corrected
  2026-10-07, at Task 7's review, the controller's ruling: `refusal_notification(code, *,
  request_id, ticket_id=None) -> (type, event key) | None` — None for `gate_down`; `refusal:<request
  id>` for every refusal but `load_failed`, which is keyed by its load, `load-failed:<ticket id>`,
  so the requests that joined one failed start send one `load_failed`. Its words name no asker, and
  its burst is per model: *The coder failed to load 4 more times since 09:12.*)*
- `NOTIFICATION_DOC: dict[str, tuple[str, str]]` — each type's *When* and *Example*, from plan.md's
  table.
- Confirmations, each the plan's *Each command says what it did, and how to undo it* row, word for
  word: `loaded(label, seconds, idle_min, command)`, `unloading(label, inflight)`,
  `unloaded(label)`, `pinned(label, until: datetime, loaded_s: float | None, command)`,
  `unpinned(label, idle_min)`, `room_list(target_gib, free_now_gib, candidates: list[Candidate],
  unload: list[str], free_after_gib)`, `room_held(unloaded: list[str], free_gib, held_gib, until:
  datetime | None)`, `room_all()`, `room_too_much(target_gib, most_gib)`, `room_done(unused_gib,
  total_gib, reloading: list[str], next_label: str | None)`, `brake_released_by_dan(reloading:
  list[str])`, `apply_waiting(model_label, quiet_for_s, needed_s)`, `apply_no_quiet(inflight:
  int)`, `apply_now_confirm(inflight: list[str])` (the askers' key labels). make-room's list: a
  numbered row per candidate, its label, its name in brackets for a chat model only, its size,
  *always loaded* or *loads when asked*, then ` · idle <n> min` for an idle on-demand model and
  ` · <used_by>` for a resident that has one; the header and the last line as the plan's example.
  *(Added 2026-10-07, at Task 7, the controller's rulings: `room_list(target_gib, free_now_gib,
  candidates, unload, free_after_gib, *, registry)`, since the chat models and `used_by` are the
  registry's, not `Candidate`'s; `target_gib` None for `--all`. A row also marks, after `used_by`,
  ` · pinned`, ` · session: <label>` and ` · <n> request(s) in flight for <age>` (*the oldest for*
  with two or more), as plan.md's rule 4 says, and ` · idle <n> min` only with none in flight.
  When unloading every candidate can't reach the target, the list ends at its rows, and
  `room_too_much` asks the question; with nothing to unload, its last line offers the hold.
  `pinned` and `room_held` take `now` (a keyword, the clock by default): an end more than a day
  away names its day too. `apply_no_quiet(inflight, deadline_s=900)` names the deadline it is
  given, so Task 32's `--deadline-s` reads true. `BRAKE_RELEASED_WITHOUT_GATE` is Task 23's text
  for `make brake-release` with the gate down.)*
- `docs.render_notifications_page(registry) -> str` — front matter (`title: "Notifications"`), a
  line saying it is generated from `stack/models.yaml` by `spark docs notifications --write`, and
  a table *Type · Priority · When · Example*, one row per type in `NOTIFICATION_TYPES` order, and
  under it a line saying that a change to the four `*_down` priorities needs `make install-units`
  after `make apply`, since the notifier's unit carries them (Task 25); `spark docs notifications
  --write | --check` (`--check` exits 1, saying the page is stale, when it differs). *(Added
  2026-10-07, at Task 7, the controller's ruling: `make docs` writes the page too, and
  `test_the_committed_notifications_page_is_current` fails while it is stale; CI's `--check` comes
  with Task 52, *Deferred notes for implementers*.)*

**The notifications' fields.** What `notification` takes for each type; each test builds its
plan.md example from these (local times in the test's zone). *(Added 2026-10-07, at Task 7, the
controller's rulings: the fields marked* added *below, each so that the plan's own example, or a
true sentence in every case the gate sends it, can be built.)*

| Type | Fields |
|---|---|
| `brake_fired` | `at`, `available_gib`, `line_gib`, `unloaded: list[(label, state)]`, `follow_up: bool`, `by_brake: bool` (sent by the brake with the gate down: its last sentence then reads *They resume once the gate is back and memory has stayed above 28 GiB available for 5 min.*). Added: `release_after_s` (gateproto's `RELEASE_AFTER_S`, which `messages` can't import, so the caller passes it: required, with no default to go stale); the 28 GiB is the registry's `brake.warn_gib`; a follow-up needs neither reading nor line; each `state` is `starting` (*loading*), `idle` or `answering`, or None when the gate's record was missing; and `release_waits_for_dan: bool`, required (a brake within the hour after an automatic release, rule 5), with `released_at`, the automatic release's time, whose last sentence is then *It fired within an hour of the automatic release at 03:40, so they stay paused until you release them: on the Spark, `make brake-release`.*, ending in `held_by_brake`'s words for Dan, in place of *They resume …*, `by_brake` or not, and needing no `release_after_s`; added 2026-10-08, the controller's ruling, at Task 14: `unload_unanswered: bool`, for a first alert that unloaded nothing while something was loaded, *Brake on brightroar at 03:12: 19.6 GiB available, under the 20 GiB line; new loads are paused. It hasn't unloaded anything yet: ~~llama-swap didn't answer its unload~~ llama-swap hasn't confirmed its unload. On the Spark, `make logs s=brake` shows why.*, then the pause sentence (corrected 2026-10-08, the controller's ruling, at Task 14's review); added 2026-10-14, at Task 23, for the controller's ruling: `falling: bool`, for a first alert the rate-of-fall watch fired above the line, whose reading then begins *Brake on brightroar at 03:12: 44.6 GiB available and falling fast toward the 20 GiB line.*, since *under the 20 GiB line* would be untrue there; a follow-up, which names no reading, refuses it (accepted 2026-10-14, the controller's ruling, at Task 23); added 2026-10-14, the controller's ruling, at Task 23: `not_unloaded: list[(label, reason)]`, the unloads llama-swap didn't do, from the brake's `unload_failed` events, which says why: *llama-swap refused its unload of the coder (HTTP 401: the brake's key)*, its status shown only where pi's list doesn't match it, as `_swap_refused` shows one, and what it means for 401 (*the brake's key*) and 404 (*its config may not match the registry*); *llama-swap's answer to its unload of the coder couldn't be read*; or, for a reason the words don't know, Task 14's *llama-swap hasn't confirmed its unload of the coder*; models with one cause together, *its unloads of the coder and Gemma*. In a first alert it follows what was unloaded (*Unloaded the embeddings, which was idle; llama-swap refused its unload of Gemma; new loads are paused.*), or, with nothing unloaded, takes the place of *llama-swap hasn't confirmed its unload* in the `unload_unanswered` form, which it then needs; a follow-up may name only these: *Brake, 03:13: llama-swap refused its unload of Gemma (HTTP 404: its config may not match the registry).* (Added 2026-10-14, the controller's rulings, at Task 23's review: a 4xx is *refused*, a 5xx *llama-swap couldn't do its unload of Gemma*, since a server error is no refusal, each with its status where pi's list doesn't match it; every form naming a failed unload ends *On the Spark, `make logs s=brake` shows why.*; and `brake_fired` refuses `falling` with the reading under the line, and *under* with it at or above the line, each a ValueError naming why.) Added 2026-10-14, the controller's rulings, at Task 23's re-review and on its fix round 2: `lifted: bool`, the gate's, for a first alert read after its pause ended (no hold stands, or a newer one), whose words end *it paused new loads, and the pause has since lifted.*, never *new loads are paused*; and `hold_written: bool`, default true, from the `fired` event, which when false ends a first alert, the gate's or the brake's own, *it couldn't write its pause, so new loads weren't paused. On the Spark, `make logs s=brake` shows why.*, and outranks `lifted`, since no pause stood; a follow-up refuses both. Added 2026-10-14, the controller's ruling on Task 23's fix round 3's concern 2: `pause_stands: bool`, a follow-up of its own for a hold a later try wrote after the first alert said new loads weren't paused, *Brake, 03:13: its pause now stands: new loads are paused until memory has stayed above 28 GiB available for 5 min.*, with rule 5's ending as the brake's journal line has it: *… until the gate is back and memory has stayed above 28 GiB available for 5 min.* when the brake sends it itself (`by_brake`); *… until you release them, since it fired within an hour of the automatic release at 03:40: on the Spark, `make brake-release`.* with `release_waits_for_dan` and `released_at`; or, with `release_assumed`, *… until you release them: the gate's saved state was damaged, so it can't tell when the last automatic release was. On the Spark, `make brake-release` resumes them.* It names no unload and no reading, and a first alert refuses it. Added 2026-10-14, the controller's ruling on Task 23's fix round 4: a first alert the brake sends late, `by_brake`, in place of a follow-up that would have reached Dan before any first alert (the gate up when it fired, down since), takes the same fields: the fire's reading and line, `unloaded` and `not_unloaded` every unload since the fire, and `hold_written` the hold as it stands when it is sent. |
| `brake_needs_release` | `fired_at`; added 2026-10-08, the controller's ruling, at Task 14's review: `available_gib` and `unloaded: list[label]`, each shown when known, *After the reboot, new loads are still paused from the brake at 03:12 (19.6 GiB available; it unloaded the coder). …*~~, `why: "reboot" \| "again"`, `released_at` (for `again`: *The brake fired again at 03:50, within an hour of its automatic release at 03:40, so new loads stay paused until you release them: on the Spark, `make brake-release`.*)~~ — sent only for a hold found after a reboot (corrected 2026-10-07, at Task 7, the controller's ruling: rule 5's alert for a brake within the hour is that brake's own `brake_fired`, with `release_waits_for_dan`, so one event sends one notification) |
| `gate_down`, `front_down`, `llama_swap_down`, `brake_down` | `at`, `result_words` — added: the notifier's result in words (Task 26's, *it crashed* …), to which the words add *; it is restarting* (*within 2 s* for the brake); ~~None, as for llama-swap that stopped answering with its unit up, gives no parenthesis~~ (struck 2026-10-08, the controller's ruling, at Task 14's re-review: superseded by the hang form at this row's end); and for `llama_swap_down` (added 2026-10-08, the controller's ruling, at Task 12's second re-review) a second form: `why: "stuck_stopping"`, `model_label`, `since`, sent by the gate once when a model is still stopping `STUCK_STOPPING_S` (5 min) after its unload call began, worded *llama-swap has been stopping the coder for 5 min; its engine may be stuck. On the Spark, `make logs s=llama-swap` shows why.*; Task 16 adds it to `messages.py`; corrected 2026-10-08, the controller's ruling, at Task 14's review: `llama_swap_down` with `result_words` None, the gate's hang, reads *The model service on brightroar isn't answering (since 09:14). …*, never *stopped* |
| `back_up` | `unit`, `down_s`; its second sentence per unit: the gate *New loads work again.*, the front *Requests go through again.*, llama-swap *Models answer again.*, the brake *Memory is watched again.* Added: `unit` is `gate`, `front`, `llama-swap` or `brake`; added 2026-10-08, the controller's ruling, at Task 14: `state_damaged: bool`, the gate's alone, with no `down_s`, *The gate on brightroar has been running again for a minute; how long it was down isn't known: its saved state was damaged. New loads work again.*; added 2026-10-08, the controller's ruling, at Task 14's review: `down_unknown: bool`, with no `down_s`, *… has been running again for a minute; how long it was down isn't known. …*, and `state_damaged` only when the downtime isn't known either |
| `refused` | ~~`model_label`, `key_label`, `needed_gib`, `free_gib`, `holders`, `next_step`~~ `code` and `moment`, the `Moment` the refusal was built from, worded for Dan's phone: *Refused <model> for <key>: <why>. <Dan's step, where there is one>.* (`no_fit`'s is the plan's example; `holders` there are those outside the stack); the burst: `model_label`, `key_label`, `count`, `since`, `code` (added 2026-10-07, at Task 7, the controller's ruling: the old fields gave no reason for any code but `no_fit`, and a `next_step` passed in would have put Dan's words in the gate) |
| `footprint_suspect` | `model_label`, `fired_at`, `command`; added: `key_label` (*for agent*) |
| `load_failed` | `model_label`, `engine_said: str \| None`, `deadline_s`; added: `command` (*`spark logs coder`*); sent once per failed load, never with a key (corrected 2026-10-07, at Task 7's review, the controller's ruling: `refusal_notification` keys it by the load's ticket); its burst: `model_label`, `count`, `since`, `code`; added 2026-10-08, the controller's ruling, at Task 15: `start_ended`, `swap_status` and `swap_kept`, worded as the refusal is, the phone showing any status |
| `brake_released` | `at`, `available_gib`, ~~`reloaded: list[label]`~~ `reloading: list[label]` (corrected 2026-10-08, the controller's ruling, at Task 17: queued at the release, not done, so *Reloading Gemma, then the embeddings.*), `loading_label: str \| None` |
| `room_hold_ended` | `why: "--done" \| "time" \| "reboot" \| "used"`, `unused_gib`, `total_gib`, `reloading: list[label]`, `next_label`; added 2026-10-08, at Task 17, from the controller's ruling at Task 13's review: `why: "damaged"`, with none of the other fields, for a hold that may have stood when the gate's saved state was damaged |
| `resident_waiting` | `label`, `needed_gib`, `free_gib`; added: `after: "hold" \| "brake" \| "apply" \| "boot" \| "restart" \| "crash"`, since *after the hold ended* is false in the other cases Tasks 15 and 17 send it; added 2026-10-08, the controller's rulings, at Task 17: `after: "gate"` (*after the gate unloaded it*), and `again: bool` with `command`, for a resident that stopped again within an hour of its last automatic reload, which needs neither `needed_gib` nor `free_gib` |
| `apply_restarted` | `at`, `reloaded: list[label]`, `on_demand: list[label]` |
| `load_started` | `label`, `key_label`, `last_s: float \| None` (`key_label` None for a resident's reload or one of Dan's commands) |
| `loaded` | `label`, `seconds` |
| `unloaded` | `label`, `why: "idle" \| "make-room" \| "unload"`, `idle_min` |
| `waiting` | `label`, `key_label`, `why: "memory" \| "brake" \| "slot" \| "dan"`, `wait_s`, `needed_gib`, `free_gib` (for `memory`); added: `command`, for `dan` (*`spark load coder`*); `loading_label`, for `slot` (*Gemma is loading, and one model loads at a time.*); `release_waits_for_dan` and, unless it waits for Dan, `release_after_s`, for `brake`, which then says the pause ends by itself, in `held_by_brake`'s words; `why` gains `draining` (added 2026-10-08, the controller's ruling, at Task 15) |
| `pin_ended` | `label`, `at`, `idle_min` (None for an always-loaded model) |
| `memory_warning` | `available_gib`, `warn_gib`, `brake_gib` |

**Tests** (`spark/tests/test_messages.py`, unless named):

- `test_each_notification_reads_word_for_word` — parametrized over plan.md's notification table
  (its *Example* column, asterisks dropped), each type with its row's inputs, and the follow-up
  `brake_fired` and the `room_hold_ended` variant (*… Reloading Gemma.*) given in full there:
  `notification(type, registry, …).message` equals it.
- `test_a_load_failed_notification_quotes_the_engine_either_way` — `CUDA error: operation timed
  out` and `failed to load model` are each quoted.
- `test_an_off_notification_sends_nothing` — the registry with `loaded: off` → `None`.
- `test_each_refusal_sends_exactly_one_type` — `REFUSAL_NOTIFICATION.get(code, "refused")` for every
  code: `footprint_suspect` and `load_failed` their own, the rest `refused`.
- `test_the_make_room_list_follows_its_rule` — the plan's make-room example from its inputs → the
  plan's block, word for word, the bracketed names on the coder and Gemma only.
- `test_each_confirmation_reads_word_for_word` — parametrized over the plan's command table: each
  confirmation function's text equals its row's *What it says*.
- `test_no_message_says_free_alone` — over every refusal, notification and confirmation the
  tests build, "free" never appears but in "free for a load" ~~.~~ *(corrected 2026-10-07, at Task
  7's review: and in the verb phrases the plan's and Task 6's own words use, "Free space with
  `spark make-room`", "Only Dan can free memory for it", "The Spark can never free that much" and
  "Free <n> and hold it?", the controller's ruling; "frees" and "freed" count as "free".)*
- `test_models_are_named_by_label` — no refusal or notification built in these tests holds a
  model's registry name, but `model_not_found`'s list ~~.~~ *(corrected 2026-10-07, at Task 7's
  review: and its notification, which may name the name asked for; the confirmations aren't
  checked, since make-room's list brackets the chat models' names.)*
- In `test_scenarios.py`: `test_the_notifications_page_is_generated_from_the_registry` —
  `render_notifications_page(the stack registry)` has twenty rows, each type's priority the
  registry's, and the `make install-units` line for the four `*_down` types;
  `test_spark_docs_notifications_check_finds_a_stale_page` — a changed page → exit 1.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (`notification` and the confirmations
  missing).
- [ ] **Step 2:** the notifications, the confirmations and the docs command; **on the Spark**,
  `uv run --frozen --project spark spark docs notifications --write`; the tests pass;
  `make test lint`.
- [ ] **Step 3: Docs.** plan.md, *What you see in Phase 2a*, dated notes (2026-10-07, this plan's
  rulings): the generated table lives at `website/reference/notifications.md`, which is kept
  current; a refusal's body carries only `message` and `code` in `error`. (The statuses, the
  retry-afters, the clamp's wording and pi's and Open WebUI's handling are already in plan.md,
  from 2026-10-07; check them against what Tasks 6 and 7 built.) A Revisions line records them.
- [ ] **Step 4: Commit.** **On the Spark:**

```bash
git add spark/src/spark/messages.py spark/tests/test_messages.py spark/src/spark/docs.py spark/tests/test_scenarios.py \
  website/reference/notifications.md website/design/plan.md
git commit -m "feat(spark): 🤖 every notification and confirmation in Dan's words, and the notifications page" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 8 [Spark]: memory and processes — MemFree, RssAnon, engines' pids, the top holders

**Files:**

- Create: `spark/src/spark/procs.py`, `spark/tests/test_procs.py`
- Modify: `spark/src/spark/memory.py`, `spark/tests/test_launch.py` (where `parse_meminfo`'s tests
  live)

**Interfaces:**

- `MemInfo` gains ~~`free_gib: float | None = None`~~ `memfree_gib: float | None = None` and
  `cached_gib: float | None = None` (`MemFree`, `Cached`), read when present; Phase 1's two fields
  unchanged. *(Renamed 2026-10-08, at Task 8's review: `free_gib` means free for a load everywhere
  else.)*
- `boot_id(path: Path = Path("/proc/sys/kernel/random/boot_id")) -> str` — its text, stripped.
- `procs.rss_anon_gib(pid: int, *, proc: Path = Path("/proc")) -> float | None` — `RssAnon` from
  `<proc>/<pid>/status`, in GiB; None for a process gone or a file without it. Never `VmRSS`.
- `procs.port_of(proxy: str) -> int | None` — the port of `/running`'s `proxy` field
  (`http://127.0.0.1:801` → 801).
- `procs.engine_pid(port: int, *, spark_uid: int, recorded: int | None = None, proc: Path =
  Path("/proc")) -> int | None` — a `recorded` pid (launch's, which the gate keeps in
  `state.ticketed`) that is alive and runs as `spark` is taken as it is, whatever its `comm`, so a
  later engine kind isn't counted as an outside holder; otherwise the process whose real uid is
  `spark_uid`, whose `comm` is `llama-server` or `whisper-server`, and whose argv holds `--port`
  followed by `port`. *(Corrected 2026-10-08, at Task 13, as the deferred notes' ruling asks: it
  gains `recorded_start: int | None = None` and takes a recorded pid only when its start time,
  `procs.start_time`, matches that too; with no `recorded_start`, it trusts none.)*
- `procs.NVIDIA_APPS = ["nvidia-smi", "--query-compute-apps=pid,used_memory",
  "--format=csv,noheader,nounits"]`; `parse_nvidia_apps(text: str) -> dict[int, float | None]` —
  MiB to GiB; `[N/A]` reads as None.
- `procs.top_holders` returns `messages.Holder`s (Task 6).
- `procs.top_holders(loaded: dict[str, tuple[str, float]], nvidia: dict[int, float | None], *,
  engine_pids: set[int], dan_uids: set[int], proc: Path = Path("/proc"), limit: int = 3) ->
  list[messages.Holder]` — each loaded model by its label at what it holds now; each other process
  holding at least 1 GiB, by `<comm> (<user>)`, at the larger of its `nvidia-smi` figure and its
  `RssAnon`; the engines' own pids left out (they are the models); `dans` true for a process whose
  uid is in `dan_uids`; largest first, `limit` of them. *(Added 2026-10-08, at Task 8's review, the
  controller's ruling: every name is put on one line with no control character, as
  `messages._one_line` puts it, since `comm` is the process's own raw text and Task 29 prints the
  holders to a terminal. A process gone mid-read is passed over, but a `PermissionError` from
  `/proc` propagates, so the holders never silently leave out a process that `/proc` lists but
  won't let the gate read.)*

**Tests** (`spark/tests/test_procs.py`, unless named; `/proc` is a tree the test builds):

- `test_rss_anon_reads_the_anonymous_figure_not_vmrss` — `status` with `VmRSS: 4194304 kB` and
  `RssAnon: 1048576 kB` → 1.0.
- `test_rss_anon_of_a_gone_process_is_none` — no `<pid>` folder → None.
- `test_port_of_reads_runnings_proxy` — `http://127.0.0.1:801` → 801; `nonsense` → None.
- `test_engine_pid_finds_the_engine_by_its_port_among_sparks_processes` — pid 200, `comm`
  `llama-server`, argv `…\0--port\0801\0…`, `Uid:` spark's → `engine_pid(801)` is 200;
  `engine_pid(802)` is None; with `recorded=300`, a live `spark` process whose `comm` is
  `python3`, → 300; `recorded` a pid that's gone → the scan's answer.
- `test_an_engine_of_another_user_is_never_matched` — the same process with Dan's uid → None.
- `test_nvidia_apps_parse_and_na_reads_as_unknown` — `"200, 26624\n300, [N/A]\n"` → `{200: 26.0,
  300: None}`; `""` → `{}`.
- `test_top_holders_name_stack_models_by_label_and_others_by_comm_and_user` — Gemma holding 27;
  a `python3` of `chendaniely` (a Dan uid) with `RssAnon` 32 GiB → `[Holder("python3
  (chendaniely)", 32.0, True), Holder("Gemma", 27.0, False)]`.
- `test_a_cuda_job_counts_at_nvidia_smis_figure` — `RssAnon` 1 GiB, `nvidia-smi` 20 GiB → 20.
- `test_no_holder_is_named_by_its_command_line` — a process whose argv holds `--token-file-here`:
  no holder's name holds it.
- `test_an_engine_is_counted_once_as_its_model` — an engine pid with `nvidia-smi` 25 GiB, its
  model loaded: one holder, the model's label.
- In `test_launch.py`: `test_meminfo_reads_memfree_and_cached` — `MemFree:` and `Cached:` read;
  without them, both None and `parse_meminfo`'s Phase 1 fields still read.
- `test_boot_id_is_read_stripped` — a file `abc\n` → `abc`.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (`spark.procs` missing; no ~~`free_gib`~~
  `memfree_gib`, *renamed 2026-10-08, at Task 8's review*).
- [ ] **Step 2:** `memory.py` and `procs.py`; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/memory.py spark/src/spark/procs.py spark/tests/test_procs.py spark/tests/test_launch.py
git commit -m "feat(spark): 🤖 read MemFree, each engine's anonymous RSS and the top memory holders" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 9 [Spark]: service plumbing — systemd's sockets, the caller's uid, the watchdog, credentials

**Files:**

- Create: `spark/src/spark/sockets.py`, `spark/src/spark/protocols.py`,
  `spark/src/spark/sdnotify.py`, `spark/src/spark/credentials.py`, `spark/src/spark/serve.py`,
  `spark/tests/test_sockets.py`, `spark/tests/test_protocols.py`, `spark/tests/test_sdnotify.py`,
  `spark/tests/test_credentials.py`
- Modify: `website/how-to/updates.md` (a uvicorn bump runs `test_sockets.py` beside
  `test_protocols.py`, and moves `serve.TESTED_AGAINST` with the pin)

**Interfaces:**

- `sockets.listen_fds(env: MutableMapping[str, str] = os.environ, pid: int | None = None) ->
  dict[str, socket.socket]` — requires `LISTEN_PID` equal to `pid` (default `os.getpid()`),
  `LISTEN_FDS` a count, `LISTEN_FDNAMES` that many colon-separated names; the sockets are fds 3
  upward, each made with `socket.socket(fileno=fd)`, so the family is the socket's own; it removes
  the three variables. `SocketsError` names what is missing or disagrees. Names in use: `front`;
  `status`, `control`. *(Added 2026-10-08, at Task 9's review, the controller's ruling: an fd that
  isn't a socket raises `SocketsError` too, naming the fd and its name.)*
- `protocols.make_protocol(*, peer_cred: bool, header_timeout_s: float | None) -> type` — a subclass
  of uvicorn's `H11Protocol` (`uvicorn.protocols.http.h11_impl`). With `peer_cred`, on
  `connection_made` it reads `SO_PEERCRED` (Linux's; on any other system `make_protocol(peer_cred=
  True)` raises at once, since the gate runs only on the Spark) from an `AF_UNIX` transport's socket
  and wraps the app, so each request's `scope["extensions"]["peer_cred"]` is `{"pid": int, "uid":
  int, "gid": int}`; a TCP connection gets no such key. With `header_timeout_s`, ~~a connection
  whose first request's headers aren't complete in time is closed; the body, once the headers are
  in, has no such limit~~ a connection is closed when it doesn't finish a request's head, or a body
  nobody will read, in time (the correction below). `protocols.peer(scope) -> PeerCred | None`,
  where `PeerCred(pid: int, uid: int, gid: int)`. `TESTED_AGAINST = {"pypi:uvicorn": "0.54.0"}`.
  *(Corrected 2026-10-08, at Task 9 and its review, the controller's rulings. The deadline covers
  each request's head on a connection, not only the first: uvicorn's keep-alive timer stops at a
  request's first byte, so a later head sent a little at a time would hold the connection. And "no
  such limit" holds only until the answer is sent. An app that answers before reading the body (the
  front's 401, 413 and 404, the gate's 403) leaves the client sending a body uvicorn drops unread,
  and each byte of it stops the keep-alive timer; so once the answer is sent, what is left of the
  body gets the same deadline, from the next read. A body the app is still reading has no limit.)*
  *(Added 2026-10-08, at Task 9's re-review: after such an early answer, the next request's deadline
  runs from the first read after that answer, not from a fresh start once the body ends.)*
- `sdnotify.notify(message: str, env: Mapping[str, str] = os.environ) -> bool` — a datagram to
  `NOTIFY_SOCKET` (a path, or `@name` for an abstract one); False, quietly, when it is unset;
  `ready()`, `stopping()`; `watchdog_interval_s(env) -> float | None` — half `WATCHDOG_USEC`, only
  when `WATCHDOG_PID` is unset or ours; `async watchdog_loop(interval_s: float)` — `WATCHDOG=1`
  every interval, from the event loop, so a stuck loop sends none. *(Added 2026-10-08, at Task 19,
  for the controller's review:)* `child_env(env) -> dict[str, str]` — `env` without
  `NOTIFY_SOCKET`, `WATCHDOG_USEC` and `WATCHDOG_PID`, for a service's child processes. systemd
  255's own tools report their exit to an inherited `NOTIFY_SOCKET`: `systemctl show` sent
  `EXIT_STATUS=0` (seen on the Spark, 2026-10-08, when Task 19 first ran the gate's core under a
  notify socket). To systemd that is a message from a pid that isn't the service's, each time the
  gate reads a unit, four every 5 s. So Task 14's `units.unit_state` and Task 18's nvidia-smi call
  run their child with `env=child_env()`.
- `credentials.read_credential(name: str, env: Mapping[str, str] = os.environ) -> str` — the file
  `$CREDENTIALS_DIRECTORY/<name>`, one trailing newline dropped; refused when the variable or the
  file is missing, or the value is empty or holds anything but printable ASCII without spaces.
  `CredentialError`'s text names the credential, never its content.
  `read_header_credential(name) -> tuple[str, str]` — exactly one `Name: value` line.
  `parse_digests(text: str) -> dict[str, bytes]` — `<key name> <64 lowercase hex>` lines, `#`
  comments and blank lines skipped; a duplicate name or a malformed line refused by line number,
  its content never shown. `match_key(presented: str, digests: dict[str, bytes]) -> str | None` —
  SHA-256 of the presented key, compared with `hmac.compare_digest` against every digest, in full,
  whatever matches first. *(Added 2026-10-08, at Task 9's review, the controller's rulings:
  `match_key` returns None for a key no encoder takes, a lone surrogate, rather than raise an
  error whose text quotes it; and `read_credential_text(name, env) -> str` reads a credential of
  many lines, the key list and the key digests, whole, refused by name when missing, empty or
  blank, not UTF-8, or holding a control character other than a tab or a line break.)*
- `serve.QuietServer(uvicorn.Server)` — its `capture_signals` is a plain context manager that only
  yields: uvicorn 0.54.0's own (`server.py`) replaces any earlier handler for SIGINT and SIGTERM
  with its own, restores it on the way out and re-raises the signal, so with two servers in one
  loop the second's handler replaces the first's and the last re-raise kills the process by
  signal. `serve.TESTED_AGAINST = {"pypi:uvicorn": "0.54.0"}`. *(Qualified 2026-10-08, at Task 9's
  review: that is what two plain uvicorn servers do, seen on the Spark. Inside `run_servers`, whose
  loop handlers are set before any server starts and get every signal through asyncio's wakeup
  fd, uvicorn's own handling turned out harmless, so `QuietServer` is a defence there;
  `test_quiet_server_leaves_sigint_and_sigterm_alone` pins it.)*
- `serve.run_servers(pairs: list[tuple[ASGIApp, list[socket.socket]]], *, protocol: type,
  graceful_s: float) -> None` — one event loop; one `QuietServer` per pair, run with
  `serve(sockets=…)`, each with `log_config=None`, `access_log=False`, `server_header=False`,
  `date_header=False`, `proxy_headers=False`, `lifespan="off"`,
  `timeout_graceful_shutdown=graceful_s`; `loop.add_signal_handler` for SIGTERM and SIGINT, which
  sets `should_exit` on every server; `READY=1` once every server listens; the watchdog loop when
  `watchdog_interval_s()` gives one; `STOPPING=1` on the way out; returns, exit 0, when a signal
  has arrived and every server has stopped. *(Added 2026-10-08, at Task 9's review, the
  controller's ruling: `ws="none"` too, so an upgrade never leaves `protocol` for a WebSocket
  library's, which would serve the request without its uid or the header deadline.)* *(Added
  2026-10-08, at Task 19, for the controller's review, as Task 18's note says the gate needs:)*
  three keyword arguments, each optional, so a service's own tasks run in the servers' loop:
  `startup`, awaited before any server serves (a signal meanwhile means none does); `stopping`,
  called once as the stop begins, so an answer that waits can end rather than hold the stop for
  `graceful_s`; and `shutdown`, awaited once every server has stopped, whatever came before, a
  `startup` that failed included. The watchdog runs from the start, through `startup` and
  `shutdown`. Its test: `test_run_servers_runs_a_services_startup_and_shutdown_in_its_own_loop`.
  *(Added 2026-10-08, the controller's ruling, at Task 19's review:)* a signal during `startup`
  cancels it, rather than waiting for it, and `shutdown` still runs. `spark gate`'s comment beside
  the call says why cancelling `core.start()` is safe. Its test:
  `test_a_signal_during_startup_cancels_it`.

**Tests:**

`spark/tests/test_sockets.py`:

- `test_listen_fds_takes_systemds_named_sockets` — a subprocess given a TCP listener and an
  `AF_UNIX` listener as fds 3 and 4, with `LISTEN_PID` its own pid, `LISTEN_FDS=2`,
  `LISTEN_FDNAMES=front:status`: it reports `front` as `AF_INET` and `status` as `AF_UNIX`, and
  none of the three variables left in its environment.
- `test_listen_fds_refuses_another_processs_sockets` — `LISTEN_PID=1` → `SocketsError` naming
  `LISTEN_PID`.
- `test_listen_fds_refuses_a_count_and_names_that_disagree` — `LISTEN_FDS=2`,
  `LISTEN_FDNAMES=front` → refused.
- `test_a_tcp_socket_from_systemd_keeps_tcp_nodelay` — a TCP listener taken through `listen_fds`,
  served with asyncio's `create_server(sock=…)`: the accepted connection's socket has
  `TCP_NODELAY` set.

`spark/tests/test_protocols.py` (a real uvicorn on a short `AF_UNIX` path, and on TCP):

- `test_the_gate_receives_each_callers_uid` — skipped off Linux, with the reason *SO_PEERCRED is
  Linux's, and the gate runs only on the Spark*: an app that answers the scope's peer uid and pid,
  over the Unix socket, from this process, answers `os.getuid()` and `os.getpid()`.
- `test_peer_cred_refuses_off_linux` — with `sys.platform` patched to `darwin`,
  `make_protocol(peer_cred=True)` raises, naming `SO_PEERCRED`.
- `test_a_tcp_request_carries_no_peer_cred` — the same app over TCP answers `none`.
- `test_forwarded_headers_change_nothing` — through `run_servers`, an app that answers its
  `scope["client"]` and `scope["scheme"]`, sent `X-Forwarded-For: 203.0.113.9` and
  `X-Forwarded-Proto: https` from 127.0.0.1 → it still sees 127.0.0.1 over http. Seen failing
  first with uvicorn's default, which trusts those headers from loopback. *(Added 2026-10-07, at
  Task 3, the controller's ruling: pins `proxy_headers=False`, so no local process, `agent`'s
  included, can make the front or the gate see a forged address or scheme.)*
- `test_a_connection_that_never_sends_its_headers_is_closed` — `header_timeout_s=0.5`; a raw
  client sends `GET / HTTP/1.1\r\n` and nothing more: the server closes the connection within 2 s.
- `test_a_request_that_sends_its_headers_in_time_is_served` — the same timeout, headers sent at
  once: 200.
- `test_a_slow_body_after_timely_headers_is_served` — the same timeout, headers at once, then a
  body trickled over 1.5 s (three times the timeout) → 200 with the whole body read.

`spark/tests/test_sdnotify.py`:

- `test_sd_notify_sends_ready_watchdog_and_stopping` — a datagram socket at `NOTIFY_SOCKET`
  receives `READY=1`, `WATCHDOG=1` and `STOPPING=1`, in order.
- `test_notify_without_notify_socket_is_a_quiet_no` — returns False, raises nothing.
- `test_the_watchdog_interval_is_half_watchdog_usec_and_only_for_our_pid` — `WATCHDOG_USEC=30000000`
  → 15.0; with `WATCHDOG_PID=1` → None; unset → None.
- `test_the_watchdog_loop_pings_only_while_the_loop_runs` — interval 0.05 s: at least 3 pings in
  0.3 s; then a coroutine that blocks the loop for 0.3 s: no ping arrives during it.

`spark/tests/test_credentials.py`:

- `test_a_credential_is_read_from_its_directory_and_never_printed` — `llamaswap-key` holding
  `abc123\n` → `abc123`; holding `ab\x07c`, or `ab c`: `CredentialError` whose text holds
  `llamaswap-key` and not the value.
- `test_a_missing_or_empty_credential_is_refused_by_name` — no `CREDENTIALS_DIRECTORY`: the error
  names it; no file: names the credential; an empty file: names the credential.
- `test_the_header_credential_reads_one_header_line` — `Authorization: Bearer tk_x\n` →
  `("Authorization", "Bearer tk_x")`; two lines, or no colon: refused.
- `test_digests_parse_and_a_duplicate_name_is_refused_by_line_number` — a comment, `dan-mac
  <hex>`, `agent <hex>` → two entries; `agent` again on line 4 → refused, the text holding
  `line 4` and no hex; a 63-character digest → refused by its line.
- `test_match_key_compares_every_digest_and_returns_the_name` — the digests of `k1` (`dan-mac`) and
  `k2` (`agent`): `match_key("k2")` → `agent`; `hmac.compare_digest`, spied on, is called twice for
  it and twice for `k1`.
- `test_match_key_refuses_an_unknown_key` — `k3` → None; `""` → None.

`spark/tests/test_sockets.py` (serve):

- `test_run_servers_serves_two_apps_on_two_sockets_and_shuts_down_in_time` — two `AF_UNIX` sockets,
  two apps answering `a` and `b`, run in a subprocess: each answers; with a stream left open that
  never ends, SIGTERM ends the process within `graceful_s` (0.5) plus 1.5 s, with exit 0 (not
  killed by the signal), both servers stopped and `STOPPING=1` sent; SIGINT the same.
- `test_run_servers_says_ready_once_both_listen` — the `NOTIFY_SOCKET` stand-in receives exactly
  one `READY=1`, after both sockets answer.

*(Added 2026-10-08, at Task 9 and its review.)* Beside these:

- **New tests.** `test_listen_fds_refuses_an_fd_that_isnt_a_socket`,
  `test_sd_notify_reaches_an_abstract_socket`,
  `test_a_later_request_on_the_connection_gets_the_same_deadline`,
  `test_an_answered_request_cant_hold_its_connection_with_a_trickled_body`,
  `test_a_websocket_upgrade_stays_a_plain_request_on_its_connection` and
  `test_quiet_server_leaves_sigint_and_sigterm_alone`.
- **Tests that check more.**
  - The uid test also sends a WebSocket upgrade.
  - The forwarded test also finds no `server:` or `date:` header and no lifespan scope.
  - The shutdown test runs for SIGTERM and for SIGINT, with a request in flight that finishes in
    the graceful time.
  - The credentials tests cover a surrogate key and `read_credential_text`.
- **Four tests skip off Linux**, each for a Linux-only fact:
  - the uid test and `test_a_tcp_request_carries_no_peer_cred`: *SO_PEERCRED is Linux's, and the
    gate runs only on the Spark*;
  - `test_a_tcp_socket_from_systemd_keeps_tcp_nodelay`: `socket.socket(fileno=)` reads a socket's
    protocol only where `SO_PROTOCOL` exists, and the front runs only on the Spark;
  - `test_sd_notify_reaches_an_abstract_socket`: abstract Unix sockets are Linux's, as systemd is.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (the five modules missing).
- [ ] **Step 2:** the five modules; the tests pass, also on the Mac's shorter socket paths, where
  ~~the uid test skips~~ four tests skip (Task 52); `make test lint`, including Task 3's
  `TESTED_AGAINST` test, which
  now finds `protocols.TESTED_AGAINST`. *(Corrected 2026-10-08, at Task 9's review: four tests
  skip on the Mac, not one, each for a Linux-only fact, as the note under the tests lists them;
  and Task 3's test finds `serve.TESTED_AGAINST` too, both of them by name.)*
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/sockets.py spark/src/spark/protocols.py spark/src/spark/sdnotify.py \
  spark/src/spark/credentials.py spark/src/spark/serve.py spark/tests/test_sockets.py \
  spark/tests/test_protocols.py spark/tests/test_sdnotify.py spark/tests/test_credentials.py \
  website/how-to/updates.md
git commit -m "feat(spark): 🤖 systemd's sockets, each caller's uid, the watchdog and credentials for the new services" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 10 [Spark]: the gate's protocol, and the CLI's standard-library client

**Files:**

- Create: `spark/src/spark/gateproto.py`, `spark/src/spark/gateclient.py`,
  `spark/tests/test_gateclient.py`
- Modify: `spark/src/spark/paths.py`, `spark/tests/test_tested_against.py` (the import check gains
  `spark.gateclient`)
- *(Added 2026-10-08, at Task 10, the controller's rulings:)* Modify also
  `spark/tests/test_doctor.py`, whose stand-in llama-swap now answers at `paths.LLAMASWAP_URL`,
  since 127.0.0.1:9100 is no longer its default; and `spark/src/spark/cli.py` with
  `spark/tests/test_cli.py`, for `cli.main`'s catch of a `GateError` (below).

**Interfaces:**

- `paths` gains, each overridable by its variable: `GATE_STATUS_SOCKET`
  (`/run/local-ai/gate-status.sock`, `SPARK_GATE_STATUS`), `GATE_CONTROL_SOCKET`
  (`/run/local-ai/gate-control.sock`, `SPARK_GATE_CONTROL`), `GATE_STATE`
  (`/var/lib/local-ai/gate`, `SPARK_GATE_STATE`), `LAUNCH` (`/var/lib/local-ai/launch`,
  `SPARK_LAUNCH`), `WHISPER_TMP` (`/var/lib/local-ai/whisper-tmp`), `VALUES`
  (`/etc/local-ai/values.env`), `FRONT_URL` (`http://127.0.0.1:9100`); `LLAMASWAP_URL`'s default
  becomes `http://127.0.0.1:900`.
- `gateproto` — the gate's constants (the Global Constraints' values, and this plan's
  `GRACEFUL_S = 20` and `LLAMA_SWAP_HUNG_S = 10`): `MAX_REQUEST_BYTES =
  65536`, `REQUEST_TIMEOUT_S = 5.0`, `LOAD_CALL_TIMEOUT_S = 200.0`, `PING_EVERY_S = 1.0`,
  `GATE_DOWN_AFTER_S = 5.0`, `DRAIN_GRACE_S = 90.0` *(was ~~`30.0`~~ until 2026-10-08: past the
  unload's 60 s, Task 16's note)*, `QUIET_S = 60`, `APPLY_DEADLINE_S = 900`,
  `ACTIVITY_EVERY_S = 1.0`, `ACTIVITY_STALE_S = 3.0`, `SESSIONS_PER_UID = 8`, `SESSION_TTL_S =
  43200`, `REFUSAL_HISTORY = 50`, `NTFY_TIMEOUT_S = 5.0`, `BURST_WINDOW_S = 600`,
  `BACK_UP_AFTER_S = 60`, `RELEASE_AFTER_S = 300`, `AUTO_RELEASE_EVERY_S = 3600`,
  `NOTIFIER_EVERY_S = 300`, `APPLY_RENEW_S = 15`, `APPLY_LAPSE_S = 60`, `NOTIFIED_KEEP_S = 86400`,
  `SESSION_HOLD_RENEW_S = 60`. *(Added 2026-10-08, at Task 12's review, the controller's ruling:
  `UNLOAD_CALL_TIMEOUT_S = 60.0`, the gate's unload call, which Task 12's client uses. And, at
  Task 12's re-reviews: `STOPPING_EVERY_S = 15` and `STUCK_STOPPING_S = 300` (Task 16), and
  `PROGRESS_KINDS`, as the note under the route table says.)*
- `Route(socket: "status" | "control", method: str, path: str, callers: "front" | "users" |
  "owner" | "admin")` and `ROUTES`, the table below; message shapes as `TypedDict`s. JSON over
  HTTP/1.1 on the Unix sockets.

  | Socket | Route | Callers | Request → answer |
  |---|---|---|---|
  | status | `POST /v1/admit` | front | `{model, key, deadline, request_id}`, `deadline` in Unix seconds (`time.time()`), as every time in these messages → held until ready or refused; always `200`, `{ok: true, model}` or `{ok: false, code, status, message, retry_after_s}`; any other status is the gate's own failure *(2026-11-09, Task 44k, as built by the usage meter's Task 44c: `{ok: true, model, load_s}`, `load_s` a number only for the request that started the load, else null; the front reads a missing or bad one as null)* |
  | status | `GET /v1/front/events` | front | NDJSON, kept open: `{op: "hello", gate_started_at, applying: bool, lapse_s, models}` (a front that gets `applying` true holds every new request, as on `hold_all`, so a restarted front holds again; `lapse_s` is the hold's bound, `APPLY_LAPSE_S`, which `hold_all` carries too; `models` is the gate's model list, `[{name, roles, label, resident}]`, which the front serves from, Dan's decision of 2026-10-07), `{op: "state", ready, starting, draining, models}` (lists of model names, and the model list again; sent with `hello` and on every change, a registry re-read among them), `{op: "drain", model, drain_id, why}` (`why` one of `make-room`, `unload`, `idle`; and, added 2026-10-08, the controller's ruling at Task 13's review, `late_start` for Task 15's abort of a start past its deadline and `unknown` for a drain resumed with no why saved, both worded neutrally), `{op: "undrain", model, drain_id}`, `{op: "unloaded", model}`, `{op: "hold_all"}` and `{op: "release_all"}` (apply's restart), `{op: "ping", at}` every second *(2026-11-09, Task 44k, as built by the usage meter's Task 44c: each model-list entry also carries `engine`, its engine's name; the front copies it when it is a non-empty string and never requires it)* |
  | status | `POST /v1/front/inflight` | front | a whole snapshot, never a delta: `{seq, front_started_at, models: {name: {count, oldest_started_at, last_end_at, requests: [{key, started_at}]}}, draining}`, so `/v1/quiet` and apply's question can name each request's asker *(2026-11-09, Task 44k, as built: also `holding` and `at`, since Task 32's review, and, for the usage meter's Task 44e, `counting_off_since`, sent only while the front's usage rows aren't being written; `front_started_at` now also gives the gate's ledger the front's start. Those last two are optional and read leniently: absent, null or anything but a time is "not reported", never a refusal, while a bad `holding` or `at` is still a `400`)* |
  | status | `POST /v1/front/drained` | front | `{model, drain_id}` |
  | status | `POST /v1/front/busy` | front | `{model, drain_id}` — the front's answer to an idle drain that finds a request in flight; the gate unloads nothing |
  | status | `POST /v1/front/refused` | front | `{at, code, model, key, message}` — a refusal of the front's own (`model_not_found`, `too_many_requests`, `route_not_served`, `draining`), for *recent* and `refused` *(2026-11-09, Task 44k, as built by the usage meter's Task 44e: also `request_id`, optional, the request's own 16 hex; the gate's ledger keeps it beside the refusal, never the key, so a ledger row joins the front's usage row by it)* |
  | status | `GET /v1/status` | users | `StatusView`, filtered for the caller |
  | status | `POST /v1/sessions` · `POST /v1/sessions/{id}/renew` · `DELETE /v1/sessions/{id}` | owner | `{model, pid, label}` → `{id, expires_at}`; `spark-admin` may end any *(2026-10-15, the controller's ruling at Task 30's review: `model` is a name or a role, resolved as `/v1/load` resolves it; Task 19's note)* |
  | control | `GET /v1/status` | admin | the full `StatusView` |
  | control | `POST /v1/load` | admin | `{model}` → the confirmation's fields (`label`, `seconds`, `idle_min`, `command`), or a refusal; held up to `LOAD_CALL_TIMEOUT_S`, not `REQUEST_TIMEOUT_S` |
  | control | `POST /v1/unload` | admin | `{model}` → NDJSON in two steps: `{inflight: n}` at once, then `{unloaded: true}` once the drain is done and the model gone, or a refusal; unbounded, since a drain waits for the requests in flight |
  | control | `POST /v1/pin` · `DELETE /v1/pin/{model}` | admin | `{model, until}` (`until` null for no end); a pin that loads first is held up to `LOAD_CALL_TIMEOUT_S` |
  | control | `POST /v1/make-room/plan` · `POST /v1/make-room` | admin | `{size_gib}` or `{all: true}` → `{plan_id, plan}`, `plan` Task 5's `RoomPlan`; `{plan_id, for_s}` → `{unloaded, free_gib, hold_gib, until}`, unbounded, since it drains each model it unloads |
  | control | `POST /v1/release` | admin | `{room: bool, brake: bool}` — `spark make-room --done` sends room only, `make brake-release` brake only *(2026-10-15, the controller's ruling at Task 30's review: either flag may be left out, as false, and a release asking neither is refused; Task 19's note)* → `{room: {unused_gib, total_gib, next_label} \| null, brake: bool, reloading: [labels]}`, what each ended, with the fields its confirmation needs |
  | control | `GET /v1/quiet` | admin | → `{quiet_for_s, last_label, inflight: [{model, model_label, key_label, age_s}]}` (`last_label` the model that answered last) *(and, added 2026-10-15 at Task 32's review: `front_connected`, `holding`, `snapshot_at`; Task 18's note)* |
  | control | `POST /v1/drain-all` · `POST /v1/undrain-all` | admin | apply's hold, written to the gate's persisted state (`GateState.applying`, Task 13), so it survives the gate's own restart: the front holds every new request (`hold_all`, and `applying` in every `hello`), admission answers `restarting` at their deadlines, never `llama_swap_down`, and nothing unloads; requests in flight finish; ended by any of the ends the next rows name, each doing the same work |
  | control | `POST /v1/apply/renew` | admin | `{since}` → `{ok: true}` while that hold stands, `{ended: true}` once it has ended, so a renewal never starts a hold again *(corrected 2026-10-08, the controller's ruling, at Task 13's re-review: never starts again a hold that has ended; a renewal of a hold the gate doesn't know at all, as after a start fresh from a damaged state file, re-creates it: Task 18)*; `make apply` sends it every `APPLY_RENEW_S` (15 s) from `drain-all` to its end |
  | control | `POST /v1/apply/begin` · `POST /v1/apply/end` | admin | `{restarting: [units]}`, persisted with the hold, before the first restart; *end*, posted once llama-swap answers again, ends the hold. Every end — *end*, `undrain-all`, the gate seeing llama-swap answer again after a restart `begin` named, and a hold not renewed for `APPLY_LAPSE_S` (60 s), before `begin` as after — takes one path, once: it re-reads the registry, releases the hold (`release_all`), then queues the residents' reload ahead of anything else, in one step of the gate's loop, so no held request takes the load slot first, and sends `apply_restarted` when llama-swap did restart; a second end does nothing. So a `make apply` that died holds new requests for at most `APPLY_LAPSE_S` past its last renewal |
  | control | `GET /v1/logs/{model}?n=` | admin | `{lines: [...]}`, the engine's last lines, read with the gate's key; `{model}` a model's name or one of its roles, resolved as `spark load`'s argument is (*added 2026-10-07, at Task 6's re-review: the refusals name the role*) |
  | control | `POST /v1/canary` | admin | `{needle}` → `{found: [where]}`: whether the string is in the gate's state, its refusal history or launch's records, never what surrounds it (doctor's `--full`) |

  There is no cancel route: the front drops its admit call when its client goes, and the gate
  takes the dropped call as the cancel.

  *(Added 2026-10-08, the controller's rulings, at Task 10's review:)*
  - `POST /v1/make-room` answers as `/v1/unload` does: NDJSON, its head at once. Each model's
    drain sends a line as it begins, `{model, label, inflight}` (`gateproto.MakeRoomProgress`,
    which Task 7's `unloading` words). The result above comes last, so a gate that is down shows
    in time.
  - Every answer with a status other than 2xx, and a refusal sent as a stream's line, is
    `gateproto.GateRefusalBody`: `{message, code}`, never the front's `{"error": …}`.
    `/v1/admit` alone answers a refusal with 200 and `ok: false`.
  - A 2xx answer with nothing in it, such as a 204, reads as `{}`.
  - `/v1/quiet`'s `inflight` items are `gateproto.QuietInflight`.
  - *(Added 2026-10-08, the controller's ruling, at Task 10's re-review:)* `POST /v1/load` answers
    as `/v1/unload` does too: NDJSON, its head at once. As the load starts, it sends
    `{model, label, last_s}` (`gateproto.LoadProgress`, which Task 7's `load_started` words); a
    model already loaded sends none. The confirmation's fields come last. A gate that is down
    then shows within the CLI's 5 s, not after the load call's 210.
  - *(Added 2026-10-08, the controller's ruling, at Task 10's re-review, on its fix round 2:)* `POST /v1/pin` on a model that isn't loaded streams as `/v1/load`
    does: its head at once, the same `LoadProgress` line as the load starts, then
    `gateproto.PinConfirmation` (`{label, until, loaded_s, command}`, which Task 7's `pinned`
    words). A pin on a model already loaded answers once, with `PinConfirmation` alone. The CLI
    reads both through `stream()`, which reads a single answer as its one line.
  - *(Added 2026-10-08, the controller's rulings, at Task 10's second re-review:)* a load, or a pin that loads, that waits for the slot or for
    memory sends a `gateproto.WaitProgress` line as it starts waiting, and again whenever its
    reason changes, before its `LoadProgress`. The line carries the fields Task 7's `waiting` words
    its reason with: `{model, label, why, needed_gib, free_gib, loading_label,
    release_waits_for_dan, release_after_s}`, None where a reason has no use for one. So a queued
    load is never silent. `LoadConfirmation.seconds` is None for a model already loaded, as
    `messages.loaded` takes it.
  - *(Added 2026-10-08, the controller's rulings, at Task 12's re-reviews, in Task 12's
    `gateproto.py`:)*
    - `POST /v1/unload` and `POST /v1/make-room` also send a `gateproto.StoppingProgress`, `{kind,
      model, label}`, every `STOPPING_EVERY_S` (15 s) from the moment a model's unload call begins
      until `/running` shows it gone, the first 15 s after the call begins (Task 16). So
      `/v1/unload` is no longer two steps: its count, any `StoppingProgress` lines, then its
      result.
    - Every progress line carries a `kind`: `WaitProgress` `"waiting"`, `LoadProgress`
      `"loading"`, `UnloadCount` and `MakeRoomProgress` `"unloading"`, `StoppingProgress`
      `"stopping"` (`PROGRESS_KINDS`). The CLI tells lines apart by `kind`, never by their keys,
      since a `StoppingProgress`'s keys are a subset of a `MakeRoomProgress`'s, in the same stream.
      A line without one is the result, or a refusal in `GateRefusalBody`'s shape. *(Added
      2026-10-08, the controller's ruling, at Task 16's review: and `AfterLoadProgress`
      `"after_load"`, `{kind, model, label}`, sent once by an unload or make-room's drain that waits
      for its model's load to end; Task 16.)*

- `StatusView` (also `--json`'s shape, for 2b's menu bar): `schema` (1, raised when a field's
  meaning changes), `host`, `at`; `memory` (`total_gib`,
  `available_gib`, `brake_gib`, `warn_gib`, `above_brake_gib`, `reserve_gib`, `owed_gib`,
  `held_gib`, `free_for_a_load_gib`, `unaccounted_gib`); `models` (each: `name`, `label`,
  `resident`, `footprint_gib`, `state` — `ready`, `starting`, `draining`, `not_loaded` (and
  `stopping`, between `draining` and `not_loaded`: added 2026-10-08, the controller's ruling, at Task
  12's second re-review, an unload call begun and `/running` still listing the model) — `inflight`,
  `oldest_request_s`, `last_use`, `pinned_until`, `sessions`, `brake_mark` with `at` and
  `seen_gib` (None without a reading: the controller's ruling, at Task 14)); `waiting` (`key_label`, `model`, `waited_s`, `wait_s`, `why` — one of `WAITING_WHY =
  ("memory", "brake", "slot", "dan", "restart", "llama_swap")` (and `draining`, since 2026-10-08,
  the controller's ruling, at Task 15; and `swap_refused`, the controller's ruling, at Task 15's review, a wait to try again after
  llama-swap refused the load; and `ticket`, the controller's ruling, at Task 15's re-review, a wait while the gate settles a load ticket it
  couldn't withdraw); `paused` (`since`, `available_gib`,
  `releases_at`, `waits_for_dan`, `last_fired`, `last_released`) or null; `held` (`size_gib`,
  `until`) or null; `pins`; `sessions`; `recent` (`at`, `text`, `code`, `model`, `key_label`);
  `health` (`front`, `gate`, `brake` with `key_checked_at`, `llama_swap`, `ntfy` with
  `failing_since` and `dropped` (added 2026-10-08, the controller's ruling, at Task 14's review: what the full queue dropped since the gate
  started), `activity_age_s`, `unticketed_engines` — each engine (`{model, port, pid}`)
  that Task 8's `procs` finds on an engine port and whose pid no ticket's start recorded this boot,
  the evidence of a load around the gate — and `no_ticket_refusals`, the count of starts launch
  refused for want of a ticket since this boot, which is the backstop working, never a bypass);
  `applying` (`since`, `restarting`) or null; `problems`. *(Added 2026-10-08, at Task 10, the
  controller's ruling: each model also carries `pinned: bool`, and `pinned_until` is only the pin's
  end, null for a pin with no end, as Task 7's `pinned` confirmation takes it, so a pin with no end
  is never read as no pin.)* *(Added 2026-10-08, at Task 18:)* `health` also carries `damaged_at`
  and `damaged_kept_as` (Task 13's, while the damage is news) and `read_problems`. That is each
  reading the gate couldn't take at its last try, in words: `/proc`, nvidia-smi, a unit's `systemctl
  show`, launch's records, its own state's save. A failed read shows there; it never ends a loop.
  *(Added 2026-11-09, Task 44k, for the usage meter's Task 44e:)* on the control socket's view only,
  `health` also carries `counting`, `{front_off_since, ledger_off_since}`.
  *(Added 2026-10-14, the controller's rulings, at Task 29's review:)* `memory` gains
  `ceiling_gib`, `committed_gib`, `starting_gib` and `ceiling_binds`, all from the view's one
  reading, and its readings are null while the gate has none; each `waiting` row gains `free_gib`,
  its own group's figure; `paused` gains `problem`, why a hold file that still holds can't be read;
  and `read_problems` also takes the view's own read of the brake's start check.
- `gateclient.GateClient(path: Path, timeout_s: float)`: `get(route) -> dict`, `post(route, body:
  dict) -> dict`, `delete(route) -> dict`, `stream(route, body: dict | None = None) ->
  Iterator[dict]` (a `POST` when a body is given, for `/v1/unload`). `GateUnavailable` —
  no socket, a refused connection, or no answer within `timeout_s` (a socket systemd holds while
  the gate is down) *(added 2026-10-14, the controller's ruling, at Task 23's review: its `sent` is true once the connection was made
  and the request may have gone out, and its `__cause__` says whether it timed out, so `make
  brake-release` words its fallback for a gate that may be up, Task 23)*; `GateForbidden` — `EACCES` on connect, its text saying which group may;
  `GateRefused(status: int, body: dict)` — any other non-2xx answer. `http.client` with an
  `AF_UNIX` connect; nothing else imported.
  *(Added 2026-10-08, at Task 10 and the controller's rulings:)*
  - `GateError` is the three's base, and is raised itself for a 2xx answer, or a stream's line,
    that isn't a JSON object. ~~`timeout_s` may be None, for no timeout, as `spark unload`'s stream
    needs (Task 30).~~ *(Corrected 2026-10-08, the controller's ruling, at Task 10's review: None
    left the connection and the answer's head unbounded too, so `spark unload` would wait for ever,
    silently, on a socket systemd holds while the gate can't start.)* `timeout_s` always bounds the
    connection and the answer's head. `stream(route, body=None, *, then_s=...)` takes its own
    `then_s` for the reads after the head: `timeout_s` by default, and None waits as long as the
    gate streams. It returns a `GateStream`, whose `close()`, or the end of a `with` block, closes
    the connection, even before its first line.
  - Each error's text is one sentence. It says the socket's state and, where there is one, the
    next step, in Task 6's words. Root and `spark-admin`'s members get Dan's words (*On the Spark,
    `make doctor` shows what's wrong.*), and any other login gets `agent`'s (*`make doctor` on the
    Spark shows Dan what's wrong.*).
  - The text never holds what was sent, nor what the gate answered beyond its `message`. That
    `message` is shown only when it is one printable line of at most 2,000 characters, and a
    `GateRefused`'s repr shows only its status.
  - `cli.main` catches a `GateError` as it catches a `ValueError`: one line on stderr, exit 1,
    never a traceback.
  - `paths`' three without a named variable read `SPARK_WHISPER_TMP`, `SPARK_VALUES` and
    `SPARK_FRONT_URL`.
  - *(Added 2026-10-08, the controller's rulings, at Task 10's review:)*
    - A route holding a space, a control character or a character outside ASCII raises
      `GateInputError`, a `ValueError` too, worded as the name given at fault, before any
      connection.
    - The body is made before any connection, so one that can't be sent leaves none open.
    - A single answer over 1 MiB, or a stream's line over 64 KiB, ~~reads as `GateUnavailable`~~
      is a plain `GateError` *(corrected 2026-10-08, at Task 10's re-review, N5: the note below)*.
    - A 2xx answer with nothing in it reads as `{}`.
    - `GateForbidden` names the next step, by whether this account is in the socket's group (the
      group database) and whether this login has the group yet:
      - a member whose login began before it joined: log in again;
      - a member still refused: the socket's permissions are wrong, and `make doctor`;
      - anyone else, on the control socket: *that is Dan's command, which runs as Dan, not as
        agent*;
      - anyone else, on the status socket: *only spark-users' members can use it, and Dan decides
        who they are* (added at Task 10's re-review).
  - *(Added 2026-10-08, the controller's rulings, at Task 10's re-review:)*
    - An answer that stops short of its `Content-Length`, as from a gate that dies after its head,
      is `GateUnavailable` (*… its answer broke off*), never a success, an empty `{}` or a refusal.
      So is a stream cut off partway, its last chunk missing or its length short: `GateStream`
      reads with `read1`, which `http.client` doesn't let take a cut for an end, as its `readline`
      does.
    - An answer or a line past its bound is a plain `GateError`, not `GateUnavailable`: the gate
      is up and answering, so Task 23's direct release of the brake's hold never fires for it.
  - *(Added 2026-10-08, the controller's rulings, at Task 10's second re-review:)* an answer `http.client` can't parse (a status line that isn't
    HTTP, a header or chunk-size line too long) reads *… its answer wasn't one the client could
    read*, never an exception's class name.

**Tests** (`spark/tests/test_gateclient.py`; a standard-library stand-in server on a short
`AF_UNIX` path):

- `test_the_client_speaks_http_over_a_unix_socket` — `get("/v1/status")` returns the stand-in's
  `{"ok": true}`; `post("/v1/load", {"model": "coder"})` sends that JSON with
  `content-type: application/json` and returns the stand-in's echo.
- `test_a_missing_socket_reads_as_gate_unavailable` — a path that doesn't exist →
  `GateUnavailable` naming it.
- `test_a_socket_nobody_answers_times_out_as_gate_unavailable` — a listening socket that is never
  accepted, timeout 0.5 s → `GateUnavailable` within 2 s.
- `test_a_closed_socket_says_who_may_use_it` — `connect` raising `PermissionError` (patched) →
  `GateForbidden`, its text naming `spark-admin`.
- `test_a_refusal_comes_back_as_gate_refused_with_its_body` — the stand-in answers 403 with
  `{"message": "not yours"}` → `GateRefused(403, {"message": "not yours"})`.
- `test_a_stream_yields_each_line_as_json` — the stand-in streams three NDJSON lines → three dicts.
- `test_every_route_names_its_socket_and_callers` — every `ROUTES` entry's socket and callers are
  from their sets; the `front` routes are exactly the six the table gives, all on `status`.
- In `test_tested_against.py`, the import check now includes `spark.gateclient`.
- *(Added 2026-10-08, at Task 10 and the controller's rulings:)*
  - In `test_gateclient.py`: `test_a_socket_nobody_listens_on_reads_as_gate_unavailable`,
    `test_no_gate_error_carries_a_credential_or_a_response_body`,
    `test_the_next_step_is_dans_only_for_a_login_that_can_take_it`,
    `test_the_status_view_carries_the_plans_fields`,
    ~~`test_a_pin_with_an_end_and_one_without_read_as_spark_pin_words_them`~~
    `test_a_models_pin_round_trips_with_an_end_or_without` (renamed at Task 10's review: it now
    checks `ModelView`'s types and its JSON round trip) and
    `test_the_gates_paths_default_to_the_plans_and_each_variable_overrides_it` (since the review, it
    drops `SPARK_*` from the environment it reads the defaults in).
  - *(Added at Task 10's review:)*
    `test_a_gate_that_accepts_and_never_answers_is_unavailable_even_when_its_stream_may_wait`,
    `test_a_stream_waits_out_a_quiet_gate_only_when_told_to`,
    `test_closing_a_stream_closes_its_connection_even_before_its_first_line`,
    `test_an_empty_2xx_answer_reads_as_an_empty_object`,
    `test_a_route_that_cant_be_sent_is_refused_as_the_callers_before_connecting`,
    `test_a_body_that_cant_be_sent_is_refused_before_connecting` and
    ~~`test_an_answer_or_a_line_past_its_bound_reads_as_gate_unavailable`~~
    `test_an_answer_or_a_line_past_its_bound_is_a_gate_error_not_a_gate_thats_down` (renamed at the
    re-review, N5); and `test_a_closed_socket_says_who_may_use_it` checks each case's next step.
  - *(Added at Task 10's re-review:)*
    `test_an_answer_that_stops_short_of_its_length_reads_as_gate_unavailable` (a head alone, a whole
    object short of its length, half a body, half a refusal) and
    `test_a_stream_cut_off_partway_reads_as_gate_unavailable_not_its_end` (no last chunk, a chunk cut
    short, a length cut short); the routes test pins `MakeRoomProgress`'s and `LoadProgress`'s
    keys, and since the fix for the pin's ruling `PinConfirmation`'s.
  - *(Added 2026-10-08, the controller's rulings, at Task 10's second re-review:)*
    `test_an_answer_the_client_cant_read_is_worded_never_named`; the routes test pins
    `WaitProgress`'s keys and `LoadConfirmation.seconds`' type; the bounds test's over-long line is
    exactly one byte past the bound, so an off-by-one fails it.
  - In `test_cli.py`: `test_a_gate_error_is_one_plain_line_never_a_traceback`, for each of the
    three errors.
  - In `test_doctor.py`: the stand-in's address follows `paths.LLAMASWAP_URL`.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (the modules missing).
- [ ] **Step 2:** `paths`, `gateproto`, `gateclient`; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/paths.py spark/src/spark/gateproto.py spark/src/spark/gateclient.py \
  spark/tests/test_gateclient.py spark/tests/test_tested_against.py
git commit -m "feat(spark): 🤖 the gate's protocol, and a standard-library client for the CLI" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 11 [Spark]: tickets, and spark launch starts nothing without one

**Files:**

- Create: `spark/src/spark/tickets.py`, `spark/tests/test_tickets.py`
- Modify: `spark/src/spark/launch.py`, `spark/src/spark/admission.py` (its docstring: the
  zero-wait backstop), `spark/tests/test_launch.py`; and what reads Phase 1's single refusal
  record: `spark/src/spark/status.py` (its `refused` line reads the newest `refusals/<model>.json`
  under `paths.LAUNCH` until Task 29 rewrites it), `spark/tests/test_status.py` (its two refusal
  fixtures written the new way) and `spark/tests/test_cli.py` (its `main_launch` test reads
  `read_refusal(launch, model)`)
- *(Added 2026-10-08, at Task 11's review, the controller's ruling:)* `spark/src/spark/doctor.py`,
  its docstring only: its sentence on "the last refusal record" became untrue with this task's
  per-model records. The rest of doctor stays Phase 1's until Task 33 rewrites it.

**Interfaces:**

- `tickets.issue(folder: Path, model: str, deadline: float, *, now: float, footprint_gib: float,
  available_gib: float, boot_id: str) -> str` — `<folder>/tickets/<model>.json`, `{model, id,
  issued_at, deadline, nonce, boot_id, footprint_gib, available_gib}` (the admitted footprint,
  which rule 9 admitted, as plan.md's rule 5 says, never the cold load; and `MemAvailable` at
  admission), written whole, mode `0600`; it returns the ticket's `id`.
- `tickets.claim(folder: Path, model: str, now: float) -> Claim(ok: bool, code: str | None, why:
  str, ticket: dict | None)` — renames the ticket to a name of its own before reading it, so only
  one claim of a ticket can win; codes `no_ticket` (none, damaged, or another model's) and
  `ticket_expired` (`deadline < now`). The ticket leaves `tickets/` whatever the outcome.
  *(Corrected 2026-10-08, at Task 11's review, the controller's ruling:)* `tickets.claim(folder:
  Path, model: str, now: float, *, boot_id: str)`. `no_ticket` covers none; damaged (not JSON, not
  an object, a field missing or of the wrong type, a number that isn't finite or is an int too large
  for a float, over `RECORD_MAX_BYTES`, nested too deep); not a regular file (a link, a FIFO, a
  folder: read without following a link or waiting on a FIFO); owned by an account other than
  launch's (the gate and launch both run as `spark`); or another model's. `ticket_expired` covers
  `deadline < now` **or another boot's `boot_id`**, since a boot can set the wall clock back. A
  claim first sweeps up the claimed copies (`.<model>.json.claim-<pid>-<hex>`) whose launch is no
  longer running, killed between its rename and its removal, never one whose launch still runs.
- `tickets.mark_started(folder, ticket, now)` — launch, just before its exec, writes the claimed
  ticket with `started_at` and `pid` (launch's own, which the engine keeps across the exec) to
  `<folder>/started/<model>.json`, which the brake reads as a load in progress while the gate's
  record is stale (Task 23), and the gate reads for the bypass check (Task 15)
  *(corrected 2026-10-08, at Task 11's review, the controller's ruling: the brake reads it always,
  in the union with the gate's record, bounded as Task 23 says; the gate counts it for the bypass
  check only as Task 18 bounds it; an engine can write `started/`, so neither trusts a record
  whole)*. *(Added 2026-10-14, the controller's ruling, at Task 23:)* the record also holds
  `start_time`, launch's own start time (`procs.start_time` of its pid, in clock ticks since boot),
  which the engine keeps, since it is exec'd in place: the brake matches the engine's exactly, and
  dates the load by the boot's clock, never the wall clock, ~~so a clock stepped since the record no
  longer makes the brake reject it~~ *(narrowed 2026-10-14, the controller's ruling, at Task 23's review: so the brake's own check of
  the engine survives a stepped clock; `tickets.started` still passes over a record dated ahead of
  now, or more than 360 s old by the wall clock, so a clock stepped back, even by a second, drops a
  record just written, the stricter way)*. `tickets.started` passes over a record whose `start_time` isn't
  whole ticks from 0; a record from before it, with none, still reads, and the brake judges it by
  its age, the stricter way. `tickets.started(folder, *, now, boot_id) -> list[dict]` — only records of this boot,
  started within `STARTED_EXPIRES_S` (360, a literal here: twice the 180 s `healthCheckTimeout`,
  which Task 12's test ties to `render.HEALTH_CHECK_TIMEOUT_S`), so a stale record can't weaken the
  brake's watch; `tickets.clear_started(folder, model)`. A record is cleared on every outcome:
  launch clears it when its exec fails, and a refused start writes none; the gate clears it when the
  load is ready, has failed, or, after `UNKNOWN`, once `/running` shows it ready or gone (Task 15).
  *(Added 2026-10-08, at Task 11's review, the controller's ruling:)* `started()` passes over a
  record that isn't a whole one of `spark`'s under its own model's name, and one dated after `now`;
  it raises `OSError` only for a folder it can't read, and `clear_started` for any failure but a
  record already gone. Their callers (Tasks 15, 18 and 23) catch `OSError`: the brake reads no
  record as no load in progress, the stricter way; a record left uncleared stops counting 360 s
  after its start.
- `tickets.withdraw(folder: Path, model: str) -> bool` — the gate removes one it issued that wasn't
  used.
- `launch.main_launch(argv, *, registry: Path = paths.REGISTRY, state: Path = paths.STATE, launch:
  Path = paths.LAUNCH, hf_home: str = render.HF_HOME, clock: Callable[[], float] = time.time) ->
  int` — in this order: the registry loads (else refused `registry`); the model is known (else exit
  2); its ticket is claimed; the brake's hold (`held_by_brake`); Phase 1's zero-wait fit (`no_fit`);
  every file the model's `source` names exists under `hf_home` (`not_downloaded`, its reason naming
  `make pull`); its refusal record cleared; `tickets.mark_started`; its `oom_score_adj`; exec, with
  every `LLAMASWAP_KEY_*` variable dropped. A refusal exits 3, prints `spark: not starting <model>:
  <reason>` on stderr and records it. Never a sleep or a retry. *(Corrected 2026-10-08, at Task 11's
  review, the controller's ruling:)* first, run as root, it exits 3 with one stderr line, before
  anything is read or written in launch's folder, and records nothing (root never writes through a
  path `spark` controls; `tickets.write_whole` refuses root too); after `tickets.mark_started`, a
  record that can't be written is refused `start_unrecorded`, since a start neither the brake nor
  the gate could see doesn't happen; at the exec, an exec that raises clears the `started/` record
  and is refused `exec_failed`. A refusal records it (all but the root refusal). The codes launch
  records are eight: `registry`, `no_ticket`, `ticket_expired`, `held_by_brake`, `no_fit`,
  `not_downloaded`, `start_unrecorded` and `exec_failed`; `held_by_brake` and `no_fit` keep Phase
  1's words.
- `launch.record_refusal(launch: Path, model, code, reason)`, `read_refusal(launch, model) -> dict
  | None`, `clear_refusal(launch, model)` — `<launch>/refusals/<model>.json`, `{at, model, code,
  reason}`, written whole. Phase 1's single `last-refusal.json` goes.
- *(Added 2026-10-08, at Task 11's review, the controller's ruling:)* the helpers later tasks reuse
  rather than re-implement: in `tickets`, `write_whole(path, data)` (whole, `0600`, root refused),
  `read_record(path, *, own)` (no link, no waiting, a regular file of at most `RECORD_MAX_BYTES`,
  with `own` one this account owns), `record_path(folder, kind, model)` (a name that isn't a model's
  refused), `RECORD_MAX_BYTES`, `NO_TICKET_WHY`, `TICKETS` and `STARTED`; in `launch`, `REFUSALS`,
  `check_refusal(launch, model)` (Phase 1's, now per model: the record, or what's wrong with it) and
  `newest_refusal(launch)`, status's interim reader, which Task 29 deletes with status's interim
  docstring note.

**Tests** (`spark/tests/test_launch.py` and `spark/tests/test_tickets.py`; `execvpe` replaced):

- `test_launch_refuses_without_a_ticket_and_records_why` — the fixture registry, room to fit, no
  hold, no ticket → exit 3; stderr `spark: not starting coder: no admission ticket from the gate`;
  `refusals/coder.json` with code `no_ticket`; no exec.
- `test_a_ticket_is_used_up_by_one_start` — `issue(…, "coder", deadline=now+60, …)` → exec
  called, the ticket gone from `tickets/` and kept under `started/` with its footprint, its
  `MemAvailable`, its `started_at` and launch's pid; a second launch → `no_ticket`.
- `test_a_refused_start_leaves_nothing_started` — a ticket and a hold → `held_by_brake`, and
  `started/` empty.
- `test_clear_started_removes_the_record` — `mark_started` then `clear_started` → `started()` is
  `[]`.
- `test_a_failed_exec_clears_its_started_record` — `execvpe` raising `OSError` → `started/` empty,
  exit 3.
- `test_started_ignores_old_and_other_boots_records` — a record 361 s old, and one with another
  `boot_id` → neither returned; one 10 s old of this boot → returned, with its `pid` and the
  ticket's `footprint_gib`.
- `test_two_claims_at_once_win_once` — two processes claim one ticket at once: exactly one `ok`.
- `test_an_expired_ticket_starts_nothing` — deadline `now − 1` → `ticket_expired`; the file gone.
- `test_a_ticket_for_another_model_starts_nothing` — a ticket for `embed`; launching `coder` →
  `no_ticket`; `embed`'s ticket still there.
- `test_a_damaged_ticket_starts_nothing` — `{` in the file → `no_ticket`; the file gone.
- `test_launch_keeps_the_hold_check_as_a_backstop` — a ticket and a hold → `held_by_brake`; the
  ticket used up.
- `test_launch_keeps_a_zero_wait_fit_check` — a ticket, 30 GiB available, the coder's 28, reserve
  24 → `no_fit`, with Phase 1's reason text.
- `test_launch_refuses_not_downloaded_naming_make_pull` — a ticket, room to fit, the model's file
  missing under `hf_home` → `not_downloaded`, the reason holding `make pull`.
- `test_engines_lose_the_internal_keys_too` — `LLAMASWAP_KEY_FRONT`, `LLAMASWAP_KEY_GATE`,
  `LLAMASWAP_KEY_BRAKE` and `PATH` set → the exec'd environment holds `PATH` and none of the three.
- `test_launch_never_waits` — `time.sleep` patched to raise: no launch path calls it.
- `test_refusal_records_are_one_per_model` — refusals for `coder` and `embed` → two files;
  `read_refusal(…, "coder")` is `{at, model: "coder", code, reason}`.
- `test_withdraw_removes_an_unused_ticket` — `issue` then `withdraw` → True, the file gone;
  again → False.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (`spark.tickets` missing; launch starts
  without a ticket).
- [ ] **Step 2:** `tickets.py` and launch; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/tickets.py spark/src/spark/launch.py spark/src/spark/admission.py \
  spark/tests/test_tickets.py spark/tests/test_launch.py spark/src/spark/status.py \
  spark/tests/test_status.py spark/tests/test_cli.py spark/src/spark/doctor.py
git commit -m "feat(spark): 🤖 spark launch starts a model only with the gate's ticket" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

*(Corrected 2026-10-08, at Task 11's review, the controller's ruling: the `git add` line gains
`spark/src/spark/doctor.py`, as the commit `e0b1daf` staged it.)*

***

### Task 12 [Spark]: the gate's async llama-swap client, and a v257 stand-in for the tests

**Files:**

- Create: `spark/src/spark/llamaswap_async.py`, `spark/tests/fake_llamaswap.py`,
  `spark/tests/test_llamaswap_async.py`
- Modify: `spark/src/spark/render.py` (`HEALTH_CHECK_TIMEOUT_S = 180`, used by the rendered config,
  so the gate's load timeout has its constant before Task 19), `spark/tests/test_render.py`
- *(Added 2026-10-08, at Task 12's review, the controller's ruling:)* Modify:
  `spark/src/spark/gateproto.py` (`UNLOAD_CALL_TIMEOUT_S`), `spark/tests/test_tested_against.py`
  (its set names `spark.llamaswap_async` and `fake_llamaswap`, and its guard on the stand-in's
  existing goes, so a stand-in moved or renamed fails there rather than leaving the check).
  *(Added 2026-10-08, at Task 12's re-review, the controller's ruling:)* `gateproto.py` gains
  `STOPPING_EVERY_S` and `StoppingProgress` (Task 16's corrected drain), and
  `spark/tests/test_gateclient.py` checks the shape with the other progress lines.

**Interfaces:**

- `AsyncLlamaSwap(base_url: str, key: str, *, load_timeout_s: float)` — one `httpx.AsyncClient`,
  `trust_env=False`, `follow_redirects=False`, the key only in `Authorization: Bearer`; the gate
  builds it with `load_timeout_s = load_timeout_for(render.HEALTH_CHECK_TIMEOUT_S)`.
- `load_timeout_for(health_check_timeout_s: float) -> float` — the load's deadline plus 20 s: the
  5 s llama-swap takes to kill a stuck start, and a margin (`gateproto.LOAD_CALL_TIMEOUT_S`, 200,
  for 180).
  - `async running() -> list[Running]` — v257's shape checked, as Phase 1's client does.
  - `async load(model) -> LoadOutcome` — `GET /upstream/<model>/health`, read timeout
    `load_timeout_s`; `LoadOutcome.READY`; `LoadOutcome.failed(status, text)` with the body's
    text; `LoadOutcome.UNKNOWN` on a timeout or a dropped call, so the caller keeps the load
    counted as starting.
  - `async unload(model) -> None` — `POST /api/models/unload/<model>`.
  - `async last_lines(model, n: int = 20, read_s: float = 1.0) -> list[str]` —
    `GET /logs/stream/<model>` read for `read_s`, then closed; its last `n` lines, every
    non-printable character escaped.
  - Errors: Phase 1's `LlamaSwapUnreachable` and `LlamaSwapAnswered`.
  - `TESTED_AGAINST = {"llama-swap": "v257"}`.
- `fake_llamaswap.FakeLlamaSwap(keys: set[str], models: list[str])` — an ASGI app with a
  controller: `script_start(model, delay_s=0.0, outcome="ready" | "exited" | "timeout")`,
  `set_state(model, state)`, `stream(model, chunks, delay_s)`, `log(model, lines)`, and what it
  saw (`requests`, with their headers). It answers as v257's source does: `/running`'s shape and
  states; `GET /upstream/<m>/health` synchronous, ending 200 once ready, or 500 with
  `upstream command exited prematurely` or `health check timed out`; `POST
  /api/models/unload/<m>` returning `OK` once stopped, cutting that model's streams in flight and
  failing its waiters with 500 `group: model unloaded`; the inference routes streaming SSE; ten
  requests per model, the eleventh a 429 with `Retry-After: 1` and code `concurrency_limit`; 401
  without a key it knows; `GET /health` unkeyed. `serve_fake(fake)` — an async context manager
  running it on a real uvicorn at 127.0.0.1:0 and yielding its URL. `TESTED_AGAINST =
  {"llama-swap": "v257"}`; each behaviour cites, in a comment, the line of llama-swap v257's own
  source (at tag `v257`, commit `f00d375`) it copies. The session's notes,
  `.superpowers/sdd/phase-1/llamaswap-v257-gate-research.md` §4–§8, point to those lines, but the
  file is git-ignored, so a comment in the public repo cites llama-swap's source, never the notes.

**Tests** (`spark/tests/test_llamaswap_async.py`, against `serve_fake`):

- `test_running_reads_v257s_shape` — Gemma ready, the coder starting →
  `[Running("gemma", "ready"), Running("coder", "starting")]`; a body without `running` →
  `LlamaSwapAnswered`.
- In `test_render.py`: `test_health_check_timeout_is_180` — the rendered config's
  `healthCheckTimeout` is `render.HEALTH_CHECK_TIMEOUT_S`, 180, and `tickets.STARTED_EXPIRES_S` is
  twice it (Task 11's literal 360).
- `test_the_load_timeout_is_the_deadline_plus_20` — `load_timeout_for(180)` is 200, which is
  `gateproto.LOAD_CALL_TIMEOUT_S`.
- `test_load_waits_past_every_other_timeout` — a start of 1.0 s, `load_timeout_s` 3 → `READY`.
- `test_a_load_call_that_times_out_reads_as_unknown_not_failed` — a start of 1 s,
  `load_timeout_s` 0.2 → `UNKNOWN`.
- `test_a_failed_start_reads_as_failed_with_its_text` — `outcome="exited"` → `failed(500, …)`, the
  text holding `upstream command exited prematurely`.
- `test_unload_returns_once_the_engine_is_gone` — a stop of 0.3 s → returns after at least 0.3 s,
  and `/running` no longer lists the model.
- `test_last_lines_reads_a_bounded_tail_and_closes` — fifty history lines, then a stream left open
  → the last twenty, within 0.6 s; an escape character arrives escaped.
- `test_no_redirect_is_followed_with_the_key` — the fake answers 302 to a stand-in that records
  headers: the stand-in sees nothing; the client raises `LlamaSwapAnswered`.
- `test_an_environment_proxy_is_ignored` — `HTTP_PROXY` pointing at a recording stand-in: it
  records nothing, and the call reaches the fake.
- `test_the_stand_in_answers_as_v257_does` — no key → 401; an eleventh request for one model →
  429, `Retry-After: 1`, code `concurrency_limit`; an unload during a stream ends the stream early;
  a waiter for a starting model gets 500 `group: model unloaded` when it is unloaded.

*(Amended 2026-10-08, at Task 12's review and its fix round 1, the controller's rulings. The
interfaces and tests above stand, as these change them:)*

- **`AsyncLlamaSwap(base_url: str, key: str, *, load_timeout_s: float, call_timeout_s: float =
  gateproto.LLAMA_SWAP_HUNG_S)`.**
  - `call_timeout_s` bounds every call's connect, write and pool wait, `running()` as a whole, and
    how long `last_lines` waits for its head.
  - `load_timeout_s` bounds `load()` as a whole, its read included. `unload()` has a bound of its
    own, `gateproto.UNLOAD_CALL_TIMEOUT_S`, 60 s (*Global Constraints*).
  - A key that is empty or isn't printable ASCII is refused before anything is sent, and the error
    doesn't name it.
  - `aclose()` and `async with`. The gate closes the client when it shuts down (Task 19).
- **`load()`.**
  - `failed(status, text)` covers every answer but a 200: a 500 from a start that failed or was
    aborted, and also llama-swap's own refusals (3xx, 401, 404, 429).
  - Its text is the body decoded with `backslashreplace`, every non-printable character escaped,
    then its head, at most `FAILED_TEXT_MAX` (2048) characters, the last of them `…` when it was cut.
  - ~~`LoadOutcome.UNKNOWN`~~ `LoadOutcome.unknown(why)` comes from any timeout or error of httpx's,
    a call never sent included, and from an answer over 1 MiB. `why` is one of `timeout`,
    `refused`, `dropped`, `too big` and `unreadable`, for the gate's journal. Elsewhere in this plan,
    *`UNKNOWN`* means an outcome of that kind.
  - `load()` raises neither of Phase 1's errors. The other calls turn every error of httpx's into
    one of them, raised from None: an answer they can't decode is `LlamaSwapAnswered`.
  - *(Added 2026-10-08, at Task 12's re-review, the controller's ruling:)* `LlamaSwapNotSent`, a
    `LlamaSwapUnreachable`, for a call that never had a connection (httpx's `ConnectError`,
    `ConnectTimeout` or `PoolTimeout`), so nothing was sent. Task 16's drain needs it: an unload
    never sent leaves the model loaded, and one sent is taken to the end by v257.
    *(Added 2026-10-08, at Task 12's second re-review:)* `running()` may raise either for a
    connection not made in time, since its whole call has the same bound as its connection;
    `unload()` and `last_lines()` always tell.
- **The stand-in's controller** gains:
  - `script_stop(model, delay_s)`;
  - `canned(method, path, status, body, headers)`, a test's hook that answers before any key is
    checked, and is never v257's behaviour;
  - `reserved(model)` and `tails(model)`;
  - `close()`, `serve_fake`'s end: v257's shutdown without its 30 s drain, every engine stopped;
  - `restart(down_s)`: llama-swap restarted on the same port, nothing listening for `down_s`, then
    serving again with every engine stopped and its logs empty, as v257 starts (Tasks 17, 18 and
    32 need it);
  - `stream(model, chunks, delay_s, drop_after=n)`: the connection dropped after `n` chunks, the
    response never finished, a test's hook for a llama-swap that dies mid-stream (Task 21).
- **The stand-in's v257 behaviours** gain:
  - `/running` sorted by model (`internal/server/api.go:363`);
  - the deadline's text in Go's duration, `health check timed out after 3m0s`;
  - a stream whose engine an unload kills ends cleanly, only early, with no `[DONE]`
    (`internal/process/process_command.go:492-507`).

  Its docstring lists what it leaves out, among them the stall of every model's requests while a
  stop runs (`internal/router/base.go:113-133`, 498-505), and the end of a ready engine's streams at
  SIGTERM rather than at the stop's end.
- **Tests:**
  - `test_running_reads_v257s_shape`: `gemma-4-26b-a4b` ready, then `qwen3.6-35b-a3b` starting, in
    that order. v257 sorts the list, so "gemma" and "coder" would come back with the coder first.
  - `test_load_waits_past_every_other_timeout`: `call_timeout_s` is 0.5.
  - `test_no_redirect_is_followed_with_the_key`: `running`, `unload` and `last_lines` raise
    `LlamaSwapAnswered`, and `load` returns `failed(302, "")`.
  - `test_a_failed_start_reads_as_failed_with_its_text` checks the 2 KiB cap too.
  - Added: `test_the_key_goes_only_in_its_header`;
    `test_a_call_nothing_answers_is_unreachable_and_a_load_is_unknown` (`refused`, and `dropped`
    for a call dropped unanswered); `test_unload_waits_its_own_bound` (a timeout leaves the model
    `stopping` in `/running`); `test_a_load_whose_answer_cant_be_read_is_unknown` and
    `test_an_answer_it_cant_read_is_answered_never_httpxs_own` (a body its `Content-Encoding`
    doesn't fit, and one over 1 MiB); `test_a_restart_serves_the_same_port_with_every_engine_stopped`;
    `test_the_stand_in_can_drop_a_stream_mid_way`.
  - *(Added 2026-10-08, at Task 12's re-review:)* `test_unload_waits_its_own_bound` also checks
    `gateproto.DRAIN_GRACE_S > gateproto.UNLOAD_CALL_TIMEOUT_S`, and that a timed-out unload isn't
    `LlamaSwapNotSent`; `test_a_call_nothing_answers_is_unreachable_and_a_load_is_unknown` checks
    that a refused call is.
  - *(Added 2026-10-08, the controller's rulings, at Task 12's second re-review:)*
    - `test_a_connection_not_made_in_time_sent_nothing_either`: a `PoolTimeout` (a pool of one, held
      by a slow unload) and a `ConnectTimeout` (a transport that never connects) are each
      `LlamaSwapNotSent` for `unload` and `last_lines`, and unknown (`timeout`) for a load. Each
      fails against `_NO_CONNECTION = (ConnectError,)`.
    - `gateproto.py` changes with Tasks 16 and 30's rulings, checked in `test_gateclient.py`:
      - every progress line carries a `kind` (`PROGRESS_KINDS`: `waiting`, `loading`, `unloading`,
        `stopping`), and no result line does;
      - `UnloadCount` gains it too;
      - `ModelState` gains `stopping`;
      - `STUCK_STOPPING_S = 300`.
    - `DRAIN_GRACE_S`'s comment says it runs from "drained" to the moment the unload call begins;
      the `> UNLOAD_CALL_TIMEOUT_S` check stays, as a sanity bound.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (the modules missing).
- [ ] **Step 2:** the client and the stand-in; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:** *(Amended 2026-10-08, at Task 12's review: fix round 1
  committed `spark/src/spark/gateproto.py` and `spark/tests/test_tested_against.py` with these,
  under its own message, `fix(spark): 🤖 …`; fix round 2, at the re-review,
  `spark/tests/test_gateclient.py` too.)*

```bash
git add spark/src/spark/llamaswap_async.py spark/tests/fake_llamaswap.py spark/tests/test_llamaswap_async.py \
  spark/src/spark/render.py spark/tests/test_render.py spark/src/spark/gateproto.py \
  spark/tests/test_tested_against.py spark/tests/test_gateclient.py
git commit -m "feat(spark): 🤖 the gate's async llama-swap client, tested against a v257 stand-in" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 13 [Spark]: the gate's state, kept across restarts

**Files:**

- Modify: `spark/src/spark/hold.py` (the hold's new fields, which the brake writes in Task 23 and
  the gate reads from Task 17)
- Create: `spark/src/spark/brakeevents.py`, `spark/tests/test_brakeevents.py`,
  `spark/src/spark/gate/__init__.py`, `spark/src/spark/gate/state.py`,
  `spark/tests/test_gate_state.py`

**Interfaces:**

- `ModelRecord(name: str, footprint_gib: float, loaded_at: float, load_fall_gib: float | None,
  fall_flagged: bool, rss_anon_at_load_gib: float | None, last_use: float, state: str)` —
  `footprint_gib` is the registry's at load, never a newer one's; `state` is `starting`, `ready` or
  `draining`.
- `Pin(model: str, until: float | None, by_uid: int)`; `Session(id: str, uid: int, pid: int, model:
  str, label: str, started_at: float, renewed_at: float)`; `RoomHold(size_gib: float, until: float
  | None, boot_id: str, created_at: float, unloaded: list[str])`; ~~`BrakeMark(model: str, at: float, seen_gib: float)`~~ `BrakeMark(model: str, at: float,
  seen_gib: float | None)` *(since 2026-10-08, the controller's ruling, at Task 14: None without a
  reading of where the marked load started)*; `RefusalRecord(at: float, model: str, key: str | None, uid: int | None, code:
  str, message: str)`.
- `GateState(models: dict[str, ModelRecord], pins: dict[str, Pin], sessions: dict[str, Session],
  room_hold: RoomHold | None, brake_marks: dict[str, BrakeMark], last_auto_release_at: float | None,
  brake_events_after: tuple[str, int] | None *(a (boot id, seq, at) since 2026-10-08, the controller's ruling,
  at Task 13's review; annotated here at its re-review)*, notified: dict[str, float], notify_failing_since:
  float | None, refusals: deque[RefusalRecord] (maxlen REFUSAL_HISTORY), applying: ApplyHold | None,
  *(and, since 2026-10-08, the controller's ruling, at Task 14's re-review, `late_alerts: list[LateAlert]`, the high alerts held to send late,
  pruned at `NTFY_LATE_KEEP_S` on every save: Task 14)*
  ticketed: dict[str, Ticketed], clean_shutdown: bool, saved_at: float, boot_id: str)`;
  `ApplyHold(since: float, by_uid: int, renewed_at: float, begun_at: float | None, restarting:
  list[str], ended: bool)` — apply's hold, saved like the rest, so a gate restarted inside an apply
  still holds; `ended` makes a second end do nothing; `Ticketed(model:
  str, pid: int, ticket_id: str, at: float)` — each engine a ticket started this boot.
  *(Added 2026-10-08, at Task 11's review, the controller's ruling: `GateState` also keeps `issued:
  dict[str, str]`, each model's ticket id for the load the gate issued it for this boot, saved
  before the load call (Task 15) and dropped once its `started/` record has moved into `ticketed` or
  the load has failed or gone; `restore` drops another boot's. Task 18's bypass check counts a
  `started/` record as ticketed only when its `id` is there, since an engine can write `started/`.)*
  *(Added 2026-10-08, the controller's rulings, at Task 17:)* `RoomHold` gains `total_gib: float |
  None = None`, the size the hold was set at, since Dan's loads shrink `size_gib` (None, a hold saved
  before it, reads as `size_gib`); `GateState` gains `recent: deque[RecentRecord]`, the gate's events
  for *recent* that aren't refusals, `RecentRecord(at, kind, text, model, uids)`, the newest
  `RECENT_HISTORY` (50), dropped once `RECENT_KEEP_S` (a day) old on every save, and
  `resident_reloads: dict[str, float]`, each resident's last automatic reload after a crash, an
  aborted start or an unknown unload, dropped once `RESIDENT_RELOAD_EVERY_S` (an hour) old on every
  save. Both stay across a reboot, bounded by time; a field either doesn't know is kept as Task 13's
  rules keep one. `hold.release_hold(state_dir, expected=None)` removes, with `expected`, only that
  hold: the file moved aside, compared, and any other put back, never over a newer one. *(Added
  2026-10-08, the controller's rulings, at Task 17's review:)* `GateState.dans_unloads: dict[str,
  str]`, each resident Dan unloaded with `spark unload` and the boot he did it in, saved, cleared by
  his `spark load` and by `restore` for another boot; and
  ~~`hold.recover_release(state_dir) -> bool`~~ `hold.recover_release(state_dir) -> Hold | None`
  *(corrected 2026-10-08, the controller's ruling, at Task 17's second re-review: it returns the
  hold it put back, or None, since Task 17's re-review)*, which puts back, at the gate's start, a
  hold a crash left aside in `release_hold`'s window when no hold file stands, and with a newer one
  standing removes the one aside.
- `STATE_FILE = "state.json"`; `load_state(folder: Path) -> tuple[GateState, str | None]` — a
  missing file gives a fresh state and None; a damaged one, a fresh state and a problem naming the
  file (for `spark status`); never raises. *(Added 2026-10-08, the controller's ruling, at Task 13's
  review: the fresh state after damage errs safe. Its `last_auto_release_at` is `now`, so no
  automatic release comes for an hour; `clean_shutdown` is false; `fresh_after_damage` asks for
  the start-up rule of Tasks 18 and 22. `load_state(folder, *, now=None, set_aside=False)`: with
  `set_aside`, which only the gate passes, the damaged file is first moved to
  `state.json.damaged-<UTC time>`, mode 0600, keeping the newest three (`DAMAGED_KEEP`), and
  `damaged_at` and `damaged_kept_as` record it, until the next boot. A file whose `schema` is
  higher than `STATE_SCHEMA` (1) is a newer version's, and is damaged under the same rules; a field
  this version doesn't know is kept, and written back as it was.)* `save_state(folder: Path, state: GateState) -> None` —
  written whole, the file and its folder fsynced, as `hold.write_hold` does.
- `restore(state, running: list[Running], *, now: float, boot_id: str, registry) -> tuple[GateState,
  RoomHold | None]` — a model `/running` shows starting is `starting`, at the registry's footprint
  if it wasn't recorded, and takes Task 15's ready-or-gone path, so its `started/` record moves into
  `ticketed` once it is ready; every loaded model's `last_use` is `now`; a model `/running` doesn't
  list is dropped; a room hold from another boot ends, and is returned so the caller sends
  `room_hold_ended`; an apply hold and `ticketed` from another boot end too; pins, ~~sessions,~~
  marks and refusals stay *(corrected 2026-10-08, the controller's ruling, at Task 13: the state
  file survives a reboot, the sessions don't; a reboot ends every session, since none of their
  processes outlives the boot)*. `notified` (~~an event key~~ a type and an event key, and when it was sent)
  drops keys older than `NOTIFIED_KEEP_S` (86,400, this plan's value) on every save, so it never
  grows for the life of the box. *(Corrected 2026-10-07, after Task 7's fix round, the controller's
  ruling: keyed by type and event key together; Task 14 has why.)* *(Added 2026-10-08, at Task
  12's re-review, the controller's ruling:)* a model `/running` shows `stopping` (a drain's unload
  under way when the gate restarted) stays counted as `stopping`, its memory not freed, until
  `/running` shows it gone, and the gate counts that unload as its own. Its leaving is never read
  as a crash, so the residents' rule doesn't reload it. *(Added 2026-10-08, the controller's
  ruling, at Task 12's second re-review:)* the gate records "unload requested" for a model in its
  state, saved, before it calls `unload`. A restore that finds the model still `ready` with that
  record, its unload queued in v257 when the gate restarted, counts its leaving as the gate's own
  unload, never as a resident to reload. The record goes once `/running` shows the model gone, or
  once the drain undrains.
- `Emit` — the protocol every gate module notifies through: `emit(type: str, event_key: str,
  **fields) -> None`.
- The hold (`hold.py`) gains `boot_id: str | None`, `episode: int | None`, `loading: str | None`
  (the model that was starting when the brake fired) and `available_gib: float | None` (what was
  available when it fired, for `held_by_brake`'s words); its `since` is local time, as Phase 1
  wrote it. `read_hold` reads Phase 1's holds, the four then None, and a hold with no `boot_id`
  counts as another boot's. `hold.release_waits_for_dan(hold, *, boot_id, last_auto_release_at,
  now) -> bool` — true for a hold from another boot, or one that fired within
  `AUTO_RELEASE_EVERY_S` of the last automatic release: the one rule Task 15's words and Task
  17's release both use.
- `brakeevents.BrakeEvent(seq: int, at: float, boot_id: str, episode: int, kind: "fired" | "unload"
  | "warn", model: str | None, state: str | None, available_gib: float, line_gib: float,
  sent_by_brake: bool)` — `line_gib` the brake line the writer acted on, so the drill's raised line
  is worded as itself; `append_event(path, event)` — one JSON line, fsynced, its `seq` taken from
  the file under `fcntl.flock`, so two writers (the brake and the S05 drill's `--once`, Task 25)
  never share one; `episode_for(path, hold, *, boot_id) -> int`, under the same lock — the standing
  hold's episode while a hold of this boot stands, otherwise the last episode in the file for this
  boot plus one (1 for none), so each drill run after a release is an episode of its own;
  `next_seq(path) -> int` — one past the file's last line, 1 for a missing file; `read_events(path,
  after: tuple[str, int] | None) -> list[BrakeEvent]` — the events after `after`, keyed on (boot id,
  seq), so a file that was removed or started again never hides the events written after it
  (`brake/events.jsonl`). *(Added 2026-10-08, the controller's ruling, at Task 13's review: the key
  keeps the event's `at` too, (boot id, seq, at), as `GateState.brake_events_after` holds it, so a
  file removed within a boot, whose seq starts from 1 again, hides nothing either.)* It reads without the lock, so it skips a last line with no newline (a
  write in progress), and never returns or advances past it. *(Added 2026-10-14, at Task 23, for
  the controller's ruling:)* `kind` gains `unload_failed`, an unload llama-swap refused or that
  failed, with `reason: str | None`, one line of at most 200 characters, never the key, so the gate
  can word the cause (the controller's ruling at Task 14; `HTTP <status>` for a refusal, since the
  controller's ruling at Task 23, which has the gate word it); and every event gains `falling: bool`, a
  step the rate-of-fall watch took above the line. Both have defaults, so a line written before
  them reads as no reason and not falling. The brake never writes `warn`: `memory_warning` is the
  gate's own. *(Added 2026-10-14, the controller's ruling on Task 23's fix round 2:)* and
  `hold_written: bool = True`, which a `fired` sets from whether its hold ~~reached the disk~~ stands
  *(corrected 2026-10-14, the controller's ruling, at Task 23's second re-review: one renamed into
  place whose folder's fsync then failed stands, and counts as written)*; a line without it reads as
  written. *(Added 2026-10-14, the controller's ruling on Task 23's fix round 3's concern 2:)* and
  `kind` gains `hold_written`, a step of its own, with the episode, the time and the reading: a
  later try wrote the hold its `fired` couldn't, so the gate's words catch up (Task 14's note). It
  goes through the brake's queue and lock as every step does. A reader older than the kind passes
  its lines over, as it does any line that isn't a whole event. *(Added 2026-10-14, the
  controller's ruling on Task 23's fix round 4:)* and `first_alert_by_brake`, with the episode: the
  brake sent the episode's first alert itself, late, in place of a follow-up (the gate up when it
  fired, down since), so the gate sends no first alert of its own for it (Task 14's note). Older
  readers pass it over too. *(Added 2026-10-14, the controller's ruling, at Task 23's review: `append_event(path, event, *, wait_s=None)` waits for
  the lock `wait_s` at most, then raises BlockingIOError, nothing written, and `episode_for(…,
  locked=True)` reads without the lock when `locked` is false: flock needs no write access, so any
  process that can read the file can hold its lock, and the brake's poll never waits on it.)*
- *(Added 2026-10-08, at Task 13, what its code gives beyond the lines above, for the tasks that
  use it:)*
  - `ModelRecord` gains `unload_requested_at: float | None = None`, the "unload requested" record
    (saved before the unload call), and its `state` takes `stopping` too, as
    `gateproto.ModelState` does. `restore` counts a model `stopping` ~~while that record stands or~~
    when `/running` shows it stopping (one found stopping with no record gets one, at `now`)
    *(corrected the same day, the controller's ruling, below: one still ready with its unload
    requested is left `draining`, for the drainer)*, a load not
    yet settled (its ticket in `issued` and not in `ticketed`, or recorded `starting`) as
    `starting`, and a `draining` model whose unload wasn't requested as `ready`. A model `/running`
    lists with no record gets one at the registry's footprint, or the registry's largest for a model
    it doesn't know, with no fall and no `RssAnon`; `ticketed` drops a model `/running` no longer
    lists.
  - `Ticketed` gains `start_time: int | None`, `procs.start_time`'s ticks (`/proc/<pid>/stat` field
    22), and `procs.engine_pid` gains `recorded_start`, as the deferred notes say.
  - `RefusalRecord.model` is `str | None`, for a refusal of the front's that named no model.
  - `save_state(folder, state, *, now=None)`: `now`, the gate's clock (`time.time()` by default),
    prunes `notified` in place and sets `saved_at`; root is refused. `notified_key(type,
    event_key)` gives `notified`'s key, `<type> <event_key>`. A fresh state's `clean_shutdown` is
    true.
  - `brakeevents.EVENTS_FILE = "events.jsonl"`; `append_event` returns the event as written, and
    refuses one the reader would pass over; a line a crash cut short is ended by the next append.
    `read_events` finds `after` by its place in the file, and takes every event as new when no
    line has that key. ~~One edge stays: a file removed by hand within a boot starts its `seq` from
    1 again, and if it reaches the gate's key before the gate reads it, the events up to that key
    are taken as read. A trim that keeps this boot's lines (the deferred notes) never does that.~~
    *(Corrected 2026-10-08, the controller's ruling, at Task 13's review: the key keeps the event's
    `at`, so that edge is closed.)*
  - `write_hold` writes the four new fields only when set, so a hold without them is Phase 1's,
    byte for byte.
  - `messages`' `brake_fired` with `unloaded=[]` words a brake with nothing loaded (the deferred
    notes).
- *(Added 2026-10-08, the controller's rulings, at Task 13, before its review:)*
  - **Sessions and a reboot.** `Session` gains `boot_id: str` and `start_time: int | None`, its
    pid's `procs.start_time` when it was recorded. A session is live only while it was recorded
    this boot and its pid's start time still matches the one recorded with it, as `Ticketed`'s
    does: `session_live(session, *, boot_id, proc) -> bool`, through the new
    `procs.still_running(pid, started)`. So a pid reused within a boot keeps no model loaded.
    `restore` ends every session from another boot (Task 16 has the rest).
  - **A model the registry doesn't know** counts at the registry's largest footprint, which errs
    safe, and `spark status` names it (Tasks 18 and 29).
  - **A model restored ready with its unload requested** is left for the drainer, `draining`, not
    `stopping`. At start the gate re-runs that unload through the drainer, drain first, so the
    requests in flight finish, and then the sent-unload rule (Task 16) applies. A model counts
    as `stopping` only once its unload call is actually sent (Tasks 16 and 18).
  - **Drains across a restart.** `ModelRecord` gains `drain_id: str | None` and `drain_why`,
    saved with `unload_requested_at`. *(Added 2026-10-08, the controller's ruling, at Task 16's
    review: and `unload_call_at: float | None`, the gate's unload call's start, saved as it begins,
    which keys a stop's stuck alert across a restart; Task 16.)* On restart the gate resumes, under its saved id, each drain
    `resumable_drains(state) -> list[SavedDrain(model, drain_id, why)]` names: each model whose
    unload it requested and that `/running` still lists, `draining` or `stopping`. The front holds
    a drained model until the gate says so (Task 12's R-3), so the gate sends `undrain` under the
    saved id for every drain it doesn't resume. `restore` puts those in `GateState.undrains: dict[str,
    str]` (model to drain id), saved until sent: a drain whose unload wasn't requested (the model
    `ready` again) and one whose model is gone. A reboot owes none, since the front starts afresh
    with it. Tasks 16, 18 and 22 have the rest. Tests:
    `test_a_saved_drain_is_resumed_or_undrained_never_left`,
    `test_a_model_still_ready_with_its_unload_requested_is_left_for_the_drainer`,
    `test_a_reboot_owes_the_front_no_undrain`,
    `test_a_session_is_live_only_in_its_boot_while_its_pid_is_the_process_recorded` and
    `test_pins_marks_and_refusals_stay_across_a_reboot_and_sessions_end`.
- *(Added 2026-10-08, the controller's rulings, at Task 13's review:)*
  - **Another boot's model record is never carried over.** A model `/running` lists on another boot's
    state is a new engine: it gets a fresh record at the registry's footprint, with no fall, no
    `RssAnon` baseline, no unload to resume and no drain.
  - **A damaged file errs safe**, as the `load_state` note above says. Tasks 17, 18, 22, 29 and 32
    have what each does with it.
  - **`issued`** loses, on a restart, the ticket id of a model `/running` doesn't list: its load has
    gone.
  - **A `/running` state other than starting, ready or stopping** counts as `starting` at its
    footprint, never as ready, and is logged.
  - **Each drain's why is its origin's**: `make-room`, `unload`, `idle`, or `late_start`, Task
    15's abort of a start past its deadline. `gateproto.DrainWhy` gains `late_start` and `unknown`.
    A drain saved with no why ~~(an older file)~~ *(corrected 2026-10-08, the controller's ruling, at
    Task 13's re-review: an unload with no why of the gate's, one `restore` found `stopping` with no
    record of it, the brake's or one after damage; a file older than schema 1 is damage)* resumes as
    `unknown` (`resumable_drains`), worded neutrally, naming no command: `messages`' `unloaded` gains *Unloaded the coder.* for `unknown`
    and *Unloaded the coder: its start ran past its deadline.* for `late_start`, and the
    `draining` refusal's words name make-room only for make-room's drains.
  - **Every record keeps the fields this version doesn't know** (`extra`), and the file's schema
    is `STATE_SCHEMA`.
- *(Added 2026-10-08, the controller's rulings, at Task 13's re-review:)*
  - **The damage survives a restart before the first save.** With `set_aside`, `load_state` saves
    the fail-safe state, whole, as soon as the damaged file has moved aside, before anything else
    runs, so a second start finds `fresh_after_damage`, `last_auto_release_at` and `clean_shutdown`
    false again. A save that fails is named in the problem.
  - **`release_assumed`**: a damaged file's fresh state marks its `last_auto_release_at` assumed,
    not real, so `brake_fired`'s words never name it as a release (Tasks 14, 17 and 23).
  - **Once moved, the file is kept**: a mode that can't be set is named in the problem, never read
    as a failed move. The cap goes by when each damaged file was last written, and never removes the
    one just moved, so a clock behind the older stamps can't.
  - **A model in an unknown state with its unload requested** stays `starting`, and isn't resumed
    until `/running` shows a state the gate knows (`resumable_drains` leaves it out; Task 18).
  - **The frozen records hash again**: `extra` is compared but not hashed.
  - **A schema is the whole number 1**: `1.0` is damage.

- *(Added 2026-10-08, the controller's ruling, at Task 15's re-review:)* a late unload found across a restart, its model `/running` shows
  starting, is `draining` here, not `starting`. It still holds the one-load slot: the admitter counts
  as holding it any model `/running` shows starting, whatever its record reads (Task 15).

**Tests** (`spark/tests/test_gate_state.py`):

- `test_pins_sessions_holds_and_marks_survive_a_restart` — a state with a pin on the coder until
  T, a session, a 40 GiB room hold with no end, a brake mark (the coder, 03:12, 26), a last
  automatic release and three refusals: `save_state` then `load_state` gives an equal state and
  no problem.
- `test_after_a_restart_every_loaded_models_last_use_is_now` — Gemma's `last_use` T − 3600;
  `restore` with Gemma ready, at T → T.
- `test_a_model_left_starting_counts_as_starting_after_a_restart` — `/running` shows the coder
  starting, the state has no record → a `starting` record at the registry's footprint.
- `test_a_model_gone_from_running_is_dropped` — a record for the coder, `/running` empty → no
  record.
- `test_a_room_hold_ends_at_the_next_boot` — a hold from boot `b1`, restored on `b2` → no hold,
  and the old one returned.
- `test_a_damaged_state_file_starts_fresh_and_says_so` — `{` → a fresh state, and a problem naming
  `state.json`.
- `test_each_loaded_model_keeps_the_footprint_it_was_loaded_with` — a record at 33, the registry
  now 41 → still 33.
- `test_state_is_written_whole_and_on_disk_before_it_returns` — `os.fsync`, spied on, is called
  for the file and its folder; a write that fails half-way leaves the previous file whole.
- `test_the_refusal_history_keeps_the_last_50` — 60 added → the newest 50, oldest first.
- `test_a_hold_carries_its_boot_episode_and_loading_model` — written and read back whole.
- `test_a_phase_1_hold_reads_with_none_and_counts_as_another_boots` — a `hold.json` without the new
  fields → a `Hold` with the four None.
- `test_release_waits_for_dan_after_a_reboot_or_a_second_brake_within_the_hour` — another boot's
  hold → true; this boot's, fired 20 minutes after an automatic release → true; 61 minutes after →
  false.
- `test_old_notified_keys_are_pruned` — keys sent 2 days and 1 hour ago, saved → only the second
  kept.
- `test_an_apply_hold_survives_a_restart_but_not_a_reboot` — a state with `applying` saved and
  loaded on the same boot → still `applying`, its `restarting` list whole; restored on another
  boot → None, and `ticketed` empty.
- In `test_brakeevents.py`: `test_events_append_whole_lines_and_continue_their_seq` — three appended
  → seq 1, 2, 3; `next_seq` 4; `test_read_events_after_a_point` — after `(b, 2)` → the third only;
  `test_a_file_started_again_still_reads` — the file removed and one event appended with seq 1 on a
  new boot `b2` → read after `(b1, 3)` gives it; `test_two_writers_never_share_a_seq` — two
  processes appending 50 events each to one file → 100 lines, seq 1 to 100, each once;
  `test_the_episode_is_the_holds_or_the_next` — a hold of this boot in episode 2 → 2; no hold, the
  file's last episode 2 → 3; a hold from another boot → the file's next;
  `test_a_half_written_last_line_is_left_for_next_time` — two whole lines and a third without its
  newline → two events; the third completed → read after the second gives it.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (`spark.gate` missing).
- [ ] **Step 2:** `gate/state.py`, `brakeevents.py`, the hold's fields; the tests pass; `make test
  lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/gate/__init__.py spark/src/spark/gate/state.py spark/tests/test_gate_state.py \
  spark/src/spark/hold.py spark/src/spark/brakeevents.py spark/tests/test_brakeevents.py
git commit -m "feat(spark): 🤖 the gate's state, kept across restarts" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 14 [Spark]: the gate's notifications

**Files:**

- Create: `spark/src/spark/gate/notify.py`, `spark/src/spark/gate/units.py`,
  `spark/tests/test_gate_notify.py`, `spark/tests/test_gate_units.py`

**Interfaces:**

- `Notifier(publish: Callable[[Notification], Awaitable[None]], registry, state: GateState,
  clock)` implements `Emit`. `emit(type, event_key, **fields)` builds the text with
  `messages.notification` and returns at once; a type the registry has `off` is dropped; an
  ~~`event_key` already in `state.notified`~~ event already in `state.notified`, which is keyed by
  the type and the event key together (`<type> <event_key>`), is dropped, so a restart never
  repeats one and two types never share a key *(corrected 2026-10-07, after Task 7's fix round,
  the controller's ruling: keyed by the event key alone, `loaded` would have been dropped as a
  repeat of `load_started`, which sends `load:<ticket id>` for the same load, and every type's key
  would have needed a prefix of its own to stay apart)*. A queue,
  served by a task of its own, publishes each, bounded by `NTFY_TIMEOUT_S`; a failure sets
  `state.notify_failing_since` to the first failure's time, and the next success clears it. Every
  type that carries a refusal (`refused`, `footprint_suspect`, `load_failed`) collapses: per
  (model, key, code), the first goes at once, the repeats within `BURST_WINDOW_S` are counted and go
  as one when it closes (*Didn't load the coder for agent 4 more times since 09:12: same reason.*);
  a different code goes at once. *(Added 2026-10-07, at Task 7, the controller's ruling: the burst
  goes on the refusal's own type, with `model_label`, `key_label`, `count`, `since` and `code`, so
  it keeps that type's priority and its `off`; a refusal that never got as far as a load
  (`FRONT_CODES`) reads *Refused … 4 more times …*.)* *(Corrected 2026-10-07, at Task 7's review,
  the controller's ruling: a front refusal's burst passes as `model_label` the model it named, the
  registry's label for a model the gate knows, else, for `model_not_found`, the name the client
  asked for, which the words show only when it reads as a model's name, and nothing for
  `route_not_served`. `load_failed` bursts per model, not per key.)*
- The event keys, each built from the event's own identity, so one model loading twice sends two
  `loaded` and a restart never repeats one: `load_started` and `loaded`, `load:<ticket id>`;
  `waiting`, `wait:<request id>`; a refusal's three types, `refusal:<request id>` *(corrected
  2026-10-07, at Task 7's review, the controller's ruling: but `load_failed`, `load-failed:<ticket
  id>`, once per failed load, both from `messages.refusal_notification`; a prefix of its own~~, since
  `notified` is keyed by the event key alone and `load_started` has sent `load:<ticket id>` for that
  load~~; `loaded` shares `load:<ticket id>` with `load_started` the same way, which this task
  settles, with a prefix per type or `notified` keyed by type and key; *settled the same day*:
  `notified` is keyed by type and key, above)*; `unloaded`,
  `drain:<drain id>`; `brake_fired`, `brake:<boot id>:<episode>:<seq>`; `brake_needs_release`,
  `brake-needs:<boot id>:<episode>`; `brake_released`, `release:<boot id>:<episode>`;
  `room_hold_ended`, `room:<created_at>`; `resident_waiting`, `resident:<model>:<wait's start>`;
  `pin_ended`, `pin:<model>:<until>`; `apply_restarted`, `apply:<since>`; `memory_warning`,
  `warn:<boot id>:<time of the fall>`; `back_up`, `back:<unit>:<inactive_since>`;
  `llama_swap_down`, `llama-swap:<outage's start>`.
- `NtfyPublisher(url: str, topic: str, header: tuple[str, str])` — `POST <url>/<topic>`, the text
  as the body, `Priority: high | default | low`, the token header from `read_header_credential(
  "ntfy-token")`, httpx with `trust_env=False`; it never logs the URL, the topic or the header.
- `ingest_brake_events(path: Path, state, registry) -> list[tuple[str, str, dict]]` — Task 13's
  `read_events(path, state.brake_events_after)`: an episode's first unload becomes
  `brake_fired` (what was unloaded, by the registry's labels, and in what state, worded with the
  event's own `line_gib`), each later unload in it a short
  `brake_fired` follow-up; a line with `sent_by_brake: true` is skipped, the brake having sent it;
  an unload of a model that was `starting` becomes a `BrakeMark` with what it was seen using;
  `brake_events_after` advances. *(Added 2026-10-07, at Task 7, the controller's ruling: each
  unload's `state` is `starting`, `idle` or `answering`, or None when the gate's record was missing,
  and `back_up`'s `unit` is `gate`, `front`, `llama-swap` or `brake`.)* *(Added 2026-10-07, at
  Task 7, the controller's ruling on rule 5: an episode's `brake_fired` carries
  `release_waits_for_dan`, Task 13's `hold.release_waits_for_dan` for its hold with
  `state.last_auto_release_at`, and that time as `released_at`, so a brake within the hour after
  an automatic release says in that one alert why new loads stay paused until Dan releases them; no
  `brake_needs_release` follows it.)*
  *(Added 2026-10-08, the controller's rulings, at Task 14:)*
  - **A `fired` event before its unloads.** The brake writes `fired`, then its first `unload`, as two
    appends, with an unload call of up to 2 s between them. `ingest_brake_events(path, state, registry,
    *, now=None, starts=None)` leaves a last `fired` with nothing after it but `warn` events for the
    next read, up to `gateproto.FIRED_ALONE_S` (5 s). Unloads that come within it go in its one
    `brake_fired`. After it, the `brake_fired` names none: with nothing loaded (`state.models`
    empty), Task 13's words, *Nothing of the stack's was loaded, so there was nothing to unload*;
    with something loaded, `messages`' `unload_unanswered` form, *Brake on brightroar at 03:12: 19.6
    GiB available, under the 20 GiB line; new loads are paused. It hasn't unloaded anything yet:
    ~~llama-swap didn't answer its unload~~ llama-swap hasn't confirmed its unload. On the Spark,
    `make logs s=brake` shows why.*, then the usual pause sentence *(corrected 2026-10-08, the controller's ruling, at Task 14's review: a
    refused unload was answered; *hasn't confirmed* stays true when it was slow, failed, refused or
    never sent)*. Unloads that come later go as the usual follow-ups. (The ruling wrote
    `make logs s=local-ai-brake`. The Makefile's `logs` target adds `local-ai-` itself, so that would
    read `local-ai-local-ai-brake.service`; the words say `s=brake`, as `stuck_stopping`'s say
    `s=llama-swap`, and the words' test reads the Makefile.)
  - **What a mark was seen using.** `BrakeMark.seen_gib` is the marked load's fall: `starts[model]`,
    its `MemAvailable` when its load began, which the core passes from the admitter's tickets, less
    the unload event's `available_gib`. Without a reading it is None, never a guess, and `spark
    status` and any message that shows it say *not known* (Task 29). `BrakeMark.seen_gib` and
    `gateproto.BrakeMarkView.seen_gib` become `float | None`. The mark's `at` is its episode's
    `fired` time, and it is made whether or not the brake sent the alert itself.
  *(Added 2026-10-08, the controller's ruling, at Task 14's review:)*
  - **A brake episode from before a reboot.** `ingest_brake_events` takes this boot's id,
    `boot_id`, a required keyword. An episode from an earlier boot that was never notified (the box
    froze, or was power-cycled, before the gate read it) sends one notification only:
    `brake_needs_release`, keyed `brake-needs:<boot id>:<episode>`, as Task 17's for the hold it
    finds after the reboot, so the two are one. Its words say when the brake fired, what was
    available and what it unloaded, each when known: *After the reboot, new loads are still paused
    from the brake at 03:12 (19.6 GiB available; it unloaded the coder). On the Spark, `make
    brake-release` resumes them.* Its `fired` is marked notified without being sent, so no alert
    of that episode says the pause ends by itself or the unload went unconfirmed; and a `fired` of
    an earlier boot isn't held back for `FIRED_ALONE_S`. It is sent only while ~~a hold from another
    boot stands~~ that episode's own hold stands, its boot and episode the hold's *(corrected
    2026-10-08, the controller's ruling, at Task 14's re-review: a hold of another episode is Task 17's to speak for, from the hold, so one hold
    never sends two alerts, and a pause that ended is never said to stand)*; with none, nothing is
    paused, and nothing goes. An episode of an earlier boot whose first alert went before the reboot
    still sends its later unloads as follow-ups.
  *(Added 2026-10-14, at Task 23, what its brake's events ask of the ingest, for the controller's
  ruling:)*
  - **A failed unload** (`unload_failed`) ~~is passed over as a `warn` is~~ *(annotated 2026-10-14,
    the controller's ruling, at Task 23's review: as a `warn` is only in the lone-`fired` wait; the ingest puts it in its group, as
    below)*: it unloaded nothing, so it
    marks nothing, and a lone `fired` before it still waits up to `FIRED_ALONE_S` for the brake's
    next unload, a poll later; past that, the `unload_unanswered` form stays true. ~~Its `reason`
    isn't worded yet: words that name the cause are the controller's to rule.~~ *(Worded 2026-10-14,
    the controller's ruling, at Task 23:)* it goes in its group as an unload does, and the words
    say why llama-swap didn't unload that model (`brake_fired`'s `not_unloaded`, Task 7's field
    table): beside what the first alert unloaded, in place of *hasn't confirmed* when it unloaded
    nothing, or in a follow-up, *Brake, 03:13: llama-swap refused its unload of Gemma (HTTP 404: its
    config may not match the registry).* A refusal also says something was loaded, whatever the
    gate's state holds; an episode from before a reboot names only what was unloaded.
  - *(Added 2026-10-14, the controller's ruling, at Task 23's re-review:)* **A first alert read after its pause lifted.** The brake's
    queue can hold its steps back past the pause's end, while another process holds the events
    file's lock. So the ingest words a first alert against the hold as it stands when it reads it:
    with none, or a newer one (another episode's), `brake_fired` takes `lifted`, *… Unloaded the
    coder, which was idle; it paused new loads, and the pause has since lifted.*, never that loads
    are paused now. A hold that names no episode (Phase 1's, or a damaged file's) counts as the
    episode's, so the words err toward paused.
  - **A first alert from the rate-of-fall watch** passes `falling` from its reading's event, so it
    says memory was falling toward the line, never under it.
  - *(Added 2026-10-14, the controller's ruling on Task 23's fix round 3's concern 2:)* **A hold
    written late.** A `hold_written` event read with its episode's first alert, which the gate
    sends, has that alert worded as paused, the ordinary form. Read after the first alert went,
    the gate's or the brake's own, saying new loads weren't paused, it is a follow-up of its own,
    `brake_fired` with `pause_stands` (Task 7's table), keyed by its seq: *Brake, 03:13: its pause
    now stands: new loads are paused until …*, rule 5's ending judged as for a first alert. None
    goes when the brake sent it itself, when the pause has lifted by the time the gate reads it
    (the gate's log says so), or for an earlier boot's episode, whose hold Task 17 speaks for. A
    `hold_written` unloads nothing, so a lone `fired` still waits past it for its first unload.
    *(Added the same day, the controller's ruling on Task 23's fix round 4:)* the first alert still
    to go from the gate is worded as paused whoever said the pause now stands, the brake's own
    `hold_written` included.
  - *(Added 2026-10-14, the controller's ruling on Task 23's fix round 4:)* **A first alert the
    brake sent late.** A `first_alert_by_brake` event means the brake sent the episode's first
    alert itself, with every unload before it, in place of a follow-up that would have reached Dan
    before any first alert (the gate up when it fired, down since). The gate then sends no first
    alert of its own for the episode, nor anything else of it read before that event; what comes
    after it is a follow-up as usual. A first alert the gate had already sent stays sent.
- `MemoryWarning` — `check(available_gib, warn_gib) -> bool`: true once per fall under the warn
  line, re-armed only above it.
- `gate/units.py`: `unit_state(unit: str, run=subprocess.run) -> UnitState(active: bool,
  n_restarts: int, active_since: float | None, inactive_since: float | None, result: str)`, from
  `systemctl show`, called off the event loop. `BackUpWatch(emit, clock)`: `observe(unit, st)` —
  when `n_restarts` rises, a crash is noted; once the unit has stayed active `BACK_UP_AFTER_S`
  since, `back_up` with its downtime (`active_since − inactive_since`); a further crash first
  resets it. `gate_restarted(state, now)` — when the previous run's `clean_shutdown` is false,
  `back_up` for the gate `BACK_UP_AFTER_S` after start, ~~its downtime `now − saved_at`~~. *(Added
  2026-10-08, at Task 13's review, following the controller's ruling there that a fresh state
  after damage has `clean_shutdown` false: ~~its `saved_at` is 0, unknown, so that `back_up` gives no
  downtime rather than `now − 0`;~~ ~~its words, for the controller to settle, go with this task.~~)*
  *(Settled 2026-10-08, the controller's ruling, at Task 13's re-review: its words say *how long it
  was down isn't known: its saved state was damaged.*, which this task adds to `messages`, with its
  test. And an episode's `brake_fired` passes `release_assumed`, `state.release_assumed`, so that
  after damage it says *New loads stay paused until you release them: the gate's saved state was
  damaged, so it can't tell when the last automatic release was.*, never *the automatic release at
  …* (Task 13 adds the words).)* *(Corrected 2026-10-08, the controller's ruling, at Task 14: since
  Task 13's re-review, `load_state(…, set_aside=True)` saves the fail-safe state at once, so its
  `saved_at` is the start, not 0, and `now − saved_at` would read *after 0 s down*. `gate_restarted`
  tests `fresh_after_damage` ~~(or a `saved_at` of 0)~~ ~~and sends `back_up` with `state_damaged=True`,
  Task 7's new field~~. The core calls it on the state as loaded, before it sets `clean_shutdown` false
  and clears `fresh_after_damage`.)* *(Corrected 2026-10-08, the controller's ruling, at Task 14's review: the downtime is never `now −
  saved_at`, since the state is saved only on a change, so `saved_at` can be hours old after an idle
  night. `gate_restarted(state, now, *, last_alive=None)`, `last_alive` the activity record's
  `written_at` as the last run left it; at `BACK_UP_AFTER_S` the downtime is, within a boot,
  systemd's own, from the gate's last `unit_state("gate")` reading through `observe`: from its
  `InactiveEnterTimestamp`, when it went inactive or failed, to its `ActiveEnterTimestamp`, when it
  became active again. Across a reboot, where its unit has no inactive time this boot, it runs from
  `last_alive` to its return. With neither, `back_up(down_unknown=True)`, *… has been running again
  for a minute; how long it was down isn't known. …*, and after a damaged state Task 13's
  `state_damaged` words. Its key is `back:gate:<when it went down>`.)*
  `LlamaSwapWatch` — `llama_swap_down` once per outage, when llama-swap hasn't answered for
  `LLAMA_SWAP_HUNG_S` (10 s, this plan's value) while its unit ~~stays active with no new restart
  (a crash is the notifier's to report)~~ is up, and never while apply's hold stands (a restart it
  expects); re-armed once it answers again. *(Corrected 2026-10-08, the controller's ruling, at Task 14's review: a llama-swap back from a
  crash, its unit up with its new `NRestarts`, that still hasn't answered `/running` for
  `LLAMA_SWAP_HUNG_S` sends `llama_swap_down` too, worded *isn't answering*: the crash itself, while
  the unit is down, stays the notifier's. And llama-swap's `back_up` (*Models answer again*) goes
  only once `/running` answers: `BackUpWatch.observe("llama-swap", st, answering=…)`, which the core
  must pass for llama-swap.)* *(Added 2026-10-08, the controller's ruling, at Task 14's re-review:)* llama-swap's `back_up` gives the downtime
  as models saw it: from when they stopped answering, the hang's start or the crash, whichever was
  first, to when `/running` answered again (for a crash between two answered readings, the reading
  that saw it back); never its unit's own systemd times. And the gate's own
  return reads `down_unknown` when `last_alive` isn't before its return (a clock set back, or a
  `written_at` from a later clock), never *after 0 s down*.
- *(Added 2026-10-08, at Task 14, what its code gives beyond the lines above, for the tasks that use
  it; the controller accepted each, for the review to judge:)*
  - **`Notifier(publish, registry, state, clock, *, timeout_s=NTFY_TIMEOUT_S, on_change=None)`.**
    `run()` is the publishing task, which the core starts. `tick()` closes the burst windows that are
    due; `emit` calls it, and `run` at least every second. `drained()` returns once nothing is queued
    or being sent, for a clean stop and the tests *(bounded since 2026-10-08, the controller's ruling, at Task 14's review:
    `drained(timeout_s=5)` returns False at 5 s, so a hung ntfy never holds a stop)*. `on_change` is called after it changes `notified`
    or `notify_failing_since`, so the core saves. `emit` raises `messages`' `ValueError` for fields
    its words refuse, even for a type that is `off`. An event's key is recorded as it is accepted. A
    notification ntfy didn't take ~~isn't sent again~~ *(corrected 2026-10-08, the controller's ruling, at Task 14's review: a high one is
    sent late; below)* is logged by its type alone. `registry` is
    replaced when the registry is read again.
  - **Bursts** are keyed by type, model, key and code, the model `messages.shown_model`'s (renamed
    from `_shown_model`, so the notifier keys on it). A `refused` with no `key_label` (one of Dan's
    commands) never collapses, since a burst's words need a key: each goes at once. The windows live
    in memory, so a restart within one loses its count, never its first.
  - **The brake's events.** Within one read, the unloads of one episode at the same local minute go
    in one notification: the episode's first group in `brake_fired`, each later one in a follow-up.
    An unload is a follow-up once any event of its episode was read before, or its `brake_fired` is
    built. Keys: the `fired` event's seq for `brake_fired` (its first unload's when the file holds no
    `fired` for it), and the group's first unload's for a follow-up. A `warn` event sends nothing:
    the gate's `MemoryWarning` sends `memory_warning`. `release_waits_for_dan` is
    `hold.release_waits_for_dan` for the hold in the events file's folder when it is the episode's
    (its boot and episode), else for one dated by the `fired` event, judged on the episode's own
    boot. ~~An episode from an earlier boot read after a reboot is still sent, and Task 17's
    `brake_needs_release` says the hold waits for Dan.~~ *(Corrected 2026-10-08, the controller's ruling, at Task 14's review: it sends one
    `brake_needs_release`, above.)*
  - **`NtfyPublisher`** raises `NtfyError`, whose text holds neither the address, the topic nor the
    token, raised from None, and refuses a URL, topic or header that isn't right without quoting it.
    ~~It raises~~ The `httpx` and `httpcore` loggers go to WARNING: httpx logs each request's URL, the
    topic in its path, at INFO, and httpcore the host at DEBUG. That quiets the gate's llama-swap
    client's request lines too. *(Corrected 2026-10-08, the controller's ruling, at Task 14's review: `notify.quiet_http_loggers()` does it,
    which the gate's logging setup calls (Task 19), so the journal never depends on whether ntfy is
    set up; the publisher's constructor no longer does.)*
  - **`unit_state(unit)`** takes `gate`, `front`, `llama-swap` or `brake` (`units.UNITS` maps each to
    its unit), runs `/usr/bin/systemctl show --timestamp=us+utc` with a 5 s timeout, and raises
    `UnitStateError`, naming the unit, when systemctl fails or answers what it can't read. Read on
    the Spark (systemd 255, 2026-10-08, a transient user unit that crash-looped): a `Restart=` crash
    sets `InactiveEnterTimestamp` at the crash and `ActiveEnterTimestamp` once the unit is active
    again, and `NRestarts` rises at the restart, so `BackUpWatch` waits for `active` with
    `active_since ≥ inactive_since`. A start by hand sets `NRestarts` back: no crash. Its first
    reading of a unit is where the count starts. `BackUpWatch.tick()` sends the gate's own return
    once it is due, and `observe` calls it. The keys: `back:<unit>:<inactive_since>`, and for the
    gate ~~`back:gate:<saved_at>` (its start's time after damage)~~ `back:gate:<when it went down>`
    *(corrected 2026-10-08, the controller's ruling, at Task 14's review, above)*.
  - **`LlamaSwapWatch(emit, clock).observe(answering, st, *, applying)`**, `applying` the state's
    `ApplyHold`: an outage starts at the first reading llama-swap didn't answer; while apply's hold
    stands (not `ended`) none is counted, and one starts afresh after it ends.
  - **`stuck_stopping`** (Task 16's words) needs nothing here: its key differs from an outage's, and
    `notified` keys by type and key, so both go.
- *(Added 2026-10-08, the controller's rulings, at Task 14's review:)*
  - **The publish queue holds at most `gateproto.NTFY_QUEUE_MAX`, 100.** A high alert is never
    dropped, and goes ahead of default and low. When the queue is full, the oldest low goes first,
    then the oldest default. Each drop is logged by its type and counted in `Notifier.dropped`,
    which `spark status` shows (Task 29), through `StatusView.health.ntfy.dropped`
    (`gateproto.NtfyHealth`).
  - **A clean stop** calls `Notifier.flush()`, which sends what each open burst window has counted,
    then `drained()`, bounded at 5 s (`DRAIN_BOUND_S`), so a hung ntfy never holds a stop (Tasks 18
    and 19).
  - **A high alert ntfy didn't take is kept**, and sent once ntfy answers again, if it is under
    `gateproto.NTFY_LATE_KEEP_S` (6 h) old. ~~Its words gain *(sent late: ntfy was out of reach at
    03:12)*, the time of its first failure (`messages.sent_late`).~~ With nothing else sent, it is
    tried again every `NTFY_LATE_RETRY_S` (60 s). Default and low alerts aren't resent. This is the
    controller's ruling under Dan's guidance, *"I'd rather err on more notifications than something
    not being clear"* (plan.md, *Visibility and notifications*, corrected with it). *(Corrected
    2026-10-08, the controller's rulings, at Task 14's re-review:)*
    - **Its words say what is known of the first send**, from the phase that failed
      (`messages.sent_late(n, failed_at, outcome)`), each with the time of its first failure:
      - a connect error or timeout, or a write that failed before the request was fully sent
        (`unreached`): ntfy never had it, *(sent late: ntfy was out of reach at 03:12)*;
      - an error status, a 5xx or a 429 among them (`refused`): ntfy was reached and refused it,
        *(sent late: ntfy refused it at 03:12)*;
      - a read timeout after the request was written, or the Notifier's own `NTFY_TIMEOUT_S`, or a
        failure it can't place (`unconfirmed`): it may have arrived, *(sent again in case the first
        didn't arrive at 03:12)*. A possible repeat, worded as one, beats a possible miss of a high
        alert (Dan's "more over unclear"). Once a try may have arrived, the words say so, whatever
        later tries find.
    - `NtfyPublisher` bounds each phase with its own httpx timeout, `NTFY_PHASES` (connect 1.5 s,
      write 1 s, read 2 s, pool 0.25 s), together within the Notifier's `NTFY_TIMEOUT_S`, which stays
      the backstop; its `NtfyError.outcome` says which failed.
    - **It is held in `GateState.late_alerts`** (Task 13's state gains it: `LateAlert(type, priority,
      message, at, failed_at, outcome)`), saved with the state, so a restart or a crash doesn't lose
      it; at most `NTFY_QUEUE_MAX`, the oldest going first; pruned at 6 h on every save; and it stays
      held until ntfy takes it. A restarted gate tries what it holds at once, and `flush()` at a clean
      stop tries it too.
  - **The hang words.** `messages`' `llama_swap_down` with no `result_words`, the gate's (its unit up,
    `/running` unanswered), reads *The model service on brightroar isn't answering (since 09:14). …*,
    never *stopped* (Task 7's table and plan.md's corrected with it).

**Tests** (injected clock; a recording `publish`):

`spark/tests/test_gate_notify.py`:

- `test_every_type_goes_at_its_registry_priority` — each type the gate sends, emitted once: each
  publish carries the registry's priority.
- `test_an_off_type_sends_nothing` — `loaded: off` → no publish.
- `test_one_notification_per_event_even_across_a_restart` — `brake_released` with event key
  `release:3`, emitted twice → one publish; a new `Notifier` over the saved state, emitting it
  again → none.
- `test_a_burst_of_identical_refusals_collapses_with_a_count` — the `footprint_suspect` type for
  the coder and `agent`, code `footprint_suspect`, at 09:12 → published at once; four more by 09:20
  → nothing; at 09:22 one publish, *Didn't load the coder for agent 4 more times since 09:12: same
  reason.*; a `refused` with `no_fit` for the same pair at 09:15 → published at once; a burst of
  `load_failed` collapses the same way.
- `test_one_model_loading_twice_sends_two_loaded` — `loaded` for the coder with tickets `t1` and
  `t2` → two publishes; `t1` again → none.
- `test_two_types_never_share_a_key` — `load_started` then `loaded`, both with `load:t1` → two
  publishes; each again → none. *(Added 2026-10-07, after Task 7's fix round: it fails if
  `notified` drops the type.)*
- `test_one_failed_load_sends_one_alert` — two requests joined to one start that fails, each
  emitting `load_failed` with `load-failed:t1` inside one open burst window → one publish, and the
  burst counts the load once, not per request. *(Added 2026-10-07, after Task 7's re-review.)*
- `test_an_ntfy_out_of_reach_stalls_nothing_and_shows_failing_since` — a `publish` that hangs:
  `emit` returns within 10 ms; after the (injected) timeout, `notify_failing_since` holds the
  first failure's time; a later success clears it.
- `test_the_token_travels_only_in_a_header` — `NtfyPublisher` against a recording stand-in: the
  request's path is `/<topic>`, the token only in `Authorization`; the captured log holds neither.
- `test_brake_events_become_brake_fired_and_its_follow_ups` — events: fired at 03:12 at 19.6;
  unload of the coder while `starting`; at 03:13 unloads of Gemma and the embeddings, `idle` →
  two notifications whose texts are Task 7's `brake_fired` and its follow-up; a `BrakeMark` for the
  coder; `brake_events_after` at the last line.
- `test_what_the_brake_sent_itself_is_not_sent_again` — the same events marked `sent_by_brake` →
  no publish; `brake_events_after` advanced.
- `test_a_drill_lines_event_is_worded_with_its_own_line` — a fired event with `line_gib` 56 at
  52.3 available → *… 52.3 GiB available, under the 56 GiB line …*, not the registry's 20.
- `test_two_episodes_send_two_brake_fired` — episodes 1 and 2 of one boot, a release between → two
  `brake_fired`, neither a follow-up.
- `test_memory_warning_once_per_fall` — readings 30, 27.4, 27, 26, 29, 27 → two warnings, at 27.4
  and at the second 27.

`spark/tests/test_gate_units.py`:

- `test_unit_state_reads_systemctl_show` — a stand-in `run` giving `ActiveState=active`,
  `NRestarts=2`, two timestamps and `Result=success` → `UnitState(True, 2, …, "success")`.
- `test_back_up_waits_for_60_seconds_of_running` — `NRestarts` 0 → 1 at T, inactive since T,
  active since T + 12: nothing at T + 30; at T + 73, `back_up`, *… after 12 s down.*; a second
  crash at T + 40 → no `back_up` for the first.
- `test_the_gate_announces_its_own_return_after_an_unclean_stop` — `clean_shutdown` false,
  `saved_at` T − 12, started at T → at T + 60 the gate's `back_up`, *… after 12 s down.*
- `test_llama_swap_down_once_per_outage_when_it_hangs` — unanswered for 10 s with its unit active
  and no new restart → one `llama_swap_down`; still unanswered at 60 s → no second; answering, then
  unanswered again → another; unanswered with `NRestarts` risen → none (the notifier's);
  unanswered while `state.applying` stands → none.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (the modules missing).
- [ ] **Step 2:** `notify.py` and `units.py`; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/gate/notify.py spark/src/spark/gate/units.py spark/tests/test_gate_notify.py spark/tests/test_gate_units.py
git commit -m "feat(spark): 🤖 the gate's notifications: one per event, at the registry's priorities" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 15 [Spark]: the gate's admission — the queue, one load at a time, tickets, refusals

**Files:**

- Create: `spark/src/spark/gate/admission.py`, `spark/tests/test_gate_admission.py`

**Interfaces:**

- `AdmitRequest(id: str, model: str, kind: "reload" | "command" | "key", key: ClientKey | None,
  deadline: float | None)` — `reload` is the gate's own reload of a resident (Tasks 17 and 18),
  with no key and no deadline; `command` is one of Dan's own commands (`spark load`, `spark pin`),
  with no key; `key` is a request through the front, with its key and its deadline.
  `privileges(req) -> Privileges(queue, uses_hold, reloads_marked, words, names_processes)` — a
  key's group's (Task 4); Dan's commands get the `dan` group's.
- Reloads rank ahead of everything, count every hold (make-room's and the brake's), and never
  time out: a resident that doesn't fit waits in the queue, `resident_waiting` sent once per wait,
  and loads once it fits. *(Added 2026-10-07, at Task 7, the controller's ruling: `reload(model,
  after)` carries why it reloads, `hold`, `brake`, `apply`, `boot`, `restart` or `crash`, for
  `resident_waiting`'s `after`, so its words are true in each case.)*
- `Admitted(model: str, loaded_now: bool, seconds: float | None)`.
- `Admitter(registry, state, llamaswap: AsyncLlamaSwap, emit: Emit, clock, *, read_mem:
  Callable[[], MemInfo], read_hold: Callable[[], Hold | None], launch: Path, hf_home: str,
  holders: Callable[[bool], list[Holder]])`:
  - `async admit(req) -> Admitted | Refusal` — a model already `ready`: Admitted at once. One
    already starting: the request joins that load and waits for it, past its key's wait,
    bounded by the load's deadline. A model whose files aren't under `hf_home`: `not_downloaded`
    at once, before any ticket. Otherwise it queues, in this order: the gate's own reloads of the
    residents, then each request by its group's `queue`, lower first (Dan's commands at 0), first
    come first served within each; when the
    one-load slot is free, the first request in that order that fits takes it, and one that doesn't
    fit keeps its place; one load at a time; each request is rechecked whenever memory, the
    hold, a load, a drain or the queue changes; at its deadline it is refused with the code for
    what it was waiting on — `no_fit`, `loading` (its turn for the one-load slot never came),
    `held_by_brake`, `footprint_suspect`, `draining`, `restarting`, `llama_swap_down`, and *(added
    2026-10-08, the controller's ruling, at Task 15's review)* `load_failed` (*kept refusing*: llama-swap answered its tries with a 429 or a
    503).
  - When a request fits: `tickets.issue(launch, model, deadline=now + LOAD_CALL_TIMEOUT_S,
    footprint_gib=<its footprint, what rule 9 admitted>, available_gib=<MemAvailable now>,
    boot_id=<this boot's>)`; `waiting` (once, if it had waited) and `load_started`;
    `llamaswap.load(model)`. `READY` → `loaded`, a `ModelRecord` with the load's fall
    (`MemAvailable` before less after), capped at the model's `cold_load_gib` plus
    `LOAD_FALL_MARGIN_GIB` (2 GiB, this plan's value) when the registry has one, else at its
    footprint, and flagged when capped. ~~`UNKNOWN` → the slot stays held until `/running` shows it
    ready or gone.~~ *(Corrected 2026-10-08, at Task 12's review, the controller's ruling: the
    ticket settles what an unknown outcome means.)*
    - **`UNKNOWN`, and any `failed` whose status isn't 500.** A 3xx, 401, 404 or 429 is
      llama-swap refusing the call, not a start that ended.
      - The ticket is withdrawn first (`tickets.withdraw`); a withdrawal and launch's claim can't
        both win.
      - If it was still there, no start used it, and the slot is freed.
      - If it had been claimed, a start is under way. The slot stays held until `/running` shows
        the model ready or gone; then the `started/` record is read as for any outcome.
      - A load still `starting` past ~~its ticket's deadline~~ its own start's deadline plus
        `llamaswap_async.PAST_THE_DEADLINE_S` (20 s) is unloaded, which aborts the start
        (`internal/process/process_command.go:384-393`). v257's health poll can hold a start past
        its deadline: the poll has no response-header timeout (`internal/config/model_config.go:181`),
        and the deadline is checked only between polls (`process_command.go:587-596`). The unload
        covers that. *(Corrected 2026-10-08, at Task 12's re-review, the controller's ruling:)*
        the start's deadline counts from the claimed ticket's `started/` record, `started_at +
        render.HEALTH_CHECK_TIMEOUT_S + PAST_THE_DEADLINE_S`, and from the ticket's deadline only
        when there is no record. v257's deadline runs from the start itself (`process_command.go:577`),
        and a start can begin late while its run loop is busy with stops. `/running` is read right
        before the unload. v257's unload has no condition, so a model that turned ready in the
        window that leaves is unloaded too, and counted as a failed load; that window is accepted.
        *(Added 2026-10-08, the controller's ruling, at Task 13's review: that unload saves
        `unload_requested_at` with `drain_why: "late_start"`, so a gate restarted before it is done
        resumes it through the drainer and words it as what it was, never as `spark unload`.)*
        *(Added 2026-10-08, the controller's ruling, at Task 16: the drainer resumes it without the
        front, as this abort itself unloads, since no request can be in flight to a model that
        never became ready; it retries an unload llama-swap never took, as this abort does. Only a
        model that turned ready by then is drained, why `unknown`. Task 16 has the rule.)*
    - **A `failed` with status 500** (the start failed, it was unloaded, or llama-swap is shutting
      down) frees the slot only once the ticket is withdrawn or the `started/` record is read.
    - **The load call runs in a task of its own** that no requester's leaving cancels: a load, once
      started, is always waited for.
    - ~~**`load_failed` goes only to a 500.**~~ *(Struck 2026-10-08, the controller's ruling, at Task 15's review: the correction below
      names what else is `load_failed`.)* llama-swap's own refusals are logged as such, never
      worded as a model that failed to start. *(Added 2026-10-08, at Task 12's re-review, the
      controller's ruling:)* nor every 500. One whose text holds `group: model unloaded` (an unload
      aborted the load: the brake's) or `group is shutting down` (llama-swap restarting) isn't
      `load_failed` either. Each is worded by its cause. *(Corrected 2026-10-08, the controller's
      rulings, at Task 15: and not only a 500 is `load_failed`.)*
      - A claimed start whose load call came back unknown, and that then leaves `/running` without
        becoming ready, is a failed start: `load_failed`, worded *The coder's start stopped before it
        was ready: `spark logs coder` on the Spark shows why.* (`agent`'s: *… Dan can see why with
        `spark logs coder` on the Spark.*). The ruling's *ended without becoming ready* holds words
        pi's retry list matches, *ended without*, so `messages` says *stopped before it was ready*.
      - llama-swap's 404 or 401 is refused at once, with no retry, as `load_failed`: *llama-swap
        refused to load the coder (HTTP 404): its config may not match the registry. On the Spark,
        `make logs s=llama-swap` shows why.*; a 401, *… (HTTP 401): it didn't accept the gate's key.
        …*; any other status but 500, 429 and 503 the same way, with no reason after it.
      - A 429 or 503 is tried again within the request's wait, 1 s then doubling to 30 s, and at its
        deadline gets `load_failed`: *llama-swap kept refusing to load the coder, and your 30 s ran
        out. On the Spark, `make logs s=llama-swap` shows why.* A status shows in a refusal only
        where pi's retry list doesn't match it, so never 429 or 503 there, which would make pi
        retry the whole turn; the phone's `load_failed` shows it: *llama-swap kept refusing to load
        the coder (HTTP 429). …*. Nothing reads `llama_swap_down` while llama-swap answers.
      - A load another unload aborted, with no brake hold standing, reads `draining` at its
        deadline, never `llama_swap_down`.

    On every outcome the model's `started/` record is read, then cleared
    (`tickets.clear_started`): ready, its `pid` and ticket go into `state.ticketed`, for the bypass
    check; failed, or gone, nothing is kept. *(Added 2026-10-08, at Task 11's review, the
    controller's ruling: the ticket's id goes into `state.issued` (Task 13), saved before the load
    call; a `started/` record moves into `ticketed` only when its `id` is that one, read with
    `tickets.read_record(…, own=True)`; an `OSError` reading or clearing it is caught and the load's
    outcome stands, since a record left uncleared stops counting 360 s after its start.)* A model
    that a restarted gate's `restore` found `starting` takes the same path once `/running` shows it
    ready or gone. `failed` ~~*(a 500 only: corrected 2026-10-08, at Task 12's review, as above)*~~
    *(struck 2026-10-08, the controller's ruling, at Task 15's review: not only a 500, as above)* →
    `load_failed`, its text launch's refusal record for the model if there
    is one, else the engine's last line (`llamaswap.last_lines`), or the deadline's variant for
    `health check timed out`; the ticket withdrawn if it wasn't used. *(Added 2026-10-07, at Task 7,
    the controller's ruling: every refusal's notification is `REFUSAL_NOTIFICATION.get(code,
    "refused")`, sent with `code` and the refusal's own `Moment` for `refused`; `load_failed`'s with
    `command` (`Moment.model_command`: its first role, else its name); `footprint_suspect`'s with
    `key_label`; `waiting` for Dan with `command`; and `load_started` with no `key_label` for a
    reload or one of Dan's commands.)* *(Corrected 2026-10-07, at Task 7's review, the controller's
    ruling: a failed load sends one `load_failed`, keyed by its ticket
    (`messages.refusal_notification`), however many requests joined it; each of them still gets the
    `load_failed` refusal. `waiting` for the slot names the model loading; for the brake, whether
    the pause waits for Dan and, if not, `RELEASE_AFTER_S`.)*
  - *owed* — `budget.owed_gib`, each model's `held_now` its load's fall, plus its engine's
    `RssAnon` growth since the load only when `registry.gate.owed_reads_rss` is on for that
    engine's kind. *held* — the room hold, not counted for a request whose privileges have
    `uses_hold`; such a load shrinks it with `budget.hold_after_dans_load`, and one that uses it up
    ends it (`room_hold_ended`, *used up by your own loads*). A refusal's `free for a load` is
    passed to Task 6 as it is, which words ~~0 and below~~ anything that rounds down to 0 as shown
    as *nothing is free for a load* (*corrected 2026-10-07, at Task 6's fix round 1, to match Task
    5's correction: 0.5 reads so too*). *(Added 2026-10-07, at Task 6: it goes in
    `Moment.free_gib`, what `free_for_a_load` returned for this request, ceiling term included.
    `available_gib`, `reserve_gib`, `owed_gib`, `held_gib` and `hold_counted` go with it, for the
    breakdown only.)* *(Added at Task 6's fix round 1, the controller's ruling: the breakdown is the
    term that gave the figure. Where `ceiling − committed` was the smaller term of `min()`, the
    gate passes `ceiling_gib` and `committed_gib` too, and the words show that term in place of
    `MemAvailable`'s. It passes `starting_gib` whenever a model is starting. Every field a code's
    words use must be filled, or `refusal` raises a `ValueError` naming it, so this task's tests
    compare each refusal's whole text.)*
  - The brake's mark: a request whose privileges lack `reloads_marked` waits its wait for a marked
    model, then `footprint_suspect`, with its notification; one that has it loads the model if it
    fits, and the mark goes.
  - `held_by_brake`'s words take the hold's `available_gib` and `since`, and whether it waits for
    Dan from `hold.release_waits_for_dan` (Task 13). *(Added 2026-10-07, at Task 6: and
    `Moment.warn_gib`, the registry's `brake.warn_gib`, and `Moment.release_after_s`,
    `RELEASE_AFTER_S`, so the words name the line and the time the release actually uses.)*
  - `cancel(request_id)` — a client gone: out of the queue at once, and nothing loads for it; a
    load already started finishes.
  - `set_restarting(on: bool)` (on while `state.applying` stands), `set_llamaswap_up(up: bool)`,
    `changed()`. While restarting, a request's deadline gives `restarting` even with llama-swap
    down, never `llama_swap_down`, and the gate sends no `llama_swap_down`: the restart is
    expected.
  - `free_for_a_load(*, uses_hold: bool) -> Decimal`, `owed() -> Decimal`, `starting_gib() ->
    Decimal`, `waiting() -> list[dict]` (`StatusView`'s `waiting` rows); `reload(model)` — queues a
    reload, as Tasks 17 and 18 call it.
- `registry.Model` gains `cold_load_gib: float | None = None` (Task 4's module), which the soak
  records (Task 45).
- *(Added 2026-10-08, the controller's rulings, at Task 15:)*
  - **A wait on a model being unloaded** has a reason of its own, `draining`, added to
    `gateproto.WAITING_WHY` (Task 10's): its `WaitProgress` line, `why: "draining"` with the other
    fields None; its `waiting` notification, *Waiting while the coder finishes unloading, for pi on
    the Mac, up to 30 s. It loads again once the unload is done, if it fits.*; and its row in
    `spark status` (Task 29).
  - **A brake hold that doesn't record when it fired or how low memory ran** (Phase 1's, or one
    that can't be read) is worded as seen, never as fired, and gives no reading: *Not loading the
    coder now: new loads are paused by a brake hold from before the gate started (seen at 09:12);
    they stay paused until you release them: on the Spark, `make brake-release`.*, or *… a brake
    hold the gate can't date (seen at 09:12) …* for one the gate first saw after its first look.
    `messages.Moment` gains `brake_seen_at` and `brake_hold_before_gate`; the phone's `refused` for
    it reads the same way.
  - **What the code gives beyond the lines above**, which later tasks rely on:
    - `Admitter(…, on_change=None, poll_s=POLL_S, proc=procs.PROC)`. `on_change` is called after
      every change to `state`, so the core saves it: before a load call, with its ticket's id in
      `state.issued`, among them. `poll_s` (1 s) bounds how long a waiting request, or a load being
      settled, goes unchecked without a `changed()`. `proc` is where the engines' `RssAnon` is read.
    - `AdmitRequest(…, after=None, uid=None)`: a reload's why, and the asker's uid, for the refusal
      history.
    - `reload(model, after) -> asyncio.Future`, queued at once, so the residents a caller queues in
      one step all go ahead of any request held meanwhile, and load one at a time, in that order
      (Tasks 17 and 18).
    - `admit(req, *, progress=None)`: `progress` is given each `WaitProgress` and `LoadProgress`
      line, for `Room.load`'s and `Pins.pin`'s streams (Tasks 16 and 17). Once `cancel(req.id)`
      has taken a request, its `admit` raises `CancelledError`.
    - `async stop()`: every task cancelled, its loads' included, then every request still waiting,
      before the llama-swap client closes (Task 19).
    - *(Added 2026-10-08, the controller's ruling, at Task 15's review:)* `privileges(req, registry) -> Privileges`, the plan's
      `privileges(req)` with the registry it reads, a module function; the gate's own reloads get
      `RELOAD` (queue −1, every hold counted, no marked model).
- *(Added 2026-10-08, the controller's rulings, at Task 15's review:)*
  - **No ticket stays live past its load.** `_gone` withdraws first. At construction the admitter
    withdraws the ticket of every registry model it has no restored load for, since a gate that
    just started owns no load it didn't restore: a ticket issued just before a restart, its model
    not yet in `/running`, would otherwise start a model rule 9 doesn't count. A withdraw that
    raises `OSError` is tried once more. If it fails again, it is never read as claimed: the slot
    is held until the ticket's deadline has passed (launch refuses `deadline < now`), or until
    `/running` shows the model, which is then settled as a start *(how the slot is held and freed,
    and when a request hears, are the re-review's and second re-review's bullets below: the controller's ruling, at Task 15's second re-review)*. A
    request whose load ends that way, with nothing ever shown in `/running`, is never told a start
    stopped: `load_failed`,
    *The gate couldn't confirm the coder's load ticket was withdrawn; on the Spark, ~~`make doctor`~~
    `make logs s=gate` shows why.* (`agent`'s: ~~*… `make doctor` on the Spark shows Dan why.*~~ *…
    Dan can see why with `make logs s=gate` on the Spark.*) *(Corrected 2026-10-08, the controller's ruling, at Task 15's re-review: `make
    doctor` doesn't read launch's folder; the reason is in the gate's journal.)* ~~After an end its requests already heard
    (a start that stopped, the drainer's unload), a ticket it can't withdraw holds the slot the same
    way.~~ *(Corrected 2026-10-08, the controller's ruling, at Task 15's re-review: after an end, a ticket it can't withdraw holds the slot the
    same way, and the load's requests were either answered (a start that stopped) or sent back to the
    queue (the brake's abort, the drainer's unload, a restart), where each waits on its own blocker,
    to its own deadline.)*
  - **A ticket that can't be written** is refused at once as the gate's own error, `load_failed`,
    *The gate couldn't write the coder's load ticket: ~~`make doctor`~~ `make logs s=gate` on the
    Spark shows why.* *(corrected 2026-10-08, the controller's ruling, at Task 15's re-review)*, never `loading`.
  - **A wait to try again after llama-swap refused** has a reason of its own, `swap_refused`, in
    `gateproto.WAITING_WHY`: its `WaitProgress` (the other fields None) and its `waiting` row, and
    no `waiting` notification, since the phone gets `load_failed` if the refusals last (Tasks 10, 29
    and 30).
  - **A hold whose `since` parses is dated by it**, whatever else it lacks: *new loads are paused by
    a brake hold from 03:12 (no reading recorded)*. Only a hold whose `since` doesn't parse is worded
    as seen.
  - **A start an unload of the drainer's ended** (make-room's, `spark unload`'s: the record's
    `unload_requested_at` set) while the gate waited for it to be ready reads `draining`, worded by
    that unload, never as a start that stopped.
  - **The registry refuses a `cold_load_gib` above `footprint_gib`**, whose cap would pass the
    footprint.
  - Loads leave the slot by identity, never by name alone.
  - Its tests: `test_a_restarted_gate_withdraws_every_ticket_it_has_no_load_for`,
    `test_a_load_that_goes_withdraws_its_ticket_first`, `test_a_withdraw_that_fails_once_is_tried_again`,
    `test_a_ticket_that_cant_be_withdrawn_holds_the_slot_until_its_deadline_and_says_so`,
    `test_a_start_that_goes_with_a_ticket_left_it_cant_withdraw_holds_the_slot`,
    `test_a_ticket_that_cant_be_written_is_refused_as_the_gates_own_error`,
    `test_a_wait_after_llama_swap_refused_says_so`, `test_a_start_another_unload_ended_is_worded_by_that_unload`,
    and three for rule 9's guards that had none failing without them (the review's I-2):
    `test_a_starting_record_with_no_load_holds_the_slot`, `test_a_model_stopping_still_counts_against_the_ceiling`
    and `test_a_model_being_unloaded_is_still_owed_its_growth`; and in `test_registry.py`, the cap in
    `test_a_cold_load_is_optional_and_positive`.
- *(Added 2026-10-08, the controller's rulings, at Task 15's re-review:)*
  - **A ticket watch never frees the slot blind.** Past the ticket's deadline it frees the slot only
    on a `/running` read that answered and doesn't list the model. While `/running` can't be read
    it holds on, and leaves `started/` alone, as every settle path does: launch may have claimed the
    ticket after the last read it saw.
  - **A watch of the constructor's settles as a start only a model with no record.** A model that
    already has one (`ready`, `draining`, `stopping`, or `starting` with its unload requested) keeps
    its record whole: the watch holds the slot until the ticket's deadline, and frees it then on a
    `/running` read that answered. *(Corrected 2026-10-08, the controller's ruling, at Task 15's second re-review: decided at each read, never once
    at construction; once that record has gone, a start the watch sees is recorded and settled.)* A
    watch that sees a start of a model with no record records it `starting` at its footprint, as
    `restore` records one, so `starting_gib()` counts it and a late unload from there saves
    `unload_requested_at`. ~~`_ticket_deadline` caps a ticket's deadline at `LOAD_CALL_TIMEOUT_S`
    from the gate's start, the most a ticket it issued lives.~~ *(Corrected 2026-10-08, the controller's ruling, at Task 15's second re-review:
    `_ticket_info` caps it at the ticket's own `issued_at` + `LOAD_CALL_TIMEOUT_S`, whatever the wall
    clock did, never by the gate's start.)*
  - **A watch has no requests of its own.** A request for the watched model never joins it: it
    waits in the queue, on its own blocker, to its own key's deadline, and is refused then with the
    *couldn't confirm* words, or by its own blocker first (the brake's `held_by_brake`, at its own
    time). A request for another model, behind a slot only a watch holds, waits as `ticket`, a
    reason added to `gateproto.WAITING_WHY` (its `WaitProgress` with the other fields None, its row,
    and a `waiting` notification, *Waiting its turn: the embeddings for pi on the Mac, up to 30 s. The
    gate is settling a load ticket it couldn't withdraw.*), and is refused `loading` in words of its
    own (`Moment.slot_ticket`): *The embeddings didn't start in time: it was waiting its turn while
    the gate settles a load ticket it couldn't withdraw, and your 30 s ran out. On the Spark, `make
    logs s=gate` shows why.* (`agent`'s: *… Dan can see why with `make logs s=gate` on the Spark.*),
    checked against pi's list. ~~A watched model's own record stays `starting`, counted in the
    figures, but no words name it as loading.~~ *(Corrected 2026-10-08, the controller's ruling, at Task 15's second re-review:)* A watched model is
    never named as the model loading. Its own record stays `starting`, counted in the figures, and
    `no_fit`'s breakdown names that term as *the model still starting may take*, true of a start
    that may be under way. The code for a request behind a watch stays `loading` (its turn for the
    one-load slot never came), with words of its own; the re-review's "not `loading`" meant its
    words.
  - **A model `/running` shows starting holds the one-load slot, whatever its record reads**, a
    late unload found across a restart (`draining`) among them. The admitter keeps the last read's
    starting models: `Admitter(…, running=None)`, `restore`'s own read; `observe_running(running)`,
    each read of the core's (Task 18); and its own reads.
  - Its tests: `test_a_watch_never_frees_the_slot_while_running_cant_be_read` (the re-review's P4),
    `test_a_restarted_gates_ticket_it_cant_withdraw_holds_the_slot_until_its_deadline` (the
    constructor's `OSError` path), `test_a_restarted_gates_watch_keeps_a_loaded_models_record_whole`
    (P2), `test_a_restarted_gates_watch_never_serves_a_model_being_drained` (P3),
    `test_a_watch_that_sees_a_start_records_it_starting` (P8),
    `test_a_request_beside_a_watch_keeps_its_own_deadline_and_its_own_blocker` (P6),
    `test_another_models_request_behind_a_watch_hears_why` (P7) and
    `test_a_model_running_shows_starting_holds_the_slot_whatever_its_record`.
- *(Added 2026-10-08, the controller's rulings, at Task 15's second re-review:)*
  - **The watch decides at each read whether the model's record is its to settle** (Minor 1,
    promoted): a record that goes while the watch runs, followed by a claim of the leftover ticket,
    gets the start recorded `starting`, counted, ticketed and settled.
  - **The constructor's watch takes the ticket's id** from the file `_ticket_info` reads (own,
    this model's, this boot's, or no watch at all, since launch's claim refuses any other), so a
    start it sees is ticketed, `loaded` goes, its id goes into `state.issued` while it starts, and
    `started/` is read before it is cleared. Its deadline is capped at the ticket's own `issued_at`
    + `LOAD_CALL_TIMEOUT_S` (Minor 4).
  - Its tests: `test_a_watch_settles_a_start_once_the_record_it_kept_is_gone` (Q8),
    `test_a_start_beside_a_watch_that_frees_still_holds_the_slot` (Q3, `_shown`'s refresh of the
    starting models), `test_a_late_unload_under_way_holds_the_slot_in_its_own_words` (Q7, the loads
    term), `test_a_tickets_deadline_is_capped_by_its_own_issue_never_the_gates_clock`,
    `test_a_constructor_watch_tickets_the_start_it_sees`,
    `test_a_load_the_gate_is_settling_counts_in_a_refusals_figure` (Q1b),
    `test_a_load_that_ends_forgets_running_showed_it_starting`,
    `test_observe_running_rechecks_at_once` and `test_a_watch_that_frees_clears_the_started_record`.

*(Added 2026-10-08, the controller's rulings, at Task 17:)* `Admitter.late_unloads: dict[str, float]`
records each model whose start past its deadline `_late_unload` unloaded, and when `/running` showed
it gone, so the residents' rule (`Drainer.unloaded_why`, Task 16) knows the gate's own abort from a
crash. `RELOAD_AFTER` gains `gate`, *after the gate unloaded it*, for the residents' rule's reloads
after `unknown` and `late_start`. *(Added 2026-10-08, the controller's ruling, at Task 17's review:)*
`Admitter.hold_seen_at(hold) -> float | None`, when admission's passes first saw that brake's hold
standing, from its `_hold_seen`: the floor of rule 5's five minutes.

**Tests** (`spark/tests/test_gate_admission.py`; an injected clock; a stand-in llama-swap whose
loads, `/running` and log lines the test scripts; memory from a list; a temporary `launch` and
`hf_home` with the models' files):

- `test_a_model_that_fits_loads_once_with_a_ticket` — residents loaded (footprints 32, 8, 3,
  holding them), 74 GiB available, the coder 41: one ticket for the coder with deadline now + 200;
  one load call; `Admitted`; a record whose fall is 74 less the reading after; the ticket's
  `footprint_gib` 41 (the footprint, even with a `cold_load_gib` of 33 in the registry),
  `available_gib` 74 and this boot's id.
- `test_a_loaded_model_is_admitted_at_once` — the coder ready → `Admitted(loaded_now=False)`, no
  load call.
- `test_one_load_at_a_time` — two models, both fitting, asked together: the second's load call
  starts only after the first's returns.
- `test_dans_keys_go_ahead_of_agents_and_first_come_within_each` — while a load runs: `agent` A,
  Dan B, `agent` C, Dan D, in that order → loads B, D, A, C; with a third group at `queue` 0 whose
  request E comes after D → B, D, E, A, C.
- `test_the_first_request_that_fits_takes_the_slot` — Dan's coder (doesn't fit) queued ahead of
  `agent`'s embeddings (fits) → the embeddings load; Dan's request keeps its place and loads first
  once memory frees.
- `test_a_residents_reload_goes_ahead_of_dans_request` — a reload of Gemma queued behind Dan's
  coder, both fitting → Gemma loads first.
- `test_a_reload_counts_every_hold_and_waits_without_a_deadline` — a 40 GiB room hold and room for
  Gemma only inside it → the reload doesn't take the hold, sends `resident_waiting` once, and loads
  once the hold ends, an hour later on the injected clock; with a brake hold, the same.
- `test_the_groups_parts_decide_apart` — a group with `uses_hold` and without `reloads_marked`:
  it loads into Dan's hold, and gets `footprint_suspect` for a marked model.
- `test_a_request_for_a_loading_model_joins_its_load_and_waits_past_its_wait` — the coder's load
  takes 50 s; Dan's request (wait 30 s) at 5 s → `Admitted` at 50 s.
- `test_no_fit_after_the_keys_wait_carries_the_moments_numbers` — the examples' moment, Dan's key →
  at 30 s `no_fit`, its message Task 6's Dan text; recorded in `state.refusals`; `refused` emitted.
  *(Added 2026-10-07, at Task 6: with a ceiling that binds, the message's figure is the admitter's
  own `free_for_a_load`, passed as `Moment.free_gib`, not available − reserve − owed.)* *(Added
  2026-10-07, at Task 6's fix round 3: and its expected breakdown is the ceiling's, *(the 102 GiB
  the GPU can allocate, less …)*, compared as the whole text, so the admitter must fill
  `ceiling_gib` and `committed_gib` whenever that term is the smaller. A gate that forgot them would
  pass `refusal`'s own checks, since `available_gib` and `reserve_gib` would be there, and the
  breakdown would no longer add up.)*
- `test_room_appearing_within_the_wait_loads_the_model` — available 48, then 90 at 10 s → loaded
  at 10 s.
- `test_loading_means_the_wait_ran_out_in_the_queue_for_the_slot` — Gemma's load holds the slot
  for 60 s; Dan's request for the coder, which fits, at 0 → at 30 s `loading`, naming Gemma.
- `test_held_by_brake_while_the_hold_stands` — a hold: Dan's request → `held_by_brake` at 30 s; the
  hold lifted at 10 s instead → loaded.
- `test_footprint_suspect_for_agent_and_dans_load_clears_the_mark` — a mark on the coder: `agent`'s
  request → at 600 s `footprint_suspect`, and its notification; Dan's → loaded, the mark gone.
- `test_a_room_hold_counts_for_agent_and_not_for_dan` — available 106, owed 0, a 70 GiB hold:
  `agent`'s coder → at 600 s `no_fit`, Task 6's `agent` text; Dan's → loaded.
- `test_with_dans_job_in_the_hold_agent_reads_nothing_free` — available 36, owed 0, the 70 GiB hold
  → `agent`'s coder, at 600 s, gets Task 6's clamp row, word for word.
- `test_dans_load_shrinks_the_hold_by_what_outside_couldnt_cover` — 50 free for a load, a 41 GiB
  hold: Dan's coder (41) → the hold is 9; a further Dan load of 9 → the hold ends and
  `room_hold_ended` is emitted.
- `test_a_client_gone_leaves_the_queue_and_nothing_loads_for_it` — `agent` waiting for memory,
  then `cancel` → memory frees and no load starts.
- `test_a_load_started_for_a_client_that_went_finishes` — `cancel` after the load call began → the
  load completes and the model's record is `ready`.
- `test_a_load_call_that_times_out_keeps_the_slot_until_running_says_ready_or_gone` — `UNKNOWN`,
  `/running` showing `starting` for 10 s then `ready`: a second request waits until then. *(Corrected
  2026-10-08, at Task 12's review: with its ticket claimed, as launch claims it.)*
- *(Added 2026-10-08, at Task 12's review, the controller's ruling:)*
  - `test_an_unknown_load_whose_ticket_was_unused_frees_the_slot` — `UNKNOWN` (`refused`), the
    ticket still on disk → withdrawn, and a second request's load starts at once.
  - ~~`test_a_refusal_of_llama_swaps_is_never_load_failed` — `failed(429, …)` and `failed(404, …)`,
    each with its ticket unused → the ticket withdrawn, the slot freed, no `load_failed` sent.~~
    *(Replaced 2026-10-08, the controller's rulings, at Task 15:)*
    `test_a_404_or_401_from_llama_swap_is_refused_at_once` — each with its ticket unused → the
    ticket withdrawn, the slot freed, `load_failed` at once in the ruling's words, never tried again;
    `test_a_429_or_503_retries_within_the_wait_then_says_llama_swap_kept_refusing` — tried at 0, 1,
    3, 7 and 15 s, then at 30 s `load_failed`, *llama-swap kept refusing …*, and nothing reads
    `llama_swap_down`; `test_a_load_llama_swap_refused_once_loads_on_its_retry`; and
    `test_a_claimed_start_that_leaves_running_unready_is_a_failed_start`.
  - *(Added 2026-10-08, the controller's rulings, at Task 15:)*
    `test_a_request_for_a_model_being_unloaded_waits_and_says_so` — its `WaitProgress` with `why:
    "draining"`, its `waiting` words, its `waiting` row, `draining` at its deadline, and the load once
    the model is gone; `test_a_brake_hold_without_its_reading_is_worded_as_seen` — Phase 1's hold at
    the gate's first look, and a hold that can't be read seen later.
  - `test_a_load_starting_past_its_deadline_and_20_s_is_unloaded` — the ticket claimed,
    `UNKNOWN`, `/running` showing `starting` past the deadline plus 20 s → the model is unloaded
    and the slot freed. *(Corrected 2026-10-08, at Task 12's re-review: the deadline counts from the
    `started/` record. A start claimed 50 s after the ticket was issued is still `starting`, healthy,
    at the ticket's deadline plus 20 s → not unloaded then; it is unloaded at its `started_at` plus
    200 s.)*
- `test_load_failed_carries_launchs_record_or_the_engines_last_lines` — `failed`, launch's record
  reason `failed to load model` → `load_failed` with Task 6's text; with no record and the last
  line `failed to load model` → the same text.
- `test_a_load_past_its_deadline_says_so` — `failed` with `health check timed out` → Task 6's
  deadline variant.
- `test_not_downloaded_is_refused_before_a_ticket` — the coder's file missing → `not_downloaded`
  at once; no ticket, no load.
- `test_restarting_during_applys_restart_window` — `set_restarting(True)`: Dan's request →
  `restarting` at 30 s; turned off at 10 s with llama-swap up → loaded.
- `test_llama_swap_down_after_the_keys_wait` — `set_llamaswap_up(False)`: Dan's request →
  `llama_swap_down` at 30 s.
- `test_while_restarting_a_down_llama_swap_reads_restarting` — `set_restarting(True)` and
  `set_llamaswap_up(False)`: Dan's request → `restarting` at 30 s; no `llama_swap_down` emitted.
- `test_every_outcome_clears_the_started_record` — ready → `started/` empty and the engine's pid in
  `state.ticketed`; failed → empty, nothing kept; `UNKNOWN`, then gone from `/running` → empty.
- `test_a_load_restored_as_starting_is_ticketed_when_ready` — a new admitter on a state `restore`
  marked the coder `starting`, its `started/` record on disk; `/running` shows it ready → its pid
  in `state.ticketed`, the record gone; 400 s later, no `unticketed_engines`.
- `test_owed_ignores_rss_growth_until_the_registry_turns_it_on` — Gemma 32, its load's fall 25,
  its `RssAnon` up 5 since: `owed_reads_rss` false → owed 7; true → 2.
- `test_a_loads_fall_is_capped_and_flagged_when_other_memory_moved` — the coder's `cold_load_gib`
  30: a fall of 40 → recorded 32, flagged; with no `cold_load_gib`, a fall of 45 → recorded 41,
  flagged.
- `test_an_unused_ticket_is_withdrawn_after_a_failed_load` — `failed` with the ticket still on
  disk → removed.
- `test_a_starting_model_and_the_ceiling_count` — a model starting at 30, committed 43, ceiling
  102: `free_for_a_load` is `min(available − reserve − owed, 59) − 30`.
- `test_waiting_load_started_and_loaded_are_emitted` — a Dan request that waits, then loads:
  `waiting` once, then `load_started`, then `loaded`.
- In `test_registry.py`: `test_a_cold_load_is_optional_and_positive` — absent → None; `0` or
  `-1` → refused, naming `cold_load_gib`.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (the module missing).
- [ ] **Step 2:** `gate/admission.py`, and `cold_load_gib` in the registry; the tests pass;
  `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/gate/admission.py spark/tests/test_gate_admission.py spark/src/spark/registry.py spark/tests/test_registry.py
git commit -m "feat(spark): 🤖 the gate admits one load at a time, Dan's keys first, and refuses with a reason" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 16 [Spark]: the gate's drain, idle unloading, pins and sessions

**Files:**

- Create: `spark/src/spark/gate/policy.py`, `spark/tests/test_gate_policy.py`
- *(Added 2026-10-08, the controller's rulings, at Task 16:)* Modify: `spark/src/spark/messages.py`
  and `spark/tests/test_messages.py` (`llama_swap_down`'s `stuck_stopping` form, and
  `front_not_connected`), `website/reference/notifications.md` (regenerated),
  `spark/src/spark/procs.py` and `spark/tests/test_procs.py` (`procs.owner_uid`), and
  `spark/src/spark/gate/state.py` (two docstrings on resumed drains). *(Added 2026-10-08, the
  controller's rulings, at Task 16's review:)* `spark/src/spark/gateproto.py` and
  `spark/tests/test_gateclient.py` (`AfterLoadProgress`), and `state.py` again
  (`ModelRecord.unload_call_at`).

**Interfaces:**

- `FrontChannel` — the gate's side of the front's calls: `snapshot` (the latest whole in-flight
  report), `connected: bool`, `send(event: dict)` (onto the open `/v1/front/events` stream),
  `drained(model, drain_id)` and `busy(model, drain_id)`.
- `Drainer(front: FrontChannel, llamaswap, admitter, emit, clock)`: `async drain(model: str, why:
  "make-room" | "unload" | "idle") -> bool` — sends `drain` with its `why`; waits for the front's
  `drained`, however long the requests in flight take; unloads; sends `unloaded`; True. For `why:
  "idle"`, the front's `busy` (a request was in flight when it marked the drain) ends it at once:
  nothing unloads, the model's last use is now, and False. ~~Not done
  `DRAIN_GRACE_S` after `drained` (the unload hung), or the channel drops at any point: sends
  `undrain` (when connected) and returns False.~~ *(Struck 2026-10-08, at Task 12's re-review: the
  corrected rule below replaces it.)* It never unloads before `drained`. *(Added
  2026-10-08, at Task 12's review, the controller's ruling:)* the unload is `llamaswap.unload`,
  bounded by `gateproto.UNLOAD_CALL_TIMEOUT_S` (60 s). Its timeout, a `LlamaSwapUnreachable`, isn't
  `llama_swap_down`: v257 still answers `/running` during a stop, since it reads the states outside
  its run loop (`internal/router/base.go:366-376`). On a timeout the gate re-reads `/running`, and
  the model stays counted as `stopping`, its memory not freed, until `/running` shows it gone.
  `llama_swap_down` comes only from `/running` itself. ~~How this meets `DRAIN_GRACE_S`, which is
  shorter than the unload's bound, is for the controller to settle before this task.~~ ~~*(Settled
  2026-10-08, the controller's ruling, after Task 12's fix round:)* the gate never sends
  `undrain` while `/running` shows the model `stopping`: a drain whose unload has begun ends
  only once `/running` shows the model gone (then `unloaded`) or back to ready (then `undrain`),
  and `DRAIN_GRACE_S` goes from 30 to 90 s, past the unload's 60 s bound, so it ends only a
  drain whose unload never answered and whose model `/running` no longer lists as stopping.
  Undrained early, a request would reach llama-swap for a stopping model, which v257 holds and
  then starts again; Task 11's tickets refuse that start, so it costs the request, not memory,
  but the request would fail for no reason Dan could see. A test: an unload that times out
  with `/running` showing `stopping` for 100 s sends no `undrain` until it shows the model gone.~~
  *(Corrected 2026-10-08, at Task 12's re-review, the controller's ruling: v257 never takes back an
  accepted unload, and a stopping model never returns to ready.)*
  - **Once the unload call is sent, the drain ends only when `/running` shows the model gone**
    *(named 2026-10-08, the controller's ruling, at Task 13's re-review: **the sent-unload rule**,
    by which the plan's other tasks refer to it)*:
    then `unloaded`, and True. It never ends with `undrain`. v257 runs an unload it has taken to the
    end, whatever happens to the call (`internal/server/apigroup.go:161`,
    `internal/router/base.go:432-440`). And a stop ends only in `stopped`
    (`internal/process/process_command.go:422-434`). *(Corrected 2026-10-08, the controller's
    ruling, at Task 12's second re-review: from the moment the unload call begins, the call counts
    as sent. Only this rule and the two below then end the drain.)*
  - **The exception is an unload llama-swap never took**, which undrains, and False:
    - one that never had a connection, refused at connect or not made in time, so nothing was
      sent: Task 12's `LlamaSwapNotSent`;
    - ~~by the same reading (added at Task 12's fix round 2, for the controller to confirm), one
      answered with an error, `LlamaSwapAnswered`. v257's 401 and 404 both come before its `Unload`
      (`internal/server/auth.go:31-34`, `internal/server/apigroup.go:153-160`), so the model stays
      loaded, and a drain that waited for it to go would wait for ever.~~ *(Corrected 2026-10-08,
      the controller's ruling, at Task 12's second re-review, which confirms the reading and
      narrows it:)* one answered with `LlamaSwapAnswered` is settled by `/running`, read again at
      once.
      - The model still listed → `undrain`, and False. v257's 401 and 404 both come before its
        `Unload` (`internal/server/auth.go:31-34`, `internal/server/apigroup.go:153-160`), so the
        model stays loaded, and a drain that waited for it to go would wait for ever.
        *(Confirmed 2026-10-08, the controller's ruling, at Task 16:)* the model still listed **as
        `stopping`** is an unload under way (the brake's, say), so the drain waits for `/running` to
        show it gone, and never undrains: that is the sent-unload rule. Only a model listed
        otherwise (ready, starting) undrains.
      - The model gone → `unloaded`, and True, and the unload counts as the gate's own.
        `LlamaSwapAnswered` also covers a 200 whose body broke off or couldn't be read, which v257
        sends only after its `Unload` has returned (`apigroup.go:161-163`).
  - ~~**`DRAIN_GRACE_S`, 90 s, bounds only a drain whose unload was never sent.** One not sent this
    long after `drained` undrains, and False.~~ *(Corrected 2026-10-08, the controller's ruling, at
    Task 12's second re-review:)* **`DRAIN_GRACE_S`, 90 s, runs from `drained` to the moment the
    unload call begins, and no further.** A drain whose call hasn't begun 90 s after `drained`
    (the gate's own step before the call held up) undrains, and False. It never runs alongside the
    call, which may already sit in v257.
  - **The channel-drop clause applies only before the unload is sent.** After that, a dropped
    channel leaves the drain to end at gone. The gate counts that unload as its own, so the
    residents' rule (Tasks 17 and 18) doesn't reload the model.
  - **While the model stays `stopping`**, `/v1/unload` and `/v1/make-room` send a
    `gateproto.StoppingProgress` every `gateproto.STOPPING_EVERY_S` (15 s), so Dan never waits in
    silence (Tasks 17, 19 and 30). Ctrl-C ends the wait, never the unload. *(Corrected 2026-10-08,
    the controller's rulings, at Task 12's second re-review:)*
    - The model counts as `stopping`, `gateproto.ModelState`'s new state, which `spark status`
      shows, from the moment its unload call begins until `/running` shows it gone, not from the
      call's timeout. The first `StoppingProgress` goes 15 s after the call begins.
    - A model still `stopping` `gateproto.STUCK_STOPPING_S` (5 min) after its call began sends one
      alert. It uses `llama_swap_down`'s type and priority, with `why: "stuck_stopping"`, worded
      *llama-swap has been stopping the coder for 5 min; its engine may be stuck. On the Spark,
      `make logs s=llama-swap` shows why.* It is sent once per stop, keyed by the model and the
      call's start.
    - The alert reaches Dan where no stream does: an idle drain, which has none, and a wait he
      left with Ctrl-C. v257's run loop waits on a killed engine's exit with no bound
      (`process_command.go:710-712`), and every model's requests stall meanwhile, while `/running`
      still answers, so Task 14's `LlamaSwapWatch` never fires for it.
    - This task adds the form to `messages.py` (Task 7's `llama_swap_down`, a `why` beside the
      notifier's fields), with its test.
- `idle_due(now, state, registry, snapshot, live: Callable[[Session], bool]) -> list[str]` —
  on-demand models with no request in flight, no live session and no pin, idle at least
  `idle_unload_min`; residents never. The gate drains each, then emits `unloaded` (*after 60 min
  idle*).
- `Pins(state, admitter, emit, clock)`: `pin(model, until, uid)` — Dan's only (a `spark-admin`
  uid); a model not loaded is loaded first, through admission as one of his commands (`kind:
  "command"`); `unpin(model, uid)`;
  `expire(now)` — `pin_ended` for each that ran out.
  *(Added 2026-10-08, the controller's ruling, at Task 10's re-review, on its fix round 2:)* a pin that loads first reports its load, as `/v1/pin` streams it
  (Task 19): `pin(model, until, uid) -> AsyncIterator[dict]` yields a `gateproto.LoadProgress`
  (`{model, label, last_s}`) as the load starts, then `gateproto.PinConfirmation`'s fields; for a
  model already loaded, `PinConfirmation`'s fields alone; a refusal on the way, as a
  `gateproto.GateRefusalBody`, last. Its test: `test_a_pin_that_loads_yields_its_start_first`, the
  coder not loaded → the `LoadProgress`, then the confirmation with `loaded_s`; loaded → the
  confirmation alone, `loaded_s` None. *(Added 2026-10-08, the controller's rulings, at Task 10's second re-review:)* a pin whose load waits for
  the slot or for memory yields a `gateproto.WaitProgress` as it starts waiting, and again
  whenever its reason changes, before its `LoadProgress`, as Task 17's `Room.load` does.
- `Sessions(state, clock, *, proc: Path, may_hold: Callable[[int], bool])`: `register(uid, pid,
  model, label) -> Session | Refusal` — the pid alive and the caller's (its `/proc` `Uid:`);
  at most `SESSIONS_PER_UID` per uid; `renew(id, uid)`; `end(id, uid, *, admin: bool)` — the
  owner or `spark-admin`; `prune(now)` — a session whose process exited, or not renewed for
  `SESSION_TTL_S`, ends. `may_hold(uid)` is false for `spark` and `spark-front`.
- *(Added 2026-10-08, the controller's rulings, at Task 13:)*
  - `register` records the session's `boot_id` and its pid's `procs.start_time` (Task 13's
    `Session` fields). A session is live only while `gate.state.session_live` says so: recorded
    this boot, and its pid still the process that started then (`procs.still_running`). `prune`
    and `idle_due`'s `live` use it, so a pid reused within a boot keeps no model loaded.
  - The drainer saves the drain's id and `why` on the model's record (`drain_id`, `drain_why`)
    ~~when it sends `drain`~~ **before it sends `drain`** *(corrected 2026-10-08, the controller's
    ruling, at Task 13's review: saved first, so a gate that stops between the two never leaves the
    front holding a drain whose id it never saved)*, and `unload_requested_at` before the unload
    call. The record turns `stopping` only once that call is sent, and an `undrain` clears all
    three. `resume(model, drain_id, why)`, which Task 18 calls at start, sends `drain` again under
    the saved id (a new one when None) and goes on as any drain does; for a model already
    `stopping`, it waits for `/running` to show it gone. *(Corrected 2026-10-08, the controller's
    ruling, at Task 16: but a `late_start` drain, which needs no `drained`, as the note at this
    list's end says.)*
  - *(Added 2026-10-08, the controller's ruling, at Task 13's review:)* every origin saves its own
    why: make-room's `make-room`, `spark unload`'s `unload`, the idle check's `idle`, and Task 15's
    late-start abort's `late_start`. A resumed drain with no why saved sends `unknown`, whose words
    name no command (`gateproto.DrainWhy`, Task 13). *(Added 2026-10-08, the controller's ruling, at
    Task 13's re-review: so does each drain the gate finishes at a start after damage, Task 18.)*

- *(Added 2026-10-08, the controller's ruling, at Task 15's review:)* the admitter's `_ready` replaces a model's record whole, so a field
  the drainer saved on a record still `starting` would be lost at ready. So the drainer never marks a
  model the admitter has `starting`: an unload asked of a starting model waits until the admitter's
  load ends, ready (then it drains the ready record, its fields saved before `drain` as above) or
  gone (then there is nothing to unload). Only Task 15's late-start abort saves an unload on a
  `starting` record, and the admitter's own `_ready` and `_undo_unload` handle it. A record `restore`
  left `starting` with its unload requested has no load of the admitter's, so `_ready` never meets
  it.
- *(Added 2026-10-08, the controller's rulings, at Task 15's re-review:)*
  - **A `draining` model still starting holds the one-load slot.** A late unload found across a
    restart is `draining` (Task 13's `restore`), not `starting`; the admitter counts as holding the
    slot any model `/running` last showed starting, whatever its record reads (Task 15), so no second
    start runs beside it while the drainer finishes the unload.
  - **The admitter's branch for an unload of the drainer's that ends a start** (Task 15's review,
    Minor 3: the requests read `draining`) is defensive. With the rule above, that the drainer never
    marks a model the admitter has `starting`, the gate's own drainer never reaches it; it stays for
    a record changed some other way.
- *(Added 2026-10-08, the controller's rulings, at Task 16:)*
  - **A resumed `late_start` drain needs no `drained`.** No request can be in flight to a model that
    never became ready: its waiters are in the gate's queue, not the front's forwarded set. So the
    drainer unloads it without the front, as Task 15's own abort (`_late_unload`) does, which never
    sends `drain` either:
    - `/running` shows it starting: unloaded at once. An unload llama-swap never took
      (`LlamaSwapNotSent`, or answered with the model still starting) is tried again at the next
      look, as Task 15's abort retries, and is never undone to `ready` while the model starts. A
      channel drop changes nothing, since nothing waits on the front.
    - It shows it ready by then: drained as any drain, why `unknown`, since requests may now be in
      flight. (Task 15's own abort, finding its model ready, keeps it, since its load's requests wait
      for it in the queue; after a restart there is no such load.)
    - It shows it gone: `unloaded`.
  - **A front that isn't connected.** `drain()` with the front's call closed sends nothing and
    returns False, its end `front_away`; one whose call drops before its unload is sent ends
    `front_dropped`. Dan's commands word both with `messages.front_not_connected(label)`: *The coder
    wasn't unloaded: the front isn't connected to the gate, so the gate can't wait for the coder's
    requests in flight to finish first. On the Spark, `make logs s=front` shows why.* It matches
    nothing on pi's list. An idle drain just skips, with one journal line while the front stays
    away.
  - **The interfaces beside the plan's**, as built:
    - `FrontChannel()`:
      - `open(first=()) -> asyncio.Queue`: the events route's queue, `hello` and `state` at its
        head; a new call drops the last.
      - `close(queue)`: a drop. Every drain still waiting hears `dropped`, and the words that end a
        drain (`undrain`, `unloaded`) still unsent go to `undelivered`. *(Added 2026-10-14, from the
        CI fixes' after-fix council: `close(queue, unsent=())`. The events route passes the event it
        took off the queue and never wrote, and it is owed ahead of the queue, where it was. A send
        that breaks now ends the call logged at ERROR, by its type and place.)*
      - `opened()`, `dropped() -> asyncio.Event`, `report(snapshot)` (`/v1/front/inflight`),
        `forget()`, and `expect(model, drain_id, *, takes_busy)`: only an idle drain takes `busy`,
        so a stray `busy` never ends another drain's wait.
      - `drained()` and `busy()` return whether a drain waited for that answer.
    - `Drainer(front, llamaswap, admitter, emit, clock, *, on_change=None, poll_s=1.0)`:
      - `drain(model, why, *, progress=None, ended=None) -> bool`: `progress` gets each
        `StoppingProgress`, and `ended` how the drain ended, a `DrainEnd`: `unloaded`,
        `not_loaded`, `gone`, `front_away`, `front_dropped`, `busy`, `not_taken`, `held`,
        `loaded_again` or `broke`. A second drain of a model joins the one under way.
      - `resume(model, drain_id, why, *, progress=None, ended=None) -> bool`.
      - `changed()`: each drain looks again, and any word the front is owed goes once its call is
        open.
      - `send_owed()`: every word the front is owed, kept in `GateState.undrains`.
      - `own_unload(model, since) -> bool`: whether the gate's own unload accounts for a model
        leaving `/running`, for the residents' rule.
      - `stop()`: every drain's task cancelled, each drain left saved for the restart.
      - `on_change` may return an awaitable, awaited where a save must come first: before `drain`
        is sent, and before the unload call, bounded there by the grace.
    - `Pins(state, admitter, emit, clock, *, may_pin, on_change=None)`: `may_pin(uid)` is true for a
      `spark-admin` uid and root. `unpin` returns `{label, idle_min, command}`, what
      `messages.unpinned` takes, or a `policy.Refusal`.
    - `Sessions(state, clock, *, proc, may_hold, on_change=None)`, and `Sessions.live(session)`, the
      `live` that `idle_due` takes.
    - `policy.Refusal(status, message, code=None)`, with `.body() -> GateRefusalBody`: the gate's own
      refusal of a session or a pin, 403 for who may, 404 for a session that isn't there, 409 for
      the rest. It isn't `messages.Refusal`.
  - **Accepted:**
    - A session's label goes on one line of at most 80 characters (`LABEL_MAX`), since Dan's
      terminal shows it.
    - A pin's or a session's end counts as its model's last use, so the model unloads
      `idle_unload_min` after that end, as `pin_ended`'s and `unpinned`'s *it unloads after 60 min
      idle* say.
    - A session's process is the caller's by `procs.owner_uid(pid)`, its real uid, public and
      tested, so `Sessions` reads no private helper of `procs`.
- *(Added 2026-10-08, the controller's rulings, at Task 16's review:)*
  - **A stop that isn't the drainer's own, undone** (the review's I-1). The admitter's own abort of a
    late start marks the record `stopping` before its call. If llama-swap never takes that unload,
    the admitter undoes it, and the model may turn ready, which that abort keeps. A drain that found
    that stop (not resumed, so not its own) waits for gone *or* for the record to leave `stopping`
    while `/running` still lists the model. Then it stops its ticker, goes back through its steps,
    and drains the model as any drain. No *still stopping* line and no stuck alert follow once the
    stop is undone, and no later drain of the model is joined to a stuck one. No `drain` was sent
    for that stop, so the sent-unload rule doesn't bind it.
  - **The stuck alert, once per stop across restarts.** `ModelRecord.unload_call_at` saves the
    unload call's start as the call begins. The stuck alert's key, `stuck:<model>:<call's start>`,
    and its `since` come from it, before a restart and after, so a restarted gate sends the same
    key and the Notifier never sends a second high alert for the same hung stop. A stop the gate
    didn't call (the admitter's abort, the brake's) is dated from `unload_requested_at`. An undrain
    clears it.
  - **An idle drain checks again before it marks the model.** Right before it marks the model, a
    fresh idle drain runs `idle_due`'s rule again, for that model. A pin, a live session, or a use
    that came between `idle_due` and the mark ends it as `busy`, with nothing marked or unloaded.
    `Drainer(…, live=)` takes `Sessions.live` for it.
  - **Two waits that were silent.** While the model loads, the drain sends each caller, once (and
    a caller that joins then), a `gateproto.AfterLoadProgress`, `{kind: "after_load", model,
    label}`, a fifth `PROGRESS_KINDS`. Dan sees it as `messages.unload_after_load(label)`: *Waiting
    for the coder to finish loading before unloading it…*. The save of the drain's id and why
    before `drain` is sent is bounded by `policy.SAVE_BOUND_S`, 5 s. A save that raises, fails, or
    doesn't end in time ends the drain, nothing sent, its end `not_saved`, with an ERROR in the
    gate's journal (*the gate couldn't save its state before draining …, so no drain was sent*).
    Dan sees it as `messages.state_not_saved(label)`: *The coder wasn't unloaded: the gate couldn't
    save its state. On the Spark, `make logs s=gate` shows why.*
  - **A joined drain's why.** Dan's command (`spark unload`, make-room) joining an idle drain gives
    it its why, the stronger reason. The record's `drain_why` is saved with it, so the `unloaded`
    notification says *as `spark unload` asked*. An idle drain the front already answered `busy`
    still ends there, and the command then drains for itself.
  - **`ended` when the gate stops.** `drain()` and `resume()` return False with the end
    `gate_stopping` when the gate stops under them, or is stopping when asked. They never raise the
    gate's own cancellation into the caller. Dan sees it as `messages.gate_stopping(label)`: *The
    gate is stopping, so it can't finish unloading the coder now. Once it's back, `spark status` on
    the Spark shows whether the coder is still loaded.* (The value is named `gate_stopping`, so it
    isn't read as a model that is stopping.)
  - **A session's model is a registry model's name.** `Sessions(…, is_model=)` refuses any other
    name, a role included, with a plain 409: *There's no model '…' in the registry, so no session
    can keep it loaded.* This replaces a length cap on it.
  - **The review's I-2.** Two safeguards gained the tests that fail without them: a word still
    queued when the front's call drops is owed and sent on the next call, and an owed `unloaded`
    goes ahead of a new `drain` of its model.
  - The words above match nothing on pi's list, and each has its test in
    `spark/tests/test_messages.py`.

*(Added 2026-10-08, the controller's rulings, at Task 17:)* `Drainer.unloaded_why(model, since) ->
DrainWhy | None` says why the gate's own unload took a model that left `/running` at or after
`since`: its record's why while its unload is requested (`unknown` when none was saved), the
drainer's own drain's once `/running` showed it gone, or `late_start` for Task 15's abort, from
`Admitter.late_unloads`. `own_unload` is `unloaded_why(…) is not None`. The residents' rule (Task
17's `Room.resident_left`) reloads after `unknown` and `late_start`, never after `unload`,
`make-room` or `idle`. Its test: `test_the_residents_rule_hears_why_the_gate_unloaded_a_model`.

**Tests** (`spark/tests/test_gate_policy.py`; an injected clock; a `/proc` the test builds):

- `test_an_on_demand_model_idle_unloads_after_60_minutes` — the coder last used at T, nothing in
  flight, no session or pin: `idle_due` at T + 59 min → `[]`; at T + 60 min → `["coder"]`.
- `test_a_resident_never_idle_unloads` — Gemma last used a day ago → `[]`.
- `test_requests_in_flight_count_as_use` — the coder last used 2 h ago, 1 in flight → `[]`.
- `test_a_live_session_keeps_its_model` — a session on the coder whose process lives → `[]`.
- `test_a_session_ends_with_its_process` — its process gone → `prune` ends it.
- `test_a_session_expires_12_hours_after_its_last_heartbeat` — renewed at T: kept at T + 12 h − 1 s,
  gone at T + 12 h + 1 s.
- `test_a_uid_holds_8_sessions_at_most` — a ninth → refused, the text naming 8.
- `test_a_session_must_name_a_live_process_of_its_caller` — another uid's pid → refused; a gone pid
  → refused.
- `test_only_the_owner_or_spark_admin_ends_a_session` — `agent` ends its own → ended; another uid
  → refused; `admin=True` → ended.
- `test_spark_and_spark_front_may_not_hold_sessions` — either uid → refused.
- `test_a_pin_keeps_its_model_until_its_time_then_pin_ended` — a pin until T + 8 h: `idle_due` at
  T + 2 h with the coder idle → `[]`; `expire` at T + 8 h → the pin gone, `pin_ended` with Task 7's
  text.
- `test_pins_are_dans_only` — `pin` from `agent`'s uid → refused.
- `test_pinning_a_model_that_isnt_loaded_loads_it_first` — the coder not loaded → admission called
  with `kind: "command"`, then the pin set.
- *(Added 2026-10-08, at Task 10's re-reviews:)* `test_a_pin_that_loads_yields_its_start_first` —
  the coder not loaded → its `LoadProgress`, then `PinConfirmation` with `loaded_s`; the coder
  loaded → `PinConfirmation` alone, `loaded_s` None; the coder's load waiting for Gemma's → a
  `WaitProgress` with `why: "slot"` and `loading_label: "Gemma"` first.
- `test_a_drain_waits_for_requests_in_flight_however_long` — 1 in flight for an hour: no unload;
  `drained` → unload, `unloaded` sent, True.
- `test_the_unload_comes_only_after_drained` — no `drained` → no unload call.
- ~~`test_a_drain_not_done_30s_after_drained_goes_back_to_serving` — `drained`, then an unload that
  hangs → at 30 s `undrain` sent, False.~~ *(Corrected 2026-10-08, at Task 12's re-review, the
  controller's ruling:)* `test_a_drain_whose_unload_is_never_sent_goes_back_to_serving_at_90s` —
  `drained`, then the unload not sent for 90 s → at 90 s `undrain` sent, False; one refused at
  connect (`LlamaSwapNotSent`), or answered 404 (`LlamaSwapAnswered`) → `undrain` at once, False.
  *(Corrected 2026-10-08, the controller's rulings, at Task 12's second re-review:)* the 90 s case
  holds the drainer before the call (the gate's own step before the call blocked) and sees
  `undrain` at 90 s, the call never begun. A hanging unload call is never this case. A 404 with
  `/running` still listing the model → `undrain`, False.
- *(Added 2026-10-08, the controller's rulings, at Task 12's second re-review:)*
  - `test_an_answered_unload_is_settled_by_running` — `LlamaSwapAnswered` for a 200 that broke off,
    `/running` no longer listing the model → `unloaded`, True, and the unload counted as the gate's
    own.
  - `test_a_model_stopping_for_5_min_sends_one_alert` — the unload call begun, `/running` showing
    the coder `stopping` for 6 min → its state `stopping` from the call's start, one
    `llama_swap_down` with `why: "stuck_stopping"` at 5 min, and no second one.
- *(Added 2026-10-08, at Task 12's re-review, the controller's ruling:)*
  - `test_an_unload_that_times_out_waits_for_gone_and_never_undrains` — the unload call times out,
    and `/running` shows the model `stopping` for 100 s → no `undrain` is sent; `unloaded` once
    `/running` shows the model gone, True.
  - `test_a_channel_drop_after_the_unload_was_sent_ends_at_gone` — the channel drops after the
    unload call is sent → no `undrain`; the drain ends True once `/running` shows the model gone,
    and the gate counts the unload as its own.
- `test_every_drain_goes_back_if_the_fronts_channel_drops` — two drains under way, the channel
  drops → both False, no unload. *(Corrected 2026-10-08, at Task 12's re-review: each before its
  unload is sent.)*
- `test_an_idle_drain_that_finds_a_request_unloads_nothing` — `idle_due` names the coder, a request
  lands before the front marks the drain, the front answers `busy` → no unload, False, and the
  coder's last use is now.
- *(Added 2026-10-08, the controller's rulings, at Task 16:)*
  - `test_an_answered_unload_with_the_model_stopping_waits_for_gone` — a 404 while `/running` shows
    the coder stopping → no `undrain`; True once it is gone.
  - `test_a_resumed_late_start_still_starting_is_unloaded_without_the_front` — the front's call
    closed → the unload call at once, no `drain`, the one-load slot held until gone, then *Unloaded
    the coder: its start ran past its deadline.*, and `unloaded` sent once the front is back.
  - `test_a_resumed_late_start_whose_unload_isnt_taken_tries_again_never_back_to_ready` —
    `LlamaSwapNotSent`, then a 404 → the record stays `draining`, its unload requested; tried again
    at the next look, a channel drop changing nothing.
  - `test_a_resumed_late_start_found_ready_is_drained_as_unknown` and
    `test_a_resumed_late_start_found_gone_sends_unloaded`.
  - `test_a_drain_with_the_front_away_sends_nothing_and_says_so` — `front_away`; three idle drains
    with the front away → one journal line, and again once it has been back and gone.
  - `test_each_drain_says_how_it_ended` — `unloaded`, `not_taken`, `front_dropped`, `not_loaded`.
  - In `spark/tests/test_messages.py`: `test_an_unload_the_front_cant_drain_says_why_and_where_to_look`
    and `test_a_stop_that_hangs_sends_llama_swap_downs_stuck_form`; in `spark/tests/test_procs.py`:
    `test_owner_uid_is_a_running_processs_real_uid`.
- *(Added 2026-10-08, the controller's rulings, at Task 16's review:)*
  - `test_a_drain_behind_an_abort_that_was_undone_drains_as_any_other` — the review's probe: the
    admitter's abort marks the coder stopping, llama-swap never takes it, the coder turns ready →
    the drain sends `drain` and unloads after `drained`; no `stopping` line and no stuck alert in
    the six minutes after.
  - `test_a_word_still_queued_when_the_fronts_call_drops_is_sent_on_the_next` (`unloaded` and
    `undrain`) and `test_an_owed_word_goes_ahead_of_a_new_drain`.
  - `test_a_stuck_stop_alerts_once_across_a_restart` — the call begun 20 s after `drained`; the alert
    at 5 min, then the state saved, loaded and restored → the resumed drain's alert has the same
    key and `since`.
  - `test_a_pin_or_session_landing_before_an_idle_drain_marks_the_model_keeps_it`,
    `test_an_unload_behind_a_load_says_it_waits_for_it`,
    `test_a_save_that_fails_or_hangs_before_drain_is_sent_ends_the_drain` (hangs, raises),
    `test_an_unload_that_joins_an_idle_drain_is_reported_as_the_unload`, and
    `test_a_sessions_model_is_a_registry_models_name`.
  - `test_the_gates_stop_leaves_each_drain_saved_for_its_restart` gains `gate_stopping`, and
    `test_a_channel_drop_after_the_unload_was_sent_ends_at_gone` no longer moves its clock back.
  - In `test_messages.py`: `test_a_drains_other_waits_and_ends_say_why_in_dans_words`; in
    `test_gateclient.py`, the progress shapes gain `AfterLoadProgress`.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (the module missing).
- [ ] **Step 2:** `gate/policy.py`; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/gate/policy.py spark/tests/test_gate_policy.py
git commit -m "feat(spark): 🤖 the gate drains before it unloads, and idle-unloads at 60 minutes; pins and sessions" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

*(Added 2026-10-08, at Task 16:)* the commit above also staged `messages.py`, `test_messages.py` and
`notifications.md` by name. The controller's rulings before review went in a second commit, a
`fix(spark)`, with the rest of the Files list and these notes, and those at its review in a third.

***

### Task 17 [Spark]: make-room and its hold, release, load and unload, the residents' preload, the brake's release

**Files:**

- Create: `spark/src/spark/gate/room.py`, `spark/tests/test_gate_room.py`
- *(Added 2026-10-08, the controller's rulings, at Task 17:)* Modify: `spark/src/spark/gateproto.py`
  (`MakeRoomAnswer.ended`, `RECENT_HISTORY`, `RECENT_KEEP_S`, `RESIDENT_RELOAD_EVERY_S`),
  `spark/src/spark/gate/state.py` (`RoomHold.total_gib`, `RecentRecord`, `GateState.recent`,
  `GateState.resident_reloads`), `spark/src/spark/hold.py` (`release_hold(state_dir, expected)`),
  `spark/src/spark/gate/admission.py` (`Admitter.late_unloads`; `RELOAD_AFTER` gains `gate`),
  `spark/src/spark/gate/policy.py` (`Drainer.unloaded_why`), `spark/src/spark/messages.py` and
  `website/reference/notifications.md` (regenerated), with their tests in
  `spark/tests/test_gate_state.py`, `test_gate_policy.py`, `test_messages.py`, `test_gateclient.py`
  and `test_gate_notify.py`; `website/design/plan.md` and the S05 and S14 scenario pages.

**Interfaces:**

- `Room(state, registry, admitter, drainer, emit, clock, *, read_mem, read_hold, release_hold,
  boot_id)`:
  - `plan(target: Decimal | ALL, uid) -> tuple[str, RoomPlan]` — a `plan_id` and Task 5's
    `RoomPlan`, as `/v1/make-room/plan` answers them; every candidate marked:
    its pin, the session using it, its requests in flight and their age, its idle time; from
    `budget.make_room_plan`, the free-now figure the admission one for Dan.
  - `async execute(plan_id, for_s: float | None, uid)` ~~`-> RoomResult(unloaded: list[str], free_gib,
    hold_gib, until, ended: list[str])`~~ *(corrected 2026-10-08, at Task 10's re-review: it yields
    its progress, then `RoomResult(unloaded: list[str], free_gib, hold_gib, until, ended: list[str])`'s
    fields as its last line, as the note below says)* — drains and unloads each, in order; a pin it unloads ends,
    and a session loses its model, each named in `ended` and in `spark status`'s *recent*; sets
    `RoomHold(size = the target, or every GiB free for a load with ALL; until = now + for_s, or
    none; this boot)`.
  - `async release(uid, *, room: bool, brake: bool) -> ReleaseResult(room: RoomDone | None,
    brake: bool, reloading: list[str])`, `RoomDone(unused_gib, total_gib, next_label)` — the fields
    `room_done`'s words need — `room` ends Dan's hold (`room_hold_ended`, *`--done`*); `brake` lifts
    the brake's hold (`release_hold`); each only what it is asked, and each answers with its own
    confirmation (`room_done`, `brake_released_by_dan`); then the reloads that one allows.
    `spark make-room --done` asks `room`, `make brake-release` asks `brake`.
  - `async load(model, uid)` — admission as one of Dan's commands (`kind: "command"`), held up to
    the load call's 200 s; `unload(model, uid) -> AsyncIterator[dict]` — a drain (`why: "unload"`),
    yielding `{inflight: n}` at once and the result when the model is gone, which `/v1/unload`
    streams. *(Added 2026-10-08, at Task 12's review, the controller's ruling:)* `execute`'s unloads
    and `unload`'s go through Task 16's drainer, so an unload
    call's timeout (`gateproto.UNLOAD_CALL_TIMEOUT_S`, 60 s) isn't `llama_swap_down`: the gate
    re-reads `/running`, and the model stays counted as `stopping`, its memory not freed, until
    `/running` shows it gone. *(Added 2026-10-08, at Task 12's re-review, the controller's ruling:)*
    while it stays `stopping`, `unload` and `execute` yield a `gateproto.StoppingProgress` (`{model,
    label}`) every `gateproto.STOPPING_EVERY_S` (15 s), so Dan never waits in silence, and their
    result line comes only once `/running` shows the model gone. A caller that goes ends the
    iterator, never the unload. Its test: `test_an_unload_left_stopping_says_so_every_15_s` — the
    unload call times out and `/running` shows the coder `stopping` for 40 s → two
    `StoppingProgress` lines, then the result once it is gone. *(Corrected 2026-10-08, the
    controller's rulings, at Task 12's second re-review: the lines count from the moment the unload
    call begins, not from its timeout, and each carries `kind: "stopping"`, so the test reads: the
    unload call begun, `/running` showing the coder `stopping` for 40 s → `StoppingProgress` lines
    at 15 and 30 s, then the result once it is gone.)*
  - *(Added 2026-10-08, the controller's rulings, at Task 10's re-review:)* `execute` and `load`
    yield their progress, as `unload` yields its count, since `/v1/make-room` and `/v1/load` now
    stream it (Task 10's notes, Task 19):
    - `execute(plan_id, for_s, uid) -> AsyncIterator[dict]` yields a `gateproto.MakeRoomProgress`
      (`{model, label, inflight}`) as each model's drain begins, then its `RoomResult`'s fields as
      the last line.
    - `load(model, uid) -> AsyncIterator[dict]` yields a `gateproto.LoadProgress`
      (`{model, label, last_s}`) as the load starts (none for a model already loaded), then the
      confirmation's fields.
    - A refusal on the way is the last line, as a `gateproto.GateRefusalBody`.
    - *(Added 2026-10-08, the controller's ruling, at Task 10's re-review, on its fix round 2:)* a
      pin that loads first yields the same `LoadProgress` before its result; Task 16's `Pins.pin`,
      which loads it, has the note, since Task 16 comes first.
    - *(Added 2026-10-08, the controller's rulings, at Task 10's second re-review:)* `load` yields a `gateproto.WaitProgress` as its request starts
      waiting for the slot or for memory, and again whenever its reason changes, before its
      `LoadProgress`. Its test: `test_load_yields_its_wait_before_its_start` — the coder's load
      queued behind Gemma's → `{why: "slot", loading_label: "Gemma", …}` while Gemma loads, then
      the coder's `LoadProgress`, then its result.
  - *(Added 2026-10-08, the controller's rulings, at Task 16:)* `unload` and `execute` drain through
    Task 16's `drainer.drain(model, why, progress=…, ended=…)`, passing `progress`, so each
    `StoppingProgress` reaches their streams. A drain that ends False with `front_away` or
    `front_dropped` (the front's call to the gate isn't open) ends the stream with a refusal line,
    `GateRefusalBody` with `code` None, in `messages.front_not_connected(label)`'s words, with its
    test. Each other `DrainEnd` of a False needs words of its own, which this task adds. The
    residents' rule asks `drainer.own_unload(model, since=…)` whether the gate's own unload took a
    resident that left `/running`.
  - *(Added 2026-10-08, the controller's rulings, at Task 16's review:)* the words this task's
    `unload` and `execute` use for two more ends are Task 16's: `not_saved`,
    `messages.state_not_saved(label)`; and `gate_stopping`, `messages.gate_stopping(label)`. Their
    streams pass each `gateproto.AfterLoadProgress` line through as it comes, as they do
    `StoppingProgress`.
  - `expire(now)` — a hold whose `until` has passed ends (`room_hold_ended`, *its time ran out*).
  - *(Added 2026-10-08, the controller's ruling, at Task 13's review:)* a make-room hold lost with a
    damaged state file sends `room_hold_ended`, its why *the gate's saved state was damaged*. The
    gate can't tell whether a hold stood, so it sends it once, at a start with
    `fresh_after_damage`, worded as a hold that may have stood. This task adds that `why`
    (`damaged`) and its words to `messages`, with its test.
- `Preloader(admitter, registry, emit, clock)`: `async run(models)` — the residents, one at a time,
  each through `admitter.reload(model)` (Task 15: ahead of the queue, every hold counted, no
  deadline); at start it waits for llama-swap with a backoff of 1, 2, 4 … s up to 30 s; a resident
  that doesn't fit waits in the queue, shows as waiting, and sends `resident_waiting` once. It runs
  at start, after a hold ends (only the residents make-room or the brake unloaded), after apply's
  restart (all the residents), and (Dan's decision, 2026-10-07, after the forward-and-back council)
  after an unplanned llama-swap restart — llama-swap answering again with every engine gone, its
  unit started anew, no apply announced — and for a resident that leaves `/running` without the
  gate or the brake unloading it (an earlyoom kill, a crash): that one. *(Added 2026-10-07, at Task
  7, the controller's ruling: each run passes `resident_waiting`'s `after` — `boot`, `hold`,
  `brake`, `apply`, `restart` or `crash` — so a resident that waits reads *Gemma didn't fit at boot:
  …*, not *after the hold ended*.)*
- `brake_release_due(now, above_since: float | None, hold: Hold, state, *, reloads_fit: bool,
  boot_id: str) -> "release" | "wait" | "needs_dan"` — `needs_dan` when Task 13's
  `hold.release_waits_for_dan` says so: a hold from another boot, or within the hour after an
  automatic release ~~(`brake_needs_release`, high, once)~~ (`brake_needs_release`, high, once,
  only for a hold from another boot: *corrected 2026-10-07, at Task 7's review*, as the note below
  says); else `release` only when memory has been above the warn line for `RELEASE_AFTER_S` and the reloads fit; else `wait`. A
  release removes the hold, sends `brake_released` naming what reloads, and reloads the residents
  the brake unloaded, never the model that was loading when it fired. *(Added 2026-10-07, at Task 7,
  the controller's ruling: `brake_needs_release` is sent only for a hold from another boot; a brake
  within the hour after an automatic release has already said it waits for Dan, in its own
  `brake_fired`, Task 14's.)* *(Added 2026-10-08, the controller's ruling, at Task 13's re-review: an
  automatic release sets `state.last_auto_release_at` to its own time and clears
  `state.release_assumed`, since that release is real.)* *(Added 2026-10-08, the controller's ruling, at Task 14's review:)*
  `brake_needs_release` for a hold found after a reboot passes, beside `fired_at`, the hold's
  `available_gib` and the labels of what it unloaded (`hold.unloaded`), each shown when known, and is
  keyed `brake-needs:<boot id>:<episode>` from the hold, the key Task 14's `ingest_brake_events` uses
  for the same brake read from the events file, so the two are one notification.

*(Added 2026-10-08, the controller's rulings, at Task 17, on its questions before any code:)*

- **The residents' rule** (Q1). Task 16's `own_unload` said only whether the gate's own unload took a
  resident, and the drainer forgot the why once the drain ended; and Task 15's own abort of a start
  past its deadline, made without a drain, would have read as a crash, so a start that always hangs
  would reload every 3 minutes or so. Now:
  - `Drainer.unloaded_why(model, since) -> DrainWhy | None` (Task 16's file): the why of the gate's
    own unload that took the model at or after `since`, its record's while its unload is requested,
    the drainer's own drain's once gone, or `late_start` for the admitter's abort, which
    `Admitter.late_unloads` (Task 15's file) records as `/running` shows it gone. `own_unload` is
    `unloaded_why(…) is not None`.
  - `Room.resident_left(model, *, shown, since) -> bool`, which the core calls for each resident
    the last `/running` read listed (as `shown`) and this one doesn't: not while the brake's hold
    stands (it is remembered, and the brake's release reloads it with the hold's own); not after
    the gate's own unload with why `unload`, `make-room` or `idle`; not for a model the brake
    marked; after `unknown` or `late_start` (`after: "gate"`, *after the gate unloaded it*, a
    seventh `resident_waiting` `after` and `RELOAD_AFTER`), and after no unload of the gate's at
    all, a crash or an earlyoom kill (`after: "crash"`). *(Corrected 2026-10-08, the controller's
    ruling, at Task 17's review: this left out the ruling's clause, and the code with it.)* But not
    for a start that ended by itself, last shown `starting` with no unload of the gate's: that is
    its load's outcome, whose `load_failed` already told Dan.
  - **One bound** for those reloads: each resident reloads by itself at most once in
    `RESIDENT_RELOAD_EVERY_S` (3,600 s), the time kept in `GateState.resident_reloads`, saved and
    dropped once an hour old. A second within the hour sends `resident_waiting` once, with
    `again: true` and `command`: *Gemma stopped again within an hour of its last automatic reload,
    so it won't reload by itself. On the Spark, `spark load small` loads it.* (matched by nothing
    on pi's list), keyed `resident-again:<model>:<that reload's time>`. Dan's `spark load`
    (`Room.load`) clears the bound.
- **Q2.** `room_hold_ended` passes `next_label` as admission's `_hold_used_up` does, so the text
  names the on-demand model after the reloads; the test text below is amended to match.
- **Q3.** `brake_released` is sent at the release, the reloads queued, not done, so it says
  *Reloading Gemma, then the embeddings.* Its field is `reloading` (was `reloaded`; Task 7's table
  below is corrected).
- **Q4.** `execute` sets make-room's hold, and saves it (bounded by `SAVE_BOUND_S`), before its
  first drain, so the room each unload frees is never open to `agent`'s requests or the gate's
  reloads. A save that fails ends the run with nothing unloaded: *make-room held nothing and
  unloaded nothing: the gate couldn't save its state. On the Spark, `make logs s=gate` shows why.*
  A drain that ends with its model still loaded ends the run with a refusal line: with something
  unloaded, the hold stays, and the line says what was done, *Unloaded the coder. Gemma wasn't
  unloaded: <that end's words>. The room freed so far stays held for you until `spark make-room
  --done` or a reboot.*; with nothing unloaded, the hold that stood before (or none) is put back.
  *(Added 2026-10-08, the controller's rulings, at Task 17's review: the hold that stays is resized
  to what is free for a load, at most the target, so the line is true; a save that fails says the
  hold Dan had stands as it was, `room_not_saved(had_hold=)`.)*
- **Q5.** `GateState.recent`, `RecentRecord(at, kind, text, model, uids)`: the gate's events for
  `spark status`'s *recent* that aren't refusals, the newest `RECENT_HISTORY` (50), each dropped
  once `RECENT_KEEP_S` (a day) old on every save, a field it doesn't know kept as Task 13's rules
  keep one. Room records a pin make-room ended and the sessions that lost the model (kind
  `make-room`, *make-room unloaded the coder: ~~your pin~~ Dan's pin on it ended, and agent's pi lost
  it.* *(corrected 2026-10-14, the controller's ruling, at Task 29's review: *your pin* read untrue in `agent`'s view, which shows the event when `agent`'s session lost the model; pins are Dan's alone, so the words are now true for every caller who sees them; `messages.room_ended`)*, `uids`
  the caller's, the pin's and each session's), and each release of the brake's hold (kind
  `brake_released`, *brake released; reloading Gemma and the embeddings*, as plan.md's `spark
  status` example has it; Dan's *brake released with `make brake-release`; …*, ~~`uids` his~~
  *(corrected 2026-10-08, the controller's ruling, at Task 17's review: both releases are system
  events, `uids` empty, which every caller sees)*).
- **Accepted as proposed:**
  - `RoomHold.total_gib`, the size the hold was set at, for `RoomDone.total_gib` once Dan's loads
    have shrunk `size_gib`; None, a hold saved before it, reads as `size_gib`.
  - `gateproto.MakeRoomAnswer` gains `ended: list[str]`; `unloaded` and `ended` carry labels and
    phrases (*your pin on the coder*, *the session agent's pi*), as Task 30 prints them.
  - The automatic release removes only the hold it judged: `hold.release_hold(state_dir,
    expected)` moves the file aside, compares, and puts back any other hold, never over a newer one
    the brake wrote meanwhile, which then stands. Room's `release_hold(expected)` callable takes it,
    None for `make brake-release`, which lifts whatever stands.
  - The 5 minutes above the warn line count from no earlier than the hold's own `since`: the
    rate-of-fall watch can fire above 28. A `since` that doesn't parse waits for Dan.
  - `last_auto_release_at` (and `release_assumed` cleared) are saved, the save awaited, before the
    hold file is removed, and put back if nothing was removed; a crash between the two leaves the
    hold waiting for Dan, which errs safe.
  - `brake_needs_release` isn't sent for a hold whose `since` doesn't parse (an unreadable file):
    `held_by_brake`'s words and `spark status` already say it waits for Dan; it is logged once. A
    Phase 1 hold's key is `brake-needs:phase-1:<since>`.
  - The words for each way a drain ends with its model loaded: `messages.not_unloaded(end, label)`,
    `front_away`/`front_dropped`, `not_saved` and `gate_stopping` in Task 16's words, and *The coder
    wasn't unloaded: llama-swap didn't take the unload, so the coder went on serving. …* (`not_taken`),
    *… the gate couldn't begin the unload soon enough after its requests finished, …* (`held`), *… it
    stopped and loaded again while the gate was draining it, …* (`loaded_again`), *… the gate's drain
    broke before the unload, …* (`broke`), and *… a request reached it first, …* (`busy`, which no
    command meets). Each is checked against pi's list.
  - `room_hold_ended`'s `damaged`, with no usage and no reloads: *If make-room was holding room for
    you, that hold has ended: the gate's saved state was damaged, so it can't tell whether one
    stood. On the Spark, `spark make-room` holds room again.*
  - `Room.unload` of a model that isn't loaded is a refusal line, *The coder isn't loaded, so there's
    nothing to unload.*, never *Unloaded the coder.*; a name the registry doesn't have, *There's no
    model 'x' in the registry, so there's nothing to unload.* (or *load*).
- **The interfaces, as built** (beside the plan's):
  - `Room(…, *, read_mem, read_hold, release_hold, boot_id, front=None, live=None,
    on_change=None)`: `front` the FrontChannel, whose snapshot gives the requests in flight; `live`
    `Sessions.live`; `on_change` may return an awaitable, awaited where a save comes first.
    ~~`registry` is replaced when the registry is read again.~~ *(Struck 2026-10-08, the controller's
    ruling, at Task 17's re-review: `registry` reads the admitter's, as Task 17's review ruled.)*
  - `plan(target, uid)` takes a `Decimal` (an int or float is read as its repr reads) or `ALL`, and
    refuses a size that isn't above 0 with `ValueError`. A plan is kept for `execute` once; the
    newest eight are kept. A plan unknown or used: *That make-room plan isn't one the gate has: it
    was used already, or the gate restarted since. Run `spark make-room` again.*; a `for_s` that
    isn't above 0: *A make-room hold's time has to be more than 0 seconds.*
  - `execute`'s hold: ~~the target; asked for more than unloading everything frees,~~ the least of
    the target and what is free for a load once the unloads are done *(corrected 2026-10-08, the
    controller's rulings, at Task 17's review: every run's hold is capped so, and one that ends
    short is sized the same)*; for `ALL`, every GiB then free for a load. A caller that goes ends the
    iterator: the drain under way goes on, and what it unloads is held, its pin ended and its
    sessions recorded, whether or not the caller is there; the run is then settled as a refused one
    (Task 17's review, above).
  - `at_start(ended)`: at the gate's start, after `restore`, `room_hold_ended` for the hold another
    boot left (`reboot`), and, at a start fresh after damage, once, for one that may have stood
    (`damaged`), keyed `room:damaged:<damaged_at>`.
  - `async check_brake(now, *, above_since) -> "release" | "wait" | "needs_dan" | None` acts on
    `brake_release_due`; None with no hold, when a resident that left while one stood reloads now.
  - ~~`Preloader(admitter, registry, emit, clock, *, llamaswap, sleep=asyncio.sleep)`~~
    `Preloader(admitter, registry, emit, clock, *, llamaswap, read_hold, on_change=None,
    sleep=asyncio.sleep)` *(corrected 2026-10-08, the controller's ruling, at Task 17's re-review:
    `read_hold` is required since Task 17's review)*: `run(models, after)` probes `/running` with
    `backoff()` (1, 2, 4 … 30 s), then queues every reload in one step, so they load one at a time,
    in order, ahead of any request; a model the brake marked is left out, since its reload would
    wait in the queue for ever. Cancelling `run` ends only its wait.
  - `brake_release_due` and `fired_at(hold)`; `RoomResult`, `RoomDone` and `ReleaseResult` are
    frozen dataclasses, sent as `dataclasses.asdict`.

*(Added 2026-10-08, the controller's rulings, at Task 17's review:)*

- **A run whose caller goes** (Dan's Ctrl-C, or the gate stopping) is settled as a refused one: a
  `try/finally` in `execute` puts back the earlier hold when nothing was unloaded and no drain is
  under way; with one under way, its done-callback settles the run when it ends. A model a drain
  unloads goes on the hold that stands, this run's or one that has replaced it, so that hold's
  `--done` reloads it; with none standing, a resident reloads at once. The run counts each model
  itself as its drain ends, and the callback only once more, so the result never misses one.
- **A run that ends short keeps a hold sized as a full run's**: the target or what is free for a
  load then, whichever is less (for `ALL`, all of that), so *The room freed so far stays held for
  you* is true. A full run's hold is capped the same way, so *… free for a load, and … of it is
  held for you* stays true when memory moved between the plan and the run.
- **System events** in *recent* have empty `uids`, which means everyone: both releases of the
  brake's hold are recorded so.
- **A crash in `release_hold`'s window** (the hold moved aside, not yet linked back) left no hold.
  `hold.recover_release(state_dir)`, which the core calls at start before anything reads the hold
  (Task 18), puts back a hold found aside when no hold file stands, and with a newer one standing
  keeps that one and removes the one aside. It fails safe.
- **The five minutes** count from no earlier than when the gate first saw the hold too
  (`Admitter.hold_seen_at`, from its `_hold_seen`; `brake_release_due(…, seen_at=)`): the brake's
  time has no zone, and reads an hour early across a clock going back (Task 23's note).
- **Left out of every automatic reload** (`room.kept_out`): a model the brake marked, the one the
  standing hold was loading (its mark may not be read in yet), and, after a hold lifted outside the
  gate, the one that hold was loading; and a resident Dan unloaded with `spark unload` this boot,
  `GateState.dans_unloads`, saved, cleared by his `spark load` or a reboot, which the boot preload
  honours.
- **llama-swap's unplanned restarts count in the hourly bound**: `Preloader.run(…, "restart")`
  stamps each resident it reloads; a second unplanned restart within the hour reloads none of those
  stamped, and one `resident_waiting` says so and names each `spark load` (~~*The model service
  restarted again within an hour of its last unplanned restart, so Gemma, the embeddings and
  whisper won't reload by themselves. On the Spark, `spark load small`, `spark load embed` and
  `spark load stt` load them.*~~ *(struck 2026-10-08, the controller's ruling, at Task 17's
  second re-review, and at Task 17's re-review before it: worded from the stamp, as the second
  re-review's block below has it)*). Boot and `make apply`'s restart reload as normal.
- **`spark unload` of a pinned model** ends the pin (and its sessions lose the model), recorded in
  *recent* (kind `unload`, *`spark unload` unloaded the coder: ~~your pin~~ Dan's pin on it ended.*,
  corrected 2026-10-14 at Task 29's review, as Q5's line above), and its
  answer, `UnloadDone`, gains `pin_ended`, which Task 30 words *Unloaded the coder; the pin on it
  ended.* (`messages.unloaded(label, pin_ended=True)`).
- **The smaller ones:** `brake_released` is sent when MemAvailable can't be read, *Brake released at
  03:40; what was available couldn't be read. …* (`available_unknown`); a rolled-back release's
  save is awaited, and one that fails is an ERROR in the journal; `room_not_saved(had_hold=)` says
  the hold Dan had stands as it was; `Room.registry` and `Preloader.registry` read the admitter's;
  `Preloader(…, read_hold, on_change=None)` reads the standing hold and saves the bound.
- Their tests: `test_a_resident_whose_start_ended_by_itself_isnt_reloaded`,
  `test_a_run_whose_caller_goes_puts_back_the_earlier_hold` (`aclose()` at the first line),
  `test_a_run_whose_caller_goes_mid_drain_is_settled_when_the_drain_ends`,
  `test_a_resident_unloaded_on_a_hold_since_replaced_reloads_at_done`,
  `test_a_target_hold_is_capped_at_what_is_free_after_the_run`,
  `test_the_result_never_misses_the_last_model_whatever_order_the_callbacks_run_in`,
  `test_the_five_minutes_count_from_no_earlier_than_the_gate_first_saw_the_hold`,
  `test_the_gate_counts_from_when_its_admission_first_saw_the_hold`,
  `test_the_preload_leaves_out_the_model_the_standing_hold_was_loading`,
  `test_a_hold_lifted_outside_the_gate_reloads_what_left_but_never_its_loading_model`,
  `test_brake_released_says_so_when_memavailable_cant_be_read`,
  `test_a_rolled_back_release_is_saved_before_it_counts_as_none`,
  `test_a_run_whose_hold_cant_be_saved_says_the_earlier_hold_stands`,
  `test_two_unplanned_restarts_in_an_hour_leave_the_residents_for_dan`,
  `test_dans_unload_of_a_resident_lasts_across_a_gate_restart_until_spark_load`,
  `test_unloading_a_pinned_model_ends_its_pin_and_says_so` and
  `test_room_and_preloader_read_the_admitters_registry`; beside them,
  `test_a_crash_between_release_holds_rename_and_its_link_back_leaves_a_hold_the_start_puts_back`
  and `test_dans_unloads_last_the_boot_and_no_longer` (`test_gate_state.py`) and
  `test_fix_round_1s_words_at_task_17s_review` (`test_messages.py`). The save-first test now proves
  the order (the first save that holds the room came before any drain was sent), and the partial
  run's test asserts the hold resized to 50.

*(Added 2026-10-08, the controller's rulings, at Task 17's re-review:)*

- **A caller that goes during the first save.** `execute`'s `try` now opens before the save that
  must come first, so a caller that goes during it (Dan's Ctrl-C right after he confirms, or the gate
  stopping) leaves the earlier hold, put back and saved again, and admission told.
- **One make-room run at a time.** A second `execute` while one runs is refused at once, before its
  plan is taken, in Task 7's voice, matched by nothing on pi's list: ~~*make-room is already
  running: wait for it, or `spark make-room --done` ends its hold.*~~ (`messages.room_running`)
  *(words corrected 2026-10-08, the controller's ruling, at Task 17's second re-review: they name
  what is still under way, the block below)*. A run counts
  as running until its result or its refusal, or, its caller gone, until it is settled.
- **The restart form is worded from the stamp:** ~~*Gemma already reloaded by itself within the
  hour, so it won't again by itself after the model service's restart. On the Spark, `spark load
  small` loads it.* (and the plural form)~~ *(corrected 2026-10-08, the controller's ruling, at Task
  17's second re-review: the stamp records a reload queued, never one done, so the words now say
  each one's automatic reload this hour is used, the block below)*, since a crash's reload and a
  restart's share the bound. The
  restart bound leaves out the residents already loaded or loading, neither naming nor stamping
  them.
- **Dan's `spark unload` mark ends when the model loads again by any path**: admission's ready (a
  request, a pin, `spark load`), and `restore` for a model `/running` lists. `_bounded_reload` asks
  `kept_out` before it stamps, so `resident_left`'s True always means a reload was queued.
- **Dan's release lifts every hold left aside too** (`hold.release_hold(state_dir)`, the gate's path
  and `make brake-release`'s fallback with the gate down), so a hold Dan lifted never comes back.
  `hold.recover_release` returns the hold it put back, or None (nothing aside, or the brake's newer
  hold standing), and says so. A hold it put back that then waits for Dan sends
  `brake_needs_release` once, `recovered: true`, keyed `brake-needs:recovered:<boot>:<episode>`:
  *New loads are still paused from the brake at 03:12 (19.6 GiB available; it unloaded the coder):
  the gate stopped while it was lifting that hold, so it waits for you. On the Spark, `make
  brake-release` resumes them.* Task 18 passes it as `room.at_start(ended, recovered=…)`.
- **`Room._hold` keeps the last hold that parsed**: an unreadable read never replaces it with a
  stand-in whose `loading` is None.
- **A gate killed mid-run:** `Room.resumed_drain_ended(model, why, end)`, which Task 18 calls with
  each resumed drain's end, puts a `make-room` drain's model, once gone, on the room hold that
  stands, so its `--done` reloads it.
- Their tests: `test_a_caller_that_goes_during_the_first_save_leaves_the_earlier_hold` (P9),
  `test_one_make_room_run_at_a_time`, `test_the_restart_form_says_what_the_stamp_says` (P8),
  `test_the_restart_bound_leaves_out_a_resident_already_loaded` (P6),
  `test_a_load_by_any_path_clears_dans_unload_mark` (P5),
  `test_a_hold_put_back_at_start_that_waits_for_dan_says_so` (P4d),
  `test_one_unreadable_read_never_loses_the_loading_model` (P7) and
  `test_a_resumed_make_room_drain_puts_its_model_on_the_hold_that_stands`; in
  `test_gate_state.py`, `test_dans_release_also_lifts_a_hold_left_aside_so_it_never_comes_back` (P4a,
  P4b), the recovery test's P4c, and `restore` ending a mark for a model `/running` lists; and the
  new words in `test_messages.py`.

*(Added 2026-10-08, the controller's rulings, at Task 17's second re-review:)*

- **The one-run refusal names what is still under way**, never `--done`, which ends the hold and
  not the drain: *make-room is still unloading the coder from its earlier run: try again once that
  finishes.*, or, with no drain under way, *make-room's earlier run is still under way: try again
  once it finishes.* (`messages.room_running(label)`, matched by nothing on pi's list). The *one
  make-room run at a time* note above had *make-room is already running: wait for it, or `spark
  make-room --done` ends its hold.*
- **The lock's release:** `_room_drain_done` settles an abandoned run in a `finally`, so a fault
  while recording (logged) never leaves make-room refusing every run until a restart.
- **The restart form says what the stamp records** (a reload queued, never one done): *Gemma's one
  automatic reload this hour is used up, so it won't reload by itself after the model service's
  restart. On the Spark, `spark load small` loads it.*, and for several, *Gemma, the embeddings and
  whisper have each used their one automatic reload this hour, so they won't reload by themselves
  after the model service's restart. …* `NOTIFICATION_DOC`'s lead-in matches, and the page is
  regenerated.
- **`resumed_drain_ended`:** with no room hold standing, a resumed make-room drain's resident
  reloads at once (`after: "hold"`), as `_room_record` does; and a resumed `spark unload` drain's
  resident is marked Dan's (`dans_unloads`), as `Room.unload` marks it.
- **A hold put back after a reboot** says so: `brake_needs_release` gains `rebooted`, with
  `recovered`, *After the reboot, new loads are still paused from the brake at 03:12 (…); the gate
  had stopped while it was lifting that hold. On the Spark, `make brake-release` resumes them.*
- **The journal line** when lifting the hold raises says it stands, or, moved aside and not put
  back, comes back at the gate's next start.
- Their tests: `test_done_doesnt_end_a_run_whose_drain_is_still_under_way_and_the_refusal_says_so`
  (N2), `test_a_fault_while_recording_an_abandoned_run_still_settles_it` (N1),
  `test_the_restart_form_is_true_in_a_crash_loop`,
  `test_a_resumed_drain_with_no_hold_standing_reloads_the_resident_and_a_resumed_unload_marks_it`
  (N5) and `test_a_hold_put_back_from_an_earlier_boot_mentions_the_reboot`;
  `test_a_run_whose_caller_goes_mid_drain_is_settled_when_the_drain_ends` gains a second run that
  isn't refused, and the unreadable-read test's no-op assert now checks `needs_dan`.

**Tests** (`spark/tests/test_gate_room.py`; an injected clock; stand-ins for the admitter's loads
and the drainer):

- `test_make_room_lists_everything_largest_first_with_marks_and_requests_in_flight` — the residents
  and the coder loaded; the coder pinned by Dan and used by `agent`'s pi session, idle 12 min;
  Gemma with 1 request in flight for 3 min → candidates the coder 41 (pinned, *agent's pi*, idle
  12), Gemma 32 (1 in flight, 180 s), the embeddings 8, whisper 3.
- `test_make_room_frees_until_its_size_is_free_for_a_load` — 9 free for a load, plan for 40 →
  unload the coder, 50 after.
- `test_make_room_asked_too_much_shows_the_most_and_unloads_nothing_unconfirmed` — the python job's
  moment, plan for 70 → not enough, the most 61; nothing unloaded until `execute`.
- `test_make_room_holds_the_room_until_done_its_time_or_the_next_boot` — execute for 40 with
  `for_s` 8 h → `RoomHold(40, T + 8 h)`; `expire` at T + 8 h → ended, `room_hold_ended` *its time
  ran out*; without `for_s`, no end.
- `test_make_room_all_holds_the_whole_box` — `ALL` → everything unloaded, the hold every GiB then
  free for a load.
- `test_unloading_a_pinned_model_ends_its_pin_and_status_says_whose` — the pinned coder in the
  plan → its pin gone; `ended` names the pin and *agent's pi*; a *recent* entry names both.
- `test_no_automatic_reload_takes_the_held_room` — 82 free for a load, 70 held: the preloader's
  Gemma (32) waits; `resident_waiting` once.
- `test_done_reloads_what_make_room_unloaded_one_at_a_time_if_they_fit` — make-room unloaded Gemma
  and the coder: `release` → Gemma reloads, the coder doesn't; `room_hold_ended`'s text ends
  ~~*Reloading Gemma.*~~ *(corrected 2026-10-08, the controller's ruling, at Task 17: with the
  embeddings unloaded too, so the one-at-a-time shows)* *Reloading Gemma, then the embeddings; the
  coder loads on its next request.*
- `test_done_with_nothing_to_reload_says_so` — make-room unloaded only the coder → *… Nothing to
  reload: the coder loads on its next request.*
- `test_the_brake_releases_after_5_minutes_above_28_if_the_reloads_fit` — above 28 since T: at
  T + 4 min 59 s `wait`; at T + 5 min `release`; the hold removed; `brake_released`; the reloads
  one at a time.
- `test_the_brake_waits_while_the_reloads_wouldnt_fit` — above 28 for 5 min, Gemma not fitting →
  `wait`.
- `test_at_most_one_automatic_release_an_hour` — released at T, fired again at T + 30 min, above
  28 for 5 min → `needs_dan`, ~~`brake_needs_release` once~~ and no `brake_needs_release`, since that
  brake's `brake_fired` said so *(corrected 2026-10-07, at Task 7, the controller's ruling)*.
- `test_a_hold_from_a_previous_boot_waits_for_dan` — the hold's `boot_id` `b1`, now `b2` →
  `needs_dan`, *After the reboot, …*; a Phase 1 hold, its `boot_id` None → `needs_dan` too.
- `test_the_model_loading_when_the_brake_fired_isnt_reloaded` — the hold's `loading` the coder →
  the release reloads the residents only, and `brake_released` ends *The coder was loading when it
  fired, so it loads again only when you ask.*
- `test_done_ends_only_the_room_hold` — a room hold and a brake hold, `release(room=True)` → the
  room hold ended, the brake's hold still standing, and `room_done`'s words.
- `test_brake_release_ends_only_the_brakes_hold` — the same, `release(brake=True)` → the brake's
  hold lifted, Dan's hold still standing, and the reloads kept out of it.
- `test_the_preload_waits_for_llama_swap_then_loads_one_at_a_time` — llama-swap unreachable three
  times (backoff 1, 2, 4 s), then up → Gemma, the embeddings, whisper loaded in registry order,
  each after the last, each through `admitter.reload`.
- `test_the_residents_come_back_after_an_unplanned_llama_swap_restart` — llama-swap's unit started
  anew, no apply announced, `/running` empty → the three residents reloaded one at a time.
- `test_a_resident_killed_outside_the_gate_reloads` — Gemma leaves `/running` with no drain and no
  brake event → Gemma reloaded; Gemma unloaded by the brake → not, until the release.
- `test_release_answers_the_fields_its_words_need` — `release(room=True)` with 40 GiB held and
  unused, the coder next → `RoomDone(40, 40, "the coder")`.
- `test_unload_yields_the_count_first` — 1 in flight → `{inflight: 1}` at once; the result once the
  drain is done.
- *(Added 2026-10-08, at Task 10's re-review:)* `test_execute_yields_each_drain_as_it_begins` — a
  plan unloading the coder (1 in flight) and Gemma → `{model: "qwen3.8-27b", label: "the coder",
  inflight: 1}` before the coder's drain is done, then Gemma's line, then the result's fields last.
- *(Added 2026-10-08, at Task 10's re-review:)* `test_load_yields_its_start_then_its_result` — the
  coder not loaded, its last load 24 s → `{model: "qwen3.8-27b", label: "the coder", last_s: 24}`
  as the load starts, then the confirmation's fields once it is ready; the coder already loaded →
  the confirmation alone.
- *(Added 2026-10-08, at Task 10's second re-review:)* `test_load_yields_its_wait_before_its_start`
  — the coder's load queued behind Gemma's → `{model: "qwen3.8-27b", label: "the coder", why:
  "slot", loading_label: "Gemma", …}` while Gemma loads, then the coder's `LoadProgress`, then its
  result.

- *(Added 2026-10-08, the controller's rulings, at Task 17:)*
  - `test_two_late_starts_in_an_hour_reload_once_then_wait_for_dan` — Gemma's start hangs past its
    deadline twice within the hour → one reload (`after: "gate"`), then `resident_waiting`'s
    *won't reload by itself* form, once, and no second reload; an hour after that reload, it
    reloads again.
  - `test_dans_load_clears_the_residents_bound`,
    `test_the_gates_own_unload_reloads_a_resident_only_when_it_wasnt_dans_choice` (`unload`,
    `make-room`: no; `unknown`, `late_start`: yes) and
    `test_a_model_that_isnt_a_resident_never_reloads_by_the_rule`.
  - `test_a_run_refused_part_way_keeps_the_hold_and_says_what_it_unloaded` and
    `test_a_run_that_unloaded_nothing_puts_back_the_hold_that_stood_before`.
  - `test_the_hold_is_set_and_saved_before_the_first_drain_so_no_reload_takes_the_room` — Gemma's
    reload waiting for memory while make-room unloads the coder → the hold saved before the drain
    is sent, and Gemma never loads into the freed room.
  - `test_make_room_starts_from_the_gates_own_figure_not_memavailable_less_the_reserve`, with the
    ceiling binding.
  - `test_brake_release_due_decides_by_rule_5` (a brake fired above the line counts from its own
    time; a `since` that doesn't parse waits for Dan), `test_the_release_never_lifts_a_newer_brakes_hold`
    and `test_a_release_whose_save_fails_lifts_nothing`.
  - `test_a_hold_lost_at_a_reboot_or_to_damage_says_so_once`,
    `test_a_plan_is_used_once_and_an_unknown_one_is_refused_in_words`,
    `test_an_unload_left_stopping_says_so_every_15_s`,
    `test_an_unload_with_the_front_away_says_why_in_words`,
    `test_an_unload_llama_swap_never_took_says_so`,
    `test_an_unload_of_a_model_not_loaded_or_unknown_is_refused_never_said_done`,
    `test_a_load_is_one_of_dans_commands_and_may_load_into_his_hold`,
    `test_a_refused_load_says_so_last`, `test_the_preloads_backoff_doubles_to_30_s`,
    `test_the_preload_skips_the_model_the_brake_marked` and
    `test_a_preload_that_goes_leaves_its_reloads_queued_and_ends_quietly_when_the_gate_stops`.
  - Beside them: `test_the_residents_rule_hears_why_the_gate_unloaded_a_model`
    (`test_gate_policy.py`); `test_recent_keeps_the_newest_50_for_a_day_and_fields_it_doesnt_know`,
    `test_the_residents_reload_times_survive_a_restart_and_go_after_an_hour`,
    `test_a_room_hold_saved_before_its_total_reads_as_its_size` and
    `test_release_hold_with_the_hold_it_judged_lifts_only_that_hold` (`test_gate_state.py`);
    `test_every_drain_that_leaves_its_model_loaded_says_why_in_dans_words`,
    `test_make_rooms_own_words_for_a_run_refused_part_way_and_its_other_refusals`,
    `test_a_room_hold_lost_to_damage_says_one_may_have_stood`,
    `test_a_resident_that_stops_again_within_the_hour_waits_for_dan` and
    `test_brake_released_says_the_reloads_are_under_way_not_done` (`test_messages.py`).

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (the module missing).
- [ ] **Step 2:** `gate/room.py`; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/gate/room.py spark/tests/test_gate_room.py
git commit -m "feat(spark): 🤖 make-room holds the room it frees; the gate releases the brake within bounds and reloads the residents" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

*(Added 2026-10-08, at Task 17:)* the commit above also staged, by name, the files the controller's
rulings at Task 17 add to the Files list.

***

### Task 18 [Spark]: the gate's core — its loops, the activity record, apply's hold and the bypass check

**Files:**

- Create: `spark/src/spark/gate/core.py`, `spark/tests/test_gate_core.py`

**Interfaces:**

- `GateCore(registry, state, …)` — ties Tasks 13–17 together. It reads memory every 250 ms and
  llama-swap's `/running` every second, the top holders (`nvidia-smi`) every 5 s, each off the
  event loop where it could block; writes the activity record every second; ingests the brake's
  events every second (with the registry, Task 14); watches the four units every 5 s; runs the
  idle check, the pins' and the hold's expiry, and the brake's release check every 5 s; saves the
  state on every change; sets `clean_shutdown` false at start and true on a clean stop. An
  engine's pid is `procs.engine_pid(port, recorded=<its state.ticketed pid>)`, so the holders and
  the bypass check never count the stack's own engine as an outside process. *(Added 2026-10-08,
  at Task 13: with `recorded_start=<its Ticketed.start_time>` too, without which no recorded pid
  is trusted.)* *(Added 2026-10-08, at Task 14, from the controller's rulings there:)* it passes
  `ingest_brake_events` its clock as `now` and, as `starts`, each starting model's
  `available_at_start` from its ticket, and emits each result through the `Notifier`; runs
  `Notifier.run()` as a task, saving the state on its `on_change`; calls
  `BackUpWatch.gate_restarted` on the state as loaded, before it sets `clean_shutdown` false and
  clears `fresh_after_damage`; reads each unit with `units.unit_state` off the event loop, catching
  `UnitStateError`, into `BackUpWatch.observe`; and feeds `LlamaSwapWatch.observe` each `/running`
  read, with llama-swap's unit as last read and `state.applying`. *(Added 2026-10-08, the controller's
  rulings, at Task 14's review:)*
  - **The current boot.** It passes `ingest_brake_events` this boot's id as `boot_id`.
  - **The order, so no mark's reading is lost.** Each second it ingests the brake's events before it
    reconciles `/running`, so a starting model's `available_at_start` is still in `starts` when the
    brake's unload of it is read; or it keeps a starting model's reading until that model's events
    are read.
  - **The gate's own return.** Before it writes its first activity record, it reads the last run's
    `activity.json` `written_at` and passes it to `BackUpWatch.gate_restarted` as `last_alive`; and
    it feeds `BackUpWatch.observe("gate", …)` from `unit_state("gate")` with the other three, so the
    downtime is systemd's within a boot.
  - **llama-swap's return.** `BackUpWatch.observe("llama-swap", st, answering=…)` takes whether
    `/running` answered at the last read, which the core must pass.
  - **`emit`'s `ValueError`.** A production path that gets it (the brake's ingest, the unit watch,
    the admitter's and the drainer's emits) logs one plain line, naming the type and the error, and
    carries on; it never crashes the gate. The tests still see it raise.
  - **A clean stop** calls `Notifier.flush()`, then `await Notifier.drained()`, which returns by
    5 s, within uvicorn's `GRACEFUL_S`.
  - **`spark status`'s ntfy health** carries `Notifier.dropped` (`NtfyHealth.dropped`).
- The activity record, `GATE_STATE/activity.json`, written whole every second: `{written_at,
  boot_id, models: {name: {state, inflight, last_use}}}`, and for a model `starting`, its
  `admitted_gib`, `started_at` and `available_at_start` from its ticket — what the brake reads
  (Task 23). A model is `starting` there from the moment its ticket is issued, not from when
  `/running` shows it, so a load's first second is never read as an unexplained fall.
- The residents' return (Dan's decision, 2026-10-07): when the unit watch sees llama-swap started
  anew with no apply announced and `/running` answering with every engine gone, or `/running`
  loses a resident that neither a drain nor a brake event accounts for, the core runs Task 17's
  `Preloader` for those residents.
- The front's model list: `hello` and every `state` carry the registry's models (`[{name, roles,
  label, resident}]`), and a registry re-read (an apply's end) sends a `state` with the new list,
  so a renamed or added model reaches the front without its restart.
- The apply hold: `drain-all` writes `state.applying` and saves it before it answers; `apply/renew`
  moves its `renewed_at`; a gate that starts with it set holds as before (admission restarting,
  `hello` with `applying` true). `end_apply(why)` is its one end, whatever ends it: `apply/end`,
  `undrain-all`, the unit watch seeing llama-swap started after `begun_at` with `/running`
  answering, or the hold not renewed for `APPLY_LAPSE_S` (60 s), checked every second, before
  `begin` as after. In one step of the event loop, with nothing admitted in between, it marks the
  hold ended and saves it, re-reads the registry, sends `release_all`, and queues the residents'
  reloads ahead of anything else (Task 15's order); then `apply_restarted` when llama-swap did
  restart, and a line in *recent* naming why it ended. A second call finds `ended` and does
  nothing.
- The bypass check, every 5 s: Task 8's engines by port, each pid against `state.ticketed` and the
  live `started/` records → `health.unticketed_engines`; launch's `no_ticket` refusal records, each
  counted once as it appears this boot → `health.no_ticket_refusals`. *(Corrected 2026-10-08, at
  Task 11's review, the controller's ruling:)* a live `started/` record counts as ticketed only when
  its ticket's `id` is one the gate issued (`state.issued`, Task 13), since an engine can write
  `started/`, and a forged record must not hide an engine from this check; launch's `ticket_expired`
  refusals count in `no_ticket_refusals` alongside `no_ticket`, since a start around the gate that
  meets a leftover ticket is refused `ticket_expired`; `tickets.started` raising `OSError` is caught
  and reported under `health`, and the check counts no record as ticketed meanwhile.
- `quiet() -> dict` — `/v1/quiet`'s answer, each request's `key_label` from the front's snapshot's
  `requests` (Task 10). *(Added 2026-10-15, at Task 32's review (C1), the controller's ruling:* and
  `front_connected`, whether the front's events call is open; `holding`, the last snapshot's
  `holding`, never true while that call is down; and `snapshot_at`, the snapshot's `at`. `drain_all`
  answers `{since, at}`, `at` the gate's clock as it takes it. `apply_renew` answers `{ok: true,
  recreated: true}` when it re-created a hold the gate didn't know (M7). Tests:
  `test_quiet_passes_on_whether_the_front_holds_and_is_connected`, and the renewal's in
  `test_a_renewal_of_an_unknown_apply_hold_recreates_it`.)*
- *(Added 2026-10-08, the controller's rulings, at Task 13:)* at start, after `restore`:
  - The core resumes each drain `gate.state.resumable_drains(state)` names, through Task 16's
    drainer under its saved id: one left `draining` (its unload requested, the model still
    listed) is drained again, so its requests in flight finish, then unloaded, and counts as
    `stopping` only once that call is sent; one `stopping` waits for `/running` to show it gone.
  - It sends the front `undrain`, under the saved id, for each entry in `state.undrains`, and drops
    each once sent, saving the state, so a gate that stops first still owes it. It sends them once
    the front's events call is open.
  - A model `restore` counted at the registry's largest footprint, being one the registry doesn't
    know, goes into `StatusView.problems`: *llama-swap runs <name>, which the registry doesn't
    know; it is counted at <n> GiB, the largest footprint the registry has.* (Task 29 prints it.)
  - Its tests: `test_a_restart_resumes_or_undrains_every_saved_drain` — a saved drain per case of
    Task 13's `test_a_saved_drain_is_resumed_or_undrained_never_left` → each resumed under its id or
    undrained under it, never left; and
    `test_a_model_restored_with_its_unload_requested_is_drained_then_unloaded` — `/running` shows it
    ready → `drain` under its saved id, the requests in flight finish, then the unload call, and
    its state is `draining`, never `stopping`, until that call is sent.
- *(Added 2026-10-08, the controller's rulings, at Task 13's review:)*
  - `test_a_restart_resumes_or_undrains_every_saved_drain` gains two cases: a resumed drain whose
    `drain_id` is None (Task 15's late-start abort), drained under a new id and answered; and a
    front that restarted too, holding nothing, which adopts each resumed `drain` and answers
    `drained` with its id (Task 22), while an `undrain` it doesn't hold changes nothing.
    *(Corrected 2026-10-08, the controller's ruling, at Task 16: a `late_start` drain whose model
    `/running` shows starting is no longer drained, but unloaded without the front, Task 16's rule;
    it is drained, under a new id and why `unknown`, only if `/running` shows it ready by then. The
    first case's test reads so.)*
  - The gate loads its state with `load_state(GATE_STATE, now=…, set_aside=True)`. **At a start
    with `fresh_after_damage`**, it reads `/running`, then:
    - ~~sends the front `undrain` for every model `/running` shows `ready` that the front holds
      drained (its snapshot's `draining`), with `drain_id` None, since the ids were lost: the front
      releases whatever drain it holds for that model (Task 22);~~
    - ~~keeps holding every model `/running` shows `stopping` until it shows it gone, then sends
      `unloaded`. Under the sent-unload rule, it never undrains a model that may have an unload in flight;~~
    - sends Task 17's `room_hold_ended` with why `damaged`;
    - ~~then clears `fresh_after_damage`, and saves.~~ *(Corrected 2026-10-08, the controller's ruling, at
      Task 18's review: the core clears it once the front's first snapshot has been settled, so a gate restarted
      before then still owes the front those drains; the engines found after damage are recorded only at the start
      whose load found the damage. Task 18's note says how.)*
    ~~`gateproto.UndrainEvent.drain_id` becomes `str | None` for it.~~
  - *(Corrected 2026-10-08, the controller's rulings, at Task 13's re-review: an `undrain` of a model
    `/running` shows `ready` could cut a request, since v257 may hold its unload queued while it
    still shows `ready`, and the record that would show it is what the damage lost; and a drain for
    a model gone or `starting` was never settled. The struck lines are replaced by these:)* **for
    every model the front holds drained** (its first snapshot's `draining` since the start), the gate
    finishes it as a drain with why `unknown`, then unloads it, and never undrains it:
    - `ready`: drained, under a new id the front adopts (Task 22), then unloaded;
    - `stopping`: held until `/running` shows it gone, then `unloaded`;
    - gone: `unloaded` at once, which releases the front's hold;
    - `starting`: held until `/running` shows it `ready` (then as `ready`) or gone (then as gone).
    The sent-unload rule (Task 16) applies to each. A resident unloaded this way is reloaded by the
    residents' rule, since `unknown` isn't Dan's `spark unload`. `UndrainEvent.drain_id` stays a
    string. Its tests, one per case:
    `test_after_damage_a_drained_ready_model_is_drained_again_then_unloaded`,
    `test_after_damage_a_drained_stopping_model_is_held_until_gone`,
    `test_after_damage_a_drained_model_gone_is_released_with_unloaded`, and
    `test_after_damage_a_drained_starting_model_waits_for_ready_or_gone`.
  - **A model `restore` left `starting` with its unload requested** (a state the gate didn't know)
    is resumed once `/running` shows it `ready` (drained, then unloaded) or `stopping` (held until
    gone), and dropped when gone; until then the admitter's ready-or-gone path never makes it
    servable.
  - **A renewal of an apply hold the gate doesn't know** (no `state.applying` at all, as after a
    start fresh from a damaged state file) re-creates the hold, `since` the renewal's, so the
    restart stays held; one that has ended still answers `{ended: true}`. Its test:
    `test_a_renewal_of_an_unknown_apply_hold_recreates_it`. (Moved here from Task 32's note.)
  - **The brake's events after damage**: `state.brake_events_after` was lost, so the core starts
    `ingest_brake_events` at the events file's current end (its last event's key), and past alerts
    aren't sent again. `spark status` notes that the brake's events before the damage weren't read.
  - **The bypass check after damage**: `ticketed` and `issued` were lost, so the engines already
    running at that start aren't reported as unticketed; each is logged as found after damage.
  - `StatusView.health` carries the damage while `damaged_at` is set, for Task 29's line.

- *(Added 2026-10-08, the controller's rulings, at Task 15's re-review:)* the core builds the Admitter right after `restore`'s `/running`
  read, with nothing awaited in between, passing that read as `Admitter(…, running=…)`, and records as
  `starting`, at the registry's footprint, any model `/running` lists that the state lacks. So no
  claim lands unseen between the read and the constructor's withdraw. It passes every later
  `/running` read to `admitter.observe_running(running)`, so a model `/running` shows starting holds
  the one-load slot whatever its record reads (a late unload found across a restart). *(Added
  2026-10-08, the controller's ruling, at Task 15's second re-review:)* only a read that answered: a failed read never reaches `observe_running`, least
  of all as `[]`, which would free the slot blind.
- *(Added 2026-10-08, the controller's ruling, at Task 15's review:)* the admitter's `read_hold` reads the hold file fresh on every pass,
  never a cached copy older than a pass: after a `group: model unloaded` abort a request tries again
  in 1 s, and only the brake's hold, read then, stops it reloading the model the brake just aborted
  before its mark is read in. `read_mem` reads `/proc/meminfo` fresh too.
- *(Added 2026-10-08, the controller's ruling, at Task 15:)* the admitter gets an accessor for each starting model's figures from
  its ticket, `admitted_gib`, `started_at` and `available_at_start`, which the activity record and
  `ingest_brake_events`' `starts` read. Task 15 keeps them in its private load records; this task
  adds the accessor, in the shape the record needs.

- *(Added 2026-10-08, the controller's rulings, at Task 16:)* the core's obligations to Task 16's
  drainer and policy:
  - It calls `drainer.changed()` on every reading, beside `admitter.changed()`. Each drain then looks
    again at its clock and at `/running`, and any word the front is owed goes once its call is open.
  - It calls `drainer.send_owed()` right after opening the front's events call with `hello` and
    `state` (`FrontChannel.open([hello, state])`). That sends `state.undrains` once the call is open,
    as the notes above ask, after a restart as after any drop.
  - It calls `drainer.stop()` before the llama-swap client closes, with the admitter's `stop()`.
  - Its idle check passes `Sessions.live` as `idle_due`'s `live`, and drains each model it names with
    why `idle`, `Pins.expire(now)` and `Sessions.prune(now)` beside it. The residents' rule asks
    `drainer.own_unload(model, since=<the last /running read that listed it>)`.
  - *(Added 2026-10-08, the controller's rulings, at Task 16's review:)* it builds the drainer with
    `live=Sessions.live`, so an idle drain checks a session again before it marks the model, and
    `Sessions` with `is_model=`, true for a name in the registry as last read.

- *(Added 2026-10-08, the controller's rulings, at Task 17:)* the core's obligations to Task 17's
  `Room` and `Preloader`:
  - It builds `Room(…, release_hold=lambda expected: hold.release_hold(<the brake's folder>,
    expected), boot_id=…, front=<the FrontChannel>, live=Sessions.live, on_change=…)` and
    `Preloader(…, llamaswap=<the gate's AsyncLlamaSwap>, read_hold=<the brake's hold, read fresh>,
    on_change=…)`. ~~and replaces each one's `registry` when it reads the registry again~~ *(corrected
    2026-10-08, the controller's ruling, at Task 17's review: both read the admitter's `registry`, so
    replacing the admitter's is enough)*.
  - *(Added 2026-10-08, the controller's ruling, at Task 17's review:)* at start, before anything
    reads the brake's hold, it calls `hold.recover_release(<the brake's folder>)`, which puts back a
    hold a crash left aside in `release_hold`'s window. *(Added 2026-10-08, the controller's rulings,
    at Task 17's re-review:)* it passes what that returns, the hold put back or None, to
    `room.at_start(ended, recovered=…)`, so a hold put back that waits for Dan says so.
  - *(Added 2026-10-08, the controller's rulings, at Task 17's re-review:)*
    - Each drain it resumes at start passes its end to `room.resumed_drain_ended(model, why, end)`
      (the drainer's `ended=`), so a make-room drain's model goes on the room hold that stands.
    - The brake's automatic release waits for an admission pass to have seen the hold
      (`Admitter.hold_seen_at`). While llama-swap answers, `observe_running` drives a pass each
      second; while it is down, the release waits, which errs safe.
    - A llama-swap start that an apply announced is never an unplanned `"restart"`, even after the
      apply's hold has ended or lapsed: its residents reload with `"apply"`.
  - *(Added 2026-10-08, the controller's rulings, at Task 17's second re-review:)*
    - **Saves land in call order**, or each writes the state as it is when it runs: a save Room's
      run cancelled (its first, of the run's hold) must never land after a later one (the earlier
      hold put back), which a save run off the event loop and not stopped by the cancel could do.
    - **`release_hold`'s rare read-only path:** should a filesystem gone read-only mid-call let
      neither the link back nor the rename back put a hold moved aside back, Room's journal line
      says the hold stands or, moved aside, comes back at the gate's next start, and
      `hold.recover_release` at that start restores it. *(Added 2026-10-14, the controller's
      rulings, at Task 23: `hold.release_hold` logs that path itself, and Room then says one true
      thing, that nothing lifted, never also that the hold no longer stands as it was.)*
  - At start, after `restore`, it calls `room.at_start(<the room hold restore ended, or None>)`,
    which sends `room_hold_ended` for another boot's hold and, at a start with `fresh_after_damage`,
    the one with why `damaged`, before it clears `fresh_after_damage`. Then it runs
    `Preloader.run(<the residents>, "boot")`.
  - Every 5 s, `room.expire(now)` and `await room.check_brake(now, above_since=…)`, `above_since`
    being when MemAvailable last rose above the warn line by its 250 ms readings, None while it is
    at or under it, so a dip between two checks restarts the 5 minutes.
  - **The residents' rule** is `room.resident_left(model, shown=<its state in the last read that
    listed it>, since=<that read's time>)`, asked once for each resident a `/running` read that
    answered no longer lists, but never during apply's restart (apply's end queues every resident)
    nor when the unit watch has seen llama-swap restart unannounced, which runs
    `Preloader.run(<the residents>, "restart")` instead. *(Added 2026-10-08, the controller's
    rulings, at Task 17's review:)* `since` is when that read was *sent*, never when its answer came,
    so an unload the drainer saw finish while the read was in flight still counts as the gate's own.
    The unplanned restart's reloads count in the residents' hourly bound (Task 17): a second within
    the hour reloads none of them, and says so once.
  - `StatusView.recent` takes `state.recent` beside the refusals, by time (Task 29).
  - *(Added 2026-10-08, the controller's ruling, at Task 17's review:)* `apply_restarted` says the
    residents *reloaded*, so it is sent only once their reloads have settled (each `Admitted`, or
    refused), never as they are queued, which Q3 corrected in `brake_released`.

- *(Added 2026-10-08, at Task 18, as built; for the controller's review:)*
  - **The interface.** `GateCore(registry, state_dir, *, registry_path, llamaswap, publish,
    brake_dir, launch, hf_home, may_pin, may_hold, keys, …)`: `state_dir` is `GATE_STATE`, which
    `start()` loads. `await start()`, `await stop()`. The loops' steps, which the tests call:
    `read_memory()`, `await read_running()`, `each_second()`, `await each_five_s()`. The front's:
    `open_front_events()` (the queue, with `hello` and `state` at its head, then `send_owed`) and
    `inflight(snapshot)`. Apply's: `drain_all(uid)` (it answers `{since}`), `apply_renew(since,
    uid)`, `apply_begin(restarting)`, `await apply_end()`, `await undrain_all()` and `end_apply(why)`.
    Views: `quiet()`, `status_view(sees=…, uses_hold=…)` and `holders(names_processes)`. The parts
    are `core.admitter`, `drainer`, `room`, `pins`, `sessions`, `preloader`, `notifier` and `front`.
  - **Saving.** Every part's `on_change` is `core.save`, which writes the state, synchronously, before
    it returns. So saves land in call order, and a load call is never sent before its ticket's id is
    on disk. *(Added 2026-10-08, the controller's rulings, at Task 18's review:)*
    - That holds outright. A save that fails before a load call sends no call. The admitter withdraws
      the ticket and refuses the request as the gate's own error, `load_failed` with Moment's
      `state_unsaved`: *The gate couldn't save its state before loading the coder, so it didn't load
      it: `make logs s=gate` on the Spark shows why.* `agent` hears *Dan can see why with `make logs
      s=gate` on the Spark.* A ticket it can't withdraw holds the slot, as any does.
    - A save that takes longer than `SAVE_SLOW_S` (1 s) is logged with how long the loop waited, so
      an fsync stalled behind other writes shows in the journal. Saves stay synchronous.
  - **`/running` not answering at the start.** It is never read as nothing running. The saved state's
    own records of this boot stand in for the read, every one counted, and admission waits for
    llama-swap. For another boot's state, nothing stands in, since no engine outlives a boot.
  - **Each later read that answered settles the records** that no load and no drain holds:
    - A model the state lacks is recorded `starting`, at the registry's footprint.
    - A record whose model has gone is dropped.
    - The transitions starting → ready, ready or starting → stopping (the brake's unload, or one
      around the gate), and ready → starting follow the read.
    - A record that changed while the read was in flight is left for the next read.
  - **The residents' rule.** A resident whose record such a read dropped, with no read since its load
    to list it, counts as leaving, from its load.
  - **Restarts.** Before the residents' rule runs, llama-swap's unit is read again. A resident gone
    with a llama-swap start since it was last listed reloads with that start:
    - `apply` when the start is the first at or after `begin` and comes while the hold stands or
      within `APPLY_LAPSE_S` of its end;
    - otherwise `restart`, through the Preloader.

    *(Added 2026-10-08, the controller's ruling, at Task 18's review:)* so a llama-swap whose
    restart comes more than `APPLY_LAPSE_S` after the hold lapsed reads as `restart`, its reloads in
    the residents' hourly bound. One whose stop takes over about a minute past a lapse is the case.
  - **Apply's ends.** `apply/end` and `undrain-all` read `/running` first, so `end_apply` knows which
    residents the restart took. A save that fails makes `drain_all` and `apply_begin` take back their
    change and raise. `begin` names llama-swap as `llama-swap` or its unit's name.
  - **The boot preload** queues only the residents with no record. One being drained, its unload
    resumed at start, would otherwise reload once its drain ends.
  - **After damage:**
    - `fresh_after_damage` is cleared once the front's first snapshot has been settled, not at the
      start. A gate restarted before then still owes the front those drains.
    - The engines found at that start go into `state.ticketed` under the ticket id
      `found-after-damage`, so a restart doesn't report them. *(Corrected 2026-10-08, the controller's
      ruling, at Task 18's review:)* only at the start whose load found the damage. A later start
      before the front's first snapshot, the flag still set, records none. So an engine started around
      the gate in between is reported.
    - The brake's events start at the file's end only while `brake_events_after` is None.
  - ~~**The brake's release check** runs every 5 s, whether llama-swap answers or not: memory readings
    drive an admission pass every 250 ms, so the hold is seen either way. Reloads it queues wait for
    llama-swap. (The Task 17 note above expects the release to wait while llama-swap is down; the
    controller may want that.)~~ *(Corrected 2026-10-08, the controller's ruling, at Task 18's review:
    no automatic release while llama-swap is down, since the gate can't verify its reloads fit.)*
    - The brake's hold lifts by itself only while llama-swap answers: its last `/running` read
      answered, sent within `LLAMA_SWAP_HUNG_S` (10 s). A read that hangs, or a loop that stopped
      reading, never counts as answering.
    - Otherwise the check runs with no time above the warn line, so Room never releases. It still
      says when a hold waits for Dan.
    - Dan's own `make brake-release` lifts the hold whatever llama-swap does.
    - The idle check, too, runs only while llama-swap answers, so no drain is begun that its unload
      couldn't follow.
  - **Engine ports.** They follow v257's own rule (`internal/config/macros.go:150-186`): from
    `ENGINE_START_PORT`, 800, one each in the models' sorted names (`core.engine_ports`). Task 24's
    `render.ENGINE_START_PORT` should become the one constant.
  - **The admitter's accessors:**
    - `starting_loads()` gives each load's `StartingLoad(admitted_gib, started_at,
      available_at_start)`. A found load's MemAvailable stays None: it is only in a record an engine
      could write.
    - `has_load(name)`.
    - `held_gib(name)`.
    - The drainer's: `draining(name)`.
  - **`StatusView.health`** gains `damaged_at`, `damaged_kept_as` and `read_problems` (gateproto,
    Task 10's note). `problems` names a model the registry doesn't know, the state's damage while it
    is news, and the brake's events left unread after damage.
  - *(Added 2026-10-08, the controller's rulings, at Task 18's review:)*
    - **`/running` is read one read at a time.** A caller while one is in flight awaits its answer:
      apply's end, beside the loop. An answer that comes after a newer read's is dropped.
    - **`each_second`'s duties** (the brake's events, apply's lapse, the activity record) are each
      guarded on their own, so one that breaks never keeps the others from running.
    - **`status_view` changes nothing.** With no memory reading yet, it reads one and keeps it nowhere.
    - **A fresh state after damage stands for nothing at a start whose `/running` doesn't answer.**
      Its `boot_id` is unknown. That is safe only because admission waits for llama-swap, and the
      first read that answers is reconciled before llama-swap counts as up.

**Tests** (`spark/tests/test_gate_core.py`; an injected clock, stand-ins for llama-swap, the front's
channel, the units and `/proc`):

- `test_the_activity_record_is_written_every_second` — three ticks of the injected clock →
  `activity.json`'s `written_at` the last tick, the models' state, in-flight counts and last use
  from the front's snapshot.
- `test_a_model_is_starting_in_the_record_from_its_ticket` — a ticket issued, `/running` not yet
  showing the model → the record has it `starting`, with its admitted footprint.
- `test_quiet_reports_whats_in_flight_and_who_asked` — the coder with 1 request of `agent`'s in
  flight since T − 20 → `quiet_for_s` 0 and the request, `key_label` `agent`; nothing in flight
  since T − 45 → 45.
- `test_apply_begin_and_end_reread_the_registry_and_reload_the_residents` — `begin` → the
  admitter's restarting on; `end` → the registry re-read from disk (a changed label shows), a
  `state` event carrying the new list, the residents' reloads queued, `apply_restarted` naming
  them.
- `test_the_residents_come_back_after_llama_swap_restarts_unplanned` — llama-swap's unit started
  anew, no apply, `/running` empty → the Preloader runs for the three residents.
- `test_a_blocking_read_never_holds_the_loop` — an `nvidia-smi` stand-in taking 1 s: the status
  view is built within 0.3 s, from the last reading.
- `test_the_holders_never_count_a_ticketed_engine` — a `spark` process of an unknown `comm` on
  801, its pid in `state.ticketed` → not among the holders.
- `test_a_gate_restarted_mid_apply_keeps_holding` — `drain-all` and `apply/begin` on one core; a
  new core on the same state folder → an admit for a loaded model's reload gets `restarting` at
  its deadline, `hello` carries `applying: true`; `apply/end` to the new core → `release_all`, and
  a held admit goes through.
- `test_the_apply_hold_ends_once_llama_swap_answers_again` — `begin` naming llama-swap; the unit
  watch's start time after `begun_at` and `/running` answering → the one end, with no `apply/end`,
  the residents' reload queued; the later `apply/end` → nothing.
- `test_drain_all_holds_and_unloads_nothing` — after `drain-all`: `hold_all` sent to the front, an
  admit call waits and gets `restarting` at its deadline, nothing unloads; after `apply/end`:
  `release_all` sent, and admission resumes.
- `test_every_end_does_the_same_work_once` — parametrized over `apply/end`, `undrain-all`, the
  automatic end and a lapse: Gemma not loaded and Dan's request for the coder held → the registry
  re-read, `release_all`, and Gemma's reload takes the load slot before the coder's; then
  `apply/end` again → nothing sent, nothing queued.
- `test_a_hold_whose_renewal_lapses_ends_before_begin_too` — `drain-all`, no `begin`, no renewal
  for 60 s → ended, its line in *recent*; renewed every 15 s for 10 minutes → still standing;
  `apply/renew` after the end → `{ended: true}`, and no hold.
- `test_an_engine_without_a_ticket_is_reported` — an engine on 801, pid 4242, in neither
  `state.ticketed` nor a live `started/` record → `health.unticketed_engines` names it; with its pid
  in either → empty; three `no_ticket` refusals this boot, each counted as its record appears →
  `no_ticket_refusals` 3. *(Added 2026-10-08, at Task 11's review, the controller's ruling: a
  `started/` record holding pid 4242 whose `id` the gate never issued → still named; two `no_ticket`
  and one `ticket_expired` → 3.)*

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (the module missing).
- [ ] **Step 2:** `gate/core.py`; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/gate/core.py spark/tests/test_gate_core.py
git commit -m "feat(spark): 🤖 the gate's core: its loops, the activity record, apply's hold and the bypass check" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 19 [Spark]: the gate's sockets and spark gate

**Files:**

- Create: `spark/src/spark/gate/app.py`, `spark/src/spark/gate/main.py`,
  `spark/tests/test_gate_app.py`
- Modify: `spark/src/spark/cli.py` (`spark gate`, its module imported inside its handler, so
  Task 3's import test still holds); `spark/src/spark/registry.py` and
  `spark/tests/test_registry.py` (`registry.parse_keys`: added 2026-10-08, at Task 9's re-review)
- *(Added 2026-10-08, at Task 19, as built; for the controller's review:)* Modify also
  `spark/src/spark/serve.py` and `spark/tests/test_sockets.py` (`run_servers`' `startup`,
  `stopping` and `shutdown`, which Task 18's note asks for); `spark/src/spark/sdnotify.py`,
  `spark/src/spark/gate/units.py`, `spark/tests/test_sdnotify.py` and
  `spark/tests/test_gate_units.py` (`sdnotify.child_env`, Task 9's note);
  `spark/src/spark/gate/core.py` (the `keys`, `llamaswap` and `launch` properties, for the routes;
  nvidia-smi run with `child_env`); `spark/src/spark/gate/policy.py` (`Sessions.may_hold` and `HOLDS_NO_SESSION`, so
  `/v1/sessions` refuses `spark` and `spark-front` before the body); `stack/keys.example.yaml`
  (its comment on a label pi's retry list matches); and this plan. *(Added 2026-10-08, the
  controller's rulings, at Task 19's review:)* `spark/src/spark/gateproto.py`
  (`APPLY_END_TIMEOUT_S`); `spark/src/spark/gate/core.py` again (`dan_uids` may be what gives
  spark-admin's members, asked at each read of the holders; a stop after a start cut short doesn't
  wait on the Notifier's queue); and `spark/tests/test_gate_core.py`

**Interfaces:**

- `build_apps(core, *, front_uid: int, admin_uids: Callable[[], set[int]]) -> tuple[Starlette,
  Starlette]` — the status app and the control app, each route authorizing the scope's
  `peer_cred` uid as Task 10's table says: `front` routes only `front_uid`; `users` any caller (the
  socket's group already limits who connects); `owner` the session's uid, or an admin uid to end
  one; `admin` an admin uid or 0. A request without `peer_cred` is refused. A refusal is 403 with a
  sentence saying who may. A body over `MAX_REQUEST_BYTES` → 413, never parsed. Every request is
  bounded by `REQUEST_TIMEOUT_S` but the routes that wait: `/v1/admit` (its key's wait),
  `/v1/front/events` (kept open), `/v1/load` and `/v1/pin` (`LOAD_CALL_TIMEOUT_S`), and
  `/v1/unload` and `/v1/make-room` (unbounded: a drain waits for its requests, and `/v1/unload`
  streams its count first).
  *(Added 2026-10-08, the controller's rulings, at Task 10's review:)*
  - `/v1/make-room` streams too: its head at once, a `gateproto.MakeRoomProgress` line as each
    model's drain begins, then its result. So the CLI bounds the head and waits for the drains
    (Task 30).
  - The gate's every answer with a status other than 2xx, the 403 that says who may ~~and a refused
    `/v1/load`~~ among them, and a refusal sent as a stream's line, is
    `gateproto.GateRefusalBody`: a top-level `message`, one plain line the CLI shows as it is,
    and `code`, None where there is none. It is never the front's `{"error": {…}}` shape, whose
    reason the CLI wouldn't show. `/v1/admit` alone answers 200 with `ok: false`.
  - A route with nothing to answer may answer 204, which the client reads as `{}`.
  - *(Added 2026-10-08, the controller's rulings, at Task 10's re-review:)*
    - `/v1/load` streams too: its head at once, a `gateproto.LoadProgress` line as the load starts,
      then the confirmation's fields, from `Room.load`'s iterator (Task 17). It is still held up to
      `LOAD_CALL_TIMEOUT_S` here.
    - Every stream (`/v1/unload`, `/v1/make-room`, `/v1/load`) ends with its result line, or with a
      refusal line in `GateRefusalBody`'s shape (`message` and `code`), and then its last chunk.
    - *(Added 2026-10-08, the controller's ruling, at Task 10's re-review, on its fix round 2:)*
      `/v1/pin` on a model that isn't loaded streams as `/v1/load` does, from `Pins.pin`'s iterator
      (Task 16): its head at once, the `LoadProgress` line as the load starts, then
      `PinConfirmation`, held up to `LOAD_CALL_TIMEOUT_S`. A pin on a model already loaded answers
      once, with `PinConfirmation` alone, and so does `DELETE /v1/pin/{model}` with its own answer.
  - *(Added 2026-10-08, the controller's rulings, at Task 10's second re-review:)*
    - *(Corrected:)* the first note above listed *a refused `/v1/load`* among the answers with a
      status other than 2xx. With its head sent at once, a refusal after a wait (`no_fit`,
      `loading`, `held_by_brake`) is a refusal line in a 200 stream. Only a refusal decided before
      the head, such as the 403 that says who may or a 413, is an error status.
    - `/v1/load`, and a pin that loads, send a `gateproto.WaitProgress` line as the request starts
      waiting for the slot or for memory, and again whenever its reason changes, before its
      `LoadProgress`, from `Room.load`'s and `Pins.pin`'s iterators.
- `GET /v1/status` through the status socket — the refusals the caller may see: those whose key's
  `account` (Task 4) is the caller's user name, and those whose record's `uid` is the caller's;
  Dan's processes only as *a process of Dan's*. Through the control socket, everything.
  *(Added 2026-10-08, at Task 18:)* `core.status_view(sees=…, uses_hold=…)` takes that filter, a
  predicate on each `RefusalRecord` and `RecentRecord`, and the caller's group's `uses_hold`.
- *(Added 2026-10-08, at Task 18:)* `GateCore.start()` and `stop()` run in the servers' own event
  loop: `start()` before they serve, `stop()` after they stop and before the llama-swap client
  closes. `run_servers` runs `asyncio.run` itself, so it needs a way to run them there. The events
  route opens its call with `core.open_front_events()`, and the in-flight route reports through
  `core.inflight(snapshot)`, never `FrontChannel.report` directly. After damage, the core settles
  the front's drains from that first report.
- `gate/main.py`: `spark gate` — `listen_fds()["status"]` and `["control"]`; credentials
  `llamaswap-key`, `ntfy-token` and `keys` (the private key list, ~~read with `registry.load_keys`~~
  read with `credentials.read_credential_text` and parsed with `registry.parse_keys`, as the note
  below says);
  `NTFY_URL` and `NTFY_TOPIC_GATE` from the environment (the values file); `spark-front`'s uid and
  `spark-admin`'s members from the system's databases, or from `SPARK_FRONT_UID` and
  `SPARK_ADMIN_UIDS` when set, for tests only; `AsyncLlamaSwap(paths.LLAMASWAP_URL, key,
  load_timeout_s=load_timeout_for(render.HEALTH_CHECK_TIMEOUT_S))`; `run_servers` with
  `make_protocol(peer_cred=True, header_timeout_s=10)` and `graceful_s=gateproto.GRACEFUL_S`.
  `TESTED_AGAINST = {"llama-swap": "v257"}`.
- *(Added 2026-10-08, at Task 12's re-review, the controller's rulings.)*
  - **A model that stays stopping.** While an unload sent leaves its model `stopping` (Task 16),
    `/v1/unload` and `/v1/make-room` send a `gateproto.StoppingProgress` line every
    `gateproto.STOPPING_EVERY_S` (15 s), from `Room.unload`'s and `Room.execute`'s iterators (Task
    17). The route stays open until `/running` shows the model gone. A caller that goes, Dan's
    Ctrl-C, ends the stream, never the unload.
  - **Shutdown.** `spark gate` cancels its load tasks (Task 15) before the client's `aclose()`. A
    load on a closed client raises httpx's `RuntimeError` instead of coming to a `LoadOutcome`.
    *(Corrected 2026-10-08, the controller's ruling, at Task 12's second re-review:)* it cancels
    every task that uses the client, not only the loads: the drains, the idle loop and the watchers
    too. Each would meet the same `RuntimeError` after `aclose()`.
- *(Added 2026-10-08, at Task 9's review, the controller's rulings.)*
  - **The key list:** the `keys` credential is read with `credentials.read_credential_text`
    (Task 9). It refuses a missing, empty or non-text file by name and never quotes it. The text
    then goes to the key list's parser: `registry.load_keys` reads a path today, so this task gives
    it a text form beside it, `registry.parse_keys(text, groups)`, which `load_keys` calls.
  - **uvicorn's logging:** `run_servers` leaves `log_config=None`, so uvicorn's WARNING-and-up
    lines and tracebacks ("Exception in ASGI application") reach stderr, and so the journal,
    through logging's last-resort handler. A traceback carries its exception's text, which code can
    build from a request (`int()` of a header quotes it). So `spark gate` puts a filter or handler
    on `uvicorn.error` that drops `exc_info` and never logs request content: a body, a header, a
    key. `test_a_raising_route_puts_no_request_content_on_stderr` checks it.
- *(Added 2026-10-08, the controller's rulings, at Task 9's re-review.)*
  - **The upgrade warnings.** The same filter drops uvicorn's "Unsupported upgrade request."
    warning and the "No supported WebSocket library detected" line after it. Any local process,
    `agent` included, can cause them, since `ws="none"` (Task 9) turns every upgrade down.
  - **Authorization before the body.** Every route authorizes on what it knows before the body,
    the caller's uid from `peer_cred`, before its first `receive()`. So a refused caller is
    answered at once, and its unread body falls under Task 9's deadline. A body the app is still
    reading has no limit (Task 9), so authorizing after reading would give the hold back.
    `test_an_unauthorized_caller_with_a_trickled_body_is_refused_at_once` checks it.
  - **Startup errors about `keys.yaml`** may name a key's name or group and a line, and PyYAML's
    may quote a snippet of that line: the list holds no key or digest, and the journal stays on
    the box. They never quote a key or a digest from anywhere else.
- *(Added 2026-10-08, the controller's ruling, at Task 14's review:)* `spark gate`'s logging setup calls `notify.quiet_http_loggers()`,
  whether or not ntfy is set up, so neither httpx's request lines, which carry ntfy's topic, nor
  httpcore's, which carry its host, reach the journal. `NtfyPublisher` no longer does it itself.
  *(Added 2026-10-14, at Task 21: the setup moved, unchanged, to `serve.configure_logging`,
  which the front shares, with `quiet_http_loggers`; `notify.quiet_http_loggers` is the same
  function.)*
  *(Added 2026-10-08, the controller's ruling, at Task 14's re-review:)* its test, in `test_gate_app.py`:
  `test_spark_gates_logging_setup_quiets_httpx_and_httpcore` — after the gate's logging setup runs,
  the `httpx` and `httpcore` loggers are at WARNING, and an httpx request to a stand-in leaves no
  line with its URL in the captured log.

- *(Added 2026-10-08, the controller's rulings, at Task 17:)* the routes on Task 17's `Room`:
  `/v1/make-room/plan` → `room.plan(Decimal(str(size_gib)) or ALL, uid)`, its `RoomPlan` as JSON
  (`plan_id` beside it); `/v1/make-room` → `room.execute(plan_id, for_s, uid)`, whose last line is
  `RoomResult`'s fields, `ended` among them (`gateproto.MakeRoomAnswer`); `/v1/release` →
  `dataclasses.asdict(await room.release(uid, room=…, brake=…))` (`gateproto.ReleaseAnswer`);
  `/v1/load` → `room.load`; `/v1/unload` → `room.unload`. `room.plan` raises `ValueError` for a
  size that isn't above 0, which the route answers 400 in words. *(Added 2026-10-08, the
  controller's rulings, at Task 17's review:)* `/v1/unload`'s result is `gateproto.UnloadDone`,
  `{unloaded: true, pin_ended}`, `pin_ended` true when the unload ended a pin on the model, which
  `room.unload` ends there, recording it in *recent*; a client that goes ends the route's iteration
  of `room.execute` (its task cancelled), and Room settles the run.
  *(Added 2026-10-15, the controller's ruling, at Task 30's review:)* `/v1/release` takes a flag
  left out as false. A flag that is there is still true or false, and a release that asks neither,
  `{}` or both false, is refused 400 in `app.NOTHING_TO_RELEASE`'s words, *The release asks to end
  neither hold: `room: true` ends make-room's, and `brake: true` lifts the brake's.* As built here,
  the route read both flags as required, so `make brake-release`'s `{brake: true}` (Task 23) was
  answered 400, *The request's room isn't true or false.*, and never reached the release. No test
  called the route, and the reviews of Tasks 19 and 23 didn't catch it; Task 30's report did.
  `gateproto.ReleaseRequest` is `total=False` with it. Its tests:
  `test_release_takes_each_hold_alone_or_both_and_a_flag_left_out_is_false` (brake only, room
  only, both, neither, a flag that isn't true or false) and
  `test_make_brake_release_lifts_the_hold_through_the_real_gate`.

- *(Added 2026-10-08, at Task 19, as built; for the controller's review:)*
  - **Who may call, on the uid alone, before the first `receive()`.** `front`: `front_uid` only,
    root not among them. `admin`: a uid `admin_uids()` gives, or 0. `users` and `owner`: any uid,
    with `peer_cred`. `POST /v1/sessions` also refuses `spark-front`'s uid and any uid
    `Sessions.may_hold` refuses (`spark`), before the body, in Sessions' own words
    (`policy.HOLDS_NO_SESSION`). A session's renewal and end are Sessions' to decide, by the id in
    the path: its owner's, or, to end it, an admin's. *(Added 2026-10-15, the controller's ruling,
    at Task 30's review, I1:)* `POST /v1/sessions` resolves its `model` as every control route
    does, the name first, then a role (`app._resolve`), and the session keeps the registry's name.
    As built here it passed the name as given, so `spark session hold --model coder`, plan.md's own
    example, was refused *There's no model 'coder' in the registry …*, a false sentence for a role
    the registry has. Roles are what let 2b's hooks name `coder` and keep working across a coder swap
    (Task 42). A name that is neither is still refused in Sessions' words, quoting it as given. Its
    test: `test_a_session_takes_a_role_as_every_control_route_does`.
  - **The body.** A `Content-Length` over `MAX_REQUEST_BYTES` is answered 413 before any of it is
    read; a body that grows past it as it is read, chunked say, the same. An empty body reads as
    `{}`; a non-empty one that isn't a JSON object is a 400. An answer sent before the body was
    read whole carries `Connection: close`, so what is left of it is never read as a request.
  - **Time.** The body's read is bounded by `REQUEST_TIMEOUT_S` on every route: a body that hasn't
    come is answered 408 and the connection closed. A bounded route's work runs shielded: past
    `REQUEST_TIMEOUT_S` the answer is a 503 in words, and the work goes on to its end, so a change
    the gate began (apply's end, whose `/running` read can take up to `LLAMA_SWAP_HUNG_S`) is never
    cut halfway. `/v1/load` and `/v1/pin` add no bound of their own: `Room.load` and `Pins.pin` give
    their admission the deadline `LOAD_CALL_TIMEOUT_S`, and a load that started is waited for to
    its own bound, as every load is. *(Corrected 2026-10-08, the controller's rulings, at Task 19's
    review:)* `/v1/apply/end` and `/v1/undrain-all` are bounded at `APPLY_END_TIMEOUT_S`, 15 s,
    past that read, and every other bounded route at 5 s. The 503 past a bound says the work is
    still going on: `app.STILL_FINISHING`, *The gate is still finishing that: `spark status` on the
    Spark shows when it's done.*, which pi's retry list matches nothing in. Its tests:
    `test_a_bounded_route_past_its_bound_says_its_still_finishing` and
    `test_apply_end_and_undrain_all_are_bounded_past_their_running_read`. *(Added 2026-10-15, at
    Task 32's review (C1):* `/v1/front/inflight`'s check takes the snapshot's `holding` (true or
    false) and `at` (a time), each optional, so a front of before still reports; one without them
    reads as not holding. `/v1/quiet` answers Task 18's added fields. Test: the route's in
    `test_an_inflight_report_from_any_uid_but_spark_fronts_is_refused`.)*
  - **The gate's stop.** `build_apps` gives both apps one `asyncio.Event`, `app.state.stopping`,
    which `spark gate` sets as its stop begins (`run_servers`' `stopping`). The events stream then
    ends; a held `/v1/admit` leaves the queue and is answered 503, `app.GATE_STOPPING`, with
    `Connection: close`; a stream ends without its result, which Task 30's CLI reads as a gate that
    stopped partway. So the stop never waits out `GRACEFUL_S` for the front's events call, which is
    always open. The front's way back is Task 22's: its note there says so. *(Added 2026-10-08, the
    controller's rulings, at Task 19's review:)*
    - A call that would wait, coming once the stop has begun, is answered that 503 at once, its body
      unread, so no admission or load starts in the moment before uvicorn stops taking
      connections. Its test: `test_a_new_admit_or_stream_at_the_gates_stop_starts_nothing`.
    - A bounded route's work, kept in a set both apps share, that is still going on past its 503 is
      the stop's too: `spark gate`'s `shutdown` waits for it up to `app.FINISH_WORK_S` (2 s), then
      cancels it (`app.finish_work`), before `core.stop()`. Then it closes the clients. So none of
      it reads `/running` on a closed client, nor saves after the core's last save. Its test:
      `test_the_gates_stop_ends_a_503d_routes_work_before_the_client_closes`.
  - **Streams** send their head at once. A pin on a model already loaded, or on a name the
    registry doesn't have, answers once (`PinConfirmation`, or a 409 in Pins' words); any other
    pin streams. `/v1/load`, `/v1/unload`, `/v1/pin` and `DELETE /v1/pin/{model}` take a model's
    name or one of its roles, resolved as `/v1/logs/{model}` resolves it.
  - **Refusals.** Starlette's own 404 and 405 answer in `GateRefusalBody`'s shape too, a route on
    the other socket saying where it is; no trailing-slash redirect. A route that breaks is logged
    by its route and the file, line and function it broke at, never its exception's text, and
    answered 500 in words, or with a refusal line partway through a stream.
  - **`/v1/front/refused`** keeps the front's words to `app.TEXT_MAX` (2,000) characters, an
    ellipsis ending words it cut, since `model_not_found`'s hold the client's own text; it keeps
    the model only when the registry has it.
  - **`/v1/canary`** looks in three places: `refusals`, the refusal history; `state`, the rest of
    the gate's state in memory, and the files of its state folder but `state.json`, which holds the
    same; and `launch`, every file under launch's folder. In files it looks for the needle as it is
    and as a JSON writer escapes it.
  - **`spark gate`** (`gate/main.py`'s `run`). A gate whose `NTFY_URL`, `NTFY_TOPIC_GATE` or
    `ntfy-token` is missing or malformed still serves. It says so once, and each notification then
    fails as ntfy out of reach does, so `spark status` shows ntfy failing. *(2026-10-14, Dan's
    decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped, the NAS phase now
    5. This is 2a's state until Phase 5, not a fault: Task 29 makes `spark status` say *ntfy not set
    up (Task 2, Phase 5)* here rather than *failing*, and Task 25's placeholder token is read as
    malformed, which this already covers.)* `SPARK_FRONT_UID` and
    `SPARK_ADMIN_UIDS` are read only when set. `hf_home` is `render.HF_HOME`, the cache the engines
    read. *(Added 2026-10-08, the controller's rulings, at Task 19's review:)* either override, when
    set, is said in the journal at the start, a warning naming it as the tests' only (its test:
    `test_the_test_only_uid_overrides_are_said_in_the_journal`). spark-admin's members are read at
    each request that needs them, and at each read of the holders (Dan's processes), from a copy
    at most `main.ADMINS_TTL_S` (5 s) old (its tests:
    `test_spark_admins_members_are_read_again_after_a_short_while` and, in `test_gate_core.py`,
    `test_dans_processes_follow_spark_admins_members`). A SIGTERM during `core.start()` cancels it;
    the comment beside `run_servers`' call says why that is safe, and what a cut in a start after
    damage costs (its test, in `test_gate_core.py`:
    `test_a_stop_after_a_start_cut_short_is_prompt`). A startup refusal is one line on stderr, exit 1: a socket other than `status` and
    `control`, or one missing; a credential; the registry or the key list; spark-front or
    spark-admin missing.
  - **`registry.parse_keys`** refuses a label `messages.pi_retry_match` matches, naming the key: the
    deferred note at Task 6's fix round 2, met where the list is parsed, so `spark front` (Task 21)
    and `load_keys` meet it too.
  - **Tests beyond the list below:** `test_every_route_refuses_whoever_its_callers_dont_include`
    (parametrized over `ROUTES`), `test_the_apps_serve_gateprotos_routes_and_no_other`,
    `test_a_session_is_its_owners_and_dan_may_end_any`,
    `test_a_streams_head_never_waits_for_its_first_line`, without which a head sent with the first
    line passed, since every first line comes at once,
    `test_each_of_the_fronts_refusals_is_worded_for_the_phone`,
    `test_a_front_refusal_that_isnt_one_is_refused_in_words`,
    `test_a_front_refusal_with_a_long_asked_name_is_kept_short`,
    `test_make_room_plan_takes_a_size_or_all`,
    `test_the_front_events_stream_its_channel_and_end_when_the_gate_stops` and
    `test_spark_gate_refuses_to_start_without_its_sockets_or_its_key_list`; in `test_registry.py`,
    `test_a_key_label_pis_retry_list_matches_is_refused`.

**Tests** (`spark/tests/test_gate_app.py`; the apps called with a scope whose `peer_cred` the test
sets, or over real sockets where named; those over real sockets read `SO_PEERCRED`, so they skip
off Linux with Task 9's reason, and the rest run everywhere):

- `test_an_inflight_report_from_any_uid_but_spark_fronts_is_refused` — `front_uid` 990: a report
  from 990 → 200; from 1000 → 403, the snapshot unchanged.
- `test_admit_and_the_front_channel_are_spark_fronts_alone` — `/v1/admit`, `/v1/front/events`,
  `/v1/front/drained`, `/v1/front/busy` and `/v1/front/refused` from 1000 → 403; each from 990 →
  not 403.
- `test_a_request_without_peer_cred_is_refused` — no `peer_cred` → 403.
- `test_the_control_socket_serves_only_spark_admin_and_root` — an admin uid → 200; 0 → 200;
  `agent`'s → 403.
- `test_status_through_the_status_socket_shows_only_the_callers_own_refusals` — refusals for Dan's
  key, for `agent`'s key (`account: agent`, no uid) and for one of `agent`'s commands (its uid, no
  key): `agent`'s call sees the second and the third, and Dan's python job as *a process of Dan's,
  32 GiB*; the control socket's call sees all three, and `python3 (chendaniely)`.
- `test_a_request_over_the_size_cap_is_refused_not_crashed` — 65,537 bytes → 413 in words; the
  next request answered.
- `test_a_caller_that_hangs_times_out` — a body that never finishes, the timeout set to 0.3 s → the
  connection closed by 1 s; an admit call held for 2 s isn't cut.
- `test_a_held_load_outlasts_the_request_timeout` — over a real socket, the timeout 0.3 s, a load
  the stand-in llama-swap holds for 1 s → `/v1/load` answers with the confirmation's fields after
  it; `/v1/unload` streams `{inflight: 1}` at once and its result after the drain.
- *(Added 2026-10-08, the controller's rulings, at Task 10's second re-review:)* `test_a_streams_head_goes_at_once_even_behind_another_load` —
  over a real socket, with Gemma's load held by the stand-in llama-swap for 2 s:
  - `/v1/load` for the coder, which queues behind Gemma's, sends its head and its `WaitProgress`
    (`why: "slot"`) within 0.5 s, and its `LoadProgress` only once Gemma's load is done;
  - `/v1/pin` for the coder does the same;
  - `/v1/make-room`, its drain waiting on a request in flight, sends its head and its first
    `MakeRoomProgress` within 0.5 s.
  A handler that sends its head only with its first line, or with its result, fails it: the CLI
  would read a gate queued behind a load as a gate that is down.
- `test_the_gate_keeps_serving_while_ntfy_hangs` — a publish that hangs: `GET /v1/status` answers
  within 0.5 s.
- `test_logs_reads_the_engines_last_lines_with_the_gates_key` — the stand-in llama-swap's lines:
  `GET /v1/logs/coder?n=5` → the last five; the stand-in saw the gate's key.
- `test_status_view_has_every_key` — `GET /v1/status`'s JSON has every `StatusView` key.
- `test_status_view_at_the_examples_moment` — the examples' inputs (121.6 GiB in all, 117 at idle,
  48 available, the residents' footprints 32, 8 and 3 holding 27, 7 and 3, the coder marked at
  03:12 seen using 26, `agent` waiting for Dan, no hold, the brake fired at 03:12 and released at
  03:40) → exactly the `StatusView` dict Task 29's test formats: `free_for_a_load_gib` 18 (Dan's
  view, his hold never counted), `above_brake_gib` 28, `owed_gib` 6, `unaccounted_gib` 26 (117 −
  48 − 43: Dan's python job, less the residents' growth still owed), `waiting[0].why` `dan`; and
  through the status socket, `agent`'s view of the same moment, its *recent* ~~only~~ its own and
  Dan's process unnamed *("only" struck 2026-10-08, the controller's ruling, at Task 17's second
  re-review: the note after this line says what else it holds)*. *(Added 2026-10-08, the
  controller's ruling, at Task 17's re-review: `agent`'s *recent* holds its own events and the
  system events, those with empty `uids`, such as the 03:40 brake release, which every caller sees;
  only other accounts' refusals and events are left out.)*
- `test_a_dropped_admit_call_cancels_its_queue_entry` — over a real socket, an admit held for
  memory; the client closes; the admitter's `cancel` is called within 1 s and no load starts.
- `test_a_front_refusal_is_recorded_and_sent` — `POST /v1/front/refused` with `model_not_found`
  → in *recent*, and one `refused` notification. *(Added 2026-10-07, at Task 7, the controller's
  ruling: the gate sends it with `code` and a `Moment` it builds from `{code, model, key}` and what
  it knows — the key's label and `words` from the key list, its group's `wait_s`, the model's label
  (for `model_not_found`, `asked_name` the model asked for, and `models` the registry's), and the
  drain's `why` for `draining` — since `refused` checks the moment as the refusal's own words do.)*
- `test_the_canary_route_answers_found_or_not_only` — a needle in a refusal record → `{found:
  ["refusals"]}`, and nothing else of the record in the answer.
- `test_spark_gate_takes_its_two_sockets_from_systemd` — `spark gate` in a subprocess, given two
  short Unix sockets as `status:control`, stand-in credentials (the key list among them), a
  stand-in ntfy and the v257 stand-in, and `SPARK_FRONT_UID` and `SPARK_ADMIN_UIDS` (test-only
  overrides of the system's databases, which `spark gate` reads only when set) naming this test's
  uid: a `GateClient` gets the status on each; SIGTERM → exit 0, `STOPPING=1` sent, and the state
  file's `clean_shutdown` true.
- `test_a_raising_route_puts_no_request_content_on_stderr` — *(added 2026-10-08, at Task 9's
  review)* ~~`spark gate` in a subprocess, as above, with a route that raises:~~ *(corrected the
  same day, the controller's ruling, at Task 9's re-review:)* a subprocess that installs
  `spark gate`'s own logging setup (`gate.main.configure_logging()`, which `spark gate` calls
  before it serves) and serves, through `run_servers`, a stand-in app that raises; production
  code gets no test-only route or switch. A request carrying a body, headers and a key stand-in,
  each a distinct marker, gets its 500, and none of the markers, nor a traceback, is on the
  process's stderr.
- `test_an_unauthorized_caller_with_a_trickled_body_is_refused_at_once` — *(added 2026-10-08, the
  controller's ruling, at Task 9's re-review)* over a real socket, the apps served through
  `make_protocol(peer_cred=True, header_timeout_s=0.5)`: a POST to a control-socket route from a
  uid that isn't an admin, its `Content-Length` 1000, gets its 403 before any body byte is sent;
  with the body then trickled a byte every 0.1 s, the connection is closed within the deadline.
- `test_parse_keys_reads_the_key_list_from_its_text` (`spark/tests/test_registry.py`) — *(added
  2026-10-08, at Task 9's re-review)* `stack/keys.example.yaml`'s text → the same keys
  `load_keys` gives for the file; a text it refuses, `load_keys` refuses the same way.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (the modules missing).
- [ ] **Step 2:** `gate/app.py`, `gate/main.py`, `spark gate`; the tests pass, Task 3's import test
  among them; `make test lint`.
- [ ] **Step 3: Commit.** *(The `git add` gained `registry.py` and `test_registry.py` on
  2026-10-08, at Task 9's re-review.)* **On the Spark:**

```bash
git add spark/src/spark/gate/app.py spark/src/spark/gate/main.py spark/src/spark/cli.py spark/tests/test_gate_app.py \
  spark/src/spark/registry.py spark/tests/test_registry.py
git commit -m "feat(spark): 🤖 spark gate: the status and control sockets, each caller known by its uid" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 20 [Spark]: the front, 1 — routes, keys, bodies and its own refusals

**Files:**

- Create: `spark/src/spark/front/__init__.py`, `spark/src/spark/front/parse.py`,
  `spark/src/spark/front/app.py`, `spark/tests/test_front_parse.py`, `spark/tests/test_front_app.py`

**Interfaces:**

- `parse.ROUTES: frozenset[tuple[str, str]]` — `("GET", "/v1/models")` and `("POST", p)` for the
  six inference paths; `GET /health` is the front's own.
- `parse.authenticate(headers: list[tuple[bytes, bytes]], digests: dict[str, bytes]) -> str | None`
  — the key from `Authorization: Bearer <key>` or `x-api-key: <key>`, through
  `credentials.match_key`; the key's name, or None. *(Added 2026-10-08, at Task 9's review, the
  controller's ruling: the digests come from the `client-keys` credential, and the key list from
  `keys`. Each is read with `credentials.read_credential_text` (Task 9), which refuses a missing,
  empty or non-text file by name without quoting it. Then `credentials.parse_digests` parses the
  first and the key list's parser the second (Task 19's `registry.parse_keys`). Task 21's
  `spark front` reads both at start.)* *(Added 2026-10-08, the controller's ruling, at Task 9's
  re-review:)* the app authorizes on the headers, the key through `parse.authenticate`, before its
  first `receive()`. So an unknown key is answered at once, and its unread body falls under Task
  9's deadline. A body the app is still reading has no limit, so reading before authorizing would
  give the hold back.
- `parse.read_json(receive, *, max_bytes: int) -> tuple[dict, bytes]` — the body parsed, and the
  bytes to send on, re-serialized from it (`json.dumps`, compact); 400 for a body that isn't a
  JSON object or has no string `model`. *(Added 2026-10-08, the controller's rulings, at Task 20's
  review:)*
  - It re-serializes with `ensure_ascii=False`, falling back to `True` only for a lone surrogate,
    and with `allow_nan=False`. An escaped emoji took three times its UTF-8 bytes, and `1e400` went
    on as `Infinity`, which isn't JSON.
  - It counts the body's `[`, `{` and `,` outside its strings before `json.loads`
    (`parse.json_parts`), and refuses one with more than `MAX_JSON_PARTS`, 1,000,000, with a 413.
    16 MiB of `[[],[],…]` took ~400 MiB to parse.
  - A body that is JSON the front can't read reads *can't be read: …*, never *isn't JSON*: one too
    deep, or with a number too large.
  - A 413 that comes mid-body says *was refused part-way*, not *wasn't read*.
  - It takes `held=`, the request's share of the front's body budget (`parse.BodyBudget`, below).
- `parse.read_form(receive, content_type: str, *, spool_dir: Path, max_bytes: int, spool_above:
  int = 1 MiB) -> Form` — `Form(model: str, fields: list[tuple[str, str]], files:
  list[FilePart(name, filename, content_type, path_or_bytes)])`; a part over `spool_above` goes to
  a file in `spool_dir` (the unit's `PrivateTmp=` `/tmp`), never memory (*corrected 2026-10-08, the
  controller's ruling, at Task 20's review:* `spool_above` is the form's file parts held in memory,
  in all, so the part that would pass it, and each after, goes to a file); two `model` fields → 400;
  `parse.encode_form(form) -> tuple[str, AsyncIterator[bytes]]` rebuilds it for upstream;
  `Form.close()` deletes every spooled file.
- `parse.ModelList` — the front's current model list, `[{name, roles, label, resident}]`: the
  deployed registry's at start, then the gate's from each `hello` and `state` event (Task 22), the
  last one kept while the gate is down (Dan's decision, 2026-10-07). `parse.resolve(name: str,
  models: ModelList) -> ModelEntry | None` — a model's name or one of its roles.
- `parse.clean_headers(headers) -> list[tuple[bytes, bytes]]` — drops `authorization`,
  `x-api-key`, `cookie`, `proxy-authorization`, `host`, `content-length`, `transfer-encoding` and
  the hop-by-hop headers (*added 2026-10-08, the controller's ruling, at Task 20's review:* and
  `x-forwarded-for`, `x-real-ip` and `forwarded`, since v257 puts them in its log lines and its
  in-flight record); `parse.both_lengths(headers) -> bool` — both `Content-Length` and
  `Transfer-Encoding` present (400).
- `parse.KeyCaps(keys, groups)` — per key, by its group (Task 4), requests waiting
  (`max_waiting`) and requests open, waiting or answering (`max_open`): `enter_open(key) -> bool`,
  `enter_waiting(key) -> bool`, their `leave_…`; past a cap, `too_many_requests`.
- `parse.journal_line(key: str, model: str, status: int, seconds: float) -> str` — `front: <key>
  <model> <status> <seconds, one decimal>s`, nothing more.
- `app.FrontApp(models: ModelList, keys, groups, digests, *, upstream, gate, caps, log)` — the ASGI
  app. A form's body,
  spooled, is capped at 200 MiB (`MAX_BODY_BYTES = 200 * 2**20`); a JSON body, parsed in memory, at
  16 MiB (`MAX_JSON_BYTES = 16 * 2**20`)~~, so a few at once stay well inside `MemoryMax=512M`~~.
  *(Corrected 2026-10-08, the controller's rulings, at Task 20's review: that claim didn't hold.
  One 16 MiB body of empty arrays took ~400 MiB to parse, and the caps let 96 bodies be held at
  once. Now:)*
  - Every body held in memory is charged to one budget for the whole front, `BODY_BUDGET_BYTES =
    192 * 2**20` (`parse.BodyBudget`, a `parse.Held` per request):
    - a JSON body by its `Content-Length` before any of it is read, or as it comes, then as the
      bytes it goes on as;
    - a form by `parse.FORM_IN_MEMORY`, what it may hold in memory.
  - A request that would pass the budget gets 429 `front_busy`, `Retry-After: 10`: *The front is
    busy holding other large requests; try again in a moment.* It gives back what it holds when
    it ends, however it ends.
  - A form's in-memory threshold, `SPOOL_ABOVE`, is the form's, not each part's.
  - **Measured on the Spark** (Python 3.12, the front's imports loaded at 33 MiB). Parsing is
    synchronous, so one parse at a time.
    - The worst parse grew the process by 192 MiB: a 16 MiB string of ASCII with one emoji, which
      Python holds at 4 bytes a character.
    - A million parts took at most 150 MiB: 500,000 objects, each with a key of its own.
    - So the front stays under about 420 MiB (33 + 192 + 192): within `MemoryMax=512M`, not well
      inside it.

  At start it refuses, naming the key and never a digest, a digest whose name the private key list
  (Task 4) lacks and a listed key with no digest. The front's own answers: `GET /health` → 200
  `{"status": "ok"}` with no key needed; an unlisted route → 404 `route_not_served`; no key or an
  unknown one → 401, `{"error": {"message": messages.UNKNOWN_KEY, "code": "invalid_api_key"}}`; an
  unknown model → 404 `model_not_found`; over a cap → 429 `too_many_requests`; a body over the cap →
  413; anything it can't parse → 400; never a traceback to the client (*added 2026-10-08, the
  controller's ruling, at Task 20's review:* its own error is a 500 with `x-should-retry: false`,
  since OpenAI's SDKs retry any 5xx). (Task 21 forwards; Task 22
  asks the gate. Here `upstream` and `gate` are stand-ins.)

**Tests** (`spark/tests/test_front_parse.py` and `spark/tests/test_front_app.py`; the app called as
ASGI with a recording upstream stand-in, unless named):

- `test_only_the_listed_routes_go_through_and_the_rest_get_route_not_served` — parametrized: `GET
  /unload`, `POST /api/models/unload/x`, `POST /api/inflight/1/cancel`, `GET /logs/stream`, `GET
  /upstream/x/health`, `GET /running`, `GET /ui`, `GET /metrics`, `GET /v1/chat/completions`, `POST
  /v1/models` → 404 with Task 6's `route_not_served` text; the upstream saw nothing. *(Added
  2026-10-08, the controller's ruling, at Task 20's review: and traversal, doubled-slash, case and
  lower-case-method variants, such as `GET /v1/../logs`, `GET /v1/x/../models`, `POST
  /v1//chat/completions` and `get /v1/models`.)*
- `test_health_is_answered_by_the_front_itself` — `GET /health`, no key → 200 `{"status": "ok"}`;
  nothing upstream.
- `test_an_unknown_key_is_refused_and_never_logged` — `Bearer nope` → 401 with the ruling's text
  and code `invalid_api_key`; the captured log holds neither `nope` nor its digest.
- `test_no_key_is_refused` — no header → 401.
- `test_bearer_and_x_api_key_both_authenticate` — `Bearer k1` → `dan-mac`; `x-api-key: k2` →
  `agent`.
- `test_the_model_is_read_from_json_or_a_form_and_roles_resolve` — JSON `{"model": "coder"}` → the
  coder; a form with `model=stt` → whisper; `{"model": "gemma-4-26b-a4b"}` → Gemma.
- `test_a_form_with_two_model_fields_is_refused` → 400.
- `test_a_json_body_goes_on_reserialized` — `{"model":"coder",  "x" : 1}` → the upstream receives
  exactly `json.dumps(json.loads(body), separators=(",", ":"))`'s bytes.
- `test_content_length_with_transfer_encoding_is_refused` — a raw request over a real uvicorn
  with both headers → 400, from h11 or the front.
- `test_auth_cookie_and_proxy_auth_headers_never_go_upstream` — a request with `Authorization`,
  `x-api-key`, `Cookie`, `Proxy-Authorization`, `Connection` and `X-Custom: 1` → the upstream sees
  `X-Custom: 1` and none of the others (its `Authorization` is Task 21's internal key).
- `test_an_upload_is_spooled_to_disk_and_deleted_when_the_request_ends` — a 3 MiB file part: while
  the request runs, the spool folder holds one file of its bytes; after the response, nothing; a
  100 KiB part writes no file.
- `test_a_body_over_200_mib_is_refused` — `Content-Length` of 200 MiB + 1 → 413 before reading;
  a chunked body that crosses 200 MiB → 413, and its spool file gone.
- `test_a_json_body_over_16_mib_is_refused` — a JSON body of 16 MiB + 1 → 413; one of 15 MiB is
  forwarded.
- `test_the_digests_must_match_the_key_list` — a digest named `robot`, and a listed key `agent` with
  no digest: each refuses the start, naming the key, the message holding no hex.
- `test_an_unparseable_request_gets_400_never_a_crash` — `{`, `[]`, `{"x": 1}` (no model), and a
  form with no boundary → 400 each; the next request is served.
- `test_model_not_found_names_the_current_models` — `qwen3.6-35b-a3b` → 404 with Task 6's text,
  listing the `ModelList`'s models. *(Added 2026-10-07, at Task 6: in the key's group's words. With
  Dan's key, its next step is the Mac's `make clients`; with `agent`'s, the Spark's
  `spark clients pi --write`, so the front passes `words` to `refusal`. Corrected at Task 6's fix
  round 1: `agent`'s is the deployed CLI's, `/opt/local-ai/app/.venv/bin/spark clients pi --write
  --registry /opt/local-ai/etc/models.yaml`, Task 34's. An empty asked name reads *There's no model
  by that name here.*, never an error.)*
- `test_too_many_requests_when_a_keys_caps_are_reached` — `agent`'s four requests held waiting →
  the fifth → 429, `Retry-After: 10`; 32 of a key's requests open → the 33rd → 429.
- `test_journal_lines_carry_key_name_model_status_and_duration_only` — one request → one line
  `front: agent qwen3.8-27b 200 1.2s` (its duration the injected clock's); no header value, body
  or file name in it.
- `test_an_unknown_key_with_a_trickled_body_is_refused_at_once` — *(added 2026-10-08, the
  controller's ruling, at Task 9's re-review)* the app on a real uvicorn through
  `make_protocol(peer_cred=False, header_timeout_s=0.5)`: a POST with an unknown key, its
  `Content-Length` 1000, gets its 401 before any body byte is sent; with the body then trickled a
  byte every 0.1 s, the connection is closed within the deadline.
- *(Added 2026-10-08, the controller's rulings, at Task 20's review:)* a test for each memory
  bound, the shared test helpers in `spark/tests/front_helpers.py` and
  `spark/tests/uvicorn_helpers.py`:
  - `test_text_outside_ascii_goes_on_at_its_own_size`: UTF-8, and a lone surrogate escaped;
  - `test_a_json_body_with_too_many_parts_is_refused_before_it_is_parsed`;
  - `test_the_spool_threshold_is_the_forms_not_each_parts`;
  - `test_a_body_past_the_fronts_budget_is_refused_busy`;
  - `test_the_budget_is_shared_by_every_request_and_released_however_each_ends`, a cancel among
    them;
  - `1e400` and the *can't be read* words in the 400 test's rows.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (`spark.front` missing).
- [ ] **Step 2:** `parse.py` and `app.py`; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/front/__init__.py spark/src/spark/front/parse.py spark/src/spark/front/app.py \
  spark/tests/test_front_parse.py spark/tests/test_front_app.py
git commit -m "feat(spark): 🤖 the front: only the inference routes, client keys as digests, bodies parsed and bounded" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 21 [Spark]: the front, 2 — forwarding, counting, streams and spark front

**Files:**

- Create: `spark/src/spark/front/upstream.py`, `spark/src/spark/front/main.py`,
  `spark/tests/test_front_forward.py`
- Modify: `spark/src/spark/front/__init__.py` (`FRONT_MODULES`), `spark/src/spark/front/app.py`,
  `spark/src/spark/cli.py` (`spark front`, its module imported inside its handler, so Task 3's
  import test still holds)

**Interfaces:**

- `Upstream(base_url: str, internal_key: str)` — an `httpx.AsyncClient` per client key, so no
  upstream connection carries two keys' requests; each with `trust_env=False`,
  `follow_redirects=False`, `Timeout(connect=5, read=None, write=60, pool=5)`; `async
  forward(method, path, headers, body: bytes | AsyncIterator[bytes], key) -> UpstreamResponse` —
  the status, the headers (hop-by-hop dropped) and `aiter_raw()`; `Authorization: Bearer
  <internal_key>` the only credential sent.
- `InFlight` — per model: a count, the oldest request's start, the last end, and each request's
  key and start; `enter(model, key) -> token`, `leave(token)`, called in a `finally` on every way
  out; `snapshot() -> dict` (the `/v1/front/inflight` shape, with `requests: [{key,
  started_at}]`).
- A disconnect: `receive()` watched for `http.disconnect` beside the stream; the upstream call
  cancelled, and its count left.
- *(Added 2026-10-08, at Task 12's review, the controller's ruling:)* **A stream cut upstream
  reaches the client as a cut.**
  - An upstream SSE stream that ends without its route's last event is a cut: `data: [DONE]` on
    `/v1/chat/completions` and `/v1/completions`, `message_stop` on `/v1/messages`, and
    `response.completed` on `/v1/responses`. Each is checked against llama.cpp b11146's output
    when this task is built. *(Added 2026-10-08, at Task 12's re-review, the controller's
    ruling:)* an engine's own error event is an end, not a cut. llama-server can end a stream with
    the route's error event, `data: {"error": …}`, or `event: error` on `/v1/messages`, and no last
    event after it. The front passes that on as the engine sent it, and its journal line says
    `error`. An SSE comment ping (`:` and a blank line), which llama-server sends to keep a quiet
    stream open, is no event. (Read in a copy of llama.cpp's server source, `server-context.cpp`,
    taken 2026-09-28 and not tied to a release; checked against b11146 when this task is built.)
  - v257 ends a stream whose engine was killed cleanly, only early
    (`internal/process/process_command.go:492-507`). The `openai` 6.40.0 that pi locks ends its
    iteration without an error when a stream stops without `[DONE]` (its `core/streaming.js`,
    `fromSSEResponse`, read 2026-10-08). So pi would show a cut answer as a whole one; the web UI
    isn't checked. A stream is cut so by the brake's unloads, by `make apply-now`, and by an
    engine's crash or earlyoom kill.
  - The front passes a cut on as a cut, never as a finish. It ends the client's response without
    its last chunk, so uvicorn closes the connection and the client's HTTP library reports a body
    that never ended, which that `openai` raises rather than ending quietly (it rethrows any error
    but an abort). Task 50's S03 drill confirms that pi shows it as an error. It injects
    nothing (plan.md: *Nothing is injected into a reply stream*). It does the same for an upstream
    connection that breaks mid-stream.
  - Its journal line says `cut`, and the count goes down as on every other way out.
- llama-swap's 429 `concurrency_limit` → the client's 429, its `Retry-After`, Task 6's words.
- *(Added 2026-10-08, the controller's ruling, at Task 20's review:)* **Cap the uploads forwarded
  at once.** v257 reads every POST body whole into memory, in its middleware, before its per-model
  limit applies (`internal/swaputil/http.go:542`, read at the review). So each 200 MiB upload the
  front forwards costs llama-swap about 200 MiB of the unified pool, and the front's 32 open per
  key would let up to 96 through. Task 21 adds a small front-wide cap on uploads forwarded at
  once, refused past it in Task 6's voice, with its test.
- `FRONT_MODULES: frozenset[str]`, in `spark/front/__init__.py`, which imports nothing, so `apply`
  (Task 31) reads it without importing uvicorn — exactly the `spark` modules the front imports at
  start, all of them before it serves: `spark`, `spark.paths`, `spark.registry`,
  `spark.credentials`, `spark.sockets`, `spark.protocols`, `spark.sdnotify`, `spark.serve`,
  `spark.gateproto`, `spark.messages`, and `spark.front` with `parse`, `app`, `upstream` and `main`
  (Task 22 adds `gatelink`). *(Added 2026-10-15, at Task 31's review, the controller's ruling:* the
  front starts in `spark.cli`, which the unit's `spark front` runs, so the set gains `spark.cli` and
  `spark.gateclient`, which `spark.cli` imports at module level; Task 31's note has why the other
  commands' modules stay out.) `spark front` — `listen_fds()["front"]`; the deployed registry's key
  groups and its names and roles (the first `ModelList`), and the credentials `client-keys`, `keys`
  and `llamaswap-key`, read once at start; `run_servers` with `make_protocol(peer_cred=False,
  header_timeout_s=10)`, `graceful_s=gateproto.GRACEFUL_S`. `TESTED_AGAINST = {"llama-swap":
  "v257"}`. *(Added 2026-10-08, at Task 9's review, the controller's ruling:)* uvicorn's
  WARNING-and-up lines and tracebacks reach stderr, and so the journal, through logging's
  last-resort handler, since `run_servers` leaves `log_config=None`. So `spark front` puts a filter
  or handler on `uvicorn.error` that drops `exc_info` and never logs request content: a body, a
  header, a key. The front's own journal lines stay as *The front's journal lines* (Global
  Constraints) give them. *(Added 2026-10-08, the controller's ruling, at Task 9's re-review:)*
  the same filter drops uvicorn's "Unsupported upgrade request." warning and the "No supported
  WebSocket library detected" line after it. Any local process can cause them, since `ws="none"`
  (Task 9) turns every upgrade down.
- *(Added 2026-10-14, as Task 21 was built; the implementer's choices, for the controller's
  review:)*
  - **The last events, checked against b11146.** The copy of llama-server's sources that the
    earlier reviews read (taken 2026-09-28) is byte for byte tag b11146's (commit `7fe450e`,
    fetched from GitHub and compared). In it, `server-context.cpp`'s stream loop ends
    `/v1/chat/completions` and `/v1/completions` with `data: [DONE]`, and the other two routes
    with nothing after their final result's events. `server-task.cpp` makes those last events
    `message_stop` for `/v1/messages` and `response.completed` for `/v1/responses`. An error
    mid-stream ends the stream with `format_error`'s event: `data: {"error": …}`, or
    `event: error` on `/v1/messages`. A quiet stream gets the ping `:` and a blank line.
    `upstream.StreamEnd` reads each line's first 256 bytes only. A stream it watches goes to the
    client chunked, with upstream's `Content-Length` dropped, so a cut shows in the client's
    framing.
  - **The upload cap: 4 uploads forwarded at once, front-wide** (`app.UPLOADS_AT_ONCE`). That
    is at most 800 MiB of the pool in llama-swap, and whisper transcribes one at a time anyway.
    The fifth gets a 429, code `uploads_busy`, `Retry-After: 30`: *The front is already sending
    4 uploads on to the model service, the most it sends at once; try again in ~~a minute~~ 30
    seconds.* ~~It is refused after its form is read and before it is forwarded, since only a
    forwarded upload costs llama-swap memory.~~ A JSON body needs no cap: the front holds each
    one it forwards, within its body budget, until its request ends. *(Corrected 2026-10-14, the
    controller's rulings, at Task 21's review:)*
    - The words say what `Retry-After` says: 30 seconds, not a minute.
    - An upload is refused after its form is read and before the gate is asked for a load. It
      takes its slot there, so one the cap would refuse never waits for a whisper load, or starts
      one, first. An upload waiting for its load holds its slot, so at most 4 uploads are
      forwarded or waiting at once.
    - The 800 MiB is what llama-swap holds. v257 passes the uploads on to whisper-server, up to
      its per-model limit, and what whisper-server holds of them isn't measured.
  - **llama-swap giving no answer** (no connection, or one closed before the head) is a 502 of
    the front's own until Task 22 asks the gate: code `llama_swap_unreached`, *The front
    couldn't reach the model service on the Spark. On the Spark, `make logs s=llama-swap` shows
    why.* (`agent`'s: *Dan can see why with … on the Spark.*). Retrying is right for a
    llama-swap that is restarting, so it carries no `x-should-retry`.
  - **`spark front` asks no gate before Task 22.** It takes every model as loaded, so every
    request is forwarded. Its subprocess test therefore gets no gate stand-in; Task 22 adds one
    with GateLink. The count starts when a request is forwarded, not while it waits for
    admission.
  - **One logging setup for both services.** `serve.configure_logging` now holds the gate's
    setup, `QuietUvicorn` and `quiet_http_loggers`, which `spark gate` and `spark front` both
    call. The front imports no module of the gate's. `notify.quiet_http_loggers` is the same
    function. The journal lines go out under the `spark.front` logger. ~~Each cut also leaves
    uvicorn's own fixed line, *ASGI callable returned without completing response.*, beside the
    front's `cut`.~~ *(Corrected 2026-10-14, the controller's ruling, at Task 21's review:)* the
    front's own setup (`front.main.configure_logging`) drops that line too, since the front ends
    a response unfinished on purpose, to pass a cut on, and its own line says `cut`. The gate
    keeps the line, where it would flag a bug. Both keep *ASGI callable returned without starting
    response.*, which is a bug in either.
  - **The chunked form through the real v257, checked.** A private v257 binary on a scratch
    port was given the front's own upload path (`encode_form` through `Upstream`) and a
    stand-in engine. It took the chunked multipart form, a 3 MiB spooled part included,
    routed it by its `model` field, and passed it on whole, still chunked. Whether
    whisper-server takes a chunked body stays Task 33's `--full` check.

**Tests** (`spark/tests/test_front_forward.py`; the front on a real uvicorn, against the v257
stand-in):

- `test_a_stream_is_forwarded_chunk_by_chunk` — five SSE chunks 0.1 s apart: the client has the
  first before the stand-in sends the last.
- `test_the_count_goes_down_when_a_response_ends_a_client_goes_or_upstream_fails` — the model's
  count is 1 during a request and 0 after each of: a full response; the client closing mid-stream;
  the stand-in dropping the connection mid-stream; the handler's task cancelled. *(Added 2026-10-08,
  at Task 12's review: the stand-in drops it with `stream(…, drop_after=n)`.)*
- *(Added 2026-10-08, at Task 12's review, the controller's ruling:)*
  `test_a_stream_cut_upstream_reaches_the_client_as_a_cut` — an unload in the stand-in mid-stream,
  and the stand-in dropping the connection mid-stream (`drop_after`): each time the client's httpx
  raises `RemoteProtocolError`, nothing is injected, and the journal line says `cut`; a full stream,
  its last event sent, still ends cleanly. *(Added 2026-10-08, at Task 12's re-review:)* and a
  stream whose last event is the engine's error event, pings (`:` lines) before it, ends cleanly,
  its journal line `error`.
- `test_a_client_gone_mid_stream_cancels_the_upstream_call` — the client closes: the stand-in sees
  its request end within 1 s.
- `test_a_silent_long_prefill_is_never_timed_out` — the stand-in sends its headers, then nothing
  for 3 s, then a chunk: the client gets the chunk.
- `test_upstream_gets_only_the_internal_key` — the stand-in saw `Authorization: Bearer <internal>`
  and no client key.
- `test_no_upstream_connection_is_shared_between_keys` — a request from each of two keys → two
  upstream connections (two client ports at the stand-in).
- `test_llama_swaps_429_is_passed_on_worded_with_its_retry_after` — the stand-in's eleventh
  request → the client's 429, `Retry-After: 1`, *Too many requests for the coder at once; try
  again in a moment.*
- `test_each_models_oldest_request_is_tracked` — requests from T and T + 5 → the snapshot's oldest
  is T; after the first ends, T + 5.
- `test_the_snapshot_names_each_requests_key` — `dan-mac` from T and `agent` from T + 5 →
  `requests` holds both, with their keys and starts.
- `test_spark_front_takes_9100_from_systemd` — `spark front` in a subprocess, given a TCP listener
  on 127.0.0.1:0 as `front`, stand-in credentials, the v257 stand-in and a gate stand-in: `GET
  /health` → 200; SIGTERM → exit 0.
- `test_a_raising_request_puts_no_request_content_on_stderr` — *(added 2026-10-08, at Task 9's
  review)* ~~`spark front` in a subprocess, as above, with the app made to raise on a request:~~
  *(corrected the same day, the controller's ruling, at Task 9's re-review:)* a subprocess that
  installs `spark front`'s own logging setup (`front.main.configure_logging()`, which `spark front`
  calls before it serves) and serves, through `run_servers`, a stand-in app that raises;
  production code gets no test-only route or switch. A request carrying a body, headers and a
  client key stand-in, each a distinct marker, gets its 500, and none of the markers, nor a
  traceback, is on the process's stderr.
- `test_the_front_imports_only_its_listed_modules` — a subprocess importing `spark.front.main`: its
  `spark` modules in `sys.modules` are exactly `FRONT_MODULES`; one importing only `spark.front`
  loads no third-party module. *(Changed 2026-10-15, at Task 31's review: with those of a second
  subprocess importing `spark.cli`, the modules are exactly `FRONT_MODULES`.)*

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (the modules missing).
- [ ] **Step 2:** `upstream.py`, `main.py`, the app's forwarding, `spark front`; the tests pass;
  `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/front/upstream.py spark/src/spark/front/main.py spark/src/spark/front/app.py \
  spark/src/spark/front/__init__.py spark/src/spark/cli.py spark/tests/test_front_forward.py
git commit -m "feat(spark): 🤖 the front forwards with its own key and counts every request until its response ends" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 22 [Spark]: the front, 3 — with the gate

**Files:**

- Create: `spark/src/spark/front/gatelink.py`, `spark/tests/test_front_gatelink.py`
- Modify: `spark/src/spark/front/app.py`, `spark/src/spark/front/main.py` (`gatelink` imported at
  start, and in `FRONT_MODULES`), `spark/tests/test_front_forward.py` (the modules test's set)

**Interfaces:**

- `GateLink(status_socket: Path, clock)` — httpx over the Unix socket
  (`httpx.AsyncHTTPTransport(uds=…)`, `trust_env=False`) *(2026-10-14, 240e4cf: the front's gate
  client now runs on `_GateTransport`, httpx's transport with its pool on `_GateNetwork`, which uses
  asyncio's own streams. anyio 4.15's UNIX stream set a cancelled read's result when a cancel and the
  gate's bytes shared a turn of the loop. The pool now honours the intended limits: no cap at once,
  8 kept. Before this, httpx's defaults of 100 and 20 held unread.)*: keeps `GET /v1/front/events` open and
  follows its events, the `models` of each `hello` and `state` replacing the front's `ModelList`
  (Task 20); `gate_up` turns false only once that call has dropped and a new one hasn't
  been answered within `GATE_DOWN_AFTER_S`; `async admit(model, key, deadline, request_id) -> dict`
  (the call dropped when the client goes); posts a whole `/v1/front/inflight` snapshot on every
  change and at least every second; `drained(model, drain_id)`. *(Added 2026-10-15, at Task 32's
  review (C1), the controller's ruling:* each snapshot carries `holding`, whether apply's hold
  stands at the front as it is made, and `at`, when it is made. A change of the hold is posted at
  once: `hold_all`, a `hello` with `applying`, `release_all`, and the hold dropped after the gate
  has been gone too long. The front holds in one step and counts each request in the step that
  clears it, so a snapshot made while it holds has every request it let through before. `holding`
  changes nothing it counts, and nothing in how it treats a drain. Tests:
  `test_the_front_reports_holding_at_once_on_hold_all_and_stops_on_release_all` and
  `test_a_front_holding_from_hello_reports_it`.)*
- What's loaded: the gate's `state` events while it's up; llama-swap's `/running`, cached for a
  second, while it's down.
- A request's way: loaded → forwarded; not loaded → `admit`, with `deadline = received_at + the
  key's wait`, nothing sent to the client meanwhile; the gate down → forwarded if loaded, else 503
  `gate_down`, the one refusal that stays a `503`, in the asking key's group's `words` (*added
  2026-10-07, at Task 6's fix round 1: `agent`'s names Dan's phone and Dan's `make doctor`, so the
  front passes `words`, and `key_label`, to every refusal it builds*); the gate restarting → each
  held admission asked again with its original deadline; llama-swap's 500 `upstream command exited
  prematurely` → asked again once and forwarded again from the held body, a second one reaching the
  client as 409 `load_failed`. A refused connection, or one reset before the response's headers
  (llama-swap crashed or restarting), goes the same way: through `admit`, with its original
  deadline, from the held body, so the gate answers it — `restarting` or `llama_swap_down` at the
  deadline, both `409`s, or a load; once the headers have gone, a cut-off stream reaches the client
  as it is. *(Added 2026-10-08, at Task 12's review, the controller's ruling: that is, as a cut,
  Task 21's rule. When the gate's events show the model left `/running` while the stream ran (the
  brake, a crash), the front's journal line for the cut says why.)*
- The drain, under one lock: on `drain`, the model is marked draining with its count checked;
  for `why: "idle"` with a request in flight, the front posts `busy` and keeps serving; otherwise
  `drained` is posted when the count reaches 0, and its new requests wait as for a load, getting
  `draining` at their deadline, worded by the drain's `why`; on `unloaded`, they go through
  admission; on `undrain`, they are forwarded. *(Added 2026-10-08, at Task 12's re-review, the
  controller's ruling:)* ~~when its call to the gate drops, the front undrains on its own, as
  plan.md's *Draining a model* says, though the gate may already have sent that model's unload
  (Task 16).~~
  - ~~A request the front then forwards reaches llama-swap for a model it is stopping. It waits out
    the stop in v257's run loop (`internal/router/base.go:498-505`), and then starts the model.~~
  - ~~`spark launch` refuses that start for want of a ticket (Task 11), so llama-swap answers 500
    `upstream command exited prematurely`.~~
  - ~~The front asks `admit` once, as above, and gets `gate_down` while the gate is down, or an
    admission.~~

  ~~It costs the request time, never memory.~~ *(Corrected 2026-10-08, the controller's ruling, at
  Task 12's second re-review: that undrain could cut a request, not only delay it. While v257's
  unload sits queued, not yet taken, the model is still ready. Its run loop picks between a
  request and the queued unload at random (`internal/router/base.go:116-133`), and a request served
  first is cut when the stop runs (`internal/router/scheduler/fifo.go:258-262`). That would break
  rule 4's "no request is cut off". So:)*
  - **Before the front has reported `drained`**, its own undrain on a dropped channel stays as
    written. The gate sends no unload before `drained` (Task 16).
  - **Once it has reported `drained`**, the front keeps holding the model until the gate, back
    again, says `unloaded` or `undrain`. It never undrains on its own after it has reported
    `drained`. Requests for that model wait their key's wait, then get `gate_down`.
  - *(Added 2026-10-08, the controller's ruling, at Task 13:)* the gate saves each drain's id
    (Task 13's `ModelRecord.drain_id`), so a restarted gate settles every drain the front holds.
    It resumes the drains whose unload it had requested, sending `drain` again under the saved id,
    and sends `undrain` under the saved id for every other (Task 18). So the front takes a `drain`
    whose id it already holds as the same drain, posting `drained` again once its count is 0, ~~and
    ignores an `undrain` or a `drain` id it doesn't hold, as after its own restart, when it holds
    nothing~~. Its test: a drained model held across the gate's restart is released by the
    `undrain` under its saved id, and a resumed `drain` under that id is answered `drained`.
    *(Corrected 2026-10-08, the controller's rulings, at Task 13's review: ignoring a `drain` could
    leave the model draining for ever, since the drainer waits for `drained` with no bound.)*
    - A `drain` whose id the front doesn't hold, as after its own restart, is **adopted**, not
      ignored: the front marks the model drained, lets its requests in flight finish, and answers
      `drained` with that id. So every drain the gate sends gets an answer. Only an `undrain` under
      an id it doesn't hold is ignored.
    - ~~An `undrain` with `drain_id` None, which the gate sends only at a start fresh from a damaged
      state (Task 18), releases whatever drain the front holds for that model. The gate never sends
      one for a model `/running` shows `stopping`: that one stays held until `unloaded` (the sent-unload rule).~~
    - Its tests gain ~~both~~: a resumed `drain` after the front's own restart answered `drained`
      with its id~~, and an `undrain` with no id releasing a held model~~.
    - *(Corrected 2026-10-08, the controller's rulings, at Task 13's re-review: the gate never
      undrains after damage.)* At a start fresh from a damaged state file, the gate finishes every
      drain the front holds as a drain with why `unknown` (Task 18): for a model `/running` shows
      `ready`, a `drain` under a new id, which the front adopts as above, answering `drained` once
      its requests in flight finish, then `unloaded`; for one `stopping` or gone, `unloaded`, which
      releases the hold. The front never undrains on its own, and the sent-unload rule (Task 16)
      holds. Its test: a held model released by `unloaded` after the gate's damaged start.
- *(Added 2026-10-14, the controller's ruling, at Task 21's review:)* **The upload cap comes
  before admission.** Task 21's app takes an upload's slot (`app.UPLOADS_AT_ONCE`) before it asks
  the gate, so an upload the cap would refuse never waits for a whisper load, or starts one,
  first. GateLink's admission path keeps that order, and the slot stays held while the upload
  waits.
- *(Added 2026-10-08, the controller's rulings, at Task 20's review:)*
  - **A resend rebuilds the form.** `parse.encode_form`'s body iterator can be used only once. So
    "forwarded again from the held body" (llama-swap's 500 `exited prematurely`, a refused
    connection) calls `encode_form(request.form)` again for a form, which it can, since the spooled
    files live until the request ends. A JSON body's bytes are held, and can go again as they are.
  - ~~**One request id for each admit.** Task 20's app makes a request id for each admit
    (`app.py`, `_wait_for_load`).~~ **One request id per request** *(corrected 2026-11-09, Task 44k,
    as the usage meter's Task 44d built it)*: the front mints it once, as the request arrives
    (`_Request.id` in `app.py`, 16 hex), and sends it at each admit, through the front's own resends
    too, so the request's usage row and the gate's ledger join on it. GateLink keeps that id when it
    asks a restarted gate again, so the gate takes the re-ask as the same request.
- `hold_all` (apply's restart), or a `hello` with `applying` true, so a front restarted inside an
  apply holds again: every new request is held, as for a draining model *(corrected 2026-10-14, the
  controller's ruling, at Task 22's review: every new request that names a model; `GET /v1/models`
  is the front's own answer, from its copy of the gate's model list, never held and never sent
  upstream)*; requests in flight
  finish; on `release_all`, or a `hello` with `applying` false, the held requests go through
  admission; at a held request's deadline it gets `restarting`, from the gate, or from the front
  itself while the gate isn't answering — never `gate_down` or `llama_swap_down`. Once the gate has
  been gone longer than the hold's `lapse_s` (from `hello` or `hold_all`), the front drops the hold
  itself and falls back to rule 8: it forwards requests for loaded models, and answers `gate_down`
  for loads. So a gate that fails at start inside an apply never holds the API.
- A refusal of its own (`model_not_found`, `too_many_requests`, `route_not_served`, `draining`) is
  posted to `/v1/front/refused` when the gate is up; not when it is down.
- *(Added 2026-10-08, at Task 19, for the controller's review:)* **The gate's stop.** As `spark
  gate`'s stop begins, its events stream ends cleanly, with its last chunk, and each admit it holds
  leaves its queue and is answered 503: a `GateRefusalBody` whose `code` is None
  (`gate.app.GATE_STOPPING`), its connection closed. So the gate's stop never waits out
  `GRACEFUL_S` for these calls. The front takes either as the gate restarting, as it takes a dropped
  call: it asks the restarted gate again, with the admit's original deadline.
- *(Added 2026-10-14, as Task 22 was built; the implementer's choices, for the controller's review:)*
  - **The app's one call.** `GateLink.clear(model, key, deadline, request_id, *, enter, admit, waits)`
    replaces Task 20's stand-in calls, `loaded` and `admit`, which GateLink keeps. It waits out
    apply's hold and any drain the front holds, asks `admit` when the model isn't loaded, and
    counts the request in flight with `enter()` in the step that cleared it. So the drain's check
    and the count stay one step, though the app races the wait against the client's disconnect in a
    task of its own. `waits()` takes the key's waiting slot before the first wait. The cap now
    counts requests waiting for a load, a drain or apply's hold. `InFlight.on_change` tells the link
    of each change to the count, in its step: `drained` at 0, and a snapshot for each change.
  - **`gate_down`, new and held.** A request that comes to admission while the gate counts as down
    gets `gate_down` at once (rule 8). One already asking when the gate's call drops keeps its
    key's wait. It is asked again under its request id and its deadline once the gate's call is
    open, and gets `gate_down` at its deadline. So the test's *at T + 5 it gets `gate_down`* is
    read as a new request at T + 5. The one from T + 3 waits on, and gets `gate_down` at its own
    deadline.
  - **A refused connection while the gate keeps admitting.** The gate admits a model it counts as
    ready at once, even while llama-swap doesn't answer. So after the first failed send the front
    goes through admission at once, then every `app.RESEND_AFTER_S` (1 s), and at the deadline
    answers `llama_swap_down` itself, in the key's words. ~~A request with no model (`GET /v1/models`)
    keeps Task 21's 502 `llama_swap_unreached`.~~ *(Corrected 2026-10-14, the controller's ruling,
    at Task 22's review: the model list is the front's own answer, below, so every request forwarded
    names a model, and the 502 is retired.)*
  - **`load_failed` after a second exit** is the front's own, in `start_ended`'s words: *The
    coder's start stopped before it was ready: …*.
  - ~~**`GET /v1/models` isn't held.** Apply's hold and drains hold the requests that name a model.
    The model list goes on to llama-swap as before, since it starts nothing. If every request is to
    be held, the controller rules it.~~ *(Ruled 2026-10-14, the controller's ruling, at Task 22's
    review: the front answers `GET /v1/models` itself, from its copy of the gate's model list,
    after the key and before any body, never sent upstream and never held. It answers in llama-swap
    v257's shape for the registry's models (`internal/server/api.go`, `handleListModels`), so pi's
    and the web UI's saved model ids keep working.*
    - *v257 lists:* `{"object": "list", "data": [...]}`, sorted by id, one entry for each model,
      its name as its `id`. Render sets no `includeAliasesInList`, so no role is listed as an id;
      pi's settings name models by name too (`spark clients`). Each entry has `object` "model",
      `created` (now), `owned_by` "llama-swap", `meta.llamaswap` (`type` "model", and `aliases`,
      its roles, when it has any) and `status.value`, "loaded" for a model llama-swap runs in any
      state but stopped, else "unloaded". For a model whose ready engine it probed it adds what it
      discovered (`architecture`, `capabilities`, `context_length`, `context_window`,
      `meta.n_ctx`). Render sets no `name`, `description` or `metadata`.
    - *The front lists* the same entries, with the same fields and order, but not what v257
      discovers by probing: the front probes no engine. Its `status.value` is "loaded" while the
      gate's last `state` lists the model, ready, starting or draining (`GateLink.running_models`),
      the last list kept while the gate is down.
    - Its tests: `test_the_model_list_is_the_fronts_own_answer_from_the_gates_list` (`test_front_app.py`),
      `test_the_model_list_is_answered_by_the_front_from_the_gates_list` (held by apply's hold, the
      gate's list changing it, and the gate down), and, in `test_front_forward.py`,
      `test_llama_swap_not_answering_leaves_the_model_list_answered_and_sends_a_model_through_admission`.
  - **The journal's why.** `parse.journal_line` takes `why`, appended in brackets. For a refusal it
    is the refusal's code, when the gate gave it or it came after a wait, but never
    `too_many_requests`. For a cut it is `gatelink.CUT_WHY`, when a `state` event shows the model
    in none of `ready`, `starting` and `draining` at or after the request's forwarding. A cut's line
    waits up to `gatelink.CUT_WHY_S` (12 s) for that event, in a task of its own. The client's
    response never waits.
  - **Refusals posted to the gate are cut** to the gate's `TEXT_MAX`, 2,000 characters, words and
    model both. So a client's long model name never takes the post past the gate's 64 KiB cap.
  - *(The controller's rulings, at Task 22's review, the Minors, as built:)*
    - **An admit's deadline holds while the gate's call stays open.** An ask that fails (a 503, a
      broken connection) is tried again `gatelink.RETRY_S` apart, but not after the deadline, when
      it gets `gate_down`. An ask the gate holds is waited for until `gatelink.LATE_ANSWER_S` past
      the deadline, then `gate_down`. That is `LOAD_CALL_TIMEOUT_S` plus `REQUEST_TIMEOUT_S`, 205 s,
      not the ruling's `REQUEST_TIMEOUT_S` alone, since the gate waits for a load it started by the
      deadline to the load's own bound (*Admission*: a load's requests wait past their key's
      wait). A bound of 5 s would refuse a request whose load is under way, and leave that load to
      nobody. Its test: `test_an_admit_ends_at_its_deadline_while_the_gates_call_stays_open`.
    - **A `drained` the gate didn't take is sent again**, at each snapshot's turn, while the drain
      is held and the gate's call is open, until the gate takes it. Its test:
      `test_a_drained_post_the_gate_didnt_take_is_sent_again`.
    - **GateLink's two tasks never end** but at its close: a step of the events call or of the
      snapshots that breaks is logged by its type, then tried again. Its test:
      `test_a_step_that_raises_never_ends_the_links_tasks`.
    - **The waits' bookkeeping awaits nothing**, so no cancel skips it: the waiting slot is given
      back by a done-callback on the gate link's work, and a count that cleared but won't be
      forwarded is left there, or at once. Its test, in `test_front_app.py`:
      `test_a_cancel_never_skips_the_waits_bookkeeping`.
    - **The stand-in checks what the front posts** with the gate's own checks (`gate.app._snapshot`,
      `_text`, `_number`, and the refused route's), and sends the gate's pings between events.
    - **The snapshots' timing is tested in two halves**: on change, with the floor's tick a minute
      away, and the 1 s floor alone.
  - **Files beyond the list:** `upstream.py` (`InFlight.on_change`, `Upstream.ready_models` and
    `exited_prematurely`), `parse.py` (`journal_line`'s `why`), `test_front_app.py` (its gate
    stand-in, on `clear`), and `spark/tests/gate_standin.py`. The stand-in speaks HTTP on asyncio's
    streams, not uvicorn, so a test can break a connection as a gate that dies does. Its listener
    stays held while it isn't serving, as systemd holds the gate's socket.

**Tests** (`spark/tests/test_front_gatelink.py`; a scriptable gate stand-in on a short Unix socket,
speaking Task 10's routes):

- `test_a_loaded_model_is_forwarded_without_asking_the_gate` — the gate's `state` says the coder is
  ready → forwarded; the stand-in saw no admit.
- `test_a_model_not_loaded_waits_for_the_gates_answer` — the stand-in holds the admit 1 s, then
  `ok` → forwarded after it; the admit carried the model, `dan-mac`, `deadline = received + 30`
  and a request id.
- `test_a_refusal_reaches_the_client_as_its_status_with_its_words_and_headers` — the stand-in
  answers `no_fit` (409, message M, `retry_after_s` 30) → the client's 409, body `{"error":
  {"message": M, "code": "no_fit"}, "retry_after_s": 30}`, `x-should-retry: false`,
  `retry-after: 30`; `loading` (409, no retry-after) → a 409 without `retry-after`; `restarting`
  (409, 60) → a 409 with `retry-after: 60`; `gate_down` (503, 30) → a 503 with `retry-after: 30`.
- `test_the_gate_counts_as_down_only_after_5s_without_an_answer` — the events call drops at T and
  reconnects hang (the socket held, never accepted): a request at T + 3 for a model not loaded
  still waits; at T + 5 it gets `gate_down` (the interval injected small).
- `test_while_the_gate_is_down_loaded_models_answer_and_loads_get_gate_down` — the gate down,
  `/running` showing Gemma ready: Gemma's request is forwarded; the coder's → 503 `gate_down`,
  Task 6's text, `retry-after: 30`.
- `test_a_gate_restart_reasks_with_the_original_deadline` — an admit held, the gate's connection
  dropped at T + 10 of a 30 s wait, the gate back → the admit asked again with `deadline =
  received + 30`.
- `test_exited_prematurely_is_asked_again_and_forwarded_from_the_held_body` — the coder thought
  ready, the stand-in answers 500 `upstream command exited prematurely` → an admit, then the same
  body bytes sent again, the client getting that answer; twice in a row → 409 `load_failed`.
- `test_drain_marks_draining_and_answers_drained_at_zero_under_one_lock` — 1 in flight, `drain`:
  a new request waits; the one in flight ends → one `drained` posted; the count never below 0.
- `test_a_request_for_a_draining_model_waits_then_gets_draining` — never unloaded, Dan's 30 s
  passes → 409 `draining`.
- `test_unloaded_sends_waiting_requests_through_admission` — `unloaded` → the waiting request's
  admit call made.
- `test_undrain_returns_the_model_to_serving` — `undrain` → the waiting request forwarded.
- *(Added 2026-10-08, the controller's ruling, at Task 12's second re-review:)*
  `test_a_drained_model_stays_held_while_the_gate_is_gone` — `drained` posted, then the events call
  drops → no undrain of the front's own; a request for that model waits its key's wait, then gets
  `gate_down`; the gate back, its `unloaded` → the next request goes through admission. A drain not
  yet `drained` when the call drops → the model served again at once.
- `test_an_idle_drain_with_a_request_in_flight_answers_busy` — 1 in flight, `drain` with `why:
  "idle"` → `busy` posted, no `drained`, and a new request forwarded at once.
- `test_draining_is_worded_by_its_reason` — `why: "unload"` → Task 6's neutral `draining` sentence;
  `make-room` → the make-room one.
- `test_a_refused_connection_goes_through_admission` — the model `ready` in the gate's state,
  llama-swap stopped → `admit` called with the original deadline, and the client gets the
  stand-in's `llama_swap_down` 409 at it; with the stand-in answering `restarting`, that.
- `test_hold_all_holds_every_new_request_until_release_all` — `hold_all`: a request for a loaded
  model is held, not forwarded; `release_all` → it goes through `admit`; held past its deadline →
  409 `restarting`.
- `test_a_restarted_front_holds_again_from_hello` — a fresh front whose first `hello` says
  `applying: true` → a request is held; the gate's channel then gone for 10 s → at the request's
  deadline, 409 `restarting`, not `gate_down`; a `hello` with `applying: false` → it goes through
  `admit`.
- `test_a_held_front_drops_the_hold_when_the_gate_stays_gone` — holding with `lapse_s` 60, the gate
  failing at start (its channel refused for 61 s) → a request for a loaded model is forwarded, and
  one for a model not loaded gets `gate_down`.
- `test_the_fronts_own_refusals_reach_the_gate` — a `model_not_found` → one `/v1/front/refused`
  post; with the gate down, none.
- `test_a_model_the_gate_adds_is_served_without_a_restart` — a `state` event whose `models` gains
  `qwen3.8-27b` → a request for it goes to `admit`, and `model_not_found` now lists it; the gate
  then down → the last list kept.
- `test_in_flight_snapshots_are_whole_never_deltas` — every posted snapshot names every model with
  its count; at least one a second, and one on each change.
- `test_nothing_is_written_to_a_waiting_clients_stream` — a streamed request waiting 1 s: the
  client receives no byte, headers included, until it is forwarded.
- `test_a_client_gone_drops_its_admit_call` — the client disconnects while waiting → the stand-in
  sees its admit call close.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (`gatelink` missing).
- [ ] **Step 2:** `gatelink.py` and the app's use of it; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/front/gatelink.py spark/src/spark/front/app.py spark/src/spark/front/main.py \
  spark/tests/test_front_gatelink.py spark/tests/test_front_forward.py
git commit -m "feat(spark): 🤖 the front asks the gate for each load, and keeps serving what's loaded while the gate is down" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 23 [Spark]: the brake for 2a

**Files:**

- Modify: `spark/src/spark/brake.py`, `spark/tests/test_brake.py`

**Interfaces:**

- `read_activity(path: Path, now: float) -> Activity | None` — `GATE_STATE/activity.json`; None
  when missing, damaged, or older than `ACTIVITY_STALE_S`.
- `brake_order(running: list[tuple[str, str]], activity: Activity | None, registry) -> list[str]` —
  with an activity record: a loading (`starting`) engine first, then models with nothing in flight,
  of any class, the longest unused first, then the rest, least recently used first; without one,
  Phase 1's order (on-demand first, then the largest).
- `LoadInProgress(model: str, admitted_gib: float, available_at_start: float, started_at: float)`;
  `loads_in_progress(activity, launch: Path, *, now, boot_id) -> list[LoadInProgress]` — the union,
  by model, of the activity record's `starting` models (when it is fresh) and the claimed tickets
  under `launch/started/` that `tickets.started` returns: this boot's, under 360 s old (Task 11).
  `admitted_gib` is the admitted footprint, never the cold load. A fall the gate knowingly admitted
  is not a crash (the controller's rulings, 2026-10-07). *(Corrected 2026-10-08, at Task 11's
  review, the controller's ruling:)* the union holds whether or not the gate's record is fresh, and
  what it takes from `started/` is bounded, since an engine runs as `spark` in llama-swap's sandbox
  and can write a record there: `available_at_start` is the brake's own reading nearest the record's
  `started_at`, never the record's `available_gib`; `admitted_gib` is at most that model's registry
  footprint; and a record counts only while its `pid` is alive and is that model's engine, read as
  `procs.engine_pid` reads one (the process on the model's engine port, run as `spark`, an engine's
  `comm`, and from Task 13 its start time). `tickets.started` raising `OSError` is caught: no record
  is no load in progress, the stricter way.
- `expected_floor(loads) -> float | None` — where the loads in progress should leave memory: the
  earliest start's `available_at_start` less every load's `admitted_gib`, less
  `LOAD_FLOOR_MARGIN_GIB` (2 GiB, this plan's value); None with nothing loading.
- `predict_breach(readings: deque[tuple[float, float]], *, brake_gib: float, lead_s: float,
  window_s: float, floor_gib: float | None) -> bool` — the fall over the last `window_s` (a
  least-squares slope of `MemAvailable` against time), extrapolated `lead_s` ahead; with a floor,
  while available is still above it, the extrapolation stops at the floor, since that much fall
  was admitted; true when the extrapolated reading is under `brake_gib`. A rise or a flat line is
  false; a load that runs past its floor counts as an unexplained fall. Since admission leaves the
  reserve (24) and the growth owed free, an admitted load's floor is above the brake line (20), so
  an ordinary load never trips the watch. `FALL_WINDOW_S = 2.0` and `UNLOAD_LEAD_S = 10.0` to start
  (Phase 1's loads fell 2.0 to 2.6 GiB/s, and v257 gives an engine 10 s to stop); Task 47 sets them
  from measurements. When it is true above the brake line, the brake holds and unloads as at the
  line. *(Added 2026-10-14, the controller's rulings, at Task 23's review:)* `predict_breach(…, min_fall_gib: float = MIN_FALL_GIB)`:
  true only when memory has actually fallen `MIN_FALL_GIB` (1.5 GiB) within the window, its highest
  reading less the latest, so noise of ±0.5 GiB, a 1 GiB step, the drills' 0.1 GiB/s hog and a
  context checkpoint of ~0.6 GiB, near the 24 GiB reserve where memory sits after an admitted load,
  never trip it, and a runaway faster than ~0.75 GiB/s does; Task 47 tunes it with the others. The
  keyword's default keeps Tasks 40 and 41's scripts working. And the floor of the loads last in
  progress stands for `FALL_WINDOW_S` and a poll after they leave them (the gate marks a load ready
  as its fall ends, or a moment after), while the window still holds their fall.
- It writes the hold's new fields (its `available_gib` among them) and the events of Task 13's
  `brakeevents` (`append_event`, with `next_seq`), so `seq` continues across restarts; each event
  carries the brake line it acted on (`line_gib`, its own registry's, so a drill copy's raised
  line is recorded as it was), and its episode from `episode_for`. A run unloads one model per
  tick, as Phase 1's does, so a `--once` drill unloads one model per start of its unit.
- `alert_without_gate(text: str, priority: str)` — only while `read_activity` is None (the gate's
  record missing or stale): ~~`subprocess.Popen(["/usr/bin/curl", "--fail", "--silent",
  "--max-time", "10", "--config", "-"], stdin=PIPE, start_new_session=True, stdout=DEVNULL,
  stderr=DEVNULL)`~~ `subprocess.Popen(["/usr/bin/curl", "-q", "--fail", "--silent", "--max-time",
  "10", "--config", "-"], stdin=PIPE, start_new_session=True, stdout=DEVNULL, stderr=DEVNULL,
  env={})` *(corrected 2026-10-14, the controller's rulings, at Task 23's review, M9 and M10:
  `-q` first, so curl reads no `.curlrc` the engines' account could plant, and an empty
  environment, since curl needs nothing of the brake's)*, its config written to stdin and closed —
  `url`, the token header's file (`header = "@<credentials>/ntfy-token"`), `header = "Priority:
  <priority>"` and ~~`data-binary`~~ `data-raw` *(corrected the same day: `data-binary` reads a file
  for a leading `@`; `data-raw` takes it as itself)* —
  so neither ntfy's address, its topic nor the text is on a command line `agent` can read; each
  value in curl's config quoting, `"` and `\` escaped with a backslash; never waited on by the
  running brake; finished children reaped each tick; the event recorded `sent_by_brake: true`. The
  text is Task 7's `brake_fired` with `by_brake`. A `--once` run (the S05 drill's unit, Task 25)
  waits for its alert, which curl's `--max-time 10` bounds, before it exits, since systemd ends a
  oneshot unit's leftover processes. *(2026-10-14, Dan's decision: ntfy optional, moving with the
  NAS phase; Phases 4 and 5 swapped, the NAS phase now 5. Until ntfy is set up: with `NTFY_URL` or
  `NTFY_TOPIC_BRAKE` unset, or the `ntfy-token` credential not one header line, which Task 25's
  placeholder isn't, it starts no curl, writes one line to its journal per episode saying ntfy
  isn't set up, so the alert wasn't sent, and records the event `sent_by_brake: false`, so the
  gate, once back, still tries it. It never fails the tick or the `--once` run for it.)* *(Added 2026-10-07, at Task 7, the controller's ruling:
  `unloaded` names each model in its state, `starting`, `idle` or `answering`, or None without the
  gate's record.)* *(Added 2026-10-07, at Task 7, the controller's ruling on rule 5: and
  `release_waits_for_dan`, Task 13's `hold.release_waits_for_dan` for the hold it wrote, with the
  last automatic release read from the gate's saved state, passed as `released_at`, so its own
  alert for a brake within the hour says why new loads stay paused until Dan releases them; and
  `release_after_s`, required, `RELEASE_AFTER_S`.)* *(Added 2026-10-08, the controller's ruling, at
  Task 13's re-review: and `release_assumed`, read from the same saved state, so after damage its
  alert says it can't tell when the last automatic release was, never names one.)* *(Added
  2026-10-08, the controller's ruling, at Task 14: when an unload fails or llama-swap refuses it, the
  brake writes an event with the reason, so the gate can word the cause. Until then, a `fired` with
  no unload after it for `FIRED_ALONE_S` (5 s) goes, with something loaded, as Task 14's
  `unload_unanswered` form, which says ~~llama-swap didn't answer the unload~~ llama-swap hasn't
  confirmed the unload (corrected 2026-10-08, the controller's ruling, at Task 14's review) and points at `make logs s=brake`; the brake's own alert while the gate is down needs the same form when it unloaded
  nothing.)*
- `spark brake --key-credential llamaswap-key` (the unit's): the key from
  `read_credential(name)`; the start check records `credential llamaswap-key` as its source, never
  the value. `--key-env` stays, for drills.
- `spark brake --release` (`make brake-release`) — through `GateClient(GATE_CONTROL_SOCKET,
  5).post("/v1/release", {"brake": true})`, which ends the brake's pause and never Dan's hold,
  printing Task 7's `brake_released_by_dan`; on `GateUnavailable`, Phase
  1's direct release of the hold file, printing ~~*The gate isn't answering, so the hold file was
  removed directly; nothing reloads until the gate is back.*~~ *(corrected 2026-10-14, the
  controller's ruling, at Task 23's review, M7: the mapping stays, its words become what is true of
  each case)* with nothing reached, *The gate isn't answering, so the hold file was removed
  directly; nothing reloads until the gate is back.*; after no answer within 5 s, the connection or
  the request taken, *The gate didn't answer within 5 s, so the hold file was removed directly. If
  the gate is up, it reloads as usual; if not, nothing reloads until it answers.*; after an answer
  broken off, the same with *stopped answering partway*; on `GateForbidden`, its text, and
  exit 1. *(Added 2026-10-07, at Task 7, the controller's ruling: that text is
  `messages.BRAKE_RELEASED_WITHOUT_GATE`.)* *(Added 2026-10-15, the controller's ruling, at Task
  30's review:)* until then, the gate as Task 19 built it answered this `{brake: true}` with a 400,
  *The request's room isn't true or false.*, since its route required both flags. So `make
  brake-release` said that, kept the hold file and exited 1: it couldn't lift the brake's hold
  through the gate. The call stays as it is. The gate now takes a flag left out as false (Task 19's
  note), and `test_make_brake_release_lifts_the_hold_through_the_real_gate` runs this call against
  the real gate app on a temp socket: the hold is lifted, and it prints `brake_released_by_dan`.

- *(Added 2026-10-08, the controller's ruling, at Task 17's review:)* the brake writes the hold's
  `since` with its UTC offset (`datetime.now().astimezone().isoformat(timespec="seconds")`), so the
  gate reads when it fired unambiguously across a clock going back; Phase 1's reader takes it as
  text. The gate also floors rule 5's five minutes at when it first saw the hold.

- *(Added 2026-10-14, at Task 23, what its code gives beyond the lines above, for the tasks that use
  it and the controller's ruling:)*
  - **`loads_in_progress`** takes, beside the plan's arguments, `registry`, `readings` (the brake's
    own readings as (wall time, GiB), kept `STARTED_EXPIRES_S` and 10 s back), `proc` and
    `spark_uid`. A `started/` record's engine is found by its model's port (`brake.engine_ports`,
    the gate core's v257 order from 800, a test holding the two equal) through `procs.engine_pid`'s
    scan, which must find the record's `pid`. ~~The record holds no start time, so the process's age
    (`/proc/uptime` less its start time) must agree with the record's: at most `LAUNCH_SLACK_S`
    (30 s) older, at most `AGE_TOLERANCE_S` (2 s) younger; an engine that has run an hour isn't a
    load just begun.~~ *(Superseded the same day by the controller's ruling, below: the record now
    holds launch's start time; the age check stays only for a record from before it.)* A model the
    registry doesn't know is no load. A model in the gate's record is
    taken from it, and its `admitted_gib` is capped at the registry's footprint too.
  - **`read_activity(path, now, *, boot_id=None)`**: another boot's record, or one more than
    `ACTIVITY_STALE_S` ahead of `now`, is None too.
  - **The watch** judges a fall only once its readings span half of `FALL_WINDOW_S`, so a `--once`
    run, one reading, has none. Below the brake line it plays no part: Phase 1's rules act there.
    True above the line, `plan_brake` takes the projection, `projected_gib`, in place of the reading
    for the shortfall, so an unload's memory on its way still counts against it. The loads in
    progress are read ~~only when the fall alone would pass the line~~ whenever the window shows a
    fall of `MIN_FALL_GIB` *(corrected 2026-10-14, the controller's ruling, at Task 23's re-review)*. A 0.2 GiB/s fall covers 2 GiB in
    `UNLOAD_LEAD_S`, so the watch acts within 2 GiB above the line, under 22, as Tasks 40 and 41
    say; `test_a_slow_fall_doesnt_trip_the_rate_watch` reads *acts at 20 as before* so, and checks
    that it never acts higher (accepted, the controller's ruling below). *(Superseded the same day,
    the controller's ruling, at Task 23's review: with `MIN_FALL_GIB`, a 0.2 GiB/s fall holds 0.4 GiB in the window, so the watch never
    acts on it, and the brake acts at the line, as before; the test says so.)*
  - **The hold** a rate-of-fall brake writes says *44.6 GiB available, falling fast toward the 20
    GiB line*. Its events carry `falling`, and the first alert says so (Task 7's field table).
  - **An unload's `state`** is the gate's record's; without it, `starting` for a model llama-swap
    shows starting, and None for the rest, whose requests only the front counts. llama-swap's
    `starting` is known without the gate, and rule 5 wants that model marked.
  - **The brake clears the `started/` record of a load it stopped.** `clear_started`'s OSError, and
    `started`'s, are said once in its journal, and stop nothing.
  - **Its own alerts:** the first alert with each `fired`, and a follow-up for each later unload while
    the gate is down. Whether it sends is decided before the event is written, so the gate never
    sends twice. Should curl then fail to start, an ALERT line says the alert wasn't sent and the
    gate won't send it. Finished curls are reaped each poll, a failed one logged by its exit code
    only. With the registry's `brake_fired` off, or no registry (its words need one), nothing goes.
  - **`make brake-release`:** a gate that answers having lifted nothing gives *brake: no hold to
    release*, or, with the hold still standing, says the gate couldn't lift it and exits 1. Any
    `GateError` but `GateUnavailable` is said, and the hold file kept.
  - **`--key-credential`:** a credential that can't be read is an ALERT line, and the brake runs on
    without a key: it holds, but can't unload, as with an unset `--key-env`.
  - **`hold.release_hold`** logs, itself, a hold it moved aside and couldn't put back (a filesystem
    gone read-only), then raises; the gate's next start restores it (`recover_release`).
  - **Not done:** `events.jsonl` isn't trimmed (the deferred note's option; 2a doesn't need it)~~, and
    the gate doesn't yet word a failed unload's `reason`~~ *(worded the same day, the controller's
    ruling below)*.

- *(Added 2026-10-14, the controller's rulings, at Task 23, on its implementer's concerns:)*
  - **`falling`'s words are accepted:** *… 44.6 GiB available and falling fast toward the 20 GiB
    line.* is true, and clear.
  - **The gate words a failed unload's reason.** The brake records `HTTP <status>` for a refusal
    (`LlamaSwapAnswered.status`, set for an error answer), or the error's own line.
    `gate/notify.py` puts each `unload_failed` in its group, and `brake_fired`'s `not_unloaded`
    says why llama-swap didn't unload that model (Task 7's field table): in the first alert, in a
    follow-up, and in the brake's own alerts while the gate is down, the same words. Its status is
    shown only where pi's list doesn't match it; a reason the words don't know keeps Task 14's
    *hasn't confirmed*.
  - **The slow-fall threshold is accepted:** at 0.2 GiB/s the brake acts just under 22 GiB, never
    above 22, and its test says so. *(Superseded the same day by `MIN_FALL_GIB`, the controller's ruling, at Task 23's review: such a
    fall never trips the watch, and the brake acts at the line.)*
  - **The start records carry the start time** (Task 11's note): `tickets.mark_started` writes
    `start_time`. The brake matches it to the engine's exactly, and reads the load's age by the
    boot's clock, `/proc/uptime` less that start time, at most `STARTED_EXPIRES_S` and
    `LAUNCH_SLACK_S`. That removes the false rejection a stepped wall clock could cause ~~,~~ *(in
    the brake's own check of the engine, narrowed 2026-10-14, the controller's ruling, at Task 23's review: `tickets.started` still
    passes over a record dated ahead of now, or more than 360 s old by the wall clock)*, and an
    engine that copies its own start time into a record has still run longer than any load. A
    record without it is judged by its age, as before, the stricter way.
  - **A model the brake marks `starting` from llama-swap, with no gate record,** is seen using
    None, never a guess (Task 14's Q2 ruling): checked through the gate's own ingest.
  - **The ALERT line** for a curl that fails to start is fine.
  - **`Room._auto_release`** no longer adds *the hold no longer stands as it was* after
    `release_hold` raised: the journal says one true thing (Task 18's note).
  - **`test_the_front_events_stream_its_channel_and_end_when_the_gate_stops`** (`test_gate_app.py`)
    passes over the heartbeat's `ping` lines, which CI once saw before `unloaded`; it is the only
    test that reads that stream's lines in order, and held 20 runs in a row.

- *(Added 2026-10-14, the controller's rulings, at Task 23's review: one Critical, three Important,
  ten Minor, each fixed with its test.)*
  - **C1, an admitted load's end.** The gate marks a load ready, and clears its `started/` record,
    as its fall ends or a moment after, while the 2 s window still holds the fall. The floor of the
    loads last in progress is kept with its monotonic time, and stands for `FALL_WINDOW_S` and a
    poll after they leave. (The slope window isn't restarted instead: the watch would be blind
    after every load.)
  - **I1, no lock before the hold.** The hold is written first, its episode from an unlocked read
    of the events. Each lock on the poll path, the events' append the only one, is tried with
    `LOCK_NB` ~~for what is left of `LOCK_WAIT_S` (0.2 s) that poll, in all~~ *(corrected 2026-10-14,
    the controller's ruling, at Task 23's re-review: a wait that succeeds cost nothing, so it wasn't "in all": a try waits `LOCK_WAIT_S`,
    0.2 s, at most, and once one has found the lock held, the polls after it try without waiting
    until one takes it; and the steps are written at the poll's end, after its hold and unload, so
    neither waits on the lock at all)*; then ~~the step goes unrecorded~~ the journal says so once,
    and the unload still goes out. The hold, `started/` and
    the gate's files are written or read with no lock. *(Corrected the same day, the controller's
    ruling on the fix round's concern 2: no step is lost for the gate.)* A step not written waits
    in memory, in order, behind any before it, and is appended at the next poll that gets the lock,
    its seq from the file then; ~~each poll first tries once, never waiting~~ *(corrected the same
    day, the controller's ruling, at Task 23's re-review: the steps are written at each poll's end, after its hold and unload, so no step
    comes before either)*. At most `PENDING_MAX`
    (64) wait: past it the oldest go, the journal says so once, and how many once the rest are
    written. A `--once` run that ends with steps waiting makes one last try of `LOCK_WAIT_S`, then
    says in the journal which went unrecorded.
  - **I2, `MIN_FALL_GIB = 1.5`**, at `predict_breach`'s interface above. A 0.2 GiB/s fall no
    longer trips the watch: the brake acts at the line.
  - **I3, the journal's line** says how the pause ends in 2a: *brake: new loads paused; the gate
    lifts the pause once memory has stayed above the gate's warn line for 5 minutes, at most once
    an hour, or `make brake-release` lifts it now* (it read *above 28 GiB available* until the
    controller's ruling, at Task 23's re-review, 2026-10-14: no figure, so it is true in the drill
    too); or, when `release_waits_for_dan` holds, *brake: new
    loads paused until `make brake-release`: it fired within an hour of the gate's last automatic
    release* (or *… the gate's saved state was damaged, so it can't tell when its last automatic
    release was*). The gate's saved state is read once ~~at the fire~~ after the poll's unload
    *(corrected 2026-10-14, at Task 23's second re-review: the re-review's Minor 9 moved it there)*,
    for this line and the alert.
  - **M1, M5:** Task 7's field table.
  - **M2, M3:** the dated notes at Task 14's ingest and Task 11's `mark_started`.
  - **M4, the start reading by the boot's clock.** The brake keeps each reading's `CLOCK_BOOTTIME`
    beside its wall time (`run_brake(…, boottime=…)`). For a record with `start_time`, the start
    reading is the one nearest the engine's start on that clock (`start_time` over CLK_TCK);
    `loads_in_progress` takes them as `boot_readings`. A record without it keeps the wall clock's
    nearest `started_at`.
  - **M6, a failed alert in words:** *brake: its own alert didn't go through: ntfy answered with
    an error* (curl's 22), *ntfy didn't answer within 10 s* (28), *it couldn't reach ntfy* (6, 7),
    or *curl exited N*, then *; the gate won't send it either, since the brake's event records it as
    sent by the brake*. No resend.
  - **M7, the release's words.** The fallback stays the brief's, on any `GateUnavailable`. With
    nothing reached, `BRAKE_RELEASED_WITHOUT_GATE`; after a timeout,
    `messages.brake_released_without_answer(5)`, *The gate didn't answer within 5 s, so the hold
    file was removed directly. If the gate is up, it reloads as usual; if not, nothing reloads
    until it answers.*; after an answer broken off, the same with *stopped answering partway*. A
    gate that is up finds the hold gone and reloads what left while it stood (Room's
    `check_brake`).
  - **M8:** the 50 ms tick test stubs fsync.
  - **M9, M10, curl.** Its config sends the text by `data-raw`, so a leading `@` is never a file to
    read. Its arguments begin `-q`, so no `.curlrc` is read: the brake runs as spark, the engines'
    account, which could plant one. It runs with an empty environment. A test runs Ubuntu's curl
    against a stand-in HTTP server on a free port and shows each.

- *(Added 2026-10-14, the controller's rulings, at Task 23's re-review: nine Minors, each fixed
  with its test.)*
  - **The loads are read ~~whenever the window shows a fall of `MIN_FALL_GIB`~~ on every poll the
    watch runs** *(corrected 2026-10-14, the controller's ruling, at Task 23's second re-review: read
    only on a fall, a load too slow to fall `MIN_FALL_GIB` within the window, then a step the gate
    marked ready as it landed, had no floor)*, not only when the projection passes the line, so a
    load's floor is known, and kept, ~~for any fall the watch could need it for~~ from the first poll
    that finds it in progress: a slow 1 GiB/s load, then a 20 GiB step with the gate marking it
    ready on that poll, trips nothing; since the correction, neither does one falling 0.7 or
    0.5 GiB/s before the step, or not falling at all, nor whisper's 3 GiB landing as one step at
    27.5.
  - **`LOCK_WAIT_S`'s words:** a try waits 0.2 s at most; once one has found the lock held, the
    polls after it try without waiting until one takes it.
  - **A poll that fires** writes the hold, then sends the unload, then logs its journal line (the
    gate's saved state read there, after the unload), then writes the steps. No step, and no lock,
    comes before the hold or the unload.
  - **An events file that isn't a regular file** is said as the file's fault, once an episode:
    *the brake's events file … isn't a regular file, so its steps can't be recorded for the gate*.
    Its steps wait, as for a lock (`brakeevents.EventsFileNotRegular`, a ValueError).
  - **A new episode** is one past both the file's last and the steps still waiting.
  - **The journal's line** names no figure: *… once memory has stayed above the gate's warn line
    for 5 minutes …*, true in the drill too, whose copy of the registry raises its own lines.
  - **Plan text** corrected in place: `alert_without_gate`'s argv and `data-raw`, the quote test,
    the release's words, Tasks 40 and 41's pace sentences, and the I1 note above.
  - **The gate's ingest** words a first alert read after its pause lifted (Task 14's note).
  - **Task 26's notifier** takes the same curl hardening (its note).
  - *(Added the same day, the controller's ruling on the fix round's concern 1:)* **a hold never
    written.** A `fired` records whether its hold ~~reached the disk~~ stands *(corrected the same
    day, at the second re-review)* (`hold_written`, Task 13's note),
    and when it didn't, the first alert, the gate's or the brake's own, says the brake couldn't
    write its pause, so new loads weren't paused, never that a pause lifted (Task 7's table).

- *(Added 2026-10-14, the controller's rulings, at Task 23's second re-review: six Minors and
  three out-of-scope points, each fixed with its test.)*
  - **The loads are read on every poll the watch runs** (the bullet above, corrected).
  - **A hold that stands counts as written.** After a failed `write_hold`, the brake reads the hold
    back: when it is this hold (the rename went through, the folder's fsync failed), `hold_written`
    is true and the journal says *the hold stands in …, but its folder's fsync failed (…), so a
    power cycle may lose it. New loads are paused*. When an unload's write, listing the model,
    fails and the episode's hold still stands, the journal says *the hold that stands still pauses
    new loads, but doesn't list every model unloaded*. Only with no hold of the episode standing is
    it *new loads aren't held*.
  - **The events-file line** is said once for each episode whose steps wait on the file, keyed on
    the newest waiting step's, and once the file is put right the journal says *its steps are
    recorded for the gate again*, once.
  - **A hold the brake can never write** no longer makes every poll a new episode with an alert.
    With the write failed and no hold standing, the episode stands in the brake's memory, for
    firing: no new episode and no new first alert (each later unload is a follow-up, as with a
    hold), and Phase 1's grace and unload rules go on as with a hold. The write is tried again at
    most once a second (`HOLD_RETRY_S`), with every model unloaded since; once one succeeds, the
    hold stands as usual and the journal gives its *new loads paused* line. Should memory stay above
    the warn line for the gate's 5 minutes first, in one stretch, the episode ends: *brake: memory
    has stayed above the warn line for 5 minutes, so episode N is over; its hold was never written,
    so no pause ever stood*. A `--once` run makes one last try before it exits, since it won't poll
    again. The `fired` keeps `hold_written` false: when it fired, no pause stood. *(Added the same
    day, the controller's rulings on the fix round's concerns:)* the write that succeeds late is
    then a `hold_written` step for the gate (Task 13's note), and, while the gate is down, the
    brake's own follow-up, *Brake, 03:13: its pause now stands: new loads are paused until the gate
    is back and memory has stayed above 28 GiB available for 5 min.* (Task 7's `pause_stands`), so
    the words catch up with the hold. `--once`'s last try is accepted: the once-a-second bound is
    the running brake's. A brake restarted during such an episode starts a new one, since nothing
    on disk records the old: rare, and it errs toward more alerts (accepted).
  - **A poll's flush waits `LOCK_WAIT_S` in all**, the waits that succeed counted too, so a reader
    that takes the lock back after each step costs a poll 0.2 s, not 0.2 s a step; what is left
    waits for the next poll.
  - **The gate's `_after_reboot` line** for an earlier boot's episode whose `fired` says its hold
    wasn't written: *the brake fired at … before the reboot, couldn't write its hold then, and none
    of its stands now, so nothing is sent*.
  - **Tests:** the overflow test stubs fsync; the order test gains steps queued from an earlier poll,
    which the reviewer's poll-start-flush mutant fails.

- *(Added 2026-10-14, the controller's rulings, at Task 23's third re-review: two Minors and one
  edge of the same shape, each fixed with its test.)*
  - **The gate's first alert after the brake's *pause now stands*.** A first alert still to go
    from the gate is worded as paused when its read holds a `hold_written`, the brake's own
    included (Task 14's note).
  - **A poll whose retry writes the hold** writes it before the poll's unload, as before; the rest,
    the gate's saved state, the journal's line, the step and the brake's own alert, comes after the
    unload, beside the fire's.
  - **No follow-up before any first alert.** With the gate up when the brake fired and down since,
    a follow-up the brake would send itself, an unload's or *its pause now stands*, is the
    episode's first alert instead: the fire's reading, every unload since, and the pause as it
    stands then, sent after the poll's unload. A `first_alert_by_brake` step follows it (Task 13's
    note), so the gate, once back, sends no first alert of its own for the episode (Task 14's
    note); later unloads follow up as usual. A brake restarted during an episode doesn't know
    whether it sent its first alert, and follows up as before.

**Tests** (`spark/tests/test_brake.py`; Phase 1's kept):

- `test_a_loading_engine_goes_first_then_idle_models_of_any_class_then_lru` — Gemma ready (0 in
  flight, used T − 10), the embeddings ready (0, T − 100), the coder starting, whisper ready (2 in
  flight, T − 1), the record fresh → `[coder, embed, gemma, whisper]`.
- `test_a_stale_or_missing_activity_record_falls_back_to_phase_1s_order` — written at T − 4 → the
  coder, then Gemma, the embeddings, whisper (on-demand first, then by size); missing → the same.
- `test_an_admitted_coder_load_never_trips_the_rate_watch` — the coder `starting` in the
  activity record (admitted 41 GiB, 74 available at its start), readings every 250 ms falling
  2.5 GiB/s from 74 to 40 → no hold and no unload.
- `test_an_unexplained_fall_at_the_same_rate_trips_it` — the same readings with nothing starting →
  hold and unload at the first reading under 45 (45 − 25 = 20), well above 28.
- `test_a_load_that_runs_past_its_admission_trips_it` — the coder `starting` from 74, the fall
  going on at 2.5 GiB/s past its floor, 31 (74 − 41 − 2) → hold and unload at the first reading
  under 31.
- *(Added 2026-10-08, at Task 11's review, the controller's ruling:)*
  `test_a_started_record_is_bounded_by_what_the_brake_reads` — a `started/` record claiming 74
  available when the brake's own reading at its start was 60 → the floor from 60; one claiming 90
  GiB for the coder → `admitted_gib` the registry's footprint; one whose `pid` is gone, or isn't the
  coder's engine on its port → no load in progress; the gate's record fresh and a record that passes
  these → still counted. The test below gives the brake its own readings from 74 and a `/proc`
  stand-in with the coder's engine at the record's `pid`.
- `test_with_the_gate_down_the_claimed_ticket_gives_the_load` — the activity record stale and
  `launch/started/coder.json` holding 41 GiB, 74 available and its start → as the first test, no
  hold.
- `test_a_stale_started_record_gives_no_floor` — the activity record stale and a `started/` record
  361 s old, or from another boot, with the same fall → hold and unload under 45, as with nothing
  loading.
- `test_a_load_marked_starting_or_started_counts_once` — the coder in both the fresh record and
  `started/` → one load, 41 GiB.
- `test_two_once_runs_with_a_release_between_are_two_episodes` — `--once` against a raised drill
  registry, the hold released, `--once` again → events in episodes 1 and 2, each with the drill's
  `line_gib`; a second `--once` while the first hold stands → the same episode.
- `test_the_floor_uses_the_admitted_footprint` — the coder admitted at 41 with a `cold_load_gib`
  of 33, 3 GiB of other memory moving during its load, falling 74 to 37 → no hold.
- `test_a_slow_fall_doesnt_trip_the_rate_watch` — 0.2 GiB/s from 40 → nothing early; the brake
  acts at 20 as before.
- `test_noise_doesnt_trip_the_rate_watch` — ±0.5 GiB around 30 for a minute → never.
- `test_the_hold_records_the_boot_the_episode_and_the_loading_model` — fired with the coder
  starting → `hold.json` holds the boot id, episode 1 and `loading: coder`.
- `test_each_step_is_recorded_for_the_gate_with_a_rising_seq` — fired and two unloads → three lines,
  `seq` n, n + 1, n + 2; a new brake on the same file continues at n + 3.
- `test_with_the_gate_down_the_brake_sends_brake_fired_itself_without_waiting` — the record stale:
  firing calls `Popen` once, with the arguments above, and its stdin holds the URL, the header
  file, the priority and Task 7's text, none of which is in its argv; a `Popen` stand-in that never
  finishes doesn't slow the tick; the event says `sent_by_brake: true`.
- `test_with_the_gate_up_the_brake_sends_nothing_itself` — the record fresh → no `Popen`;
  `sent_by_brake: false`.
- `test_finished_alerts_are_reaped` — a finished stand-in is polled and dropped on the next tick.
- `test_a_quote_in_the_text_is_escaped_for_curls_config` — a text holding `"` and `\` → the
  config's ~~`data-binary`~~ `data-raw` line *(corrected 2026-10-14, at Task 23's review, M9)* holds
  them escaped, and reads back as the text.
- `test_once_waits_for_its_alert_before_exiting` — `--once`, the record stale, a `Popen` stand-in
  that finishes after 0.2 s → the run returns after it, not before.
- `test_the_brake_reads_its_key_from_its_credential` — `--key-credential llamaswap-key` with a
  stand-in `CREDENTIALS_DIRECTORY`: the client's key is the file's; the start check's record names
  `credential llamaswap-key` and not the value.
- `test_release_goes_through_the_gate_and_falls_back_when_it_doesnt_answer` — the gate answers → its
  words, the hold left to the gate; `GateUnavailable` → the hold file removed and the fallback's
  words; `GateForbidden` → its words, exit 1, the file kept.
- `test_the_brake_never_waits_on_the_gate_a_socket_or_ntfy` — a hanging `Popen` and a missing
  record: each tick takes under 50 ms of its own.
- *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5:)* `test_without_ntfy_set_up_the_brake_sends_nothing_and_says_so` — the
  record stale and, in turn, no `NTFY_URL`, no `NTFY_TOPIC_BRAKE`, and the credential holding Task
  25's placeholder: firing calls no `Popen`, writes one journal line for the episode (a second
  unload in it, none more), records `sent_by_brake: false`, and a `--once` run exits 0.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail for the new behaviour; Phase 1's still
  pass.
- [ ] **Step 2:** the brake; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/brake.py spark/tests/test_brake.py
git commit -m "feat(spark): 🤖 the brake unloads idle models first, watches the rate of fall, and alerts by itself while the gate is down" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 24 [Spark]: render — llama-swap's config and unit

**Files:**

- Create: `spark/src/spark/schema.py`, `stack/llama-swap/config-schema.v257.json`,
  `spark/tests/test_schema.py`
- Modify: `spark/src/spark/render.py`, `stack/templates/local-ai-llama-swap.service`,
  `stack/models.yaml` (whisper's `--tmp-dir /var/lib/local-ai/whisper-tmp`; Gemma's
  `--slot-prompt-similarity` only if Step 3 adopts it), `spark/src/spark/apply.py`
  (`validation_env`), `spark/tests/test_apply.py` (its two tests of `KEY_ENVS` move to
  `INTERNAL_KEY_ENVS`), `spark/tests/test_render.py`, `spark/tests/test_stack_registry.py`,
  `website/design/plan.md` (Step 3's ruling, and a Revisions line)
- *(Added 2026-10-14, at the task:)* Modify: `spark/src/spark/gate/core.py` and
  `spark/src/spark/brake.py` (their `engine_ports` read `render.ENGINE_START_PORT`, Task 18's
  note), `spark/tests/test_brake.py` (the one constant, and the brake's imports), and this file
  (Task 45's check of the ruling)

**Interfaces:**

- `render.LLAMASWAP_LISTEN = "127.0.0.1:900"`, `ENGINE_START_PORT = 800` (Task 12 made
  `HEALTH_CHECK_TIMEOUT_S`, 180), `INTERNAL_KEY_ENVS = ("LLAMASWAP_KEY_FRONT", "LLAMASWAP_KEY_GATE",
  "LLAMASWAP_KEY_BRAKE")`; `KEY_ENVS` retires, and `apply.validation_env` uses the new names.
  Render refuses a registry whose engines' ports (800 upward, one per model) would reach 900.
  *(Added 2026-10-08, at Task 18:)* the gate's bypass check and holders find each engine on its
  port by v257's rule, from the start port one each in the models' sorted names
  (`gate.core.engine_ports`). Until this task adds `ENGINE_START_PORT`, the core has its own 800. This
  task makes the core read render's, so the two can't drift; its Files then gain
  `spark/src/spark/gate/core.py`.
- `engine_cmd` passes `--alias <the model's name>` to every llama.cpp engine; `SPELLINGS` gains
  `("-a", "--alias")`, so `args` may not set it.
- The config: `healthCheckTimeout: 180`, `startPort: 800`, `apiKeys` the three
  `${env.LLAMASWAP_KEY_…}` references; the rest as Phase 1's.
- The unit: `ExecStart=…/llama-swap -config /opt/local-ai/etc/llama-swap.yaml -listen
  127.0.0.1:900`; `EnvironmentFile=/etc/local-ai/secrets/internal-keys.env`;
  `Environment=SPARK_LAUNCH=/var/lib/local-ai/launch`; `Restart=always`, `RestartSec=5`;
  `AmbientCapabilities=CAP_NET_BIND_SERVICE`, `CapabilityBoundingSet=CAP_NET_BIND_SERVICE`;
  `NoNewPrivileges=yes`, `ProtectSystem=strict`, `ReadWritePaths=/var/lib/local-ai/whisper-tmp
  /var/lib/local-ai/cache /var/lib/local-ai/cuda-cache /var/lib/local-ai/launch`,
  `ProtectHome=yes`, `PrivateTmp=yes`, `InaccessiblePaths=/etc/local-ai/secrets` *(2026-11-09, Task
  44k: `InaccessiblePaths=/etc/local-ai/secrets -/var/lib/local-ai/usage
  -/var/lib/local-ai/gate-ledger` since the usage meter's Task 44f, which Task 44l deploys)*,
  `RestrictSUIDSGID=yes`, `ProtectKernelTunables=yes`, `ProtectControlGroups=yes`; no
  `PrivateDevices=` or `MemoryDenyWriteExecute=`; `OnFailure=local-ai-notify@%n.service`;
  `After=nvidia-cdi-refresh.service nvidia-persistenced.service`, since on this box DGX OS's
  `nvidia-cdi-refresh.service` loads `nvidia-uvm`, and under `NoNewPrivileges=` an engine can't
  load it itself (bootstrap's `/etc/modules-load.d/` stays Task 39's fallback).
- `schema.check(config: dict, schema: dict) -> list[str]` — every keyword v257's file uses:
  `type`, `properties`, `additionalProperties`, `required`, `enum`, `items`, `minimum`, local
  `$ref`, `allOf`, `if`/`then`, `not`, `oneOf`, `propertyNames`, `pattern`, `minLength`,
  `maxLength`, `minItems`, `minProperties`, `uniqueItems`, `dependencies` (both its array and its
  schema form), and `format`, read as a note, not checked; the annotations `$schema`, `$id`,
  `title`, `description`, `default` and `definitions` are skipped; any other keyword fails closed,
  naming it. One line per problem with its path; render refuses a config with any. The vendored
  file is `https://raw.githubusercontent.com/mostlygeek/llama-swap/v257/config-schema.json`, whose
  SHA-256 read `d75ebf1e18806194ce674ebd59cb70b6f8bf93cb6ec65c2392e0e17fc9d0b076` on 2026-10-07:
  Step 1 compares it, and records it in `test_schema.py`. *(Added 2026-10-14, at the task; accepted
  at its review, the controller's ruling:)* two readings go past JSON Schema's letter, each
  stricter, never looser. An object whose schema lists its `properties` and says nothing of
  `additionalProperties` is read as closed, departing on purpose from JSON Schema's default, which
  leaves it open: so a key v257 accepts but its schema doesn't list is refused at render time. v257
  decodes its config with yaml.v3, which drops a key it doesn't know (`internal/config/load.go`),
  and its schema leaves the top level, a model and a group open, so the `swapp` of
  `test_a_mistyped_group_key_fails_the_schema_check` would pass both, and leave the group at v257's
  default, `swap: true`. And `$ref` is checked beside its sibling keywords, not instead of them (the
  file gives it none). Neither holds under `not`, `if` or `oneOf`, where a stricter subschema could
  let more through.
- `--slot-prompt-similarity`: read b11146's code for what it does to a slot's choice, weigh it for
  Gemma's two slots (Phase 1's council: at 0.10 a short new prompt can take a long chat's slot and
  its cache), and put it to the controller, who rules and tells Dan (*Values the box decides*);
  only then does `ALLOWED` gain `("-sps", "--slot-prompt-similarity")` and Gemma's `args` the
  value, with a comment saying why. *(Ruled 2026-10-14, the controller: 0.5; plan.md's dated note,
  in the Phase 2a line, says why, and Task 45 checks it.)*

**Tests** (`spark/tests/test_render.py`, `test_schema.py`, `test_stack_registry.py`):

- `test_llama_swap_listens_on_900_and_the_engines_start_at_800` — the unit's `ExecStart` ends
  `-listen 127.0.0.1:900`; the config's `startPort` is 800.
- `test_render_refuses_engine_ports_that_would_reach_900` — 101 stand-in models → a `RenderError`
  naming 900; 100 → renders.
- `test_llama_swap_takes_only_the_three_internal_keys` — `apiKeys` is exactly the three references.
- `test_every_llama_cpp_engine_answers_as_its_registry_name` — each llama.cpp `cmd` holds `--alias
  <name>`; whisper's holds no `--alias`.
- `test_alias_is_render_owned_in_every_spelling` — `args: [-a, x]` or `[--alias, x]` → refused.
- `test_llama_swap_binds_below_1024_with_only_cap_net_bind_service` — `AmbientCapabilities` and
  `CapabilityBoundingSet` are each exactly `CAP_NET_BIND_SERVICE`.
- `test_llama_swap_is_sandboxed_without_private_devices_or_mdwe` — the eight settings above
  present; `PrivateDevices` and `MemoryDenyWriteExecute` absent.
- `test_llama_swap_restarts_always_and_alerts_on_failure` — `Restart=always`, `RestartSec=5`,
  `OnFailure=local-ai-notify@%n.service`.
- `test_llama_swap_starts_after_what_loads_nvidia_uvm` — `After=` names
  `nvidia-cdi-refresh.service` and `nvidia-persistenced.service`.
- `test_only_the_tickets_folder_whispers_tmp_and_the_caches_are_writable_to_llama_swap` —
  `ReadWritePaths` is exactly those four. *(Added 2026-10-08, at Task 11's review, the controller's
  ruling: the fourth is launch's whole folder, `/var/lib/local-ai/launch`, never only
  `launch/tickets`: launch, inside the sandbox, renames in `tickets/` and writes `started/` and
  `refusals/`; a narrower path would refuse every start as `start_unrecorded` or leave refusals
  unrecorded. The test asserts the folder, not a subfolder.)*
- `test_llama_swap_reads_only_internal_keys_env` — its one `EnvironmentFile` is
  `internal-keys.env`.
- `test_whisper_writes_its_temporary_files_outside_the_hf_cache` (stack registry) — its `--tmp-dir`
  is `/var/lib/local-ai/whisper-tmp`.
- `test_the_rendered_config_passes_v257s_schema` — `schema.check` of the real registry's config →
  `[]`.
- `test_a_mistyped_group_key_fails_the_schema_check` — a group with `swapp: false` → a problem
  naming `swapp`.
- `test_a_wrong_enum_fails_the_schema_check` — `logToStdout: everything` → a problem naming it.
- `test_an_unknown_keyword_fails_closed` — a schema holding `dependentSchemas` → a problem naming
  it, whatever the config; one holding only the listed keywords and annotations → none.
- `test_dependencies_are_checked_in_both_forms` — `cors` with a `dependencies` array whose named
  property is missing → a problem; a schema form not met → a problem.
- `test_the_vendored_schema_is_v257s` — the file's SHA-256 is the recorded one.

**Steps:**

- [ ] **Step 1:** vendor the schema: **on the Spark**, fetch it from the tag above into
  `stack/llama-swap/`, check its SHA-256 against the one above (anything else: stop, and tell the
  controller), and record it in the test.
- [ ] **Step 2:** the failing tests; run them: they fail (port 9100, `KEY_ENVS`, no schema check).
- [ ] **Step 3:** weigh `--slot-prompt-similarity`, as above; the controller rules, and tells Dan;
  record the ruling in plan.md (the Phase 2a line's item, with a Revisions line).
- [ ] **Step 4:** render, the unit, the registry's tmp-dir; the tests pass; `make test lint`.
- [ ] **Step 5: Commit.** **On the Spark:**

```bash
git add spark/src/spark/schema.py stack/llama-swap/config-schema.v257.json spark/tests/test_schema.py \
  spark/src/spark/render.py spark/src/spark/apply.py spark/tests/test_apply.py stack/templates/local-ai-llama-swap.service \
  stack/models.yaml spark/tests/test_render.py spark/tests/test_stack_registry.py website/design/plan.md
git commit -m "feat(spark): 🤖 llama-swap on 127.0.0.1:900, its engines from 800, internal keys only, sandboxed" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 25 [Spark]: render — the new units, the brake's drill among them; the polkit rule's seven

**Files:**

- Create: `stack/templates/local-ai-front.socket`, `local-ai-front.service`,
  `local-ai-gate-status.socket`, `local-ai-gate-control.socket`, `local-ai-gate.service`,
  `local-ai-notify@.service`, `local-ai-brake-drill.service`; `spark/tests/test_units.py`
- Modify: `spark/src/spark/render.py` (`UNITS`, `POLKIT_UNITS`, the notifier's priorities),
  `stack/templates/local-ai-brake.service`, `stack/templates/local-ai-pull.service`,
  `stack/host/50-local-ai.rules`, `stack/host/bootstrap.sh` (`ROOT_UNITS`, `ENABLED_UNITS`,
  `install_units`), `spark/tests/test_polkit.py`, `spark/tests/test_bootstrap.py`,
  `spark/tests/test_render.py`

**Interfaces:**

- `render.UNITS` — `local-ai-llama-swap.service`, `local-ai-brake.service`,
  `local-ai-compose.service`, `local-ai-pull.service`, `local-ai-front.socket`,
  `local-ai-front.service`, `local-ai-gate-status.socket`, `local-ai-gate-control.socket`,
  `local-ai-gate.service`, `local-ai-notify@.service`, `local-ai-brake-drill.service`.
  `render.POLKIT_UNITS` — the seven services: llama-swap, the brake, compose, the pull, the front,
  the gate, and the brake's drill.
- `local-ai-front.socket` — `ListenStream=127.0.0.1:9100`, `FileDescriptorName=front`,
  `NoDelay=yes`, `TriggerLimitIntervalSec=0`, `Service=local-ai-front.service`;
  `WantedBy=sockets.target`. *(Added 2026-10-14, at Task 25: `IPAddressDeny=any` and
  `IPAddressAllow=localhost` here too. systemd applies a service's list only to the sockets the
  service makes itself, never to one passed to it, and advises the same list on both
  (`systemd.resource-control(5)`). The socket listens on 127.0.0.1 only, so this is defense in
  depth.)*
- `local-ai-front.service` — `Type=notify`, `WatchdogSec=30`, `User=spark-front`,
  `Group=spark-front`, `SupplementaryGroups=spark-users`, `ExecStart=/opt/local-ai/app/.venv/bin/spark
  front`, `Environment=SPARK_REGISTRY=/opt/local-ai/etc/models.yaml`,
  `Environment=SPARK_LLAMASWAP_URL=http://127.0.0.1:900`,
  `LoadCredential=client-keys:/etc/local-ai/secrets/client-keys.sha256`,
  `LoadCredential=llamaswap-key:/etc/local-ai/secrets/front.key`,
  `LoadCredential=keys:/etc/local-ai/keys.yaml` (the private key list, Task 4), `Restart=always`,
  `RestartSec=2`,
  `StartLimitIntervalSec=0`, `OOMScoreAdjust=-900`, `MemoryMax=512M`, `TimeoutStopSec=30`,
  `Wants=` and `After=local-ai-llama-swap.service`, `After=local-ai-gate-status.socket`,
  `Requires=local-ai-front.socket`, `OnFailure=local-ai-notify@%n.service`; sandbox:
  `NoNewPrivileges=yes`, `ProtectSystem=strict` *(with `ReadWritePaths=-/var/lib/local-ai/usage`
  and `UMask=0027` since the usage meter's Task 44f, which Task 44l deploys: 2026-11-09, Task 44k)*,
  `ProtectHome=yes`, `PrivateTmp=yes`,
  `PrivateDevices=yes`, `ProtectProc=invisible`, `CapabilityBoundingSet=`,
  `RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX`, `IPAddressDeny=any`,
  `IPAddressAllow=localhost`; `WantedBy=multi-user.target`.
- `local-ai-gate-status.socket` — `ListenStream=/run/local-ai/gate-status.sock`, `SocketUser=spark`,
  `SocketGroup=spark-users`, `SocketMode=0660`, `FileDescriptorName=status`,
  `TriggerLimitIntervalSec=0`, `Service=local-ai-gate.service`; `local-ai-gate-control.socket` the
  same with `…/gate-control.sock`, `SocketGroup=spark-admin`, `FileDescriptorName=control`; each
  `WantedBy=sockets.target`. *(Changed 2026-10-14, at Task 25's review, the controller's ruling:
  the control socket's `SocketUser=` is `root`, not `spark`, as this said. With `spark` as its
  owner, anything running as `spark`, llama-swap and every engine included, could connect, and
  only the gate's uid check turned it away. With `root`, only `spark-admin`'s members connect, and
  on this box that is Dan alone. The gate needs no access to the path, since systemd passes it the
  socket, and its uid check stays as the second line. Nothing running as `spark` calls the
  control socket: its callers are Dan's `spark` commands and `make brake-release`, which runs as
  Dan. The status socket stays `spark`'s.)*
- `local-ai-gate.service` — `Type=notify`, `WatchdogSec=30`, `User=spark`, `Group=spark`,
  `ExecStart=… spark gate`, `Sockets=` both, `LoadCredential=llamaswap-key:…/gate.key`,
  `LoadCredential=ntfy-token:…/ntfy-gate.header` (with `SetCredential=ntfy-token:not-set-up`
  beside it, 2026-10-14, below), `LoadCredential=keys:/etc/local-ai/keys.yaml`,
  ~~`EnvironmentFile=/etc/local-ai/values.env`~~ `EnvironmentFile=-/etc/local-ai/values.env`
  (2026-10-14, below), `Environment=` `SPARK_REGISTRY`, `SPARK_STATE`,
  `SPARK_GATE_STATE`, `SPARK_LAUNCH`, `SPARK_LLAMASWAP_URL=http://127.0.0.1:900`, `HF_HOME`,
  `Restart=always`, `RestartSec=2`, `StartLimitIntervalSec=0`, `OOMScoreAdjust=-900`,
  `TimeoutStopSec=` ~~30~~ 45 (see the shutdown test below), `After=` llama-swap,
  `OnFailure=local-ai-notify@%n.service`; sandbox:
  `NoNewPrivileges=yes`, `ProtectSystem=strict`, `ReadWritePaths=/var/lib/local-ai/gate
  /var/lib/local-ai/launch /var/lib/local-ai/brake` *(and `-/var/lib/local-ai/gate-ledger` since the
  usage meter's Task 44f, which Task 44l deploys: 2026-11-09, Task 44k)*, `ProtectHome=yes`,
  `PrivateTmp=yes`; no
  `PrivateDevices=`, `ProtectProc=` or `ProcSubset=`; `WantedBy=multi-user.target`.
- `local-ai-notify@.service` — `Type=oneshot`, `DynamicUser=yes`, `StateDirectory=local-ai-notify`,
  `LoadCredential=ntfy-token:…/ntfy-notify.header` with `SetCredential=ntfy-token:not-set-up`,
  ~~`EnvironmentFile=/etc/local-ai/values.env`~~ `EnvironmentFile=-/etc/local-ai/values.env`
  (both 2026-10-14, below),
  `Environment=NOTIFY_FRONT=<p> NOTIFY_GATE=<p> NOTIFY_BRAKE=<p> NOTIFY_LLAMA_SWAP=<p>` (the
  registry's priorities for `front_down`, `gate_down`, `brake_down`, `llama_swap_down`; so a change
  to one of these four needs `make install-units` after `make apply`, which the generated
  notifications page says beside them), `ExecStart=/usr/local/libexec/local-ai-notify %i` (Task
  26's script, which bootstrap installs, Task 27); `NoNewPrivileges=yes`,
  `ProtectSystem=strict`, `ProtectHome=yes`, `PrivateTmp=yes`, `PrivateDevices=yes`; no
  `[Install]`. *(Added 2026-10-14, at Task 25's review, the controller's ruling, a value the box
  decides: `TimeoutStartSec=30`. A oneshot has no start timeout by default (`systemd.service(5)`),
  and while a run hangs, every later `OnFailure=` start for its unit joins that run and sends
  nothing. 30 s is above curl's `--max-time 10`.)*
- The brake's unit — `LoadCredential=llamaswap-key:…/brake.key`,
  `LoadCredential=ntfy-token:…/ntfy-brake.header` with `SetCredential=ntfy-token:not-set-up`,
  ~~`EnvironmentFile=/etc/local-ai/values.env`~~ `EnvironmentFile=-/etc/local-ai/values.env`
  (both 2026-10-14, below), `ExecStart=… spark brake --key-credential llamaswap-key`,
  `Environment=SPARK_GATE_STATE=/var/lib/local-ai/gate`,
  `Environment=SPARK_LLAMASWAP_URL=http://127.0.0.1:900`, `StartLimitIntervalSec=0`,
  `OnFailure=local-ai-notify@%n.service`; no `llama-swap.env`.
- `local-ai-brake-drill.service` — the S05 drill (Task 48), as Phase 1's drill ran `spark brake
  --once` against a copy of the registry: rendered from the same source as the brake's unit, so
  its `User=`, `Group=`, credentials, values file, environment and sandbox can't drift from the
  brake's, but `Type=oneshot`, `ExecStart=… spark brake --once --key-credential llamaswap-key`,
  `Environment=SPARK_REGISTRY=/opt/local-ai/etc/brake-drill.yaml` and
  `ConditionPathExists=/opt/local-ai/etc/brake-drill.yaml`; no `Restart=`, `OnFailure=` or
  `[Install]`. `/opt/local-ai/etc` is `root:spark-admin 2775` (Phase 0), so Dan writes the copy,
  `spark` reads it, and `agent` can't write it. *(Added 2026-10-14, at Task 25: the brake's
  template marks a line, `render.BRAKE_SHARED`. render copies every line of the brake's
  `[Service]` after that line, to the section's end, into the drill's unit. The brake's
  `OOMScoreAdjust=-900` is among them. The brake has no sandbox in 2a, so neither has the drill.)*
  *(Added 2026-10-14, at Task 25's review, the controller's ruling, a value the box decides: the
  drill's own `TimeoutStartSec=60`, since a oneshot has none by default. Its `--once` run waits up
  to 15 s for its alert's curl (`brake.ALERT_WAIT_S`), on top of its bounded llama-swap calls and
  lock tries.)*
- The pull's unit — `User=spark-pull`, `Group=spark-pull`, `UMask=0027`,
  `XDG_CACHE_HOME=/var/lib/local-ai/pull-cache`, `CUDA_CACHE_PATH` gone.
- `bootstrap.sh`: `ROOT_UNITS` is `render.UNITS`; `ENABLED_UNITS` every unit with an `[Install]`;
  `install_units` leaves template names (`…@.service`) out of its `systemctl show
  --property=NeedDaemonReload` call, since systemd 255 refuses one and says nothing for the units
  after it; its polkit `say` line names the seven services. *(Added 2026-10-14, at Task 25: so a
  run cut off before its reload, having installed only the notifier template's new copy, leaves
  systemd on the old copy until the next run that installs anything.)*
- *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5.)* **The gate's, the failure notifier's and the brake's units start without
  ntfy's files**, and so does the drill's, which copies the brake's lines, since Task 2 now runs in
  Phase 5 and none of those files exists until then:
  - **The values file** is `EnvironmentFile=-/etc/local-ai/values.env` on each: the leading `-`
    lets a missing file pass.
  - **Each ntfy header** keeps its `LoadCredential=ntfy-token:…/ntfy-<publisher>.header`, with
    `SetCredential=ntfy-token:not-set-up` beside it. In systemd 255, `SetCredential=` is
    `LoadCredential=`'s default: with the file missing, the unit starts with the placeholder, and
    with the file there, the file wins (`systemd.exec(5)`, *SetCredential=*: "not being able to
    retrieve the credential from the path specified in LoadCredential= … is not considered
    fatal"). The placeholder isn't a header line, so the gate reads it as malformed and runs
    without ntfy (Task 19), and the brake and the notifier send nothing (Tasks 23 and 26). It
    holds nothing secret, as a `SetCredential=` value must not, since other processes can read it
    over systemd's IPC. It is never empty: systemd 255 starts no unit with an empty one.
  - **Only ntfy's credential gets a default.** A key, the key list and the digests stay required,
    so a unit without one still doesn't start.
  - **Checked on the box, 2026-10-14,** with transient user units (`systemd-run --user`, stand-in
    files, no secret): `LoadCredential=` of a missing file alone fails, result 243
    (`CREDENTIALS`); with `SetCredential=testcred:not-set-up` beside it, the unit starts with the
    placeholder's 10 bytes, and with a stand-in file there, the file's 16; an empty
    `SetCredential=` value fails; `EnvironmentFile=-` of a missing file starts, and without the `-`
    fails. `ImportCredential=` of a name in no credential
    store starts too, but systemd 255 has no form that renames what it imports, so each
    publisher's token would need its own name under `/etc/credstore/`, apart from the other secret
    files, and the code would read three names. Not taken.
  - **What Task 25's implementer verifies on the box,** with the rendered units, before the
    commit: the test below, which runs each unit's lines as a transient user unit, with neither
    file there (it starts, and `ntfy-token` holds the placeholder) and with stand-in files there
    (the file's bytes); and `systemd-analyze verify` on each, as before. The system units with the
    real paths are checked at the cutover (Task 38), on a box with no ntfy files.

**Tests** (`spark/tests/test_units.py` on the rendered units, unless named):

- `test_9100_is_held_by_a_socket_unit_that_never_gives_up` — the front's socket as above.
- `test_the_front_gate_and_brake_never_give_up_restarting` — each: `Restart=always`, `RestartSec=2`,
  `StartLimitIntervalSec=0`.
- ~~`test_the_gates_sockets_are_0660_spark_with_their_groups`~~ — both sockets as above. *(Renamed
  2026-10-14, at Task 25's review: `test_the_gates_sockets_are_0660_with_their_owners_and_groups`,
  since the control socket is now `root`'s.)*
- `test_the_front_only_wants_llama_swap_never_requires_it` — `Wants=` and `After=` name it; no
  `Requires=`, `BindsTo=` or `PartOf=` does.
- `test_the_front_and_the_gate_are_notify_units_with_watchdogs` — `Type=notify`, `WatchdogSec=30`.
- `test_the_front_reaches_only_localhost_and_spools_under_private_tmp` — `IPAddressDeny=any`,
  `IPAddressAllow=localhost`, `PrivateTmp=yes`, `MemoryMax=512M`.
- `test_the_front_runs_as_spark_front_in_spark_users` — `User=spark-front`,
  `SupplementaryGroups=spark-users`.
- `test_keys_and_tokens_arrive_by_loadcredential_never_the_environment` — each credential as above,
  the key list's among them; no `EnvironmentFile=` of the front, the gate, the brake or the notifier
  is under
  `/etc/local-ai/secrets`.
- `test_only_llama_swap_reads_internal_keys_env` — across every rendered unit.
- `test_the_gate_keeps_dev_nvidia_and_other_processes_visible` — no `PrivateDevices=yes`,
  `ProtectProc=` or `ProcSubset=` in the gate's unit.
- `test_onfailure_is_on_the_four_services` — the front, the gate, the brake and llama-swap; not
  compose, the pull or the drill.
- `test_the_drill_unit_is_the_brakes_but_once_on_the_drill_copy` — the drill's `User=`, `Group=`,
  `LoadCredential=`, `EnvironmentFile=` and sandbox lines equal the brake's; `Type=oneshot`; its
  `ExecStart=` ends `brake --once --key-credential llamaswap-key`; `SPARK_REGISTRY` and
  `ConditionPathExists=` name `/opt/local-ai/etc/brake-drill.yaml`; no `Restart=`, `OnFailure=` or
  `[Install]`.
- `test_graceful_shutdown_fits_inside_timeout_stop_sec` — `TimeoutStopSec=30` on the front and the
  gate, above `gateproto.GRACEFUL_S`, 20, which both mains pass.
  *(Added 2026-10-08, after Task 19's review, the controller's ruling: the gate's stop can take
  about 27 s at worst, its 20 s grace plus up to 2 s for work still running past a 503 plus the
  notifier's 5 s bound, so the gate's unit gets `TimeoutStopSec=45`, not 30, and the test asserts
  it exceeds `GRACEFUL_S` + 2 + `NTFY_TIMEOUT_S` with margin; the front stays at 30.)*
- `test_the_new_services_score_minus_900` — `OOMScoreAdjust=-900` on the front and the gate.
- `test_the_notifier_runs_ubuntus_curl_as_a_dynamic_user` — its unit as above.
- `test_the_notifier_carries_the_registrys_priorities` — `front_down: off` in the registry →
  `NOTIFY_FRONT=off`; the others `high`.
- `test_the_pull_runs_as_spark_pull_with_umask_0027` — as above.
- `test_the_brake_reads_its_key_by_credential` — as above.
- `test_every_rendered_unit_passes_systemd_analyze_verify` — skipped where `systemd-analyze` is
  missing: `systemd-analyze verify` on each, with its output holding no complaint but a missing
  binary or user this machine lacks.
- *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5:)* `test_ntfys_files_are_optional_to_every_unit_that_reads_them` — the
  gate's, the notifier's, the brake's and the drill's units each hold
  `EnvironmentFile=-/etc/local-ai/values.env`, never the line without its `-`, and beside each
  `LoadCredential=ntfy-token:` a `SetCredential=ntfy-token:not-set-up`; no `SetCredential=` value
  is empty, and none names another credential.
- *(The same:)* `test_each_unit_renders_a_form_that_starts_without_ntfys_files` — skipped where
  `systemd-run --user` can't reach a user manager (the Mac, CI): for each of those four units, a
  transient user unit with its `EnvironmentFile=` and credential lines, every path moved under
  `tmp_path`, runs a stand-in that reports only whether `ntfy-token` exists and its size. With
  neither file there it starts, exits 0 and reports the placeholder's 10 bytes; with stand-in
  files there it reports the stand-in header's size. Seen to fail once with the `-` and the
  `SetCredential=` line taken out.

`spark/tests/test_polkit.py`, `test_bootstrap.py`:

- `test_spark_admin_starts_stops_and_restarts_the_seven_services` — yes for each of the seven, the
  drill's included, each verb.
- `test_the_sockets_and_the_notifier_are_not_on_the_rule` — `start` on each socket and on
  `local-ai-notify@local-ai-gate.service` → not handled.
- `test_the_rule_names_exactly_the_services_render_writes` — the rule's list is
  `render.POLKIT_UNITS`.
- `test_install_units_installs_and_enables_the_sockets` — `ROOT_UNITS` is `render.UNITS`;
  `ENABLED_UNITS` holds the three sockets, the front and the gate, and not the notifier, the pull
  or the drill.
- `test_install_units_never_asks_systemctl_show_about_a_template` — the dry run's `systemctl show`
  line names no `@.service`, and the drill's unit is in it.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (the templates missing).
- [ ] **Step 2:** the templates, render, the rule, bootstrap's lists; the tests pass; `make test
  lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add stack/templates/local-ai-front.socket stack/templates/local-ai-front.service \
  stack/templates/local-ai-gate-status.socket stack/templates/local-ai-gate-control.socket \
  stack/templates/local-ai-gate.service stack/templates/local-ai-notify@.service \
  stack/templates/local-ai-brake-drill.service \
  stack/templates/local-ai-brake.service stack/templates/local-ai-pull.service stack/host/50-local-ai.rules \
  stack/host/bootstrap.sh spark/src/spark/render.py spark/tests/test_units.py \
  spark/tests/test_polkit.py spark/tests/test_bootstrap.py spark/tests/test_render.py
git commit -m "feat(stack): 🤖 units for the front, the gate, the failure notifier and the brake's drill; the polkit rule's seven" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 26 [Spark]: the failure notifier's script

**Files:**

- Create: `stack/host/local-ai-notify`, `spark/tests/test_notifier_script.py`
- Modify: `Makefile` (`lint` shellchecks the new script)

**Interfaces:**

- `stack/host/local-ai-notify` (POSIX `sh`): its argument the failed unit; the type and the words
  from it (Task 7's `*_down` sentences, word for word); the result in words from
  `$MONITOR_SERVICE_RESULT` (`exit-code`, `signal`, `core-dump` → *it crashed*; `watchdog` → *it
  stopped answering*; `oom-kill` → *it ran out of memory*; `timeout` → *it timed out*; anything
  else → *it failed*); the time, `date +%H:%M`; nothing sent for a priority of `off`; at most one
  alert per unit per `NOTIFIER_EVERY_S` (300), kept as a stamp file in `$STATE_DIRECTORY`; then
  `"${CURL:-/usr/bin/curl}" --fail --silent` ~~`--show-error`~~ `--max-time 10 --config -`, its config on
  stdin: the `url` (`$NTFY_URL/$NTFY_TOPIC_NOTIFY`), `header = "@$CREDENTIALS_DIRECTORY/ntfy-token"`,
  `header = "Priority: <p>"` and `data-binary`, each value in curl's config quoting with `"` and
  `\` escaped, so neither the address, the topic nor the text is on a command line; never a
  journal line. (`CURL` is for the tests; the unit never sets it.) *(Added 2026-10-14, the controller's ruling, at Task 23's re-review:
  the brake's curl hardening, Task 23's review M9 and M10, holds here too: `-q` as curl's first
  argument, so no `.curlrc` is read; `data-raw` in place of `data-binary`, so a leading `@` is
  never a file to read; and a minimal environment for curl, with nothing of the unit's.)*
  *(Added 2026-10-14, at Task 26, as built:)*
  - **No `--show-error`, and curl's output and errors go nowhere** (`>/dev/null 2>&1`), as the
    brake's do. curl's error names ntfy's host (*Could not resolve host: …*, *Failed to connect to
    … port …*, seen with Ubuntu's curl 8.5.0), and the gate's and the brake's logs never hold it.
    The script says curl's exit code in words instead, as `brake.CURL_FAILURES` does. It exits 1,
    so the notifier's unit shows as failed.
  - **Only a sent alert writes the stamp**, so a failed send holds nothing back.
  - *(Added the same day, at Task 26's review.)* **The stamp fails open.** These three cases are
    the only exceptions to at most one alert per unit per 300 s:
    - a stamp that is damaged, or later than the clock (a clock since put back), holds nothing back;
    - with no state folder, every failure sends, and its line says so;
    - when the stamp can't be written, the alert still goes, and the next isn't held back.
  - *(Added the same day, at Task 26's review.)* **`globoff` is the config's first line**, so curl
    takes the URL as it is. Without it, a `{a,b}` or `[1-2]` in `NTFY_URL` or the topic fans one
    alert out into several POSTs. The brake's `curl_config` takes the same line, since `NTFY_URL`
    reaches it through `_url_ok`, which passes one.
  - **Each outcome has its journal line:** a sent alert, one held back and a failed send, as well
    as ntfy not set up. A priority of `off` writes none.
  - **A unit that isn't one of the four** exits 2, with no alert and a line that says so.
  - **A priority that isn't** `high`, `default`, `low` or `off` sends at `high`, with a line of
    its own naming its variable.
  - **The credential counts as set up** only when it is one `Name: value` header line, as the
    brake's check takes it (`credentials.read_header_credential`, with header names narrowed to
    letters, digits and `-`). Each value goes in curl's config quoting as the brake's
    `_curl_quoted` does it: a line break, tab, carriage return or vertical tab as curl's own
    escape too.
- *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5.)* **Without ntfy set up, it does nothing, successfully.** With `NTFY_URL` or
  `NTFY_TOPIC_NOTIFY` unset, or the `ntfy-token` credential Task 25's placeholder (`not-set-up`) or
  missing, it runs no `curl`, writes one line to stderr, which the journal keeps, and exits 0:
  *ntfy isn't set up (Task 2, Phase 5), so no alert was sent: <unit> failed at HH:MM (<result in
  words>).* The line names what is missing by its variable's or credential's name, never a value.
  It writes no stamp, so the first alert after Task 2 isn't held back. The alert's own text still
  never carries a journal line.

**Tests** (`spark/tests/test_notifier_script.py`; the script run with a stand-in `curl` that records
its arguments and data, a stand-in `date`, and temporary credential and state folders):

- `test_the_notifier_sends_unit_result_and_time_only` — `local-ai-gate.service`, `exit-code`, 09:14
  → one `curl`, its arguments as above, `Priority: high`, its data Task 7's `gate_down` text.
- `test_each_result_reads_in_words` — the five results, and an unknown one, give their words.
- `test_the_notifier_sends_at_most_one_alert_per_unit_per_5_minutes` — the gate twice 10 s apart →
  one `curl`; the front then → one; the gate at + 301 s → another.
- `test_a_quote_in_a_value_is_escaped_for_curls_config` — `NTFY_TOPIC_NOTIFY` holding `"` and `\`
  → the config's `url` line holds them escaped.
- `test_the_token_reaches_curl_as_a_header_file_never_argv` — the config on stdin holds
  `@<credentials>/ntfy-token`; neither the arguments nor the config hold the token's text, and the
  arguments hold neither the URL nor the topic.
- `test_an_off_priority_sends_nothing` — `NOTIFY_GATE=off` → no `curl`, exit 0.
- *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5:)* `test_without_ntfy_set_up_it_sends_nothing_and_says_so` — in turn, no
  `NTFY_URL`, no `NTFY_TOPIC_NOTIFY`, the credential holding `not-set-up`, and no credential file:
  no `curl`, exit 0, one stderr line naming the unit, the result in words and what is missing, no
  stamp file; then, with all of them set, the next failure sends at once.
- `test_the_script_and_messages_agree` — for each of the four units, the script's text equals
  `messages.notification`'s for the same unit, result and time. *(Added 2026-10-07, at Task 7, the
  controller's ruling: `result_words` is the script's result in words, *it crashed* …, to which the
  words add *; it is restarting*, and *within 2 s* for the brake; and the host is the box's short
  host name.)*

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (the script missing).
- [ ] **Step 2:** the script, `make lint`'s list; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add stack/host/local-ai-notify spark/tests/test_notifier_script.py Makefile
git commit -m "feat(stack): 🤖 the failure notifier's script: unit, result and time, once per unit per 5 minutes" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 27 [Spark]: bootstrap for 2a — the users, root-only secrets, the cache moves to spark-pull

**Files:**

- Modify: `stack/host/bootstrap.sh`, `spark/tests/test_bootstrap.py`, `spark/src/spark/doctor.py`
  (`secrets_folder`, `spark_folders`), `spark/tests/test_doctor.py`, `spark/src/spark/models.py`,
  `spark/tests/test_models.py`, `website/how-to/secret-files.md`, `website/how-to/bootstrap.md`

**Interfaces:**

- `users_and_groups` gains `spark-front` (system, its own group, no home, `nologin`, in
  `spark-users`) and `spark-pull` (system, its own group, home `/var/lib/local-ai`, `nologin`).
- `directories`: `/etc/local-ai/secrets` becomes `root:root 0700`, and each file in it `root:root
  0600` (root writing in a folder only root controls); `/var/lib/local-ai/gate`,
  `/var/lib/local-ai/launch`, `…/launch/tickets`, `…/launch/started`, `…/launch/refusals` and
  `/var/lib/local-ai/whisper-tmp` are made `spark:spark 0750`; `/var/lib/local-ai/pull-cache`
  `spark-pull:spark-pull 0750`. `/var/lib/local-ai/hf` leaves the `spark` line: `install -d` sets
  the owner and mode of a folder that exists, so every re-run would hand the moved cache back to
  `spark` and drop its setgid bit. `/usr/local/libexec` and the `user@<uid>.service.d` folders
  (Task 28) are made `root:root 0755` before anything is installed into them, since neither exists
  on this box and `install` doesn't make folders.
- `hf_cache_to_pull` — `/var/lib/local-ai/hf` becomes `spark-pull:spark`, `2750` at the top and its
  folders setgid, so `spark` reads every model file through its group; hf_xet's logs included. It
  runs after `users_and_groups` and `directories`. When the cache is already `spark-pull:spark 2750`
  with setgid folders it does nothing and says so, whatever is running, so a later re-run (Task 39's
  or Task 47's, with the stack up) passes it. Only when there is something to move does it refuse,
  changing nothing, naming why and failing the run, while `local-ai-llama-swap`, `local-ai-brake` or
  `local-ai-pull` is active, or `fs.protected_hardlinks` isn't 1. It changes owners with `chown -R
  -P --no-dereference`, so it never follows a link (the lesson: root never writes through a path
  `spark` controls; with every `spark` unit stopped, nothing of `spark`'s runs to race it). It
  leaves `hf/tmp` as it is while the deployed registry still names it as whisper's `--tmp-dir`.
- `notifier` — installs `stack/host/local-ai-notify` as `/usr/local/libexec/local-ai-notify`, `0755
  root:root`.
- `doctor.secrets_folder` — `root:root 700` and closed to Dan; `doctor.spark_folders` — adds the
  gate's, launch's and whisper's folders, and the cache `spark-pull:spark 2750`.
- `models.pull` no longer makes whisper's tmp-dir.
- `secret-files.md` — the 2a files: `internal-keys.env` (`LLAMASWAP_KEY_FRONT`, `_GATE`, `_BRAKE`);
  `front.key`, `gate.key`, `brake.key`, each key generated once and written to its raw file and to
  `internal-keys.env`, never displayed; `client-keys.sha256`, the digests of the existing client
  keys, one `<key name> <hex>` line each; the three ntfy headers (Task 2's) *(optional until Task 2
  runs, in Phase 5: 2026-10-14, below)*; hash checks that print only *match*; the private key list, `/etc/local-ai/keys.yaml` (Task 4: names, labels, groups and
  accounts; private, not secret), written from `stack/keys.example.yaml` with the digests file's
  names, `0640 root:spark-admin`; making a new client key after 2a, which changes both files and
  needs `make restart-front`; and `llama-swap.env` kept, `0600 root:root`, for
  the rollback until the close (Task 51). Every block in it run first against a temporary folder
  standing in for `/etc/local-ai/secrets`, as Phase 1's were.
- *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5.)* **ntfy's files are optional until Task 2.** The three ntfy headers and the
  values file, with its `NTFY_*` lines, come with Task 2, in Phase 5, and nothing in 2a needs them
  (Task 25's units start without them). Bootstrap never makes, needs or checks them.
  `secret-files.md` names them as Task 2's, links `ntfy.md` for them, and its checks over the
  secret folder report them as *ntfy not set up (Task 2, Phase 5)* while no header is there and the
  values file, if any, has no `NTFY_URL` line, never a failure. Some of them there and some not is
  a Task 2 left half done: that check names each one missing, by name only.
- *(Added 2026-10-14, at Task 27, as built; for the controller to accept:)*
  - **The cache's move refuses while any unit that runs as `spark` or `spark-pull` is active**:
    `local-ai-gate.service` and `local-ai-brake-drill.service` beside the three above, since both
    run as `spark` from the cutover, and the move's safety rests on nothing of `spark`'s running.
    At Task 36 neither is installed, so stopping the brake and llama-swap is still enough.
    *(Revised at Task 27's review, 2026-10-14, the reviewer's I1, M1 and M2. That check missed a
    process of `spark`'s outside the units (a crontab job, a shell), took an activating,
    deactivating or silent unit as stopped, and came once, before a chown that leaves a folder
    `spark`'s until its walk finishes; and chmod follows a link it is handed. Now, just before the
    chown, the move also refuses while `pgrep -l -u spark,spark-pull` finds any process (named by
    pid and command name), while a unit isn't `inactive` or `failed`, while a file the move covers
    (the cache, `hf/tmp` aside while it stays `spark`'s) has a second name (`-type f -links +1`), or
    while anything it covers but a link is writable by its group or others. After the chown and
    before any chmod it checks again that every path it moved is `spark-pull:spark` and writable by
    neither group nor others, and stops there if not; only then can nothing of `spark`'s swap a
    folder `find -P … -type d ! -type l` hands chmod. The done-check counts a writable path as not
    moved. Nothing strips a bit, since Ubuntu's coreutils 9.4 `chmod -R` can follow a link swapped in
    during its walk.)*
    *(Revised again at Task 27's re-review, 2026-10-14, the controller's ruling on the reviewer's N1
    to N4. `huggingface_hub` makes its lock files `0664`, and Xet's `.lock` and `.refs` `0666`, on
    purpose, so refusing files' write bits would have stopped the move at Task 36 and every re-run
    after a later download. Now: the guard refuses a folder writable by its group or others (named
    with its owner, for a remedy run as that owner), anything but a folder with a second name
    (`! -type d -links +1`, so a hard-linked symlink or FIFO too), and any ACL beyond the mode
    (`getfacl -R -P --skip-base`, read-only, as root; a default ACL would make the pull's new files
    writable by `spark` whatever its umask), never a file's write bits. The second check, after the
    chown and before any chmod, wants every path `spark-pull:spark`, no folder writable by group or
    others, no second name and no ACL, and names the first path it finds. Once it passes, the move
    clears group and other write on files (`find -P … -type f -perm /022 -exec chmod go-w {} +`)
    beside the setgid pass, as safely, since every folder is closed by then. The done-check counts
    owners, group, setgid and folders' write bits, not files', since a later download makes its lock
    files writable again by design.)*
  - **launch's `tickets`, `started` and `refusals` are made by `spark`**
    (`runuser -u spark -- install -d -o spark -g spark -m 0750 …`): `launch` is `spark`'s, and root's
    `install -d` there would follow a link `spark` planted (CLAUDE.md's lesson). The folders
    directly under `/var/lib/local-ai`, root's, root makes.
  - **The move's done-check never looks at `hf/tmp`**, so a re-run after the cutover (Tasks 39 and
    47), with the stack up and the registry naming `whisper-tmp`, passes while `hf/tmp` is still
    `spark`'s for the close to remove (Task 51). `hf/tmp` moves with the rest only in a move that
    finds the registry not naming it.
  - **The deployed registry is read as the admin who ran sudo**, as `install_units` reads what
    apply staged, within 10 s and 1 MiB; one that can't be read leaves `hf/tmp` out of the move
    and says so. The check is a match of `/var/lib/local-ai/hf/tmp` as a whole path, so a comment
    naming it errs the same safe way.
  - **A new box, with no cache, gets an empty one**, `spark-pull:spark 2750` (`mkdir`, `chown`,
    `chmod`, never `install -d`); nothing refuses, since nothing moves.
  - **The move checks itself afterwards**, as the hold checks `apt-mark`, and fails loudly if the
    cache isn't `spark-pull:spark 2750` with setgid folders.
  - **The secrets step changes only regular files** in the folder, and names anything else, which
    it leaves as it is.
  - **doctor's *spark's folders* also checks the pull's cache**, `spark-pull:spark-pull 750`.
    launch's own folders are inside one of `spark`'s, out of Dan's reach, so doctor doesn't read
    them; Task 36 Step 2 reads them with sudo.
  - **`secret-files.md`'s Phase 1 steps now write with `umask 077` and no `chgrp`**, so a step run
    after 2a's bootstrap keeps its file `0600 root:root`, with a dated note on Phase 1's rule.

**Tests** (`spark/tests/test_bootstrap.py`, on dry runs and stand-ins as Phase 1's, unless named):

- `test_bootstrap_adds_spark_front_in_spark_users_and_spark_pull` — the dry run's `useradd` lines
  for both, and `usermod -aG spark-users spark-front`.
- `test_the_secrets_folder_becomes_root_only_and_its_files_0600` — `install -d -o root -g root -m
  0700 /etc/local-ai/secrets`; for a stand-in folder with two files, each `chmod 0600` and `chown
  root:root`.
- `test_the_gate_launch_and_whisper_tmp_folders_are_sparks` — `install -d -o spark -g spark -m 0750`
  for each of the six; `pull-cache` for `spark-pull`.
- `test_the_cache_moves_to_spark_pull_with_a_setgid_group` — a stand-in cache (folders, files, a
  link) and logging `chown`/`chmod` → `chown -R -P --no-dereference spark-pull:spark`, `chmod 2750`
  on the top and `g+s` on each folder.
- `test_the_cache_move_refuses_while_sparks_units_run` — `systemctl` reporting llama-swap active and
  a cache still `spark:spark` → refused, naming it; nothing changed.
- `test_a_re_run_after_the_move_changes_nothing` — a moved cache (`spark-pull:spark 2750`, setgid
  folders), llama-swap active → the step says it's done, changes nothing, and the run exits 0.
- `test_directories_never_name_the_cache` — no `install -d` line of the dry run names
  `/var/lib/local-ai/hf`.
- `test_the_folders_installs_need_are_made_first` — `install -d -o root -g root -m 0755
  /usr/local/libexec` comes before the notifier's `install`.
- `test_the_cache_move_refuses_without_protected_hardlinks` — `sysctl` reporting 0 → refused.
- `test_hf_tmp_stays_sparks_while_the_registry_names_it` — a deployed registry naming
  `/var/lib/local-ai/hf/tmp` → `hf/tmp` left out of the move; one naming `whisper-tmp` → moved with
  the rest.
- `test_the_notifier_script_is_installed_root_owned` — `install -m 0755 … /usr/local/libexec/local-ai-notify`.
- `test_the_dry_run_prints_every_new_step` — each new step's `==>` line.
- In `test_doctor.py`: `test_secrets_folder_must_be_root_root_700_and_closed` — `root:spark 750`
  now fails, naming `root:root 700`; `test_sparks_folders_include_the_gates_launchs_and_whispers`.
- In `test_models.py`: `test_the_pull_no_longer_makes_whispers_tmp_dir`.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail.
- [ ] **Step 2:** bootstrap, doctor's two checks, the pull; the tests pass; `make test lint`.
- [ ] **Step 3: Docs.** `secret-files.md` and `bootstrap.md` (the 2a re-run: stop llama-swap and the
  brake first, keep a second SSH session open while it runs, since it changes sshd's PAM stack, then
  `make bootstrap`), their blocks run on stand-ins first. *(2026-10-14: `secret-files.md`'s check
  block run on stand-ins three ways too: with no ntfy file, reporting *ntfy not set up (Task 2,
  Phase 5)*; with the three headers and `NTFY_URL`, silent about ntfy; and with one header
  missing, naming it.)*
- [ ] **Step 4: Commit.** **On the Spark:**

```bash
git add stack/host/bootstrap.sh spark/tests/test_bootstrap.py spark/src/spark/doctor.py spark/tests/test_doctor.py \
  spark/src/spark/models.py spark/tests/test_models.py website/how-to/secret-files.md website/how-to/bootstrap.md
git commit -m "feat(host): 🤖 bootstrap for 2a: spark-front and spark-pull, root-only secrets, the cache moves to spark-pull" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 28 [Spark]: agent's processes get an OOM score root sets

**Files:**

- Create: `stack/host/local-ai-agent-oom` (the `pam_exec` script), `stack/host/agent-oom.conf` (the
  `user@` drop-in)
- Modify: `stack/host/bootstrap.sh`, `spark/tests/test_bootstrap.py`, `Makefile` (`lint`),
  `website/how-to/bootstrap.md`; and, only if the controller's ruling below changes them,
  `spark/src/spark/launch.py` (`OOM_ADJ_RESIDENT`, `OOM_ADJ_ON_DEMAND`) and
  `stack/host/earlyoom.default`

**Interfaces:**

- `/usr/local/libexec/local-ai-agent-oom` (`0755 root:root`), run by a root-owned line, `session
  optional pam_exec.so /usr/local/libexec/local-ai-agent-oom` *(corrected 2026-10-14, at Task 28's
  review, the controller's ruling: `session optional pam_exec.so type=open_session
  /usr/local/libexec/local-ai-agent-oom`, so pam_exec never starts the script at close, when the PAM
  environment holds agent's `~/.pam_environment`: below)*, that bootstrap ~~appends to~~
  *inserts before the first session line of (corrected 2026-10-14, at Task 28: below)*
  `/etc/pam.d/sshd` once; for `PAM_USER=agent` and `PAM_TYPE=open_session` only, it writes
  `AGENT_OOM_SCORE_ADJ` to the session process's `oom_score_adj` as root, which also sets the floor
  its descendants can't go under.
- `/etc/systemd/system/user@<agent's uid>.service.d/local-ai-oom.conf` — `[Service]`
  `OOMScoreAdjust=<AGENT_OOM_SCORE_ADJ>`, for what runs under `agent`'s user manager, tmux
  included; bootstrap reads the uid from `id -u agent`.
- The value, chosen with the engines' (900 and 1000) and earlyoom's `--prefer`, which adds 300 to an
  engine's score: a job of `agent`'s holding a tenth of memory must score above every engine, so
  earlyoom picks it first. The reasoning goes in a comment beside the value. The value, and any
  change to the engines' scores or to `earlyoom.default`, is the controller's ruling, and Dan is
  told (*Values the box decides*). A change to `earlyoom.default` is said in the task's report,
  since Task 38's rollback runs Phase 1's doctor, whose `earlyoom` check then fails as well.
- *(Added 2026-10-14, at Task 28, as built, with the controller's rulings:)*
  - **The value is 1000, and `earlyoom.default` loses `--prefer`; launch's 900 and 1000 stay.**
    - The kernel's score is (1000 + 1000 × RSS / (RAM + swap) + adj) × 2/3. On the box, a
      llama-server at adj 1000 holding 2,643,628 kB read 1345, as the formula gives.
    - `--prefer` added 300 after the 2/3, worth 450 points of adj, so no `agent` score could pass an
      engine's. With it, the engines scored 1644 on demand and 1578 resident, against 1392 for a job
      of `agent`'s holding a tenth of RAM at 1000.
    - Without it: 1344 and 1278 against that 1392. An empty process of `agent`'s scores 1332, below
      the on-demand engine and above a resident.
    - A process of Dan's at 0 holding 90% of RAM scores 1196, below every engine.
    - The script's comment has the arithmetic, and `test_the_values_put_a_large_agent_job_first`
      checks it.
  - **The line goes before sshd's first session line, not appended.** On the box, sshd's stack has
    `session required pam_env.so user_readenv=1` further down, which reads `~/.pam_environment`, and
    `pam_exec` hands the script the PAM environment. Appended, the hook would run as root in an
    environment `agent` chose: `LD_PRELOAD` would run `agent`'s code before the script's first line.
    *(Corrected 2026-10-14, at Task 28's review, the reviewer's C1 and the controller's ruling: the
    position keeps that environment out at open only. sshd closes the session on the same PAM
    handle, whose environment by then holds what `pam_env` read. A `session` line's module runs at
    close too, so the line as first built would have started the script as root at every close of
    `agent`'s session, in that environment (it was never deployed). The reviewer showed it with the box's own libpam: a scratch
    `LD_PRELOAD` ran before the script, with `PAM_TYPE=close_session`. The line is now `session
    optional pam_exec.so type=open_session /usr/local/libexec/local-ai-agent-oom`, and pam_exec
    returns at close before it forks. The script's own `PAM_TYPE` check stays as a second line.
    `test_libpam_reads_the_written_line_and_runs_the_hook_at_open_only` drives the host's libpam
    with the written line: it parses, the script runs at open and not at close, and a misspelled
    control word fails the stack. It is skipped where libpam has no `pam_start_confdir`.)*
  - **The refusals.** Bootstrap refuses, changing nothing and naming the line, while:
    - a line before that point names `user_readenv` or `user_envfile`, in sshd's file or a file it
      includes there;
    - a line names the hook but isn't the line exactly;
    - the line stands after sshd's first session line;
    - the file, its folder or `/var/backups` isn't root's own, or `pam_exec.so` is missing;
    - *(added 2026-10-14, at Task 28's review, M3)* the last line with words before that point ends
      in a backslash, which libpam would join the hook's line onto. A `session` line counts in any
      case, since libpam reads a line's type without regard to case.
  - **The swap.** Bootstrap backs the file up to `/var/backups/pam.d-sshd.<time>`, writes the new one
    with `mktemp` in `/etc/pam.d`, checks it is the old one with only the line added, and swaps it in
    with `mv`, `root:root 0644`, then reads it again. A re-run changes nothing. *(Since the review,
    M4: `sync` writes the new file to disk before the `mv`.)*
  - **The script.** It runs builtins only, with `PATH` fixed and `IFS` reset, and reads no variable
    but `PAM_USER`, `PAM_TYPE` and the shell's `PPID`. It writes only `/proc/$PPID/oom_score_adj`,
    once `$PPID` is past 1 and its comm is `sshd` or `sshd-session`. It exits 0 for anyone else and
    any other `PAM_TYPE`, and 1 when `agent`'s open_session can't be given the score, which the
    `optional` line ignores.
  - **The drop-in's folder**, `user@<uid>.service.d`, is made `root:root 0755` directly in
    `/etc/systemd/system` before the drop-in goes in. A folder already there that is a link, not a
    folder, or not root's own is refused. `systemctl daemon-reload` follows.
  - **cron.** `/etc/cron.deny` names `agent`, `root:root 0644`, made or appended once. A crontab's
    jobs would start outside the hook and the user manager, at cron's score of 0. `cron.allow` is
    left alone (none on the box), and a crontab of `agent`'s is named.
  - **Files.** Also modified: `stack/host/earlyoom.default`, `website/design/plan.md`, phase-0.md
    and phase-1.md (dated notes on `--prefer`), `website/how-to/qwen3.8-flash-next.md` (its `choom`
    note) and `website/scenarios/s05-memory-critically-low.md`.

**Tests** (`spark/tests/test_bootstrap.py`):

- `test_bootstrap_installs_the_hook_for_sshd_and_agents_user_manager` — the dry run installs the
  script, ~~appends~~ *inserts (2026-10-14, as built)* the `pam_exec` line only if it is missing,
  writes the drop-in with the value, and reloads systemd. *(As built, the PAM line's own tests run
  the step for real against a stand-in `/etc/pam.d`, Ubuntu's stock sshd file:
  `test_the_hook_line_goes_before_sshds_first_session_line`, `test_a_second_run_changes_nothing`,
  the refusals' tests, and `test_the_line_bootstrap_writes_parses`. The drop-in's and
  `/etc/cron.deny`'s run the same way. The hook's are split by case.)*
- `test_the_hook_acts_only_for_agent` — the script run with a stand-in `/proc`: `PAM_USER=chendaniely`
  → writes nothing and exits 0 at once; `agent` and `open_session` → writes the value; `agent` and
  `close_session` → nothing; and the line bootstrap ~~appends~~ *inserts (2026-10-14, as built)* is
  `session optional`, so a failure of the script never stops a login. *(2026-10-14, at Task 28's
  review: pam_exec never starts the script at close any more, since the line carries
  `type=open_session`. So the script's `close_session` case is its second line of defence, and the
  libpam test checks the first.)*
- `test_the_hook_and_drop_in_are_root_owned_and_not_agents` — the dry run's owners and modes.
- `test_the_values_put_a_large_agent_job_first` — from `launch`'s values, earlyoom's `--prefer`
  bonus and `AGENT_OOM_SCORE_ADJ`: an `agent` process holding 10% of memory scores above every
  engine holding 2%. *(2026-10-14, the controller's ruling at Task 28: `earlyoom.default` has no
  `--prefer`, so the test reads the bonus from the file, now none, and asserts the flag is gone. With
  the bonus, no `agent` score could pass an engine's.)*

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail.
- [ ] **Step 2:** the script, the drop-in, bootstrap, the value; the tests pass; `make test lint`.
- [ ] **Step 3: Docs.** `bootstrap.md`: what the hook does, and that Task 40 tests it as `agent`.
- [ ] **Step 4: Commit.** **On the Spark:**

```bash
git add stack/host/local-ai-agent-oom stack/host/agent-oom.conf stack/host/bootstrap.sh spark/tests/test_bootstrap.py \
  Makefile website/how-to/bootstrap.md
git commit -m "feat(host): 🤖 agent's processes get an OOM score that root sets and agent can't lower" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

  (Add `spark/src/spark/launch.py` and `stack/host/earlyoom.default` to the `git add` if the review
  changed them.)

***

### Task 29 [Spark]: spark status for 2a

**Files:**

- Modify: `spark/src/spark/status.py`, `spark/tests/test_status.py`, `Makefile` (`status`'s help)
- *(Added 2026-10-14, at Task 29, as built, with the controller's rulings below:)* Modify also:
  `spark/src/spark/gate/core.py` and `spark/tests/test_gate_core.py` (ntfy `not_set_up`, the brake's
  start check), `spark/src/spark/gate/main.py` (`_NoNtfy.not_set_up`), `spark/src/spark/gateproto.py`
  (`BrakeHealth`'s and `NtfyHealth`'s comments), `spark/tests/test_gate_app.py` (the examples'
  moment carries a passed check at 09:00), `spark/src/spark/launch.py` and
  `spark/tests/test_launch.py` (`newest_refusal` deleted, D14), `spark/src/spark/brake.py` and
  `spark/tests/test_cli.py` (a comment each), `website/design/plan.md` (the example's dated
  correction and a Revisions line) and `website/scenarios/s05-memory-critically-low.md` (a dated
  note).

**Interfaces:**

- `spark status [--json]` — a member of `spark-admin` (by `os.getgroups()`) reads
  `GET /v1/status` on the control socket, anyone else on the status socket, both through
  `GateClient` with a 3 s timeout; no key, and no call to llama-swap. It exits 0 whatever it finds.
- `format_status(view: dict, *, tz) -> str` — the plan's layout (*What you see in Phase 2a*), its
  rows in this order: the header (`<host> · <available> GiB available of <total> · <n> above the
  brake's <brake> GiB line`, the total rounded down like *available*, so 121.6 reads 121, as
  `free -g` does), `free for a load` (at 0 or below, `free for a load: none (…)`, never a negative
  number), `loaded`, `not loaded` (with a model's brake mark
  under it), `waiting`, `paused`, `held`, `recent`, `health`; and, only when `unaccounted_gib` is
  above 0, `used by other processes: <n> GiB` under `free for a load`, as plan.md's example has it
  (`used by other processes: 26 GiB`). Cold residents hold less than their footprints, so the
  formula goes below 0 at idle; then there is no line, and `--json` keeps the formula's value. The
  words for what the example doesn't show:
  - paused, automatic: `paused      since 03:12 (19.6 GiB available) · resumes by itself after 5
    min above 28 GiB available`; waiting for Dan: `paused      since 03:12 (19.6 GiB available) ·
    waits for you: make brake-release`;
  - held: `held        40 GiB for you until 18:00 · spark make-room --done ends it` (`until
    a reboot` without an end);
  - apply's hold, in the `held` row: `held        new requests, for make apply since 14:02 ·
    until the model service answers again`;
  - the oldest request, in a loaded row: `answering 1 (oldest 3 min)` when it is a minute or more;
  - ntfy failing: `ntfy failing since 08:52`;
  - a `waiting` row by its `why`: `memory` → `waiting for memory: needs 41 GiB, 18 free for a
    load`; `brake` → `waiting for the brake's pause to end`; `slot` → `waiting its turn: Gemma is
    loading`; `dan` → the example's `waiting for you: spark load coder`; `restart` → `waiting for
    the model service's restart`; `llama_swap` → `waiting for the model service to answer`;
    `draining` → `waiting while the coder finishes unloading` *(added 2026-10-08, the controller's ruling, at Task 15)*;
    `swap_refused` → `waiting to try again: llama-swap refused the load` *(added 2026-10-08, the controller's ruling, at Task 15's review)*;
    `ticket` → `waiting its turn: the gate is settling a load ticket it couldn't withdraw` *(added 2026-10-08, the controller's ruling, at Task 15's re-review)*;
  - a pin, in the `held` row: `pins the coder until 18:00` (`pins none` without one).
- The gate not answering: the header from `/proc/meminfo` (the brake line from the deployed
  registry), then `gate        not answering: what's loaded, waiting, held or paused is unknown
  until it's back · make doctor`.
- `--json` — the `StatusView` as the gate gave it; with the gate not answering, `{schema: 1, host,
  at, memory: {total_gib, available_gib, brake_gib}, gate: "not answering"}`, so 2b's menu bar has
  a shape for that too.
- *(Added 2026-10-08, the controller's ruling, at Task 14:)* a brake mark whose `seen_gib` is None
  (no reading of where its load started) says *not known*: `marked: it was loading when the brake
  fired at 03:12 (seen using: not known)`, never a number.
- *(Added 2026-10-08, the controller's ruling, at Task 13:)* a model llama-swap runs that the
  registry doesn't know is counted at the registry's largest footprint (Task 13's `restore`), which
  errs safe, and `spark status` names it: the gate puts it in `StatusView.problems` (Task 18), with
  the footprint it is counted at, and its `problem` line shows it.
- *(Added 2026-10-08, the controller's ruling, at Task 14's review:)* the `health` row's ntfy part shows the notifications the full queue
  dropped since the gate started, when there are any: `ntfy ok · 3 notifications dropped`, or
  `ntfy failing since 08:52 · 3 notifications dropped`.
- *(Added 2026-10-08, the controller's ruling, at Task 13's review:)* after a start fresh from a
  damaged state file, the `health` row shows *state started fresh at 06:15; the damaged file is
  kept as /var/lib/local-ai/gate/state.json.damaged-<UTC time>* (Task 13's `damaged_at` and
  `damaged_kept_as`, through Task 18's `StatusView.health`), or *… the damaged file couldn't be
  kept* without a path, until the next boot.
- *(Added 2026-10-08, at Task 18:)* `health.read_problems` lists each reading the gate couldn't take
  at its last try, in words (Task 10's note). The `health` row shows each, so a failed read is
  never silent.
- *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5.)* **ntfy not set up is its own state, not a failure.** Until Task 2 runs, in
  Phase 5, the gate runs on Task 19's publisher for a gate without ntfy, and `spark status` would
  otherwise read *ntfy failing since …* for weeks. So:
  - `health.ntfy.status` gains `not_set_up` beside `ok` and `failing`. The gate sets it while it
    runs without ntfy, whatever the reason its journal line gave. This changes built code,
    `gate/main.py` (the publisher says it is the one for a gate without ntfy), `gate/core.py` (the
    status view) and `gateproto.NtfyHealth`'s comment, in this task, with its test.
  - The `health` row then shows `ntfy not set up (Task 2, Phase 5)`, with no *failing since* and no
    dropped count, since the gate keeps no ntfy to send to. `--json` carries `not_set_up` as it
    is, for 2b's menu bar.
  - The two built texts that still name the phone (*ntfy is optional until Task 2*, under *Global
    Constraints*): `messages._ALERT`, in the `gate_down` and `llama_swap_down` refusals, and
    `docs.py`'s opening of the notifications page. The controller rules their words before this
    task starts; this task changes them, with `test_messages.py`, plan.md's refusal table and the
    page regenerated (`spark docs notifications --write`), and its commit adds those paths. *(Done
    the same day, ahead of this task, Dan's decision, in its own commit: both texts, their tests
    in `test_messages.py`, `test_gate_admission.py`, `test_gateclient.py` and `test_scenarios.py`,
    plan.md's refusal table and the page. This task has nothing left to change in them.)*

- *(Added 2026-10-08, the controller's ruling, at Task 17:)* the `recent` rows take, beside the
  refusals, `GateState.recent` (Task 17), the gate's events that aren't refusals, all in one list
  by time, each its `text`: a pin make-room ended and the sessions that lost the model (*make-room
  unloaded the coder: ~~your pin~~ Dan's pin on it ended, and agent's pi lost it.*, corrected
  2026-10-14 at Task 29's review: words true for every caller, Task 17's Q5), and each release of the
  brake's hold, as plan.md's example has it, *brake released; reloading Gemma and the embeddings*
  (*reloading*, since the line is recorded as the reloads are queued; plan.md's example is corrected
  with it). Through the status socket, an event shows when its `uids` holds the caller's ~~.~~, or
  when its `uids` is empty, a system event, which every caller sees *(corrected 2026-10-08, the
  controller's ruling, at Task 17's review: both releases of the brake's hold are recorded so, and
  the note hid them from every caller)*.
- *(Added 2026-10-14, the controller's rulings, at Task 29, after its NEEDS_CONTEXT; as built in
  `593fed8` and the commit after it:)*
  - **Q1, `paused`:** it reads `paused      no` when no hold stands. The view carries no last-fired
    or released time then (Task 18's `paused` is null, and the gate times only automatic releases);
    the release shows in *recent*, and a marked model's mark says when the brake fired. plan.md's
    example is corrected with it.
  - **Q2, a refusal in *recent*:** `HH:MM  for <key label>: <text>`, its whole one-line text, never
    shortened, since the gate keeps each refusal's whole message in the asker's words; newest first;
    `agent`'s view keeps *a process of Dan's*. plan.md's example is corrected with it. The human
    view shows the newest 10 rows, then, when there are more, `… and N older: spark status --json
    shows them all`; `--json` keeps every row (the controller's ruling at the same task: up to 100
    whole refusals is a wall).
  - **Q3, the brake's start check:** the gate reads the brake's `key-check.json` on each view
    (`GateCore._brake_health`). `health.brake.status` is `ok`, with `key_checked_at`, only for a unit
    that is up and a check that passed; otherwise `down`, `unknown` (its unit not read yet), `start
    check failed: <why>`, `start check waiting for llama-swap`, `start check not recorded` or `start
    check unreadable`. Status prints `brake ok (key checked 09:00)`, or `brake <that> (make logs
    s=brake)`, never *brake ok*. Task 25's gate unit already reads the brake's folder (it runs as
    `spark`, the folder's owner, and its `ReadWritePaths=` lists it), so the unit is unchanged. S05
    gains a dated note.
  - **D1–D15**, in brief:
    - D1: next steps name Dan in a non-admin caller's view (`format_status`'s `words`, from
      `gateclient._words()`): *only Dan can load it again*, *waiting for Dan: …*, *waits for Dan:
      make brake-release*, *… for Dan … Dan's spark make-room --done ends it*, *make doctor shows Dan
      what's wrong*, *make logs s=brake shows Dan why*.
    - D2: `spark load` names the model's first role, from the deployed registry, else its name.
    - D3: `health` shows the model service only when it isn't ok; the damage, read problems,
      unticketed engines, no-ticket refusals and a stale activity record each get a line under it;
      each of the view's `problems` is a `problem` line.
    - D4: *free for a load*'s breakdown adds up as shown, as `messages._breakdown` does, with Dan's
      hold only where the figure counts it (*the 40 GiB make-room holds for Dan*); where the GPU's
      ceiling or a starting load gave the figure, *(the GPU's ceiling or a load still starting
      holds it below … available, less …)*.
    - D5: the header in tenths within 10 GiB of the brake line, `below` past it, never `-0`.
    - D6: times as `HH:MM` within a day of the view's `at`, else with their day, in the box's zone.
    - D7: *recent* newest first.
    - D8: a loaded row's last column: `loading`, `unloading`, `stopping`, `answering N (oldest M
      min)`.
    - D9: a gate error other than not answering is said as its sentence; an answer status can't read
      says so; exit 0.
    - D10: every line escaped.
    - D11: a pin with no end, *pins the coder with no end set*.
    - D12: *sessions: agent's pi, since 08:40*, or *sessions none*.
    - D13: waits as *2 min of 10*, *12 s of 30*, *40 s of 10 min*.
    - D14: `launch.newest_refusal` deleted.
    - D15: the Makefile's help, *room for a load, what's loaded, waiting, paused or held, recent,
      health (from the gate)*.
- *(Added 2026-10-14, the controller's rulings, at Task 29's review, fix round 1:)*
  - **I1:** each `waiting` row carries its own group's figure, `WaitingView.free_gib`, from the
    view's one reading (`Admitter.waiting(figures)`): `agent`'s, and the gate's own reloads',
    count make-room's hold. Status prints that, never the viewer's figure.
  - **I2:** `status_view` takes *free for a load*, *owed* and the ceiling's terms from one
    `admitter._figures(mem.available_gib)`, with `mem` the gate's last memory reading.
    `MemoryView` gains `ceiling_gib`, `committed_gib`, `starting_gib` and `ceiling_binds`, so status
    names the term that gave the figure (the memory term, *the 102 GiB the GPU can allocate, less
    …*, and *the 27 GiB the model still starting may take*). When no breakdown adds up, it shows the
    figure alone and names no cause. With no reading of memory at all, the view's readings are
    null, never 0, and status says *memory can't be read*.
  - **I3:** the gate's reads of the brake's records never follow a link, never wait and read at
    most `tickets.RECORD_MAX_BYTES`. `brake.read_key_check` and `hold.read_hold` (and
    `release_hold`'s read of what it moved aside) read through `tickets.read_record(path,
    own=False)`. `_check_time` guards the whole conversion, as `room.fired_at` does, and a passed
    check whose time isn't one reads *start check unreadable*. A hold file that isn't a plain small
    file still holds, so the brake still fires and writes a true hold in its place.
  - **I4:** the gate's events read true for every caller: *Dan's pin on it ended* (Task 17's Q5,
    corrected there).
  - **Minors:**
    - each time reads with its own offset (`status.local_zone()` returns None);
    - an unreadable hold reads *paused by a brake hold whose file can't be read*, with the gate's
      reason under it (`PausedView.problem`);
    - plan.md's note is corrected;
    - status exits 0 on any size or time past a reading;
    - the gate's 500 tells `agent` that `make logs s=gate` is Dan's;
    - sizes under a GiB read *less than 1 GiB*;
    - the start check's unread reason shows under `health` (computed in the view, which changes
      nothing);
    - a wait never reads below 0, clamped in `Admitter.waiting` and in status.
    - Minors 9 to 11 go to the phase-end list.
  - **Files also:** `gate/admission.py`, `hold.py`, `messages.py` (`room_ended`), and the tests
    `test_gate_admission.py`, `test_gate_state.py`, `test_brake.py`, `test_gate_room.py` and
    `test_messages.py`.

**Tests** (`spark/tests/test_status.py`; a gate stand-in on a short Unix socket):

- `test_status_prints_the_plans_example_moment_line_for_line` — the `StatusView` of the plan's
  moment (121.6 GiB in all, 48 available, the residents loaded with Gemma answering 1, the coder
  marked from 03:12 seen using 26, `agent` waiting 2 min of 10 for Dan, the brake fired at 03:12 and
  released at 03:40, `agent`'s pi session since 08:40, the two *recent* lines, the key checked at
  09:00, 117 GiB at idle) → exactly the plan's fifteen lines, `used by other processes: 26 GiB`
  among them, copied into the test.
- `test_agents_status_shows_only_its_refusals_and_no_dans_processes` — a view filtered as the
  status socket gives it → no Dan refusal; a holder shown as *a process of Dan's*.
- `test_status_shows_paused_and_held_when_they_stand` — the two `paused` forms and the `held` form
  above, each word for word, a pin in the `held` row, and apply's hold.
- `test_each_waiting_reason_has_its_words` — every reason in `gateproto.WAITING_WHY` → its words
  above, word for word; so a reason added later fails until it has its own.
- `test_unaccounted_memory_is_idle_less_available_less_footprints` — idle 117, 48 available, 64 of
  footprints → `used by other processes: 5 GiB`; 0 → no line.
- `test_cold_residents_print_no_other_processes_line` — idle 117, 83.5 available, the residents'
  43 of footprints holding 33.5, nothing else running → `unaccounted_gib` −9.5 in `--json`, and no
  `used by other processes` line.
- `test_the_oldest_request_shows_from_a_minute` — 3 min → `(oldest 3 min)`; 40 s → nothing added.
- `test_notifications_failing_since_shows` — `failing_since` 08:52 → `ntfy failing since 08:52`.
- *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5:)* `test_ntfy_not_set_up_reads_as_such` — `status: not_set_up`, with a
  `failing_since` and 3 dropped → `ntfy not set up (Task 2, Phase 5)`, and neither *failing* nor
  *dropped* on the row; and, in `test_gate_core.py`,
  `test_a_gate_without_ntfy_reports_not_set_up` — the core with the publisher for a gate without
  ntfy → `health.ntfy.status` `not_set_up`; with a publisher that raises `NtfyError` →
  `failing`.
- `test_with_the_gate_down_status_says_so_and_shows_memory` — `GateUnavailable` → the header from
  memory and the `gate` line above; exit 0; with `--json`, the gate-down shape above.
- `test_nothing_free_for_a_load_reads_none` — `free_for_a_load_gib` −58 → `free for a load: none
  (…)`, and no minus sign anywhere.
- `test_json_carries_the_same_for_the_menu_bar` — `--json` prints the stand-in's view unchanged.
- `test_status_reads_the_socket_its_account_may` — with `spark-admin`'s gid in `os.getgroups()`, the
  control socket; without, the status socket.
- `test_status_sends_no_key` — nothing read from `SPARK_API_KEY`; no HTTP call but the gate's.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (Phase 1's status asks llama-swap).
- [ ] **Step 2:** `status.py`; the tests pass; `make test lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/status.py spark/tests/test_status.py Makefile
git commit -m "feat(spark): 🤖 spark status in plain words: room, loaded, waiting, paused or held, recent, health" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 30 [Spark]: the commands — load, unload, pin, make-room, release, logs, sessions

**Files:**

- Create: `spark/src/spark/commands.py`, `spark/tests/test_commands.py`
- Modify: `spark/src/spark/cli.py`, `Makefile` (`logs` takes `front`, `gate` and `notify`;
  `brake-release`'s help; `tunnel`'s help, *forward the Spark's model API, 127.0.0.1:9100*, which
  is the front from 2a), `spark/tests/test_makefile.py`, `spark/tests/test_tested_against.py`
  (the import check gains `spark.commands`), `website/how-to/deploy.md` (`spark` on your `PATH`)

**Interfaces:**

- `spark load <model|role>`, `spark unload <model|role>`, `spark pin <model> [duration]`, `spark
  unpin <model>`, `spark make-room <size> [--for <duration>]`, `spark make-room --all`, `spark
  make-room --done`, `spark logs <model|role> [-n N]`, a role resolved as `spark load` resolves it
  (*added 2026-10-07, at Task 6's re-review: the refusals name the role*) — each on the control
  socket; `spark session start --model M --pid P --label L`, `spark session renew <id>`, `spark
  session end <id>` — on the status socket, for 2b's hooks. Each prints Task 7's confirmation, or
  the refusal's message (exit 1). Each registers with `cli.py` with its imports inside its handler,
  as Task 3's test holds it to. *(Added 2026-10-07, at Task 7, the controller's ruling: make-room's
  list is `room_list(…, registry=…)`, the registry the CLI reads, since `Candidate` carries neither
  a model's capability nor its `used_by`; when the plan isn't `enough`, the list ends at its rows
  and `room_too_much` asks.)*
- `spark session hold --model M --label L` (Dan's decision, 2026-10-07, after the forward-and-back
  council) — a session for a process that isn't on the Spark, such as Orca's pi on the Mac: it
  registers its own pid, renews every 60 s, and ends the session when its stdin closes, or on
  SIGTERM or SIGHUP; a Mac hook runs `ssh brightroar spark session hold …` in the background, and
  the session ends when pi exits or the Mac sleeps. *(Added 2026-10-15, at Task 30's review: the
  hook calls the deployed `spark` by its full path and holds ssh's stdin open, and a sleeping Mac is
  noticed only after about 2 h 11 min. Task 30's notes below say why.)*
- Each command's client timeout: `GateClient`'s 5 s for `make-room`'s plan, `--done`, `logs`, ~~the
  pins without a load~~ `unpin` *(corrected 2026-10-08, at Task 10's second re-review: every
  `spark pin` now reads `/v1/pin` as a stream, since the CLI can't tell beforehand whether it loads)*
  and the sessions; ~~the load call's 200 s plus 10 for `load` and for a `pin`
  that loads;~~ ~~none for `unload` and for `make-room`'s unloads, whose drains wait for their requests~~
  — `unload` reads `/v1/unload`'s stream, printing the count's sentence at once and the result when
  it comes.
  *(Corrected 2026-10-08, the controller's rulings, at Task 10's review:)*
  - **Why not none.** "None" left the call unbounded from the connect on, so on a socket systemd
    holds while the gate can't start, `spark unload` would wait for ever, silently.
  - **`unload` and `make-room`** call `GateClient(GATE_CONTROL_SOCKET,
    REQUEST_TIMEOUT_S).stream(…, then_s=None)`. The 5 s bound the connect and the answer's head, so
    a gate that is down is `GateUnavailable` within 5 s, and the lines after the head wait as long
    as the drains take.
  - **`make-room`'s stream.** It prints Task 7's `unloading` for each `MakeRoomProgress` line as it
    comes, then `room_held`.
  - *(Added 2026-10-08, at Task 12's re-review, the controller's ruling:)* **A model that stays
    stopping.** `unload` and `make-room` print each `gateproto.StoppingProgress` line as it comes,
    every 15 s while llama-swap hasn't finished its unload. The words are in Task 7's voice, and
    this task adds them to `messages.py`, with their test: *Still stopping the coder: llama-swap
    hasn't finished its unload…*. Ctrl-C ends the wait and the command, never the unload, which
    llama-swap finishes by itself. Its test: `test_unload_says_so_while_the_model_stays_stopping`
    — the stand-in streams two `StoppingProgress` lines before the result → both sentences, then
    *Unloaded the coder.*
  - *(Added 2026-10-08, the controller's ruling, at Task 16:)* **A front that isn't connected.**
    An unload, or one of make-room's, that the gate couldn't drain because the front's call to the
    gate isn't open ends its stream with a refusal line in `messages.front_not_connected`'s words
    (Task 17): *The coder wasn't unloaded: the front isn't connected to the gate, so the gate can't
    wait for the coder's requests in flight to finish first. On the Spark, `make logs s=front`
    shows why.* `unload` and `make-room` print it as any refusal, exit 1. Its test: the stand-in
    streams that refusal line → its sentence, exit 1, never *Unloaded the coder.*
  - *(Added 2026-10-08, the controller's rulings, at Task 16's review:)* `unload` and `make-room`
    print an `after_load` line (`gateproto.AfterLoadProgress`) with
    `messages.unload_after_load(label)`'s words, *Waiting for the coder to finish loading before
    unloading it…*, and the refusals in `messages.state_not_saved`'s and `messages.gate_stopping`'s
    words as any refusal. Their test covers the `after_load` line.
  - **Path parameters** — a model, a role or a session id — are quoted with
    `urllib.parse.quote(name, safe="")` before they go in a route.
  - **`parse_size`'s `Decimal`** goes in a body as `float(size)`, since json can't encode a
    `Decimal`.
  *(Added 2026-10-08, the controller's rulings, at Task 10's re-review:)*
  - **`load`** calls `GateClient(GATE_CONTROL_SOCKET, REQUEST_TIMEOUT_S).stream("/v1/load", …,
    then_s=LOAD_CALL_TIMEOUT_S + 10)`. A gate that is down shows within 5 s. As the load starts, it
    prints `load_started`'s words for its `LoadProgress` line, *Loading the coder (24 s last
    time)…*, then `loaded`'s confirmation.
  - **A stream that ends without its result line** is `GateUnavailable`, worded *The gate stopped
    partway through …; on the Spark, `make doctor` shows what's wrong.* It is never a silent
    success. The client already takes a stream cut off partway (no last chunk) as
    `GateUnavailable`; this covers one the gate ended cleanly but short.
  - **A refusal sent as a stream line** is recognized by `GateRefusalBody`'s shape (`message` and
    `code`), raised as `GateRefused`, and printed as the refusal, exit 1.
  - *(Added 2026-10-08, the controller's ruling, at Task 12's second re-review; it corrects every
    "for each `…Progress` line" in this task's notes:)* **A progress line is told apart by its
    `kind`, never by its keys.**
    - `waiting` is worded by `waiting`, `loading` by `load_started`, `unloading` (`UnloadCount`,
      `MakeRoomProgress`) by `unloading`, and `stopping` by the *Still stopping…* sentence.
    - A `StoppingProgress`'s keys are a subset of a `MakeRoomProgress`'s, in the same stream, so
      telling them apart by keys would misread one as the other.
    - A line without a `kind` is the result, or a refusal by the shape above.
  *(Added 2026-10-08, the controller's ruling, at Task 10's re-review, on its fix round 2:)*
  - **`pin`** calls `GateClient(GATE_CONTROL_SOCKET, REQUEST_TIMEOUT_S).stream("/v1/pin", …,
    then_s=LOAD_CALL_TIMEOUT_S + 10)`, as `load` does, since it can't know beforehand whether the
    pin loads. A pin that loads streams its `LoadProgress`, and `pin` prints `load_started`'s words,
    *Loading the coder (24 s last time)…*, before `pinned`'s. A pin on a model already loaded
    answers once, which `stream()` reads as its one line, and `pin` prints `pinned`'s words alone.
    Either way a gate that is down shows within 5 s.
  *(Added 2026-10-08, the controller's rulings, at Task 10's second re-review:)*
  - **A queued load says what it waits for.** `load`, and a `pin` that loads, print a line for
    each `WaitProgress`, in Task 7's `waiting` words for its reason, as Dan's own command words
    them (no key, and no wait to give). For example, *The coder is waiting its turn to load: Gemma
    is loading, and one model loads at a time…* or *The coder is waiting for memory: it needs
    41 GiB, and 18 GiB is free for a load…*. The brake's reason takes `held_by_brake`'s words for
    Dan. A `messages` function of Task 30's own holds them, with its test. *(Added 2026-10-08,
    the controller's rulings, at Task 15's review:)* `draining` reads ~~*The coder is waiting while it finishes unloading…*~~
    *Waiting while the gate unloads the coder…* *(reworded 2026-10-08, the controller's ruling, at Task 15's re-review: the coder isn't
    waiting on itself)*, and `swap_refused` *Waiting to try again: llama-swap refused to load the
    coder, and the gate asks again within your wait.*, which matches nothing on pi's list.
    *(Added 2026-10-08, the controller's ruling, at Task 15's re-review:)* `ticket` reads *The coder is waiting its turn: the gate is settling
    a load ticket it couldn't withdraw…*.
  - **The result line ends it.** Each streamed command stops reading at its result line, or a
    refusal line, and closes the stream there. So a cut after the result is never shown as an
    error after a success.
- A question (`make-room`'s confirmation) is asked only on a terminal: without one it exits 2,
  saying to run it in a terminal or add `--yes`; `--yes` answers yes.
- `parse_size(text) -> Decimal` — `41G`, `41GiB`, `41` → 41; `parse_duration(text) -> int` — `8h`
  → 28800, `90m` → 5400, `2d` → 172800; anything else a `ValueError` naming it.
- `make logs s=front|gate|notify` — `journalctl -u local-ai-front.service`, `-u
  local-ai-gate.service`, and `-u 'local-ai-notify@*'`.
- `deploy.md`: bare `spark` on the Spark is the deployed one, linked once into `~/.local/bin`.

- *(Added 2026-10-08, the controller's rulings, at Task 17:)* make-room's result carries `ended`,
  the pin and the sessions it ended, a phrase each (*your pin on the coder*, *the session agent's
  pi*), which `make-room` prints after `room_held`'s sentence in words of its own, with their test;
  a run a drain refused part-way ends with a refusal line that says what it unloaded and that the
  room stays held (Task 17), printed as any refusal, exit 1; and a plan the gate no longer has is
  refused in words, *That make-room plan isn't one the gate has: …*. *(Added 2026-10-08, the
  controller's ruling, at Task 17's review:)* `unload` prints `messages.unloaded(label, pin_ended=…)`
  from `UnloadDone`, *Unloaded the coder; the pin on it ended.* when the gate ended a pin, with its
  test.

- *(Added 2026-10-15, at Task 30, what its code gives beyond the lines above, and the controller's
  rulings at Task 30's review:)*
  - **`--done`** sends `{room: true, brake: false}`, `gateproto.ReleaseRequest`'s shape. The gate
    takes a flag left out as false since Task 30's review (Task 19's note), so `{room: true}` alone
    would do as well.
  - **Durations:** `parse_duration` takes a whole number and `s`, `m`, `h` or `d`, from 1 s up to
    365 days, so a pin's or a hold's end is always a time the clock can show. `parse_size` takes a
    decimal size too (`40.5G`) and `G` or `GiB` in either case, never 0. Each refusal is argparse's
    usage error (exit 2), in the parse function's own words, naming what was given.
  - **`--for` goes only with a size:** `room_all`'s words name no end, so `--for` with `--all` or
    `--done` is a usage error (exit 2).
  - **Sessions:** `spark session start` prints the id alone, for 2b's hooks; `renew` and `end`
    print nothing when they succeed. `spark session hold` prints nothing while it runs. A renewal
    the gate refuses ~~means the session has ended~~ with 404 or 403 means the session has ended,
    or isn't this account's: the gate's sentence, exit 1, and no `DELETE`. Any other renewal that
    doesn't take, the gate out of reach or its own error (a 5xx), is said on stderr, *The session
    wasn't renewed this time: …*, and tried again at the next renewal. The renewal's time is checked
    on every pass, so data waiting on stdin never holds it back. *(Corrected 2026-10-15, at Task
    30's review, Minors 1–3: a 5xx ended the hold too, and stdin could starve the renewal; each path
    now has its test.)* `--model` takes a role, which the gate resolves (Task 19's note, the same
    day).
  - **`spark session hold` over SSH, for 2b's hook** *(added 2026-10-15, the controller's rulings,
    at Task 30's review, I2; plan.md's command table row and Revisions with it)*. Checked read-only
    on brightroar:
    - **The full path.** `ssh brightroar <cmd>` runs a non-interactive shell, which reads
      `~/.bashrc` (it returns at once for a non-interactive shell) and never `~/.profile`, the only
      place `~/.local/bin` joins the `PATH`. So the hook calls `/opt/local-ai/app/.venv/bin/spark`
      by its full path; deploy.md's bare `spark` is for logins.
    - **A stdin it holds open.** The hold ends when its stdin closes, so the hook feeds ssh's stdin
      from a pipe it keeps open for pi's life. Never `ssh -n`, `-f` (which implies `-n`), or a bare
      `&` in a non-interactive shell, which gives stdin from `/dev/null`: each ends the session at
      once.
    - **A sleeping Mac.** sshd on the box sets no `ClientAlive*`, and TCP keepalive starts after
      7200 s and sends nine probes 75 s apart. So a Mac that sleeps is noticed about 2 h 11 min
      later, not at once, and the session keeps the coder loaded until then. Renewals don't bear on
      it: the gate's pid check ends the session once sshd ends the command. A `ClientAliveInterval`
      on the box would shorten that; that is Dan's decision, for 2b.
  - **Ctrl-C** ends the wait and the command, exit 130, with a line of `messages.stopped_waiting`
    on stderr saying what the gate goes on with: a load that had started, an unload, an unload
    make-room had begun. At make-room's question it is a no (*Nothing unloaded, and nothing
    held.*). Never a traceback: everything a command waits on, its read of the registry included,
    runs inside the catch *(corrected 2026-10-15, at Task 30's review, Minor 7: the registry's read
    came before it)*.
  - **New words in `messages.py`, in Task 7's voice, each with its test:** `load_started` (made
    public; the `load_started` notification's words go through it), `command_waiting` (the nine
    `WAITING_WHY` reasons as Dan's own command words them, and *The coder is waiting…* for a line
    whose reason can't be read), `still_stopping`, `stopped_partway`, `room_ended_words` (*Your pin
    on the coder ended, and the session agent's pi lost its model.*), `room_no_hold` (`--done` with
    no hold: *There's no make-room hold, so there's nothing to end.*, exit 0), `room_declined`,
    `room_needs_a_terminal` and `stopped_waiting`.
  - **`--yes`** prints the question with its answer, *… [y/N] y*, so a script's log shows what was
    answered.
  - **`spark logs`** without `-n` asks for 20, the gate's own default.
  - **The registry the CLI reads is optional:** a label falls back to the name given, make-room's
    list to labels alone (no names in brackets, no `used_by`), and the brake's warn line, which a
    waiting line names, to the plan's 28 GiB.
  - **Free for a load now,** the figure make-room's list starts from, is the plan's `most_gib`
    less the candidates' sizes, both the gate's own numbers. Through the answer's JSON floats it can
    be off by about 1e-14 GiB.
  - **A progress line of a kind added later** prints nothing, and
    `test_every_progress_kind_and_waiting_reason_has_words` fails until it is worded.
  - **Every printed line is escaped** (a control character written out), since labels, session
    labels and an engine's lines come from outside. Progress is flushed as it comes, so it shows
    over SSH's pipe too.
  - **The import check** (Task 3's review, Minor 4) also runs each command's handler, and `spark
    status`'s and `spark launch`'s, in a subprocess against `test_commands.py`'s stand-in. A lazy
    heavy import inside a handler then fails it, where parsing alone passed.

**Tests** (`spark/tests/test_commands.py`; a gate stand-in answering each route as Task 10 gives
it):

- `test_load_says_loaded_in_n_seconds_and_how_to_keep_it` — the stand-in's `{seconds: 24}` →
  *Loaded the coder in 24 s. It unloads after 60 min idle; `spark pin coder` keeps it.*; a refusal →
  its message, exit 1. *(Added 2026-10-08, at Task 10's re-review:)* the stand-in streams `{model,
  label, last_s: 24}` first, and *Loading the coder (24 s last time)…* comes before the
  confirmation; a refusal line ends it with its message, exit 1.
- *(Added 2026-10-08, at Task 10's re-review:)*
  `test_a_stream_that_ends_without_its_result_says_the_gate_stopped` — `/v1/unload`'s stream ends
  cleanly after `{inflight: 1}` → *The gate stopped partway …*, exit 1, never *Unloaded the coder.*
- `test_unload_waits_for_requests_in_flight_and_says_so` — *Unloading the coder once its 1 request
  in flight finishes…*, then *Unloaded the coder.*
- `test_pin_with_a_duration_says_until_when_and_how_to_end_it` — `pin coder 8h` at 10:00 → the
  stand-in got `until` 18:00; *The coder stays loaded until 18:00 (loaded it first, 24 s). `spark
  unpin coder` ends the pin.* *(Added 2026-10-08, at Task 10's re-review:)* the stand-in streams
  `{model, label, last_s: 24}` first, and *Loading the coder (24 s last time)…* comes before the
  pin's sentence.
- *(Added 2026-10-08, at Task 10's re-review:)* `test_a_pin_on_a_model_already_loaded_says_only_the_pin`
  — the stand-in answers once, `{label, until, loaded_s: null, command}` → *The coder stays loaded
  until 18:00. `spark unpin coder` ends the pin.*, with no *Loading* line; the gate down →
  `GateUnavailable`'s sentence within 5 s, exit 1.
- `test_unpin_says_when_it_unloads` — *The pin on the coder ended; it unloads after 60 min idle.*
- `test_make_room_shows_the_list_and_asks_once` — the plan's make-room example → the plan's list
  block, word for word, then `Unload 1? [y/N]`; `y` → `POST /v1/make-room`, then the plan's
  *Unloaded the coder. 50 GiB is free for a load, …* sentence; anything else → nothing posted, exit
  1. *(Added 2026-10-08, at Task 10's re-review, the controller's ruling:)* the stand-in streams the
  coder's `MakeRoomProgress` (`inflight: 0`) first, and *Unloading the coder…* comes before the
  *Unloaded the coder. …* sentence, as plan.md's command table now shows.
- `test_make_room_asked_too_much_offers_the_most` — *Unloading everything leaves 61 GiB free for a
  load, not 70. Free 61 and hold it? [y/N]*
- `test_make_room_for_sets_its_end` — `--for 8h` → `for_s` 28800.
- `test_make_room_all_and_done` — `--all` → `{all: true}`, the plan's `--all` sentence after one
  question; `--done` → `POST /v1/release` with `{room: true}` only, and from its answer's `room`
  fields, *Hold ended, all 40 GiB of it unused. Nothing to reload: the coder loads on its next
  request.* *(Added 2026-10-08, the controller's rulings, at Task 10's second re-review:)* the stand-in streams a `MakeRoomProgress` for each
  model `--all` unloads, and an *Unloading …* line comes for each before *Unloaded everything. …*,
  as plan.md's `--all` row now shows.
- *(Added 2026-10-08, the controller's rulings, at Task 10's second re-review:)* `test_a_cut_after_the_result_is_never_shown_as_an_error` — the
  stand-in streams `{inflight: 1}`, `{unloaded: true}`, then cuts the connection with no last chunk
  → *Unloading the coder once its 1 request in flight finishes…*, *Unloaded the coder.*, exit 0,
  and no error line.
- *(Added 2026-10-08, the controller's rulings, at Task 10's second re-review:)* `test_a_queued_load_says_what_it_waits_for` — the stand-in streams a
  `WaitProgress` (`why: "slot"`, `loading_label: "Gemma"`), then a `WaitProgress` (`why:
  "memory"`, 41 needed, 18 free), then the `LoadProgress`, then the result → *The coder is waiting
  its turn to load: Gemma is loading, …*, *The coder is waiting for memory: …*, *Loading the coder
  (24 s last time)…*, *Loaded the coder in 24 s. …*, in that order.
- `test_a_question_without_a_terminal_refuses_without_yes` — stdin not a terminal → exit 2 and the
  sentence; `--yes` → proceeds.
- `test_logs_reads_through_the_control_socket` — `logs coder -n 5` → `GET /v1/logs/coder?n=5`, each
  line printed, escaped.
- `test_session_commands_use_the_status_socket` — `start` → `POST /v1/sessions` on the status
  socket, the id printed; `renew` and `end` likewise.
- `test_session_hold_lives_as_long_as_its_stdin` — `session hold` in a subprocess: a `POST
  /v1/sessions` naming its own pid; a renewal after 60 s (injected); stdin closed → `DELETE`, exit
  0; in another run, SIGHUP → `DELETE`, exit 0.
- `test_each_command_waits_as_long_as_its_route` — `load` against a stand-in holding the load 6 s
  (the client timeout scaled down) → the confirmation, not *the gate isn't answering*; `unload`
  printing its count before the stand-in's result arrives.
- `test_no_command_sends_a_key` — no command reads a key from the environment.
- `test_sizes_and_durations_parse` — the cases above, and `x` refused.
- In `test_makefile.py`: `test_make_logs_takes_front_gate_and_notify` — with a stand-in
  `journalctl`, each target's arguments.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail (`spark.commands` missing).
- [ ] **Step 2:** `commands.py`, the CLI, the Makefile; the tests pass; `make test lint`.
- [ ] **Step 3: Docs.** `deploy.md`: the link into `~/.local/bin`, its block run first with a
  temporary `HOME`.
- [ ] **Step 4: Commit.** **On the Spark:**

```bash
git add spark/src/spark/commands.py spark/tests/test_commands.py spark/src/spark/cli.py Makefile \
  spark/tests/test_makefile.py spark/tests/test_tested_against.py website/how-to/deploy.md
git commit -m "feat(spark): 🤖 spark load, unload, pin, make-room, release, logs and sessions, through the gate's sockets" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 31 [Spark]: spark apply, 1 — the diff, and what each change restarts

**Files:**

- Modify: `spark/src/spark/apply.py`, `spark/tests/test_apply.py`, `Makefile` (`restart-front`)

**Interfaces:**

- `diff_text(files: dict[str, str], etc: Path, installed: dict[str, str | None]) -> str` — a
  unified diff of each file that changes: what `apply` deploys itself against `etc`, root's staged
  copies against root's installed ones; the app by file name.
- `RestartPlan(now: list[str], after_quiet: list[str])`; `plan_restarts(changed: list[str],
  app_changes: list[str], registry_old, registry_new, outdated: list[str], *, restart_front: bool)
  -> RestartPlan` — llama-swap's config or unit → `after_quiet`; the front → `after_quiet` when a
  file of `FRONT_MODULES` (read from `spark.front`, which imports nothing, Task 21) changed, or
  `restart_front`; never for a change to the registry's names or roles, which reach the front
  through the gate's events (Dan's decision, 2026-10-07, after the forward-and-back council); the
  gate and the brake → `now` for any change to the app or the registry; the compose unit → `now`,
  as Phase 1. A unit that isn't running is never restarted.
- `restart_order(units: list[str]) -> list[str]` — a fixed order: the brake, then the gate, then
  the front, then llama-swap last; the compose unit restarts on its own, as Phase 1. When
  `after_quiet` isn't empty, `now`'s brake and gate restart with it, after the drain, in this
  order, since the app's sync comes after the wait.
- `RUNNING_UNITS` gains `local-ai-front.service` and `local-ai-gate.service`.
- `spark apply --restart local-ai-front.service` (`make restart-front`) — for a change of the key
  digests or the key list, which `apply` doesn't deploy; the front restarts through the same
  wait.
- *(Added 2026-10-15, at Task 31, as built; each for the controller's ruling:)*
  - `restart_front` restarts the gate too, in `now`. The gate reads the key list at start as well
    (`LoadCredential=keys`, `spark.gate.main`) and admits only the keys it knows, so a key added
    to the list would be refused by the old gate's admission (a 400) once the restarted front
    knows it.
  - `registry_old` and `registry_new` compare the registry's key groups. The front reads them
    only at start, for each key's wait and caps (`spark.front.main`), so a change to them restarts
    it after the quiet moment. A deployed registry that won't load counts as changed.
  - The app's environment (`pyproject.toml`, `uv.lock`, `.python-version`) counts as the front's
    files: it installs uvicorn and httpx, which `uv sync` replaces under the running front. Until a
    sync finishes, every file of the app counts, as in Phase 1, so the front also restarts after
    a sync that failed.
  - `plan_restarts` takes `active`, and `RestartPlan` has a third list, `not_running`: the units a
    change touches that aren't running, which apply never starts.
  - `restart_order` puts the compose unit after llama-swap, on its own, never between the second
    look at llama-swap and its restart, nor inside apply's hold.
  - After a run cut off part-way, the front counts as outdated by when its own files were last
    written (`FRONT_APP`), never by the app's sync, which would restart it for every app change.
    ~~Its restart for the key groups or for `--restart` leaves no file newer than its start, so a run
    cut off before that restart leaves it to `make restart-front`.~~ *(Corrected 2026-10-15, at the
    review, the controller's ruling (I2):* just before it writes, apply touches a stamp in its `etc`
    folder for each restart no file's time records: `KEY_GROUPS_STAMP`, mapped in `DEPLOYED` to the
    front, for the key groups, and `RESTART_FRONT_STAMP`, to the gate and the front, for
    `--restart`. A run cut off before that restart leaves the stamp newer than the unit's start, so
    the next `make apply` owes it. A refusal, a dry run, the staging stop and a failed sync return
    before the write, and touch none.)
  - Until Task 32's wait, an `after_quiet` restart goes ahead only while llama-swap has no model
    loaded (a stopped llama-swap has none), or with `--now`. Apply asks llama-swap again just before
    each one, and a model found loaded holds back the rest of them. *(Replaced 2026-10-15 by Task
    32's wait and hold: Task 32's note.)*
  - The diff escapes control characters, as `make install-units` refuses them. At the staging stop
    it shows only root's pending files. The app's changed files are named one to a line, and
    render's warnings print before the diff (the controller's note at Task 5).
  - `app_changes` holds paths in the `spark/` project, as `app_diff` gives them
    (`src/spark/gate/admission.py`), not repo paths.
- *(Added 2026-10-15, at Task 31's review, the controller's rulings, as built in its fix round:)*
  - `FRONT_MODULES` gains `spark.cli` and `spark.gateclient`. The unit runs `spark front`, so the
    front starts in `spark.cli`'s `main` and `_front`, and `spark.cli` imports `spark.gateclient`
    at module level. `build_parser`'s other commands' modules are left out: they are imported only
    to add their subcommands, and none of their code runs once the front serves.
    `test_the_front_imports_only_its_listed_modules` checks the set against what importing
    `spark.front.main` and `spark.cli` loads.
  - Under `make restart-front`, apply's refusal while models are loaded says to unload what's loaded
    (`spark unload <model>`), then run `make restart-front` again, since no make target passes
    `--now` with `--restart`; Task 32 replaces that step. A failed sync says to run `make
    restart-front` again, not `make apply`, which wouldn't restart the front for the key list.
    *(Replaced 2026-10-15, at Task 32: `make restart-front` waits for the quiet moment as `make
    apply` does, and refuses only while the gate isn't answering.)*
  - `make install-units`' closing line says that apply restarts the front, as it does llama-swap,
    only while no model is loaded, and restarts no socket. *(Since Task 32, 2026-10-15: only once
    nothing is in flight.)*
  - `secret-files.md`, plan.md's *Deploy workflow* and S17 gain dated notes, with a Revisions line.

**Tests** (`spark/tests/test_apply.py`):

- `test_apply_shows_a_diff_of_what_it_would_change` — one changed line in `llama-swap.yaml` → the
  output holds a unified diff with that line, as `-` and `+`; a changed unit → its staged-against-
  installed diff.
- `test_a_change_to_the_gates_code_restarts_the_gate_and_the_brake_at_once` —
  `spark/src/spark/gate/admission.py` changed → `now` holds the brake and the gate; `after_quiet`
  is empty.
- `test_a_change_elsewhere_in_the_app_never_restarts_the_front` — `spark/src/spark/leakcheck.py`
  changed → the front in neither list.
- `test_a_change_to_the_fronts_modules_restarts_it_after_the_quiet_moment` —
  `spark/src/spark/front/parse.py`, and `spark/src/spark/messages.py`, each → the front in
  `after_quiet`.
- `test_a_change_to_the_registrys_names_or_roles_never_restarts_the_front` — a role added, a model
  renamed, a footprint changed → the front in neither list (the gate and the brake in `now`).
- `test_llama_swaps_restart_waits_for_the_quiet_moment` — `llama-swap.yaml` changed → llama-swap in
  `after_quiet`.
- `test_restart_front_waits_too` — `restart_front=True` → the front in `after_quiet`.
- `test_a_unit_that_isnt_running_is_never_restarted` — the front stopped, its module changed → in
  neither list.
- `test_restarts_follow_a_fixed_order` — llama-swap, the front, the gate and the brake, given in any
  order → the brake, the gate, the front, llama-swap.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail.
- [ ] **Step 2:** `apply.py`'s diff and plan, `make restart-front`; the tests pass; `make test
  lint`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/apply.py spark/tests/test_apply.py Makefile
git commit -m "feat(spark): 🤖 spark apply shows the diff, and restarts the front only for its own modules" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 32 [Spark]: spark apply, 2 — the quiet wait, drain now and apply-now

**Files:**

- Modify: `spark/src/spark/apply.py`, `spark/tests/test_apply.py`, `Makefile` (`apply`'s and
  `apply-now`'s help), `spark/src/spark/doctor.py` (S17's check), `spark/tests/test_doctor.py`,
  `website/scenarios/s17-changing-models.md` (a dated note: built, the drill in Task 50),
  `website/how-to/deploy.md` (*Every later change*)

**Interfaces:**

- `wait_for_quiet(gate: GateClient, *, quiet_s=QUIET_S, deadline_s=APPLY_DEADLINE_S, clock, say,
  ask) -> "quiet" | "drained" | "declined"` — `GET /v1/quiet` every second; while it waits it says,
  once per change, Task 7's *Waiting for a quiet moment: the coder answered 20 s ago, and it needs
  60 s with nothing in flight. Ctrl-C leaves everything as it was; `make apply-now` restarts now.*
  At the deadline it asks Task 7's *No quiet minute in 15 minutes. Drain now, holding new requests
  while the 2 in flight finish? [y/N]*; yes → `POST /v1/drain-all`, then waits for nothing in
  flight ("drained"); no → "declined". Ctrl-C at any point → nothing changed, exit 130.
  `spark apply --deadline-s <n>`, an option `--help` doesn't list, shortens the 15 minutes for a
  drill (Task 50), so the drill needs no code change and no restart of the front. *(Added
  2026-10-07, at Task 7, the controller's ruling: the question is `apply_no_quiet(inflight,
  deadline_s=<that deadline>)`, so it names the deadline it was given.)*
- *(Added 2026-10-08, the controller's rulings, at Task 19's review:)* **`apply/end` and
  `undrain-all` take longer than the other routes.** The gate bounds each at
  `gateproto.APPLY_END_TIMEOUT_S`, 15 s, past its `/running` read, so apply's client for those two
  waits longer than that: a `GateClient` timeout of `APPLY_END_TIMEOUT_S` plus a margin, never
  `REQUEST_TIMEOUT_S`. A 503 from either, `gate.app.STILL_FINISHING`, means the gate is still
  ending the hold, not that it failed: apply says so, points at `spark status`, and never counts it
  as a failure.
- Root's files come first, as in Phase 1: when any is pending, apply stages them and stops, exit
  0, before it asks the gate anything (the cutover's Step 2 depends on it).
- The order, when a restart waits for the quiet moment: render and validate; the diff; the wait;
  on the quiet reading, `POST /v1/drain-all` at once (nothing is in flight then, so it costs
  nothing), and on drain now, the same, then the wait for the requests in flight to finish; from
  `drain-all` on, the gate's persisted hold stands: the front holds every new request, admission
  answers `restarting`, never `llama_swap_down`, and nothing unloads; only then the app's sync and
  the files written; `POST /v1/apply/begin` (the units it restarts, saved with the hold); the
  restarts in Task 31's order — the brake, then the gate, then its control socket answering within
  30 s, then the front, only if its own files changed (*or, 2026-10-15, as `plan_restarts` plans
  it: also for the app's environment, the key groups and `--restart`, Task 31's notes*), then
  llama-swap last; the gate's
  `health.llama_swap` `ok` within 30 s, llama-swap answering again; `POST /v1/apply/end` (the hold
  released, the held requests through admission, the registry re-read, the residents reloaded,
  `apply_restarted` sent); on any failure after `drain-all`, Ctrl-C included, `POST
  /v1/undrain-all`. From `drain-all` to its end, `apply/renew` every `APPLY_RENEW_S` (15 s), from a
  thread of its own, so a long wait or sync never lets it lapse. SIGHUP (a dropped SSH session)
  and SIGTERM end it as Ctrl-C does, with the same cleanup and nothing more written, exiting 129
  and 143. A gate that doesn't answer within 30 s of its restart stops apply, exit 1, naming the
  gate; the hold then lapses at the gate, or the front drops it (Task 22). A hold whose apply died
  some other way lapses 60 s after its last renewal (Task 18). *(Added 2026-10-08, the controller's
  ruling, at Task 13's review: a renewal of an apply hold the gate doesn't know, as after a start
  fresh from a damaged state file, re-creates the hold, `since` the renewal's, so the restart stays
  held. One the gate knows has ended still answers `{ended: true}` (Task 18 answers both).)*
  *(Moved 2026-10-08, the controller's ruling, at Task 13's re-review: that rule is the gate's, and
  is now in Task 18's text, with its test; `spark apply` needs no change for it.)*
- `--now` (`make apply-now`) — asks Task 7's *This restarts the model service now and cuts off the
  2 requests in flight (pi on the Mac, agent). Continue? [y/N]*, naming each from `/v1/quiet`;
  without requests in flight it doesn't ask.
- A change that restarts nothing after the quiet moment applies at once.
- With the gate not answering: when llama-swap or the front must restart, it refuses unless
  `--now` (*apply can't see what's in flight while the gate isn't answering; `make apply-now`
  restarts anyway*); when llama-swap isn't running, it deploys without asking the gate (the
  cutover's case, Task 38).
- doctor's S17 check — `GET /v1/quiet` answers.
- *(Added 2026-10-15, at Task 32, as built; each for the controller's ruling:)*
  - **apply never asks llama-swap.** From the cutover llama-swap refuses Dan's key, so Phase 1's
    `models_loaded`, `wait_for_running` and `--key-env` are gone. Task 31's look before each
    `after_quiet` restart went too: the hold replaces it.
  - **"llama-swap answering again" is the gate's own end of the hold.** apply waits for the
    gate's `health.llama_swap` `ok` *and* `applying` null. The gate ends the hold only once a
    `/running` read sent after llama-swap's new start has answered (`_check_apply_end`). An `ok`
    alone may come from a read before the restart. `apply/end` follows, a second end that does
    nothing.
  - **The quiet path waits under the hold too.** After `drain-all` it waits for nothing in flight,
    ~~so a request that arrived between the quiet reading and the hold isn't cut off~~. "Nothing in
    flight" needs the front's counts: a reading with `quiet_for_s` 0 and nothing listed counts as
    not knowing. *(Corrected 2026-10-15, at Task 32's review (C1), the controller's ruling: a
    reading taken just after `drain-all` could predate the front's hold, and miss a request let
    through before it; and a front whose call was down got no `hold_all` at all.)* What holds
    instead:
    - The front's snapshot carries `holding` and `at` (Task 22's note).
    - `/v1/quiet` passes on `holding`, `front_connected` and `snapshot_at`; `drain-all` answers
      the gate's `at` (Task 18's and Task 19's notes).
    - apply counts nothing in flight only from an idle reading with `holding` true and the front
      connected, made at or after `drain-all`'s `at` (`drained`). It reads it again just before the
      front's and llama-swap's restarts, and without `--now` restarts neither until it holds.
    - The quiet minute itself needs the front connected too.
  - **`--now` takes the hold too.** With the gate answering it asks only when requests are in
    flight. It then posts `drain-all`, `begin` and `end`, and doesn't wait for the requests in
    flight, which the restart cuts off. With the gate down it restarts without the hold, can't
    confirm llama-swap, and exits 1.
  - **The gate's answering check is `GET /v1/status`**, after every restart of the gate,
    at-once path included. A gate that fails it stops every later restart, the compose unit's
    too. apply still posts `undrain-all`, and says the hold lapses if that gets no answer.
  - **With llama-swap stopped**, a front that must restart still asks the gate and waits while
    it answers. apply deploys without the gate only when the gate doesn't answer. With nothing in
    `after_quiet`, the cutover's Step 4, it asks the gate nothing.
  - **`make restart-front` waits and drains as `make apply` does.** This replaces Task 31's interim
    refusal. Its waiting sentence drops *`make apply-now` restarts now*. Its declined and gate-down
    lines name `make restart-front` (and `make doctor`).
  - **The waits outlast a gate restart.** A reading the gate doesn't answer is said once and tried
    each second for up to 30 s. After that, "nothing was changed", exit 1. Any other gate error at
    the first reading, in the wait, at `drain-all` or at `begin` is said, never a traceback.
  - **Words of apply's own**, beside Task 7's:
    - for a gate without the front's counts, for no request since the front started, and (added
      the same day, concern 4) for a front that isn't reporting its counts;
    - the drain's *Holding new requests while the 2 requests in flight finish (pi on the Mac,
      agent). Ctrl-C ends the hold and leaves everything as it was.*;
    - the line for a stop by Ctrl-C, SIGHUP or SIGTERM, which says what the run left;
    - `apply: done: …`, and lines while it waits up to 30 s after a restart.

    A model in flight is named by the oldest request's model, not `last_label`. A quiet moment under
    a second old reads *answered 1 s ago*, never *is answering now*.
  - **Interruptions.** Ctrl-C now exits 130, with a line, at any point, the at-once path included,
    where it was a traceback. Only the first of Ctrl-C, SIGHUP and SIGTERM interrupts, so the
    cleanup isn't cut short.
  - **The hold's end.** `apply/end` only when every restart went through, `undrain-all` after any
    failure. The hold ends before the compose unit's restart. A renewal answering `{ended: true}`
    before `begin`, or before the front's or llama-swap's restart, stops apply there: requests
    flow again, so that restart would cut them off.
  - *(Added 2026-10-15, the controller's rulings on Task 32's concerns:)*
    - **Concern 3 — no restart after a hold the gate has ended.** Just before each restart of
      the gate, the front and llama-swap, apply confirms with the gate that its hold still stands:
      a synchronous `apply/renew` (`ApplyGate.confirm`), with the client's own 5 s bound. If the
      gate answers `{ended: true}`, apply restarts nothing more. It does the same if the call fails
      or the answer can't be read. Each case says so, with what to run, and exits 1: `make apply`
      again, or, when the gate didn't answer, `make doctor` first. The hold then ends with
      `undrain-all`. So the renewal thread's 15 s lag no longer leaves a window for a restart.
    - **Concern 2 — llama-swap counts as back only once the gate ends the hold.** This is a safe
      false failure, and its words now say which case it is: the gate didn't answer; llama-swap
      didn't answer the gate; or the gate sees llama-swap answer but hasn't confirmed its new
      start, in which case llama-swap may well be serving (`make status`).
    - **Concern 4 — a crashed front.** The gate keeps the front's last report, so apply never
      sees quiet. ~~Once a wait has lasted 10 s, and every 10 s after, apply reads the gate's
      `GET /v1/status` `health.front`. While it isn't `ok`, both waits say *the front isn't
      reporting its counts (`make logs s=front` shows why)*.~~ *(Corrected 2026-10-15, at Task 32's
      re-review (N3): the review's C1 removed that 10 s check, `_FrontWatch` and `FRONT_CHECK_S`.
      apply now knows at once, from each `/v1/quiet` reading's `front_connected`. The quiet wait
      then says *the front isn't reporting its counts (`make logs s=front` shows why)*, and the
      drain wait says *The front isn't connected to the gate (`make logs s=front` shows why), so it
      holds no new requests, …*.)* The 15-minute deadline still offers drain now. Nothing is cut.
    - **Concern 1 — CLAUDE.md** stays as it is until the cutover. Task 38's record step already
      updates its *Never reload llama-swap* gotcha, with README §Conventions.
  - *(Added 2026-10-15, the controller's rulings on Task 32's review:)*
    - **C1, drained only under the front's own hold.** See *The quiet path* above. The front sets
      `holding` in every snapshot and posts one at once when its hold starts or ends. The gate's
      `/v1/quiet` never reports `holding` for a front whose call is down. `holding` changes nothing
      the front counts, and nothing in how it treats a drain (the sent-unload rule): it is only
      reported. Without the front's hold, apply restarts nothing without Dan's say. It waits with
      words saying why, and at the 15-minute deadline asks, as before.
    - **I1, a dropped SSH session ends the hold.** apply's cleanup posts `undrain-all` first, in a
      `finally`, then writes its line. Every line goes through `_say`, which survives `OSError`
      (EIO on a hung-up terminal) by pointing stdout and stderr at `/dev/null`, so nothing later,
      not even the exit's flush, fails on the terminal.
    - **M3.** A `drain-all` that never reached the gate (GateUnavailable's `sent` false) made no
      hold, so no `undrain-all` follows. One whose answer was lost gets `undrain-all`, and words
      for a hold that may exist.
    - **M4.** llama-swap's third failure reads *the gate, which sees llama-swap answer, didn't
      confirm its new start … apply counts llama-swap as back only once …*.
    - **M5.** On the quiet path, the wait for nothing in flight under the hold keeps the quiet
      wait's 15-minute deadline and asks Task 7's question. A no ends the hold, and nothing was
      changed.
    - **M6.** With the front's call down, the drain wait never says *Holding new requests*, and the
      deadline's question counts nothing from a stale snapshot.
    - **M7.** `apply/renew` answers `recreated: true` when it re-created a hold the gate had lost.
      apply treats that as a hold not confirmed, and restarts nothing more.
    - **M1 and M2.** The help of `make apply-now` (it asks only when the gate lists requests in
      flight, and with the gate down cuts them off without asking) and of `make restart-front` (it
      waits for a quiet minute).
  - *(Added 2026-10-15, the controller's rulings on Task 32's re-review:)*
    - **N1 — `holding` only from the call open now.** The gate's FrontChannel numbers each events
      call as it opens, and notes which call each snapshot came on. `/v1/quiet` gives `holding`
      only for a snapshot that came on the call open now. Until the
      front posts on a call that has opened again, it reads as not holding, so apply waits, as for
      a disconnected front. This uses no clock, so no clock step can loosen it. The front posts
      only while its call is open, one post at a time. Test:
      `test_a_reopened_call_holds_nothing_until_the_front_reports_on_it`, which runs apply's
      `drained` on the gate's own answers.
    - **The clock behind each comparison** (the re-review's out-of-scope point 4, and M9):
      - `snapshot_at >= drained_at` compares the front's `time.time()` at the snapshot with the
        gate's `time.time()` as it took drain-all, on one host. A backward step makes later
        snapshots look older, so apply waits, and asks at the deadline. A forward step raises the
        bar. Neither lets an earlier snapshot through.
      - The quiet minute is `quiet_for_s`, the gate's `time.time()` less the front's last end, on
        the same host. A step can shorten or lengthen it. It no longer decides a restart: only
        `drained` under the hold does.
      - The 15-minute deadline, the waits' second between readings, and `ASK_AFTER_S` use apply's
        own `time.monotonic()`.
      - N1's check uses no clock.
    - **N2.** The drain wait's question at the deadline is its own. A quiet minute was found, or
      Dan said drain now, and new requests are held, so the question says what is pending.
      Either *Requests are still in flight after 15 minutes: the 2 requests in flight (…). Keep
      holding new requests until they finish?*, or *The front hasn't confirmed in 15 minutes that
      it holds new requests, so apply can't tell what's in flight. Keep waiting?*. Each says what
      a no does: *nothing is changed*, or, before a restart with the files deployed, *nothing more
      is restarted*. A drain wait asks only after `ASK_AFTER_S` (10 s) of its own, so the front's
      post after a gate restart comes first.
    - **N5.** `--now` with the front's call down asks its own question, *The front isn't
      reporting its counts, so apply can't tell what's in flight. This restarts the model service
      now and cuts off any request in flight. Continue? [y/N]*. It never says new requests are
      held.
    - **N6.** `gateproto.InflightSnapshot` declares `holding` and `at` as optional keys (a
      `total=False` subclass), and so does `ApplyRenewed` for `recreated`, so run time agrees.
    - **N8 and the refused drain-all.** M3's words have tests. A `drain-all` the gate refused
      (anything but a 503) made no hold, or the gate took it back. So no `undrain-all` follows,
      and the line says only that nothing was changed.
    - **N4** (a signal during the cleanup's own `undrain-all` cuts it short, and the hold lapses
      within a minute, nothing cut) goes to the phase-end list. **N7**, doctor's S17 check against
      the fields apply now reads, goes to Task 33.
  - *(Added 2026-10-15, the controller's ruling on Task 35's finding, the box reviewer's M-7:)*
    **The app's sync comes before the hold.** `uv sync` takes the venv's lock and the project's in
    `/tmp`, each `0666`, and `flock` works on a read-only file. Any account could make it wait,
    silently, up to uv's 300 s per lock, while every new request on the box was held.
    - Order: the sync runs in `drain()`, before `drain-all`, wherever a hold is taken. That is
      after the quiet wait, after the yes to drain now (`wait_for_quiet`'s `drain_all`), or after
      `--now`'s question. Without a hold it comes where it was. The registry, llama-swap's config
      and the stamps are still written after the drain. Nothing else apply does under the hold can
      wait on another account's lock: the files are written by atomic rename, the restarts go
      through systemctl, and the gate's calls are bounded.
    - Bound: `SYNC_TIMEOUT_S`, 180 s, on ~~`uv sync -v`~~ `uv --color never sync -v` (no colour,
      so `FORCE_COLOR` can't hide the DEBUG prefix from the filter), with `UV_LOCK_TIMEOUT` set to
      240 s, past it. When it hits, uv is stopped. apply names the lock ~~from uv's own~~ only when
      uv was still waiting on it as it was stopped: its last line uv's own *Waiting to acquire …
      lock … at `<path>`* line, with nothing after it (uv says more once it has a lock it waited
      on), *the app's sync waited on a lock: <path>, which another process holds, so apply stopped
      it after 3 minutes; …*, and exits 1, with no hold taken and nothing restarted. A sync that is
      slow without a lock reads *didn't finish within 3 minutes*. Both lines, the lock's and
      "didn't finish within 3 minutes", say the environment may be part-way synced.
    - uv's own lines are shown, each control character escaped as the diff's are, its DEBUG, TRACE
      and INFO lines (from `-v`) never; and before the sync, `apply: syncing the app (uv sync, up
      to 3 minutes)`. *(This item and the one above changed 2026-10-15, at Task 35's review, as
      built in Task 32's `3f8fa2c`: the reviewer's M2, M3 and M5.)*
    - A stop after the sync is worded for it. A decline at the deadline, or a gate error, reads
      *the app is synced, but nothing else was deployed or restarted*. Ctrl-C reads *stopped by
      Ctrl-C after syncing the app; … the next `make apply` restarts each unit still running older
      files*.
    - What this costs: during the sync no request is held, so a load in that window runs `spark
      launch` from a part-synced app. That was already so for a change that restarts only the
      brake and the gate (no hold), and in Phase 1. *(Added 2026-10-15, at Task 35's review, the
      reviewer's M7:)* And the venv now changes under the running brake, gate and front for the
      whole drain wait, up to the 15-minute deadline and however long drain now takes, where it
      used to change seconds before their restarts. A module imported for the first time in that
      span loads the new files into the old code. The app's own imports are eager, so that is
      unlikely from `spark`; the case to name is a third-party lazy import, as a uvicorn or
      Starlette bump could bring.
    - Tests: `test_the_sync_runs_before_drain_all` (the quiet path, drain now, `--now`),
      `test_a_sync_that_waits_on_a_lock_takes_no_hold_and_restarts_nothing`,
      `test_a_sync_shows_uvs_own_lines_and_never_its_debug_ones` and
      `test_a_stop_after_the_sync_says_the_app_is_synced`. The brief's
      `test_the_quiet_path_holds_new_requests_too` and
      `test_nothing_is_written_until_the_drain_is_done` now pin the sync before `drain-all`.
      *(Added 2026-10-15, at Task 35's review, with Task 32's `3f8fa2c`:)*
      `test_a_sync_that_got_its_lock_and_then_ran_slow_isnt_said_to_wait_on_a_lock`,
      `test_a_sync_that_waits_on_a_lock_takes_no_hold_on_drain_now_or_with_now`,
      `test_a_failed_syncs_own_lines_are_shown_escaped` and
      `test_uvs_debug_lines_are_never_shown_under_force_color`.
  - **Elsewhere.** A question with no terminal to answer on counts as no. `--deadline-s` takes
    seconds above 0. The dry run reads `/v1/quiet`, and nothing else of the gate. The S17 check
    is a sixteenth `make doctor` line now; Task 33 adds the rest.

**Tests** (`spark/tests/test_apply.py`, a gate stand-in; `spark/tests/test_doctor.py`):

- `test_apply_waits_for_60s_with_nothing_in_flight_and_says_what_its_waiting_on` — the coder
  answered 20 s ago → the waiting sentence once; `quiet_for_s` reaching 60 → it goes on.
- `test_ctrl_c_during_the_wait_leaves_nothing_changed` — `KeyboardInterrupt` in the wait → no file
  written, no sync, no restart; exit 130.
- `test_after_15_minutes_apply_offers_drain_now` — never quiet for 900 s (injected clock) → the
  question; `y` → `drain-all`, then on with nothing in flight; `N` → exit 1, nothing changed.
- `test_the_deadline_can_be_shortened_for_a_drill` — `--deadline-s 60`, never quiet → the question
  at 60 s; `--help` doesn't name the option.
- `test_drain_now_holds_new_requests_until_those_in_flight_finish` — after `drain-all`, it waits
  for `/v1/quiet`'s `inflight` to empty; a failure after it → `undrain-all` posted.
- `test_apply_renews_the_hold_while_it_runs` — a drain wait of 100 s (injected clock) →
  `apply/renew` every 15 s from `drain-all` until `apply/end`, then none.
- `test_sighup_and_sigterm_clean_up_like_ctrl_c` — `spark apply` in a subprocess against the gate
  stand-in, sent SIGHUP during the drain wait → `undrain-all` posted, no file written, exit 129;
  SIGTERM → the same, exit 143.
- `test_a_gate_that_fails_at_start_stops_apply` — the gate's socket not answering for 30 s after
  its restart → no further restart, exit 1, the gate named.
- `test_the_quiet_path_holds_new_requests_too` — the quiet reading → `drain-all` posted before the
  sync, the files and the restart.
- `test_root_files_pending_stage_before_any_gate_call` — root's files pending, llama-swap active,
  the gate not answering → staged, exit 0, and no call to the gate.
- `test_nothing_is_written_until_the_drain_is_done` — the sync and the writes come after the wait
  returns, never before.
- `test_apply_now_names_the_requests_it_would_cut_off_and_asks` — two in flight → the question
  naming *pi on the Mac, agent*; `y` → restarts; `N` → nothing.
- `test_the_gate_is_told_before_and_after_the_restart` — `begin` before `systemctl restart`, `end`
  after the gate reports llama-swap `ok`.
- `test_the_restarts_run_in_their_fixed_order` — a change that restarts all four → `systemctl
  restart` for the brake, the gate, the front, llama-swap, in that order; a status call answered
  between the gate's restart and the front's; `begin` before the brake's.
- `test_a_front_whose_files_didnt_change_isnt_restarted` — llama-swap's config and a footprint
  changed → the brake, the gate, llama-swap; no front.
- `test_a_change_needing_no_restart_applies_at_once` — a footprint changed → no wait; the gate and
  the brake restarted.
- `test_with_the_gate_down_apply_restarts_llama_swap_only_with_now` — `GateUnavailable`, llama-swap
  running and changed → refused with the sentence, exit 1.
- `test_with_llama_swap_stopped_apply_deploys_without_the_gate` — llama-swap inactive, the gate not
  answering → files deployed, nothing waited for, nothing restarted.
- `test_doctor_checks_s17` — S17's check passes when `/v1/quiet` answers, and fails naming the gate
  otherwise.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail.
- [ ] **Step 2:** the wait, the order, `--now`, doctor's S17 check; the tests pass; `make test
  lint`.
- [ ] **Step 3: Docs.** `deploy.md`'s *Every later change*; S17's dated note (built, not yet
  verified).
- [ ] **Step 4: Commit.** **On the Spark:**

```bash
git add spark/src/spark/apply.py spark/tests/test_apply.py Makefile spark/src/spark/doctor.py spark/tests/test_doctor.py \
  website/scenarios/s17-changing-models.md website/how-to/deploy.md
git commit -m "feat(spark): 🤖 make apply waits for a quiet minute, offers drain now, and restarts llama-swap under loaded models" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 33 [Spark]: spark doctor for 2a

**Files:**

- Modify: `spark/src/spark/doctor.py`, `spark/tests/test_doctor.py`; the scenario pages S01, S02,
  S03, S05 and S14 (a dated line each: its doctor check exists)

**Interfaces** (each a `Check`; doctor never prints a key, a URL, a topic or a token):

- `front` — 9100's `/health` answers 200; a request without a key gets 401; `GET /unload`, `POST
  /api/models/unload/x` and `GET /logs` get 404 `route_not_served`. *(Corrected 2026-10-15, after
  Task 33, as its last as-built note below says: a 200 from `/health` and a 401 without a key don't
  tell the front from Phase 1's llama-swap, which holds 9100 until the cutover, so 9100 is the
  front only when its `/health` answers exactly the front's `{"status": "ok"}`, decided once,
  before anything with the key goes there.)*
- `llama-swap` — its unit active; `SPARK_API_KEY` refused at `http://127.0.0.1:900/running` (401).
  *(Added 2026-10-14, at Task 24's review:)* `doctor.py`'s refusal of a `SPARK_LLAMASWAP_URL` that
  isn't an http(s) URL still offers `http://127.0.0.1:9100` as its example, the front's port from
  the cutover: it names llama-swap's `http://127.0.0.1:900`, or no address, and the string
  `test_doctor.py` pins moves with it (the deferred notes, *doctor's example address is the front's
  from the cutover*).
- `gate` — `GET /v1/status` on the control socket answers; its `health` shows the four services.
- `brake` — its start check passed (Phase 1's, folded into `stack units`).
- `ntfy` — the gate's `health.ntfy`: ok, or *notifications failing since HH:MM: `make logs
  s=gate`*. *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5
  swapped, the NAS phase now 5:)* or, for `not_set_up` (Task 29), *not set up (Task 2, Phase 5)*
  as a **WARN**, never a FAIL. So doctor gains a third verdict: a `Check` carries `warn`, the
  report prints it as `WARN`, it doesn't fail the run or count against *N of M checks pass*, and
  the summary line adds how many warned (`doctor: <n> of <n> checks pass, 1 warning`). Only this
  check warns, for now.
- `sockets` — each socket file (`/run/local-ai/gate-status.sock`, `gate-control.sock`) a socket,
  ~~`spark`'s~~, `0660`, its group. *(Corrected 2026-10-14, at Task 25's review, the controller's
  ruling: the status socket is `spark:spark-users`, and the control socket `root:spark-admin`,
  each `0660`.)*
- `stack units` — the five services that keep running (llama-swap, the brake, compose, the front,
  the gate) and the three sockets active; the pull and the drill's unit are oneshots that run only
  when asked, and aren't checked.
- `key list` — `/etc/local-ai/keys.yaml` (Task 4) loads, `0640 root:spark-admin`, its groups the
  registry's.
- `version drift` — `llama-swap -version` names v257; `llama-server --version` prints `version:
  0.5.0-dev (build 11146, commit …)`, so b11146 is read as `build 11146`;
  `whisper-server`'s binary is the one under `v1.9.4`; the deployed venv's uvicorn is the lock's;
  each mismatch named.
- `llama-swap config` — the deployed `/opt/local-ai/etc/llama-swap.yaml` against the vendored
  schema.
- `S01` — the registry's on-demand idle time is 60 and the residents never idle-unload; `S02` —
  `POST /v1/make-room/plan` with 1 GiB answers, unloading nothing; `S03` — a made-up model through
  the front gets 404 with `model_not_found`'s words; `S05` — the brake active, its start check
  passed, and the gate's `health.activity_age_s` under 3 (doctor, as you, can't read the gate's
  folder); `S14` — `OnFailure=` and `StartLimitIntervalSec=0` on
  the four, by `systemctl show`, and the notifier's script installed; `S17` (Task 32).
- `a model, end to end` — the embeddings through the front with `SPARK_API_KEY`.
- `bypass` — FAILs only on evidence of a real bypass: the gate's `health.unticketed_engines`, an
  engine running that `spark launch` didn't start with a ticket, named by model, port and pid (the
  design's bypass sweep). `health.no_ticket_refusals`, the starts launch refused for want of a
  ticket since boot, is the backstop working: a note with its count (*3 starts refused for want of
  a ticket since boot: the backstop working*), never a failure.
- `root's copies` — follows `render.UNITS`, all eleven, not Phase 1's four.
- `spark doctor --full` adds: a 170 MB upload to `/v1/audio/transcriptions` through the front; the
  privacy canary — a unique string sent through chat and speech-to-text, then looked for in the
  journal (as you, in group `adm`) and through `POST /v1/canary` (the gate's state, its refusal
  history and launch's records, which only `spark` reads), found in none. The front's spool isn't
  searched: no account but the front sees its private `/tmp`, and Task 20's test pins that each
  upload's file goes when its request ends.
- *(Added 2026-10-15, at Task 33, as built; each for the controller's ruling:)*
  - **Doctor loads nothing** (the controller's ruling at the dispatch). Phase 1's end-to-end check
    loaded the embeddings when they weren't loaded. Now a model is asked only once the gate's view
    shows it `ready`: the end-to-end check, the upload and the canary. A model not loaded fails its
    line, which names `spark load <role>`. A resident never unloads for being idle, so this holds
    on a healthy box. A model unloaded between the view and the request would still be loaded by
    that request: the window is the time between two calls.
  - **Thirty lines, thirty-two with `--full`**, in this order: Phase 0's eight with *agent's OOM
    score* after *earlyoom*, then *root's copies*, *needrestart*, *engine config files*, *stack
    units*, *sockets*, *key list*, *version drift*, *llama-swap config*, *llama-swap*, *front*,
    *gate*, *ntfy*, *bypass*, *web services*, *a model, end to end*, S01, S02, S03, S05, S14 and
    S17; `--full` adds *a 170 MB upload* and *privacy canary*. The brake has no line of its own: its
    start check stays in *stack units*, and S05 reads it too; the *gate* line reads the gate's own
    `health.brake` (Task 29).
  - **The brake's start check is read as the gate reads it** (`brake.read_key_check`, Task 29's
    review, I3): no link followed, no FIFO waited on, and a cap. Phase 1's doctor read it with a
    plain `read_text()`. Doctor reads no other file `spark` can write: the activity record's age,
    the bypass sweep and the canary's places come from the gate.
  - ***agent's OOM score***, a line the interfaces didn't list (Task 28's concern C5): sshd's PAM
    file has bootstrap's line, exactly, as its first session line; the hook's script and `agent`'s
    drop-in are the repo's, root's own; `/etc/cron.deny` names `agent`, and no `/etc/cron.allow`
    does.
  - ***stack units*** checks the five services and the three sockets. A socket that is down names
    `systemctl status` and `sudo systemctl start`, since the polkit rule leaves the sockets out.
  - **S14 checks the start limit on three units, not four.** The front, the gate and the brake set
    `StartLimitIntervalSec=0`. llama-swap's unit keeps systemd's own limit, with `RestartSec=5`,
    which can't reach five starts in 10 s (Task 25's units). `OnFailure=` is checked on all four.
    `systemctl show` names the setting `StartLimitIntervalUSec`, read here from systemd's D-Bus
    documentation on this box, and shows none as `0`; no deployed unit has shown it yet, so the
    cutover's first doctor is the check.
  - **S17 checks what apply reads** (Task 32's re-review, N7): the answer must pass apply's own
    `read_quiet`, so `holding`, `front_connected` and `snapshot_at` come with the counts.
  - **S01** checks the deployed registry's 60 minutes, and that the gate counts the same models as
    always loaded as the registry. **S03**'s refusal is `model_not_found`, as the interfaces say,
    not the scenario's own `no_fit`, which can't be asked for without filling memory.
  - ***version drift*** runs `/opt/local-ai/bin/llama-swap/<version>/llama-swap -version` for
    `versions.yaml`'s version, and the deployed registry's llama-server with `--version`, which
    prints its line on stderr (about 0.3 s and 330 MB, seen 2026-10-15; since the review, only with
    memory above the warn line, below). It checks that the
    registry's whisper-server is under `v1.9.4`'s folder and is there, and asks the deployed venv's
    Python for uvicorn's version, against `spark/uv.lock`'s.
  - **No example address.** A `SPARK_LLAMASWAP_URL` or `SPARK_FRONT_URL` that isn't an http(s)
    URL is named, with *unset it for llama-swap's (or the front's) own address*, and no address. A
    redirect's line no longer names the address either: one from the environment can carry a
    password.
  - **The `--full` upload** is a WAV of silence, 170,000,000 bytes, 48 kHz stereo (about 15
    minutes), streamed with its Content-Length. The front spools it and sends it on chunked, so
    this is the check that whisper-server takes a chunked body (Task 21's note). It hasn't run on
    the box yet.
  - **The canary** is `doctor-canary-<16 hex digits>`: in a chat message (`max_tokens` 1), and as
    speech-to-text's `prompt` and file name. Two seconds later doctor reads `journalctl
    --output=verbose --since=@<start>` (*`--all` added at the review, below*), then asks `POST
    /v1/canary`.
  - **What doctor's requests leave behind.** The front writes a journal line for each. The
    refusals it asks for on purpose, the three routes' `route_not_served` and S03's
    `model_not_found`, go into the gate's *recent*, which `spark status` shows. From Phase 5 they
    may send `refused` notifications too: for the controller to rule on.
  - `deploy.md`'s Phase 1 sentence that doctor loads the embeddings (*When something is wrong*)
    is Task 35's to correct, with that runbook's other doctor lines. *(Done 2026-10-15, in Task 35,
    `45ac806`, with `updates.md`'s account of doctor, which the review found still Phase 1's.)*
- *(Added 2026-10-15, at Task 33's review, the controller's rulings, as built in its fix round:)*
  - **A memory guard** (I1). Doctor reads `MemAvailable` from `/proc/meminfo`, which works with
    the gate down. Under the registry's warn line (28 GiB), or when it can't be read,
    `llama-server --version`, which starts CUDA, isn't run: the build is read from the registry's
    folder for it, as whisper-server's is, and the line says so. `--full`'s upload, which
    llama-swap holds whole in memory, isn't sent either: its line fails, says why, and says to run
    `--full` again once memory is back above the line.
  - **The canary reads the journal with `--all`** (I2): `journalctl --no-pager --quiet --all
    --output=verbose --since=@<start>`, pinned whole in a test. Without `--all`, journalctl shows a
    field holding a CR, an ESC or a byte that isn't UTF-8 as `[N bytes blob data]`, and the canary
    in it would never be found.
  - **The hook's line, read as bootstrap reads it.** `/etc/pam.d/sshd` must be root's own and
    written only by root. A line before the hook's that ends in a backslash is flagged, since
    libpam joins the hook's line onto it. A line that's gone is `make bootstrap`'s to put back.
    One that's misplaced or changed is taken out by hand first, since bootstrap refuses it
    (`bootstrap.md`, its Phase 2a re-run). A `cron.allow` or `cron.deny` that can't be read says
    so.
  - **No check's line names `make doctor`.** The gate's client ends its words with that step,
    which is doctor itself, so the gate, S02, S17 and canary lines name `make logs s=gate` and
    doctor's own *stack units* and *sockets* lines instead. Each canary FAIL names a next step, and
    so does *can't read /etc/pam.d/sshd*.
  - **S01's line says what it checks:** the gate counts the registry's residents as always
    loaded. Whether they are loaded now is for the end-to-end check and `make status`.
  - **A 170 MB upload that gets no answer** reads as such. The front refuses some uploads before
    reading them, which closes the connection mid-send.
  - **The front line's `GET /unload`** relies on the front's route filter. Were the filter broken,
    the front would pass the route on with its own key and unload every model. The module's
    docstring says so.
- *(Corrected 2026-10-15, a correction to the notes above. It was found on the box that day,
  read-only, as Dan was about to run the clone's doctor for Task 36's Step 3. It wasn't run, and
  nothing was unloaded:)*
  - **The front line didn't know whether 9100 was the front.** Until the cutover, and again after
    a rollback, 9100 is Phase 1's llama-swap. Its `/health` answers 200, with the text `OK`, and
    `/v1/models` without a key answers 401, as the front's do. So both of the line's guards
    passed, and it went on to send `GET /unload`, `POST /api/models/unload/x` and `GET /logs` with
    Dan's key. Phase 1's llama-swap obeys `GET /unload` with that key: every model would have
    unloaded. S03 sent its chat request with the key to whatever answered on 9100. The end-to-end
    line, `--full`'s upload and the canary sent theirs only once the gate's view showed a model
    loaded, which no gate gives before the cutover; had one, Phase 1's llama-swap would have taken
    them with Dan's key, and loaded a model for any it hadn't loaded.
  - **Now doctor decides once, first, whether 9100 is the front** (`front_identity`). It is only
    if its `/health`, asked without a key, answers 200 with a JSON body that is exactly the front's
    `{"status": "ok"}`, read up to 256 bytes. Probe's reads gained a `limit`, and a body past it is
    no answer, by its Content-Length or as it comes, chunked. Otherwise the front line reads *9100
    answers as llama-swap does, not as the front: the cutover hasn't happened, or this is Phase 1's
    layout after a rollback. Phase 2a's doctor runs after the cutover, and `make doctor` from a
    `main` worktree checks Phase 1's layout*, and 9100 gets nothing after its `/health`. The four
    lines that would send it the key, or ask a model there (*a model, end to end*, S03, *a 170 MB
    upload* and *privacy canary*), fail with *nothing sent:* and the same words, unless a reason of
    their own comes first, such as a registry that doesn't load. A `/health` that doesn't answer
    200 keeps its old line, and those four say the front line has the reason. The check tells the
    front from llama-swap. It is no defence against a process that takes 9100 to pass for the
    front: that is what the front's socket, held by PID 1, is for.
  - **Tests**, each seen failing on the code before the fix:
    `test_doctor_sends_nothing_with_the_key_to_phase_1s_llama_swap_on_9100` (a stand-in on a free
    port, answering as Phase 1's llama-swap answered, gets only `GET /health`, without a key);
    `test_doctor_sends_nothing_with_the_key_to_a_9100_whose_health_isnt_the_fronts` (the same, for
    six other bodies: other JSON, JSON cut short, and the front's own words padded past the cap);
    `test_the_front_is_known_by_its_own_health_and_still_gets_every_check` (the front's stand-in:
    `/health` asked once, first, without a key, and every line passes, `--full`'s too); and
    `test_a_chunked_health_past_the_cap_isnt_the_front`.
  - Task 36's Steps 2 and 3, Task 38's rollback and *How a code task runs* gain dated notes, as do
    `bootstrap.md`, `updates.md` and `deploy.md`.

**Tests** (`spark/tests/test_doctor.py`, a `Probe` stand-in; one pass and one failure per check,
and):

- `test_routes_outside_the_list_must_get_route_not_served` — the front answering 200 for `/unload`
  → FAIL naming `/unload`.
- `test_a_client_key_must_be_refused_at_llama_swaps_port` — 900 answering 200 to your key → FAIL;
  401 → ok.
- `test_ntfy_prints_a_verdict_never_the_url` — failing since 08:52 → FAIL with that time; a stand-in
  URL nowhere in the output.
- *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5:)* `test_ntfy_not_set_up_is_a_warning_never_a_failure` — `not_set_up` →
  `WARN  ntfy: not set up (Task 2, Phase 5)`, exit 0 with every other check passing, and the
  summary counting one warning; `failing` → FAIL and exit 1, as before.
- `test_socket_modes_and_groups_are_checked` — `0666` → FAIL naming it; another group → FAIL.
- `test_version_drift_names_the_component` — `v256` from llama-swap → FAIL naming v256 and v257;
  llama-server's `(build 11146, …)` → ok, `(build 11145, …)` → FAIL naming b11145; uvicorn 0.53.0
  deployed → FAIL.
- `test_stack_units_skips_the_oneshots` — the pull and the drill inactive, the five active → ok;
  the front inactive → FAIL naming it.
- `test_the_key_list_must_load` — a key whose group the registry lacks → FAIL naming the key.
- `test_the_deployed_config_is_checked_against_v257s_schema` — `swapp` in it → FAIL naming it.
- `test_each_2a_scenario_has_its_check` — each of the six, failing on its own fault: idle 30 (S01);
  the plan route refusing (S02); the front answering 200 for a made-up model (S03); a stale activity
  record (S05); no `OnFailure=` on the brake (S14); `/v1/quiet` unanswered (S17).
- `test_full_runs_the_upload_and_the_canary` — without `--full`, neither runs; with it, both, and
  the canary found in the journal stand-in → FAIL naming the journal; the canary route answering
  `found: ["refusals"]` → FAIL naming it.
- `test_only_an_engine_without_a_ticket_fails_the_bypass_line` — `unticketed_engines: [{coder, 801,
  4242}]` → FAIL naming the coder, 801 and 4242.
- `test_no_ticket_refusals_are_a_note_never_a_failure` — `no_ticket_refusals` 3, no unticketed
  engine → PASS, with the note and its count.
- `test_roots_copies_follow_render_units` — a missing `local-ai-gate.service` copy → FAIL naming
  it.
- `test_doctor_still_never_prints_a_key` — Phase 1's, over every new check.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail.
- [ ] **Step 2:** the checks; the tests pass; `make test lint`.
- [ ] **Step 3: Docs.** The five scenario pages' dated lines.
- [ ] **Step 4: Commit.** **On the Spark:**

```bash
git add spark/src/spark/doctor.py spark/tests/test_doctor.py website/scenarios/s01-morning-start.md \
  website/scenarios/s02-big-job.md website/scenarios/s03-doesnt-fit-interactive.md \
  website/scenarios/s05-memory-critically-low.md website/scenarios/s14-gate-down.md
git commit -m "feat(spark): 🤖 spark doctor checks the front, the gate, the brake, ntfy and each of 2a's scenarios" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 34 [Spark]: spark clients — agent's pi waits 15 minutes

**Files:**

- Modify: `spark/src/spark/clients.py`, `spark/tests/test_clients.py`, `website/how-to/pi.md`

**Interfaces:**

- `spark clients pi --write [--http-idle-timeout-ms N]` — with the flag, also merges
  `{"httpIdleTimeoutMs": N}` into `~/.pi/agent/settings.json`: the old file backed up with its
  mode, every other setting kept, a file pi can't read (not JSON, not an object) refused before
  anything is written. Without the flag, `settings.json` is untouched. The Mac's `make clients`
  doesn't change.
- `pi.md`: `agent` runs the deployed CLI against the deployed registry,
  `/opt/local-ai/app/.venv/bin/spark clients pi --write --registry /opt/local-ai/etc/models.yaml
  --http-idle-timeout-ms 900000`; and `agent`'s key, after 2a, comes from secret-files.md's *a new
  client key*, its digest in `client-keys.sha256`.

**Tests** (`spark/tests/test_clients.py`):

- `test_agents_settings_get_the_15_minute_idle_timeout` — no file → `{"httpIdleTimeoutMs": 900000}`.
- `test_other_settings_are_kept_and_backed_up` — `{"theme": "dark"}` at mode 0600 → both keys; the
  backup holds the old text, mode 0600.
- `test_without_the_flag_settings_are_untouched` — a settings file's bytes and time unchanged.
- `test_a_settings_file_that_isnt_an_object_is_refused` — `[]` → refused, naming the file, nothing
  written.
- *(Added 2026-10-15, at Task 34, as built (c1c3fa3), the controller's review:)* beyond the
  interface:
  - `settings.json` is read without following a link and without waiting on a FIFO, and only from a
    regular file. A link there is refused, naming the file, and nothing is written.
  - The flag without `--write` is refused, and nothing is written.
  - The backup and the new file are each written whole into a new file in the same folder, then
    renamed over the old one.
  - `models.json` is still written as before, through a link if one is there: that is on the phase's
    list for its close.
  - A `retry.provider.timeoutMs` in agent's settings, or a project's own `.pi/settings.json`,
    overrides pi's idle timeout. `pi.md` doesn't say so yet: that is on the phase's list for its
    close too.
  - `bootstrap.md` gains one sentence pointing at the command.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail.
- [ ] **Step 2:** `clients.py`; the tests pass; `make test lint`.
- [ ] **Step 3: Docs.** `pi.md`, its blocks run first as you with a temporary `HOME`.
- [ ] **Step 4: Commit.** **On the Spark:**

```bash
git add spark/src/spark/clients.py spark/tests/test_clients.py website/how-to/pi.md
git commit -m "feat(clients): 🤖 spark clients sets agent's pi to wait 15 minutes for a response" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 35 [Spark]: the deploy runbook — the first deploy, its rollback, the engines' log

**Files:**

- Modify: `website/how-to/deploy.md`, `website/how-to/index.qmd`, `website/how-to/updates.md`

**What the runbook gains:**

- *Before the first deploy*: 2a's secret files (secret-files.md) and the values file (`ntfy.md`).
  *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5: the values file and ntfy's headers are optional, and a box without them
  deploys and serves, with `spark status` showing *ntfy not set up (Task 2, Phase 5)*; `ntfy.md`
  sets them up when ntfy comes.)*
- *First deploy*, for a new box: the sockets started before the services.
- *Moving a Phase 1 box to 2a*: Task 38's sequence, word for word, and its rollback to Phase 1's
  layout.
- *When something is wrong*: an engine's lines with `spark logs <model>`, in place of Phase 1's
  `curl` to 9100's `/logs/stream/upstream`, which the front now refuses; `make logs
  s=front|gate|notify`.
- *Every later change*: Task 32's.
- *An urgent fix during a phase's build*: nothing deploys from `phase-2a` before the cutover
  (*Deploys during 2a*); the fix is committed on `main`, deployed from a `main` worktree, pushed
  with Dan's OK and merged into `phase-2a` — the block Task 37 runs, on stand-ins first.
  *(2026-10-16, Dan's decision, at the cutover: and from the cutover until the merge, the other way
  round, committed on `phase-2a` and deployed from its clone; the section gains it.)*
- `updates.md`: a uvicorn or Starlette bump runs `test_protocols.py` and `test_sockets.py` first,
  and `make apply` then restarts in Task 31's order; Dependabot's `spark/` bumps wait while a
  phase is being built (*Dependabot during 2a*).
- *(Added 2026-10-14, at Task 25's review, the controller's ruling:)* **the front starts a stopped
  llama-swap.** The front's unit has `Wants=local-ai-llama-swap.service` (Task 25), so any start
  of the front starts llama-swap too: its restart after a crash, and a connection to 9100 after Dan
  has stopped `local-ai-front.service`, since PID 1 still holds the port. The upgrade-day runbook
  (`updates.md`), and any step in `deploy.md` that keeps llama-swap stopped, say so. ~~To keep it
  stopped, they stop the front's socket too, **on the Spark**, with sudo, since the polkit rule
  doesn't cover sockets (`sudo systemctl stop local-ai-front.socket local-ai-front.service`), and
  start the socket again at the end.~~ *(Corrected 2026-10-15, at Task 35's review, the
  controller's ruling: stopping the front's socket frees 9100, and any account, `agent` included,
  could bind it and receive Dan's clients' requests and keys, so no runbook stops it to keep
  llama-swap down. Nor does `systemctl mask --runtime`: it writes to `/run/systemd/system`, and
  root's copy of the unit in `/etc/systemd/system` comes first (systemd.unit(5)'s load path;
  systemd 255's `unit_file_build_name_map`). They hold llama-swap down with a drop-in,
  `/run/systemd/system/local-ai-llama-swap.service.d/held-down.conf`, holding `[Unit]` and
  `ConditionPathExists=/dev/null/held-down`, a path that can never exist: written, then `sudo
  systemctl daemon-reload`, then `sudo systemctl stop local-ai-llama-swap`; undone by removing it,
  `daemon-reload` and `sudo systemctl start local-ai-llama-swap`; and gone at a reboot, `/run`
  being a tmpfs. A condition that isn't met skips every start, the front's `Wants=` included, and
  fails nothing, so the front keeps 9100. deploy.md has the blocks, under Keeping llama-swap
  stopped, run only on stand-ins, and updates.md's upgrade day and the three model-test runbooks
  use it.)*
- *(Added 2026-10-14, at Task 27's review, the reviewer's M8:)* **deploy.md's two `open-webui.env`
  blocks move off Phase 1's rule.** The block after *If the page refuses even the first signup*,
  which appends the admin's email and password, and the one that removes them still write with `umask
  027` and `chgrp spark` (`0640 root:spark`). Since Task 27, bootstrap makes every secret file
  `0600 root:root` in a folder only root reads, and secret-files.md writes them as root with
  `umask 077` and no `chgrp`. Both blocks change the same way, run on stand-ins first. Until then
  they are harmless in a folder only root reads, and the next bootstrap resets the file.
- *(Added 2026-10-15, at Task 31's review, the controller's ruling:)* **what `make apply` never
  restarts.** The runbook gives the restart for each:
  - **A socket unit**, `local-ai-front.socket`, `local-ai-gate-status.socket` or
    `local-ai-gate-control.socket`. `make install-units` installs a changed one, but apply restarts
    no socket, so it takes its new definition only once it is started again, which needs sudo,
    since the polkit rule excludes sockets, or at the next boot.
  - **A secret read at start**, which apply never sees: `internal-keys.env` (llama-swap's
    `EnvironmentFile=`), `front.key`, `gate.key` and `brake.key` (each unit's `LoadCredential=`),
    the ntfy headers (the gate's, the brake's and the failure notifier's) and `values.env` (the
    gate's, the brake's and the notifier's `EnvironmentFile=`). The notifier runs only when started,
    so it reads its own at each start. The key digests and the key list are `make restart-front`'s
    (Task 31).

**Steps:**

- [ ] **Step 1:** the runbooks; every block in them run first, the sequences with stand-ins for
  `sudo`, `systemctl` and `make` that log their calls, as this plan's own were (*How the command
  blocks were checked*).
- [ ] **Step 2:** `make test lint`; **on the Spark**, `uv run --frozen --project spark spark docs
  check-scenarios`.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add website/how-to/deploy.md website/how-to/index.qmd website/how-to/updates.md
git commit -m "docs(website): 🤖 deploying 2a: the first deploy, its rollback, reading an engine's log" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

## ⇄ Push point — Tasks 1–35 go to GitHub

- [ ] The Spark session runs leak-guards.md's [*Before every push*](../how-to/leak-guards.md#before-every-push)
  with `phase-2a` as `<branch>`; then **Dan OKs the push** (`git push`). `gh run watch`: CI is
  green, and its `tests` job ran the polkit tests that need Node. Task 36 installs the new rule
  only after this run.

***

### Task 36 [Dan]: bootstrap again, and the secret files for 2a

**Files (the session's record):** `changelog.md`, `README.md` (§Current state; §My environment: the
key list), `CLAUDE.md` (*Where that material goes instead*: the key list, `/etc/local-ai/keys.yaml`,
private but not secret); and **[Dan]** the vault's entry note gains it.

- [ ] **Step 1 [Dan, on the Spark]:** `make bootstrap-dry-run`, and read it. Stop the brake and
  llama-swap, which stops every model, since the cache's move refuses while they run:
  `systemctl stop local-ai-brake.service local-ai-llama-swap.service`, which the polkit rule allows
  without sudo. Then `make bootstrap`, with a second SSH session to the box left open until a fresh
  login works afterwards, since bootstrap changes sshd's PAM stack (Task 28; bootstrap.md says so).
  Then start them again: `systemctl start local-ai-llama-swap.service local-ai-brake.service`. The
  stack serves in Phase 1's layout meanwhile, reading the model files through the group.
  *(Added 2026-10-14, at Task 27's review: the move also refuses while any process runs as `spark`,
  in a unit or not, so bootstrap.md's step 3 checks `pgrep -l -u spark` before `make bootstrap`.)*
  *(Added 2026-10-14, at Task 28, as built: "a fresh login" is one of Dan's and one of `agent`'s,
  tested from the Mac before the second session closes. `agent`'s reads 1000 in
  `/proc/self/oom_score_adj`. bootstrap.md's step 4 has both, and how to put
  `/etc/pam.d/sshd` back from the copy the run made in `/var/backups`. Its step 6 checks the hook,
  the drop-in, the line's place, `/etc/cron.deny` and earlyoom's arguments without `--prefer`.)*
  *(Added 2026-10-14, at Task 28's review, M7: from this bootstrap on, earlyoom runs without
  `--prefer`. `main`'s `earlyoom.default` still has it until 2a merges. So any `make doctor` run from
  a `main` worktree fails its *earlyoom* check as well, as expected: an urgent fix deployed from `main`
  before the merge (*Deploys during 2a*), and Task 38's rollback. Nothing else differs because of it.)*
- [ ] **Step 2 [Spark]: Check it.** **On the Spark:**

```bash
getent passwd spark-front spark-pull | cut -d: -f1,7
id -nG spark-front
stat -c '%U:%G %a %n' /var/lib/local-ai/hf /var/lib/local-ai/gate /var/lib/local-ai/launch /var/lib/local-ai/launch/tickets /var/lib/local-ai/launch/started /var/lib/local-ai/launch/refusals /var/lib/local-ai/whisper-tmp /var/lib/local-ai/pull-cache
test -x /usr/local/libexec/local-ai-notify && echo "notifier: installed" || echo "notifier: missing"
test -x /usr/local/libexec/local-ai-agent-oom && grep -c 'local-ai-agent-oom' /etc/pam.d/sshd || echo "agent's OOM hook: missing"
```

  Expected: both users with `/usr/sbin/nologin`; `spark-front spark-users`; `spark-pull:spark 2750
  /var/lib/local-ai/hf`; `spark:spark 750` for the gate's, launch's (and its three folders) and
  whisper's; `spark-pull:spark-pull 750` for the pull's cache; `notifier: installed`; `1`. **[Dan,
  on the Spark]** `sudo stat -c '%U:%G %a' /var/lib/local-ai/hf/tmp; sudo find /var/lib/local-ai/hf
  -type f ! -perm -g=r | head -3; sudo du -sh /var/lib/local-ai/hf; sudo -k` reads `spark:spark 750`
  (left for whisper until the cutover), no file the group can't read, and about 36 GiB *(read 55G on 2026-10-15, as run: the cache had gained `qwen3.8-27b`'s files since this was written, and keeps `qwen3.6-35b-a3b`'s)*. Then `make
  doctor`: its *secrets folder* and *spark's folders* lines pass; the lines that need the cutover
  (the front, the gate, the sockets, the scenarios) fail, as expected until Task 38; the stack
  serves. *(Corrected 2026-10-14, at Task 27's review, the reviewer's M3 and M4: `hf/tmp` reads
  `spark:spark` with `750` or `755`, most likely `755`, since Phase 1's pull made it under systemd's
  default umask, not yet seen; `getent group spark-admin` names Dan alone; and bootstrap.md's step 6
  also lists anything in the cache writable by its group or others, or that the group can't read or
  enter, expecting none.)* *(Corrected 2026-10-15, with Task 33's correction that day: this `make
  doctor` is the clone's, Phase 2a's, and 9100 is still Phase 1's llama-swap. Until that correction,
  its front line, finding `/health` answering 200 and a request without a key 401, went on to send
  `GET /unload` with Dan's key, which Phase 1's llama-swap obeys: every model would have unloaded.
  Since it, doctor first checks that 9100's `/health` answers exactly the front's `{"status":
  "ok"}`. Here it doesn't, so the front line reads *9100 answers as llama-swap does, not as the
  front: …*, nothing after `/health` goes to 9100, and each line that would have sent it something
  fails without sending it, S03's with *nothing sent: …*. They fail as expected until Task 38, with
  the gate's, the sockets' and the scenarios' lines.)*
- [ ] **Step 3 [Dan, on the Spark]:** secret-files.md's 2a steps: the three internal keys, each
  written once to its raw file and to `internal-keys.env`; `client-keys.sha256` from the existing
  client keys; each file `0600 root:root`. Its hash checks print only *match*. Then the key list,
  `/etc/local-ai/keys.yaml`, from `stack/keys.example.yaml`, its names the digests file's, `0640
  root:spark-admin`; ~~`spark doctor`'s *key list* line (as the deployed app can't yet run it, the
  clone's `uv run --frozen --project spark spark doctor`) passes for it~~ doctor's *key list*
  check, run alone, passes for it. *(Corrected 2026-10-15, found on the box that day, read-only,
  before the clone's doctor was run for this step: it wasn't, and nothing was unloaded. The clone's whole doctor is Phase 2a's, and until the
  cutover 9100 is Phase 1's llama-swap. Its front line sent llama-swap's own admin routes with
  Dan's key, `GET /unload` among them, which Phase 1's llama-swap obeys: every model would have
  unloaded. Task 33's correction, the same day, stops that. Before the cutover, though, only the key
  list is checked here, by the command below. It runs that one check and reads two files, the key
  list and the repo's registry, and sends nothing anywhere. It isn't a test run, so `make test`'s
  cap, which `CLAUDE.md` sets for test runs, doesn't apply.)* **On the Spark**, from the clone's
  root:

```bash
uv run --frozen --project spark python -c 'from pathlib import Path; from spark import doctor; from spark.registry import load_registry; c = doctor.key_list(doctor.Probe(Path(".")), load_registry("stack/models.yaml"), None); print(("ok" if c.ok else "FAIL") + " | " + c.detail)'
```

  Expected: `ok | /etc/local-ai/keys.yaml loads: <n> keys, each in one of the registry's key
  groups (dan and agent)`, `<n>` the number of keys in the list. *(Run on 2026-10-15, after Task 36's
  record: it passed.)*
- [ ] **Step 4 [Dan, on the Spark]:** `sudo ls -l /etc/local-ai/secrets`, read aloud by name and
  mode only, never a value: the 2a files, the ntfy headers (Task 2), `llama-swap.env` still there
  for the rollback. *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4
  and 5 swapped, the NAS phase now 5: the ntfy headers aren't there until Task 2 runs, in Phase 5,
  and their absence is expected; secret-files.md's check reports it as *ntfy not set up (Task 2,
  Phase 5)*, Task 27.)*
- [ ] **Step 5: The record and commit.** **On the Spark:**

```bash
git add changelog.md README.md
git commit -m "docs(machine): 🤖 record bootstrap's 2a re-run and the new secret files" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 37 [Spark]: cap_drop for Open WebUI and SearXNG, and SearXNG's request timeout — from main, before the cutover

The web containers run as root on the host's network with Docker's default capabilities, so
either could take 127.0.0.1:900 or 800 and up whenever it is free. So this comes before the
cutover (Dan's decision, 2026-10-07, after the forward-and-back council), and since nothing
deploys from `phase-2a` before then (*Deploys during 2a*), it is made in a `main` worktree,
deployed from there as an urgent fix is, pushed with Dan's OK, and merged into `phase-2a`. It
changes only the Compose file and SearXNG's settings, which Phase 1's stack already renders.

*(Added 2026-10-15, Dan's decision: `main`'s full-context apply for the coder is skipped, since
the cutover replaces the box's config. ~~The box keeps running `qwen3.8-27b` at 163,840 tokens until
the cutover.~~)* *(Corrected the same day, Dan's decision: this task's own deploy from the `main`
worktree, Step 3's `make apply`, deploys `main`'s registry too. `main` is at `e32096c` by then.
So the coder goes to its full 262,144 tokens at Step 3, before the cutover. `make apply-dry-run`
there, before this task's change, read: llama-swap's config changes only in the coder's
`--ctx-size`, 163,840 to 262,144; the registry gains the corrected budget check's notes and
`idle_available_gib`, and the coder's footprint goes from 35 to 41; 10 app files change, from
`main`'s render, registry and clients work since 2026-10-08; and llama-swap and the brake restart.
Root's four units render as installed. Phase 1's `make apply` restarts llama-swap only while no
model is loaded. At the dry run none was, so nothing needs unloading first. A model loaded before
Step 3 makes `make apply` refuse, and then it is unloaded first.)* This task's merge of `main` into `phase-2a` is what carries the coder: `main`'s
registry names `qwen3.8-27b` at 262,144 tokens, while `phase-2a`'s still names
`qwen3.6-35b-a3b`. A trial merge on 2026-10-15 conflicts in `stack/models.yaml` exactly on that
entry, among 12 files. Resolve it to `main`'s `qwen3.8-27b`, keeping `phase-2a`'s own changes
around it: whisper's `--tmp-dir` and Gemma's `--slot-prompt-similarity`. A resolution that keeps
`phase-2a`'s side makes the cutover put the box back on `qwen3.6-35b-a3b`, whose files are still
on disk. Task 38's Step 2 checks the coder's name in the registry before it deploys. Task 42's coder
swap then finds the registry already swapped, and keeps only its measurements and its pull.

**Files** (in the `main` worktree, then merged):

- Modify: `stack/templates/compose.yaml`, `stack/templates/searxng-settings.yml`,
  `spark/tests/test_render.py`, `changelog.md`, `README.md`, `website/architecture.qmd` (both
  labels, built)

**Interfaces:** both services `cap_drop: [ALL]`; `cap_add:` only a capability its container is shown
to need on the box, each with a comment saying what failed without it; SearXNG's
`outgoing.request_timeout` above its slowest engine's measured answer (Phase 1 saw duckduckgo take
2.7 s against 3 s).

**Tests** (`spark/tests/test_render.py`, `main`'s):

- `test_the_web_containers_drop_every_capability` — each service's `cap_drop` is `[ALL]`.
- `test_each_capability_added_back_carries_its_reason` — every `cap_add` entry has a comment on its
  line.
- `test_searxng_waits_longer_than_its_slowest_engine` — `outgoing.request_timeout` is above 2.7.

**Steps:**

- [ ] **Step 1: The worktree.** **On the Spark**, from the `phase-2a` clone:

```bash
git worktree add ../local-ai-main main && git -C ../local-ai-main pull --ff-only
```

- [ ] **Step 2:** in the worktree, the failing tests; run them: they fail.
- [ ] **Step 3:** `cap_drop: [ALL]`, nothing added back yet, and the timeout; the tests pass;
  `make test lint`. **[Dan, on the Spark, in tmux]**, in the worktree: `make apply`; `make
  install-units`; `make apply`.
- [ ] **Step 4: Check it, adding back only on evidence.** **[Dan, on the phone]** the web UI end to
  end: log in, chat, an image, a document's embeddings, speech; and a search. Each failure is read
  in `make logs s=open-webui` or `s=searxng`, and the one capability it names is added back, with
  its reason, then Step 3 again. **On the Spark** (Dan; sudo), neither container can bind a port
  below 1024:

```bash
for c in local-ai-open-webui-1 local-ai-searxng-1; do sudo docker exec "$c" python3 -c 'import socket; socket.socket().bind(("127.0.0.1", 900))' 2>&1 | tail -1; done
sudo -k
```

  Expected: `PermissionError: [Errno 13] Permission denied`, twice.
- [ ] **Step 5: Commit on `main`, push, and merge.** **On the Spark**, in the worktree:

```bash
git add stack/templates/compose.yaml stack/templates/searxng-settings.yml spark/tests/test_render.py \
  changelog.md README.md website/architecture.qmd
git commit -m "feat(stack): 🤖 the web containers drop every capability they don't need" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

  Then *Before every push* with `main` as `<branch>`, and **Dan OKs** `git push origin main`. Back
  in the `phase-2a` clone, **on the Spark**: *(Added 2026-10-15, at Task 35's review, the
  controller's ruling: first `git diff --stat HEAD...main -- .github/workflows`. If it lists
  anything, ~~the merge is made on the Mac, since~~ the Spark's token can't push a branch that brings
  in a `.github/workflows/` change (`CLAUDE.md`'s Building it)~~: `main` is pushed from the Spark
  with Dan's OK as above, the worktree removed, and the merge made on the Mac, which takes
  `phase-2a` as at any switch~~. It applies today: `origin/main` has changed `publish-website.yml`
  since 2a branched. deploy.md's urgent-fix section says the same. Today's merge of `origin/main`,
  tried in a scratch clone at Task 35, also conflicted in twelve files, not only the four below.)*
  *(Corrected 2026-10-15, Dan's decision: one route for this merge and the closing one, plan.md's
  *Closing 2a* route. The Spark session makes the merge here, resolves every conflict and runs 2a's
  tests, as below, then commits it **without pushing**. **On the Mac**, the merge commit is
  fetched from the Spark over SSH, the scan before every push runs, and the Mac pushes `phase-2a`.
  Since this is now the first merge of `main` into `phase-2a`, it also does what *Closing 2a*
  describes for the closing merge:*
  - *`website/architecture.qmd`'s opening keeps both sides: `main`'s opening, then 2a's sentence on
    a built part that a later phase changes, then `main`'s *The overview* section with its include;*
  - *the same merge commit brings `website/_overview.qmd`'s labels up to 2a's phases, as Closing
    2a lists them;*
  - *`stack/models.yaml` is resolved to `main`'s `qwen3.8-27b`, as noted above;*
  - *on the Mac, before the push, `make docs` passes, `check-scenarios` included, and the overview
    reads right on the home page and the Architecture page.*

  *The closing merge at 2a's end then brings in only what `main` has gained since, by the same
  route.)*

```bash
git merge --no-ff main -m "chore(repo): 🤖 merge main's cap_drop into phase-2a" -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
git worktree remove ../local-ai-main
```

  The merge can conflict in four files, since `phase-2a` changes each of them too (a stand-in merge
  at 65edda5 conflicted in the first two; the plan review's council-fix check, 2026-10-07). Resolve
  each, **on the Spark**, before committing:
  - `changelog.md`: keep both entries, `main`'s `cap_drop` entry and `phase-2a`'s, newest first.
  - `website/architecture.qmd`: keep `phase-2a`'s text and diagrams, and make the `cap_drop` part
    that `main` built read as built (solid, not planned), so the page stays true.
  - `README.md`: keep both sides' lines in §Current state (likely only once ~~Tasks 2 and 36 have~~
    Task 36 has run; Task 2 runs in Phase 5 since 2026-10-14).
  - `spark/tests/test_render.py`: keep both sides' tests.

  Then stage those files by name, finish the merge without editing its message, and run the tests:

```bash
git add changelog.md website/architecture.qmd README.md spark/tests/test_render.py
git commit --no-edit
make test lint
```

  With no conflict, `git merge` commits by itself and only `make test lint` is needed.

***

### Task 38 [Spark]: the cutover — the front, the gate, llama-swap on 900

**Files (the record):** `changelog.md`, `README.md` (§Current state; §Conventions if a rule
changes), `CLAUDE.md` (the gotchas *Never reload llama-swap while models are loaded* and the
reserve: 2a's half built and running, with the date; and README §Conventions with it),
`website/architecture.qmd` (the front, the gate, the three sockets, the notifier, llama-swap at
900, the engines at 800 and up, the brake's idle-first order, ~~and the edges from the gate, the
brake and the notifier to ntfy,~~ all solid; *2026-10-14, Dan's decision: ntfy optional, moving with
the NAS phase; Phases 4 and 5 swapped, the NAS phase now 5: ntfy, the phone's alerts and the edges
into ntfy stay dashed, labelled Phase 5, unless Task 2 has run by then*), `website/design/plan.md` (*Anyone on the box can take
127.0.0.1:9100* closed as built; *To verify*: the engines bind below 1024 with the capability they
inherit, and the gate receives each caller's uid; a Revisions line), `website/how-to/deploy.md`
(only what the cutover corrects)

- [ ] **Step 1: The rollback, before anything moves.** If the cutover can't be fixed in place, the
  way back is Phase 1's layout, llama-swap on 9100 with `llama-swap.env`'s client keys and Phase
  1's brake key, both still on the box (Task 36). Check that `main` renders it. **On the Spark:**

```bash
d=$(mktemp -d) && git worktree add "$d/main" main && (cd "$d/main" && uv run --frozen --quiet --project spark spark render --out "$d/out") && grep -h -e '-listen' -e 'EnvironmentFile' "$d/out/systemd/local-ai-llama-swap.service"; git worktree remove --force "$d/main"
```

  Expected: `render: 8 files → …`, then `EnvironmentFile=/etc/local-ai/secrets/llama-swap.env` and
  an `ExecStart` ending `-listen 127.0.0.1:9100`.

  The rollback itself, only if it comes to that. **On the Spark** (Dan; sudo asks twice: ~~for the
  first line, and again at `make install-units`, after `sudo -k`~~ at `make install-units`, and
  again at the `disable` line, since `make install-units` ends with `sudo -k`). *(Added 2026-10-15,
  at Task 35's review, the controller's ruling: run it a line at a time, never pasted whole, or the
  next line is read as sudo's password or as `make install-units`' answer. If `git worktree add`
  fails, a `../local-ai-rollback` left from an earlier try among the causes, stop there: `cd` can
  still land in that old folder, or fail and leave the shell in the `phase-2a` clone, and the ~~three~~
  `make` lines must run only in a fresh `main` worktree. The first case was seen on stand-ins at
  Task 35; deploy.md says so.)*

```bash
git worktree add ../local-ai-rollback main
cd ../local-ai-rollback
make apply
make install-units
sudo systemctl disable --now local-ai-front.service local-ai-front.socket local-ai-gate.service local-ai-gate-status.socket local-ai-gate-control.socket
sudo -k
make apply-now
```

  Then, at once, **on the Spark**, start llama-swap and the brake, which `main`'s `make apply-now`
  doesn't: it restarts only what runs. After a rollback from Step 4 both are stopped, and 9100 has
  been free since that stop; after one from later they run, and this does nothing:

```bash
systemctl start local-ai-llama-swap.service local-ai-brake.service
```

  *(Changed 2026-10-15, at Task 35's review, the controller's ruling. The block's `disable` line came
  first, before the worktree, `main`'s `make apply` and `make install-units`, so 9100 stayed free
  for minutes, through `make install-units`' review: any account could have taken it, and Open WebUI
  sends its key there. `main`'s units now go in first, and the `disable` line and `make apply-now`
  follow each other, so the port is free for the seconds `make apply-now` takes to restart
  llama-swap. The block had no start line either: `main`'s `make apply-now` restarts only active
  units (its apply.py, "apply starts nothing"), so after a failed Step 4 it left llama-swap and the
  brake stopped, and 9100 free. The reordered block and the start line ran on stand-ins that log
  their calls; deploy.md's copies are byte-identical.)*

  Then `make doctor` from that worktree passes every one of Phase 1's fifteen checks but *secrets
  folder*, which reports `root:root 700`, as 2a's bootstrap left it (Task 36), and is expected
  (and *earlyoom* too, if Task 28's ruling changed `earlyoom.default`, since Phase 1's file then
  differs from the running arguments); a plan revision says what failed. *(It did, 2026-10-14:
  Task 28 took `--prefer` out of `earlyoom.default`, so the rollback's doctor fails *earlyoom* as
  well, as expected: none of the rollback's steps touches earlyoom, which keeps 2a's arguments.)*
  *(Corrected 2026-10-15, at Task 35's review: it passes them only once llama-swap and the brake
  run. Without the start line, after a failed Step 4, its units, llama-swap and end-to-end checks
  failed too. The rollback leaves 2a's bootstrap and secret files in place: the two accounts, the
  PAM hook, `agent`'s drop-in and cron line, earlyoom without `--prefer`, the polkit rule, 2a's
  units disabled, the internal keys, the digests and the key list, and the cache, `spark-pull`'s,
  so no `make pull` from `main`; deploy.md lists them.)* *(Added 2026-10-15, with Task 33's
  correction: that worktree's doctor, `main`'s, never the `phase-2a` clone's. After a rollback 9100
  is Phase 1's llama-swap again. Until that correction, 2a's front line sent it `GET /unload` with
  Dan's key, which it obeys: every model would have unloaded. Since it, 2a's doctor finds 9100
  answering as llama-swap does, fails its front line, and sends 9100 nothing after `/health`.)*

  *(Added 2026-11-09, Task 44k, from the usage meter's Task 44h:)* after the rollback, **on the
  Mac**, OpenCode and Hermes Agent need their providers back on `SPARK_API_KEY`, since Phase 1's
  llama-swap doesn't know the keys they have of their own:

```bash
uv run --frozen --project spark spark clients opencode --write --key-env SPARK_API_KEY
```

```bash
uv run --frozen --project spark spark clients hermes --write --key-env SPARK_API_KEY
```

  Then restart both (`opencode service restart`; start Hermes again). deploy.md's copies are
  byte-identical, and its list of what the rollback leaves names the usage and gate-ledger folders
  too.

- [ ] **Step 2:** `make apply`. Expected: it lists root's ten new or changed unit files (the
  compose unit is unchanged), stages them, and stops, before it asks the gate anything (Task 32),
  since no gate runs yet. *(Added 2026-10-15, with Task 37's note on the coder:)* before this
  step, check the coder the cutover will deploy, from the clone, **on the Spark**:
  `grep -c 'qwen3.8-27b' stack/models.yaml; grep -c 'qwen3.6-35b-a3b' stack/models.yaml`.
  Expected: at least `1`, then `0`. Anything else means Task 37's merge kept `phase-2a`'s old
  coder. Stop, and resolve `stack/models.yaml` to `main`'s `qwen3.8-27b` before going on.
- [ ] **Step 3 [Dan, on the Spark]:** `make install-units`. Read every file it shows: they are what
  root will run. It installs root's copies and enables the sockets and the services, and starts
  nothing new. Step 4 follows at once, with no reboot between: a boot now would start the front
  and the gate against Phase 1's app, the front's socket and Phase 1's llama-swap both wanting
  9100.
- [ ] **Step 4 [Dan]: the cutover, its deploy.** **On the Spark:**

```bash
systemctl stop local-ai-brake.service local-ai-llama-swap.service
make apply
```

  Stopping llama-swap stops every model and frees 9100; `make apply` then deploys the config, the
  registry and the app with nothing to wait for (Task 32). Expected: it deploys, and exits 0.
  Anything else — render or validation refusing, `uv sync` failing, the network dropping — leaves
  Phase 1's app deployed under the new units root now holds: stop here, and run Step 1's rollback,
  which restarts Phase 1's llama-swap. *(Corrected 2026-10-15, at Task 35's review: it starts
  llama-swap and the brake only with its start line, added that day, since `main`'s `make
  apply-now` starts nothing. Run it at once: 9100 is free from this step's stop.)*
- [ ] **Step 5 [Dan]: the cutover, its start**, only after Step 4 exited 0. **On the Spark** (Dan;
  sudo asks once). *(Added 2026-10-15, at Task 35's review, the controller's ruling: a line at a
  time, never pasted whole, or the next line is read as sudo's password.)*

```bash
sudo systemctl start local-ai-front.socket local-ai-gate-status.socket local-ai-gate-control.socket
sudo -k
systemctl start local-ai-llama-swap.service local-ai-gate.service local-ai-front.service local-ai-brake.service
```

  The front's socket takes 9100, and the gate loads the residents one at a time. The polkit rule
  lets you stop and start the services without sudo; only the sockets need it, and `sudo -k` drops
  it before anything else runs, so the clone's own code never runs with sudo's credential cached
  (*Lessons from Phase 0*). 9100 is free from Step 4's stop until the socket starts, the cutover's
  one window.
- [ ] **Step 6 [Spark]: Check it.** `make doctor` passes every line. `make status` reads as the
  plan's layout. `make logs s=gate` shows the residents loading one after another. *(Added
  2026-10-15, at Task 35's review: run `make doctor` once `make status` shows the residents loaded.
  Straight after Step 5 its end-to-end line fails while the embeddings model is still loading,
  since doctor loads nothing, Task 33.)*
  *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5. Unless Task 2 has run, which it won't have in 2a: `make doctor` passes every
  line but `ntfy`, which reads `WARN  ntfy: not set up (Task 2, Phase 5)` and fails nothing (Task
  33); `make status`'s `health` row reads `ntfy not set up (Task 2, Phase 5)` (Task 29); `make logs
  s=gate` holds ~~its one line that ntfy isn't set up, and no other ntfy line~~ the line it logs at
  its start, `ntfy isn't set up for the gate (NTFY_URL or NTFY_TOPIC_GATE isn't set: the values
  file gives both): no notification reaches the phone, …`, then one `notify: a <type> notification
  wasn't sent: ntfy isn't set up for the gate (…)` warning for each notification it would have
  sent, `load_started`, `loaded` and `refused` among them; and the gate, the
  brake and the notifier's units started with neither the values file nor a header file there,
  the system-unit check Task 25 left for this step.)* *(Corrected 2026-10-16, at the cutover: the
  gate logs what *ntfy is optional until Task 2* says, once that ntfy isn't set up, and then each
  notification failing as ntfy out of reach does. "No other ntfy line" was never what Task 19 built.
  `deploy.md`'s Step 6 had the same words, and is corrected with this.)*
  *(Added 2026-10-14, at Task 24's review, the controller's ruling:)* llama-swap's keys under its
  sandbox, checked here first as a system unit.
  Its unit reads `EnvironmentFile=/etc/local-ai/secrets/internal-keys.env` while
  `InaccessiblePaths=/etc/local-ai/secrets` hides that folder. systemd.exec(5) says environment
  files are read from the service manager's own file system, before any bind mounts, but a user
  unit can't apply that sandbox on this box (`kernel.apparmor_restrict_unprivileged_userns = 1`),
  so nothing has run it. This step confirms llama-swap read its three keys: a call through the
  front with a client key is answered, not a 401 (the front forwards it with its own internal key:
  pi's and the web UI's answers below are such calls), and the gate's own key reaches `/running`
  (`make status` shows the residents' states, which the gate reads there, and `make logs s=gate`
  holds no 401 from llama-swap). *(Added the same day, at Task 24's review, the controller's
  ruling:)* The brake's key is checked too: its start check, which asks llama-swap's `/running`
  once with its own key, passed, as `make status`'s ~~brake line (*llama-swap took its key at …*)~~
  *health* row (`brake ok (key checked …)`) and `make doctor`'s *stack units* line (`… llama-swap
  took the brake's key at …`) show. *(Corrected 2026-10-15, at Task 35's review, the controller's
  ruling: 2a's `spark status` shows the brake in its health row, in those words, since Task 29;
  the words this gave are doctor's.)* Above the warn line the brake calls llama-swap for
  nothing else, so a wrong key would otherwise stay silent until the brake has to act. If any of the
  three keys fails its check, the cutover stops there (Step 8). *(Added 2026-10-14, at Task 25's
  review, the controller's ruling:)* the units' accounts, sockets and sandboxes, checked here first
  as system units. A user unit on this box couldn't apply them: `ProtectSystem=` and `PrivateTmp=`
  were accepted there but not applied, and `PrivateDevices=`, an empty `CapabilityBoundingSet=`,
  `DynamicUser=` and `User=` were refused (Task 25's report). **On the Spark**, read each against
  its unit file:
  - `systemctl show -p User,Group,SupplementaryGroups` for each service: `spark-front`,
    `spark-front` and `spark-users` for the front; `spark` and `spark`, with no supplementary group
    set, for the gate, the brake, llama-swap and the drill; `spark-pull` and `spark-pull`, none set,
    for the pull. For the notifier,
    `systemctl show -p DynamicUser local-ai-notify@local-ai-gate.service.service` reads `yes`: an
    instance's name, since systemd 255 refuses `systemctl show` for a template's.
  - `stat -c '%U:%G %a'` for each socket: `spark:spark-users 660` for
    `/run/local-ai/gate-status.sock`, and `root:spark-admin 660` for
    `/run/local-ai/gate-control.sock`.
  - `systemctl show -p IPAddressDeny,IPAddressAllow` for the front's socket and service: each
    reads `IPAddressAllow=127.0.0.0/8 ::1/128` and `IPAddressDeny=0.0.0.0/0 ::/0`, which is how
    systemd 255 shows `localhost` and `any` (read on this box, from a transient user unit).
  - `systemd-analyze security` for the front and the gate, its live overall exposure recorded
    here. The offline baseline, read from the rendered files at Task 25 (`systemd-analyze security
    --offline=true`, this box's systemd 255), is 4.7 (OK) for the front and 8.3 (EXPOSED) for the
    gate.

  If an account, a socket or an IP list differs from its unit file, or a live exposure is more
  than 0.5 above its offline baseline, the cutover stops there for review (Step 8). *(The stop
  condition for the exposure was made explicit 2026-10-14, at Task 25's review, the controller's
  ruling.)* Then
  the listening ports, numbers only. **On the Spark:**

```bash
ss -Hltn | awk '{print $4}' | sed 's/.*://' | sort -n | uniq | tr '\n' ' '; echo
```

  Expected among them: 800, 801, 803, 900 and 9100, and no 5800: llama-swap gives ports by the
  models' sorted names, so Gemma has 800, the embeddings 801 and whisper 803, and 802 is the
  coder's once it loads. `make logs s=front` holds no key, header or body. A request for a made-up
  model, with Dan's key on curl's stdin. **On the Spark:**

```bash
curl -s -H @- -H 'Content-Type: application/json' -d '{"model":"no-such-model","messages":[{"role":"user","content":"hi"}]}' http://127.0.0.1:9100/v1/chat/completions <<<"Authorization: Bearer $SPARK_API_KEY"; echo
```

  Expected: a 404 body with `model_not_found`'s words, listing the models. **[Dan, on the Mac]**,
  through `make tunnel`, pi answers. **[Dan, on the phone]**, the web UI chats, searches and
  transcribes. Bare `spark` on Dan's `PATH`, as `deploy.md` gives it (Task 30), used by the tasks
  after this one. **On the Spark:**

```bash
mkdir -p ~/.local/bin && ln -sf /opt/local-ai/app/.venv/bin/spark ~/.local/bin/spark && command -v spark
```

  Expected: `~/.local/bin/spark`, spelled out as a full path.

  *(Added 2026-10-08, the controller's ruling, at Task 14's re-review:)* ntfy's rate limit against the gate's queue. Task 2 read ntfy's
  per-visitor request limit (by default a burst of 60, then one request per 5 s). The gate's publish
  queue holds up to 100, so a full queue flushing after an outage would draw 429s past the burst: the
  lows and defaults past it lost, and each high one sent late as *refused*. If the limit the NAS runs
  would clip a flush, the fix is a Compose variable on the NAS, decided then with Dan, and recorded.
  *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5. This check, and the queue's flush it guards, run here only if Task 2 has run;
  in 2a it won't have, so both move to Task 2, in Phase 5, and this step checks the *ntfy not set
  up* lines above instead.)*
- [ ] **Step 7 [Dan, as `agent`]: what `agent` can't do.** `sudo -iu agent` on the Spark, then, while
  **[Dan]** runs `systemctl restart local-ai-front.service` in another terminal. **On the Spark, as
  `agent`:**

```bash
python3 -c '
import socket, sys, time
port, won = int(sys.argv[1]), 0
for _ in range(300):
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", port))
        won += 1
    except OSError:
        pass
    finally:
        s.close()
    time.sleep(0.1)
print(f"bound {port} {won} times in 30 s")' 9100
```

  Expected: `bound 9100 0 times in 30 s`. The same block with `900` in place of `9100`, while
  **[Dan]** restarts llama-swap: `bound 900 0 times in 30 s`. Then, still as `agent`:
  `/opt/local-ai/app/.venv/bin/spark status` answers through the status socket;
  `/opt/local-ai/app/.venv/bin/spark make-room --done` is refused at the socket, saying who may; a
  request to `http://127.0.0.1:9100/unload` with `agent`'s key reads `route_not_served`'s words;
  the same key at `http://127.0.0.1:900/running` gets 401. (A key goes to curl on stdin, never its
  command line, as Phase 1's Global Constraints say.)
- [ ] **Step 8: Stop and ask Dan** if any check fails: whether it is fixed in place or the rollback
  (Step 1) runs is his call, and a plan revision records it.
- [ ] **Step 9: The record and commit.** **On the Spark:**

```bash
git add changelog.md README.md CLAUDE.md website/architecture.qmd website/design/plan.md website/how-to/deploy.md
git commit -m "docs(machine): 🤖 the front, the gate and llama-swap on 900 are serving" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 39 [Spark]: a cold boot under llama-swap's sandbox

**Files (the record):** `changelog.md`, `README.md`, `website/design/plan.md` (*To verify*:
`NoNewPrivileges=` and `CapabilityBoundingSet=` from a cold boot; a Revisions line); and, only if an
engine can't load `nvidia-uvm`, `stack/host/bootstrap.sh` and `spark/tests/test_bootstrap.py`
(`nvidia-uvm` in `/etc/modules-load.d/`, test first).

- [ ] **Step 1 [Dan, on the Spark]:** power the box off and on (`sudo poweroff`, then the power
  button), so nothing from the last boot has `nvidia-uvm` loaded.
- [ ] **Step 2: Check it.** **On the Spark:**

```bash
lsmod | grep -c '^nvidia_uvm'
pgrep -u spark -x 'llama-server|whisper-server' | sort -n | tr '\n' ' '; echo
nvidia-smi --query-compute-apps=pid --format=csv,noheader | sort -n | tr '\n' ' '; echo
echo "nvidia-cdi-refresh done at $(systemctl show -p ExecMainExitTimestampMonotonic --value nvidia-cdi-refresh.service) us, llama-swap started at $(systemctl show -p ExecMainStartTimestampMonotonic --value local-ai-llama-swap.service) us"
```

  Expected: `1`; the same pids on the second and third lines, so every engine runs on the GPU, not
  on the CPU, which llama.cpp falls back to without `nvidia-uvm`; and, since Task 24's `After=`,
  `nvidia-cdi-refresh.service` done before llama-swap started, both a few seconds after boot. The
  record says which unit loaded `nvidia-uvm`. Then `make status`: the three residents loaded, one
  after another (`make logs s=gate`); `make doctor` passes. If a resident failed to start for want
  of `nvidia-uvm` (`spark logs <model>`), bootstrap loads it at boot: write that change test first,
  **[Dan]** re-runs `make bootstrap`, and this task runs again.
- [ ] **Step 3: The record and commit.** **On the Spark:**

```bash
git add changelog.md README.md website/design/plan.md
git commit -m "docs(machine): 🤖 record a cold boot under llama-swap's sandbox" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

  (With `stack/host/bootstrap.sh` and its test, if Step 2 changed them.)

***

### Task 40 [Spark]: the drills' memory hog, and agent's OOM score, tested as agent

**Files:**

- Create: `stack/measure/hog.py`, `spark/tests/test_hog.py`
- Modify (the record): `changelog.md`, `README.md`, `website/design/plan.md` (*`agent`'s own GPU
  jobs are outside the gate*: resolved in 2a, or moved to 2b, with a Revisions line);
  `website/scenarios/s06-agent-gpu-step.md` only if it moves.

**Interfaces:** `hog.py`, PEP 723 (Python ≥3.12, no dependencies), run with `uv run`: the one way
the drills lower memory (Tasks 40, 47, 48 and 50), sized from `MemAvailable` read at the time,
never a fixed size (the controller's ruling, 2026-10-07).

- `main(argv)` with `--leave` (GiB, required: the `MemAvailable` it brings the box down to, ~~never
  below~~ *within a step above it, though other processes can still take memory below it, and the
  floor is the guard: 2026-10-16, below*), `--floor` (GiB, default 24: the reserve, 4 above the
  brake's line; a `--leave` under it is refused, exit 2), `--step-gib` (0.25), `--pause-s` (2.5)
  and `--hold-s` (how long it holds at `--leave` before it frees everything and exits 0).
- `grow(read_available, take, free_all, *, leave_gib, floor_gib, step_gib, pause_s, sleep) ->
  Result(held_gib, stopped: "leave" | "not_reflected" | "floor", detail)` *(and `"under_leave"`,
  2026-10-16: below)* — before each step it
  re-reads `MemAvailable`, and stops growing when that, less a step, would pass under `--leave`; a
  step is anonymous memory with every page written; after each, it re-reads every 250 ms, for up
  to 5 s, until `MemAvailable` has fallen since its start by at least 90% of all it holds, and
  otherwise frees everything and stops `not_reflected`, exit 3. While it holds, a reading under
  `--floor` frees everything at once and stops `floor`, exit 3. It prints each step's total and
  `MemAvailable`, and frees everything on every way out, Ctrl-C and SIGTERM included *(and SIGHUP
  and Ctrl-Z, 2026-10-16: below)*.
- The pace: 0.25 GiB every 2.5 s is 0.1 GiB/s, and one step inside the rate watch's 2 s window reads
  as under 0.2 GiB/s, which Task 23's watch ~~(10 s ahead, the brake at 20) takes for a breach only
  under 22 GiB available, below the floor~~ never takes for a breach: it acts only on a fall of
  `brake.MIN_FALL_GIB`, 1.5 GiB, within its window, and one step falls 0.25 GiB *(corrected
  2026-10-14, the controller's ruling, at Task 23's re-review; the controller's ruling at Task 23's review first added this beside the
  struck clause)*. So a drill trips the brake only where it raises the brake's thresholds on
  purpose (Task 48). Its pace test reads `MIN_FALL_GIB` too, through `predict_breach`'s default.
- *(2026-10-16, the controller's rulings at Task 40's two reviews, as built in `16ce2e4`, `5151e9f`
  and the commit after them:)*
  - **The floor can only be raised** (`16ce2e4`): a `--floor` under 24 is refused, exit 2, nothing
    taken, as a `--leave` under the floor is. Every drill leaves 24 or more.
  - **The pace can only be slowed:** a `--step-gib` over 0.25 or a `--pause-s` under 2.5 is
    refused, exit 2, nothing taken. The pace test checks only 0.25 GiB steps 2.5 s apart against
    the rate watch, and a bigger step or a shorter pause could read to it as a fall.
  - **`--leave`:** the hog stops anywhere within a step above it, and other processes can still
    take memory below it; the floor is the guard. `MemAvailable` already under `--leave` at the
    start takes nothing and stops `under_leave`, exit 3; at `--leave` or within a step above it,
    nothing is taken, exit 0.
  - **The floor's reading:** while it holds anything, the hog reads `MemAvailable` every 0.25 s:
    after a step, through each pause, which it sleeps in 0.25 s slices, and through the
    hold. A reading under the floor frees everything at once.
  - **Every way out:** SIGHUP (exit 129) and Ctrl-Z (SIGTSTP, exit 148) free everything, as Ctrl-C
    (130) and SIGTERM (143) do. Ctrl-Z ends the hog rather than pausing it, since a paused hog
    would hold its memory with nothing watching the floor. Under `uv run`, Ctrl-Z also stops uv
    itself (measured on the box, uv 0.12.18): `fg` lets it exit, 148, or `kill %1` ends it, and
    the memory is freed either way. uv forwards SIGINT, SIGHUP and SIGTERM, so a signal sent to
    the process group reaches the hog twice; a second signal while it frees is ignored. An error
    (an allocation refused, `/proc/meminfo` unreadable) frees everything and exits 1. `--help`
    lists the exit codes.
  - **`--hold-s` defaults to 3600 s,** an hour, so a hog left running ends by itself (the first
    build's choice, 8e84530, not a review's ruling). S03 and S05 give none and end it with Ctrl-C.

**Tests** (`spark/tests/test_hog.py`, the script loaded from its path, a stand-in reader and
allocator):

- `test_it_stops_at_leave` — `MemAvailable` from 74, falling with each step taken, `--leave 48` →
  26 GiB held, stopped `leave`.
- `test_a_leave_under_the_floor_is_refused` — `--leave 20` → exit 2, nothing taken.
- `test_a_step_that_doesnt_show_stops_it` — the reading not falling after the third step →
  `not_reflected`, exit 3, every step freed.
- `test_a_fall_under_the_floor_while_it_holds_frees_everything` — holding, then a reading of 23 →
  `floor`, exit 3, everything freed.
- `test_it_frees_everything_on_any_way_out` — an exception, `KeyboardInterrupt` and SIGTERM at step
  5 → each step freed.
- `test_its_pace_stays_under_the_rate_watch` — the default step and pause, readings every 250 ms
  from 74 down to the floor, through Task 23's `predict_breach` with `brake.FALL_WINDOW_S`,
  `brake.UNLOAD_LEAD_S` and the registry's `brake_gib` → never true; so Task 47's new constants
  re-check it (`brake.MIN_FALL_GIB` among them, `predict_breach`'s default: added 2026-10-14, the
  controller's ruling, at Task 23's review).
- *(Added 2026-10-16, at Task 40's two reviews, as built.)* The six gained cases: a step that
  shows a second late (with the first build, 8e84530); a `--floor` under 24, and a `--leave` under a raised floor; a fall seen
  right after a step, in a pause, and while it holds, each read within 250 ms; SIGHUP and Ctrl-Z
  among the ways out. Five more: `test_a_faster_pace_is_refused`,
  `test_nothing_is_taken_at_or_under_leave`, `test_its_help_lists_every_exit_code`,
  `test_a_second_signal_while_it_frees_changes_nothing`, and `test_its_memory_is_resident_and_freed`,
  the one test that takes real memory: 4 MiB through the script's own allocator, refusing any
  bigger mapping. The pace test's control, a hog fifty times as fast that the watch does catch,
  runs through `grow`, since `main` refuses that pace.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail.
- [ ] **Step 2:** the script; the tests pass; `make test lint`. Commit. **On the Spark:**

```bash
git add stack/measure/hog.py spark/tests/test_hog.py
git commit -m "feat(stack): 🤖 one memory hog for the drills, sized from MemAvailable" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

- [ ] **Step 3 [Dan, as `agent`]:** `agent`'s tmux server outlives a login, so one started before
  Task 36's bootstrap keeps the old score in every pane. With Dan's OK — it ends `agent`'s
  sessions — `tmux kill-server` as `agent`; then a fresh login (`ssh brightroar-agent` from the
  Mac), and a new tmux. **On the Spark, as `agent`**, outside tmux and then inside it:

```bash
cat /proc/self/oom_score_adj
python3 -c 'v = int(open("/proc/self/oom_score_adj").read()); f = open("/proc/self/oom_score_adj", "w"); f.write(str(v - 1)); f.close(); print("now", open("/proc/self/oom_score_adj").read().strip())' 2>&1 | tail -1
```

  Expected: Task 28's value, then `PermissionError: [Errno 13] Permission denied`. ~~(As you, today,
  the second line succeeds: an ordinary process may lower its own score until root sets a floor.)~~
  *(Corrected 2026-10-16, checked as Dan that day. The block's second line was
  ~~`python3 -c 'v = int(open("/proc/self/oom_score_adj").read()); open("/proc/self/oom_score_adj", "w").write(str(v - 1))' 2>&1 | tail -1`~~,
  which can't show a refusal: CPython makes the buffered write only as it finalizes the file, and
  outside dev mode it drops an error from that close silently. As Dan, writing -500 that way exited
  0 with no output. The line above closes the file itself, then reads the score back. And as Dan a
  lowering is refused too: an unprivileged process can't go below its `oom_score_adj_min`, the
  value root last set for it, which is 0 for Dan's login, his score.
  Raising succeeds: the corrected line, with `v + 1`, printed `now 1`.)*
  Inside tmux, also the server's own. **On the Spark, as `agent`**, in tmux:

```bash
cat "/proc/$(tmux display -p '#{pid}')/oom_score_adj"
```

  Expected: Task 28's value.
- [ ] **Step 4 [Dan, on the Spark]: a job of `agent`'s, against earlyoom.** `agent` can't read
  your clone, so leave it a copy it can. **On the Spark**, as you:

```bash
d=$(mktemp -d) && chmod 755 "$d" && install -m 644 stack/measure/hog.py "$d/hog.py" && echo "$d"
```

  Then, **as `agent`**, in tmux: `uv run --no-project <that folder>/hog.py --hold-s 300 --leave
  <N>`, with N the `MemAvailable` that `grep MemAvailable /proc/meminfo` reads just before, in
  GiB, less 12 (about a tenth of memory). While it holds, **[Dan, on the Spark]** (sudo) runs
  Phase 0's earlyoom dry run (phase-0.md, Task 11 Step 2: `sudo earlyoom --dryrun -r 1 -M …`, its
  `-M` above the box's free memory so earlyoom believes it must act), with the `--prefer` and
  `--avoid` that `stack/host/earlyoom.default` holds now, for about five seconds, then Ctrl-C and
  `sudo -k`. Expected: the process it would kill is the hog, `agent`'s, and no engine. Then Ctrl-C
  in `agent`'s pane (the hog frees everything), and, as you, `rm -r` the folder. *(2026-10-14, Task
  28, the controller's ruling: `earlyoom.default` has no `--prefer` from then on, so the dry run
  takes its `--avoid` alone. A hog of about 12 GiB at 1000 scores about 1392, against 1344 for the
  coder's engine at 2% of RAM; the script's comment has the arithmetic.)* *(2026-10-16, at Task 40:
  12 GiB exactly scores 1391; 1392 is a tenth of RAM, 12.16 GiB. The hog stops within a step above
  `--leave`, so at `MemAvailable` less 12 it holds at most 12 GiB and scores about 1390 to 1391,
  still about 47 above the coder's engine.)*
- [ ] **Step 5: Stop and ask Dan** if either check fails: whether Task 28's hook comes out in a
  revert commit, and the item moves to 2b with a plan revision, is his call, since a check run in
  a tmux server older than the hook reads a working hook as a broken one.
- [ ] **Step 6: The record and commit.** **On the Spark:**

```bash
git add changelog.md README.md website/design/plan.md
git commit -m "docs(machine): 🤖 agent's processes carry a root-set OOM score" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 41 [Spark]: the CUDA-allocatable ceiling, carefully

*(2026-11-09, Dan's decisions; [the speech service's design](speech-service.md), constraint 4: this
task runs with `make speech` stopped, as do Tasks 43, 44, 45 and 47 to 50.)*

*(2026-11-09, Dan's decision; plan.md's Revisions: from the next deploy the stack's reserve is 17, the
brake's line 14 and the warn line 21. This script keeps its own floor of 24, so it still stops about
93 GiB in, and the *at least* in Step 4 stands. Its default is the drills' floor now, not the stack's
reserve, in its words and its tests. Run after the deploy it never passes the warn line, so it sends no
`memory_warning`; the lines below that say it sends one, at 28, are as written before that date.)*

**Files:**

- Create: `stack/measure/cuda_ceiling.py`, `spark/tests/test_cuda_ceiling.py`
- Modify: `stack/models.yaml` (`allocatable_gib`, `allocatable_measured`), `website/design/plan.md`
  (rule 9's ceiling; *To verify* resolved; a Revisions line), `CLAUDE.md` (the gotcha's "to be
  measured"), `README.md` (§Hardware, where it gives the ceiling), `cosmicbboy-local-ai.md` (a claim
  this measures, `[adapted]` to `[verified]`, and no other), `changelog.md`
- *(The controller's rulings of 2026-10-16, at the script's review, written 2026-11-09:)* Modify:
  `spark/tests/test_hog.py`, for the same test of the hog's reader that this task's reader gets.

**Interfaces:** `cuda_ceiling.py`, PEP 723 (Python ≥3.12, no dependencies), run with `uv run`:
`main(argv)` with `--lib` (default `/opt/local-ai/bin/llama.cpp/b11146/libcudart.so.13`),
`--reserve` (default 24), `--step-gib` (0.25) and `--pause-s` (2.5); `measure(cuda, *,
read_available, reserve_gib, step_gib, pause_s, sleep) -> Result(allocated_gib, stopped: "reserve"
| "cuda_error" | "not_reflected", detail)` *(and `"under_reserve"`: below)* — it prints
`cudaMemGetInfo`'s free and total first,
with nothing allocated; then, before each step, stops when `MemAvailable` less a step would fall
under the reserve; else `cudaMalloc`s a step, `cudaMemset`s it (touching every page), and prints
the running total and `MemAvailable`; after each step it re-reads every 250 ms, for up to 5 s,
until `MemAvailable` has fallen since its start by at least 90% of all it holds, and otherwise
frees everything and stops `not_reflected`; it stops at the first CUDA error; every pointer is
freed on every way out, Ctrl-C included. It never allocates "until failure". CUDA's allocations
don't show in a process's RSS, so earlyoom can't pick this script: its own reading, confirmed at
every step, is its guard against a `MemAvailable` that reports late.

*(The controller's rulings of 2026-10-16, at the script's review of 7fb4c76, written 2026-11-09, as
built in the commit that adds this note:)*

- **`stopped` gains `under_reserve`.** While CUDA holds anything, a reading under the reserve frees
  everything at once, before any other CUDA call or printed line, and stops `under_reserve`, exit
  3. It is read right after each step, through the wait for a step to show, and through each pause
  in 250 ms slices.
- **The check after each step gains an absolute cap.** It waits up to 5 s, reading every 250 ms,
  until ~~`MemAvailable`'s fall since the start is at least 90% of all CUDA holds *and* the shortfall,
  what CUDA holds less that fall, is at most `max(step_gib, 1.0)` GiB~~ the shortfall, what CUDA holds
  less `MemAvailable`'s fall since the start, is at most 10% of all CUDA holds, allowing at least
  0.1 GiB and at most `max(step_gib, 1.0)` GiB *(the controller's ruling of 2026-11-09, at the
  script's re-review: 10% of a first step is 0.025 GiB, tighter than `MemAvailable`'s own noise, a
  0.029 GiB rise over 5 s)*; otherwise it frees everything and stops `not_reflected`, exit 3. The 90% alone would allow 9 GiB at 90 GiB held. That is exactly
  what *confirmed at every step*, above, confirms. Each step's line prints the shortfall.
- **A CUDA error, exit 4 for every one, says what it is worth.** Only `cudaMalloc`'s out of memory
  (code 2) can be a ceiling, and not when ~~`MemAvailable` is still more than a step above the reserve
  while~~ `cudaMemGetInfo`'s free is under 1 GiB: that is the page cache, not the ceiling *(struck
  2026-11-09, at the script's re-review: `cudaMalloc` runs only with `MemAvailable` at least a step
  above the reserve, so the clause could differ only at exact equality)*. An out of
  memory that `cudaMemGetInfo` doesn't answer after can't be told from the page cache. Any other
  CUDA error (`cudaMalloc` with another code, `cudaMemset`, `cudaDeviceSynchronize`,
  `cudaMemGetInfo`) measures nothing. The words say which: Step 4 has the rules. *(The controller's
  rulings of 2026-11-09, at the script's re-review:)* An out of memory with nothing allocated
  measures nothing and is Dan's call. Otherwise all it can show is that the page cache's signature
  is absent, so its words ask for a second run before the figure is recorded.
- **A watchdog,** a daemon thread reading `MemAvailable` every 250 ms whatever the main thread is
  doing, ends the process at once with `os._exit(3)` on a reading under the reserve while CUDA holds
  memory, after one line to stderr that can't block on a stalled terminal. The process's exit frees
  CUDA's memory. It covers a blocked stdout and a call hung inside CUDA; its exit skips the main
  thread's words. With nothing held it never fires, so the main thread's *clear the box first*
  still reaches the screen. It stops when the run ends. *(The controller's rulings of 2026-11-09, at
  the script's re-review:)* Its exit runs whatever its line does, and its line says that a result
  line already printed above still stands.
- **At the reserve the result's line is printed before the free,** so a signal during the free
  can't lose it: the run then exits with the signal's code, the result on screen.
- **The other exits:** 0 measured; 1 an error outside CUDA, or a `cudaFree` that failed; 2 refused,
  nothing allocated; 3 stopped, nothing measured; 4 a CUDA error; 129, 130, 143 and 148 for SIGHUP,
  Ctrl-C, SIGTERM and Ctrl-Z, each with everything freed. `--help` lists them.

The rate watch is accounted for by pace, not paused: 0.25 GiB every 2.5 s is Task 40's hog's pace,
under Task 23's trigger ~~while more than 22 GiB is available~~ *(corrected 2026-10-14, the controller's ruling, at Task 23's re-review:
always, since the trigger needs a fall of `brake.MIN_FALL_GIB`, 1.5 GiB, within its window, which a
0.25 GiB step never makes; the controller's ruling at Task 23's review first added this beside the
struck clause, and this correction takes its place)*, and the script stops at the reserve, 24. So the
measurement sends `memory_warning` once, as it passes 28, and no `brake_fired`. About 16 minutes
for the 93 GiB the box can give.

**Tests** (`spark/tests/test_cuda_ceiling.py`, the script loaded from its path, a stand-in `cuda`):

- `test_it_stops_when_memavailable_would_pass_the_reserve` — `MemAvailable` from 117, falling with
  each step taken, reserve 24 → 93 GiB allocated, stopped `reserve`.
- `test_a_step_that_doesnt_show_stops_it` — the reading not falling after the third step →
  `not_reflected`, every pointer freed.
- `test_its_pace_stays_under_the_rate_watch` — the default step and pause, readings every 250 ms
  from 117 down to the reserve, through Task 23's `predict_breach` with its constants (`MIN_FALL_GIB`
  among them since 2026-10-14, the controller's ruling, at Task 23's review) and the
  registry's `brake_gib` → never true.
- `test_it_touches_every_step` — `cudaMemset` called once per allocation, with its pointer and size.
- `test_it_frees_everything_on_any_way_out` — an exception at step 5, and `KeyboardInterrupt` at
  step 5 → `cudaFree` for each pointer taken.
- `test_it_stops_at_the_first_cuda_error` — `cudaMalloc` failing at step 10 → stopped
  `cuda_error`, the 9 taken freed.
- `test_it_reads_memgetinfo_before_allocating` — the first printed line holds the stand-in's free
  and total, before any `cudaMalloc`.
- *(The controller's rulings of 2026-10-16, at the script's review, written 2026-11-09, as built.)*
  The seven gained cases: ~~a step that shows 89% of itself~~ a first step just over the 0.1 GiB
  allowed, and a step over 10% with 2 GiB held *(2026-11-09, the floor's ruling)*; a shortfall over
  1 GiB (from step 81 no step shows, and it stops at step 85, where the 90% alone would reach 89); CUDA's context not taken
  for a step; drops to 23 and to 23.99 after a step, in a pause and while a step shows, each freed
  within 250 ms and before any other call; one while a step still hasn't shown; whose fall it was, the
  last step's own or something else's; each CUDA error's verdict, word for word; every way out, an
  unreadable `/proc/meminfo` and a closed pipe among them; a signal inside `cudaMalloc` or `cudaFree`,
  and one as the watchdog stops. New: the reserve's and the pace's refusals; nothing allocated within
  a step of the reserve; `--help`'s exit codes; the ctypes binding; a library that isn't libcudart; a
  `cudaFree` that fails; the reader, unpatched, against a stand-in `meminfo`, as `test_hog.py` now
  tests the hog's; and the watchdog: within 250 ms of a drop, never at or above the reserve or with
  nothing held, stopped when the run ends, never waiting on a stalled terminal. No test loads a
  library, reads the box or ends the process. *(The controller's rulings of 2026-11-09, at the
  script's re-review, as built:)* A first step at 89% of itself passing as noise; an out-of-memory
  `cudaMalloc` with nothing allocated; the second-run words; a watchdog whose words fail, and one
  whose reading raises.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail.
- [ ] **Step 2:** the script; the tests pass; `make test lint`.
- [ ] **Step 3: Measure it** **[Dan, on the Spark, watching in tmux]**. `spark make-room --all`
  (one question), so the box is clear and held for you; the brake and earlyoom running. Then, in
  tmux, `/opt/local-ai/bin/llama.cpp/b11146/llama-server --list-devices`, then ~~`uv run
  stack/measure/cuda_ceiling.py`~~ `uv run --no-project stack/measure/cuda_ceiling.py`. ~~Expected on
  the phone: `memory_warning` once, and no `brake_fired`.~~ Expected, read where the note below
  says since ntfy isn't set up until Phase 5: `memory_warning` once, and no `brake_fired` *(both
  corrected 2026-11-09, the controller's ruling at the script's re-review)*. Then `spark make-room
  --done`: the residents reload. If the brake fires anyway,
  Dan stops the script with Ctrl-C (it frees everything); the residents then reload only after the
  brake's release, 5 minutes above 28 GiB, not at `--done`; and the reading goes to Task 47, since
  the watch's constants are wrong. *(Added 2026-10-16, the controller's rulings, from the script's
  build, 7fb4c76:)* Before the script, `grep MemAvailable /proc/meminfo`: the run expects the
  registry's idle 117 GiB, less the ~0.24 GiB CUDA's own context takes, and the script refuses to
  start within a step of the reserve. Run it as `uv run --no-project stack/measure/cuda_ceiling.py`,
  as its docstring gives it: about 371 steps of 2.5 s from ~116.8 GiB to 24, about 15.5
  minutes, so expect *at least about 92.75 GiB*, not 93. ~~Expected on the phone: `memory_warning`
  once~~ ntfy isn't set up until Phase 5, so `memory_warning` is read in `spark status`'s *recent* row
  and `make logs s=gate` (its *notification wasn't sent* line), and `brake_fired` in `make logs
  s=brake`. Each step's line prints `cudaMemGetInfo`'s free beside `MemAvailable`; keep the whole
  output for the record. *(The controller's rulings of 2026-10-16, at the script's review, written
  2026-11-09:)* While it runs, don't pause the pane's output (Ctrl-S) or pipe it to a pager: a line
  that can't be written stops the script with CUDA's memory held. Ctrl-C can't end a call hung inside
  CUDA: from another pane, `kill -KILL <pid>`, the pid the script's second line prints (its own
  Python, not `uv`), ends it, and the driver frees a process's CUDA memory when it exits. The
  watchdog (*Interfaces*) ends the process by itself, exit 3, on a reading under the reserve while
  CUDA holds memory, with one line of its own in place of the script's other words; above the
  reserve it does nothing, so a blocked pane or a hung call there is still Dan's to end. *(Added
  2026-11-09, the controller's ruling:)* Before `spark make-room --all`, stop any by-hand model, by
  step 5 of its runbook's *Run it again*: `website/how-to/qwen3.8-27b-sglang.md` for the fast coder
  on SGLang, or `website/how-to/qwen3.8-flash-next.md` for Flash-Next, whose step 5 also restores the
  stack. `spark make-room --all` can't clear a process outside the gate, and the run needs the idle
  ~117 GiB, so the `grep MemAvailable /proc/meminfo` above comes after both.
- [ ] **Step 4:** the registry follows. The method stops at the reserve, so on an idle box it
  shows *at least* about 93 GiB (117 available less the 24 reserve), below the reported 102: when
  the script stopped at the reserve, `allocatable_gib` is the figure it reached, recorded as *at
  least* that, with `allocatable_measured: true` and a comment saying it is a lower bound (Dan's
  decision, 2026-10-07, after the forward-and-back council). The ceiling term then equals the
  reserve's at idle and never binds; `cosmicbboy-local-ai.md`'s claim becomes `[verified]` only
  for *at least 93 GiB*. ~~A run stopped by `cuda_error` below that is a real ceiling, recorded as it
  is.~~ *(Struck 2026-11-09: the rulings below say which `cuda_error` is one.)* *(Added 2026-10-16,
  the controller's ruling, from the script's one real check at its build:
  `cudaMemGetInfo`'s free equals `MemFree`, which leaves out the page cache, 43 GiB of it at the
  time, while `MemAvailable` counts it. A `cuda_error` while `MemAvailable` is still far above the
  reserve and `cudaMemGetInfo`'s free is near 0 says CUDA didn't reclaim the page cache: not the
  ceiling, and a question for the gate, which admits loads by `MemAvailable`. **Stop and ask Dan.**
  The script's own stops: `reserve`, exit 0, the measurement; `under_reserve` and `not_reflected`,
  exit 3, which measure nothing; a CUDA error, exit 4.)* ~~A run stopped `not_reflected` proves
  nothing: **stop and ask Dan.**~~ *(The controller's rulings of 2026-10-16, at the script's review,
  written 2026-11-09, in place of the two struck sentences:)* `reserve`, exit 0, is the measurement.
  `under_reserve` or `not_reflected`, exit 3, measure nothing, and so does the watchdog's exit, also
  3 *(the controller's ruling of 2026-11-09: unless a result line is already printed above its line,
  which stands)*: Dan may run it once more, and a second such stop means **stop and ask Dan**. Exit 3 with nothing
  allocated means the box wasn't clear. A CUDA error, exit 4, is read by its words. ~~An out-of-memory
  `cudaMalloc` is a ceiling, recorded as it is, unless `MemAvailable` was still more than a step
  above the reserve while `cudaMemGetInfo`'s free was under 1 GiB: that is the page cache, not the
  ceiling, and **stop and ask Dan**.~~ *(The controller's rulings of 2026-11-09, at the script's
  re-review, in its place:)* An out-of-memory `cudaMalloc` with nothing allocated measures nothing:
  **stop and ask Dan**. With `cudaMemGetInfo`'s free under 1 GiB it is the page cache's signature,
  not the ceiling: **stop and ask Dan**. So too for an out-of-memory `cudaMalloc` after which
  `cudaMemGetInfo` didn't answer, and for any other CUDA error, which measures nothing: **stop and
  ask Dan**, before any rerun. *(The controller's ruling of 2026-11-09:)* An out-of-memory
  `cudaMalloc` that is none of those shows only that the page cache's signature is absent, so it is
  recorded only after a second run agrees within 1 GiB; if they disagree, **stop and ask Dan**.
  `reserve`, exit 0, stays the measurement as it is, needing no second run: a `reserve` lower bound
  is what the registry records, and a `cuda_error` figure is a real ceiling only once repeated. A
  `cudaFree` that fails exits 1, after the result's line: the line
  stands, and the driver frees that memory as the process exits. Render still passes. **If
  render refuses the 2a set at the measured ceiling, stop and ask Dan** before Task 42: the swap
  waits for his choice (the design's: the old coder, still the registry's and on disk, or his
  full-context, f16 rule), and a plan revision records it.
- *(Added 2026-10-08, the controller's ruling, at Task 17's re-review:)* Step 3 also checks when an
  engine's memory comes back. Through the `spark make-room --all` that opens it, `MemAvailable` is
  read every 250 ms in a second tmux pane (Task 43's `sample_memory.py` comes later, so a plain read
  of `/proc/meminfo` in a loop), beside `spark status`'s view of each engine leaving `/running`. The
  record shows whether `MemAvailable` rises the moment `/running` shows the engine gone, or a beat
  later. make-room's hold is sized from the figure read at that moment (Task 17), so a late rise
  would leave it short, the rest open to `agent`. A late one is reported to the controller, with
  how late.
- *(2026-12-07, the first run, and Dan's decision after it:)* Step 3 ran on 2026-12-07, with the
  stack's reserve at 17 since 2026-11-12, and the script's floor still the drills' 24.
  - **Its result.** `MemAvailable` was 115.93 GiB at its start. It stopped `reserve` at 24, exit 0:
    CUDA gave 90.50 GiB in 362 steps, every page touched, and `MemAvailable` fell 91.71 GiB.
    Neither `brake_fired` nor `memory_warning` was sent: the warn line is 21, under where it
    stopped. `MemAvailable` less `cudaMemGetInfo`'s free stayed between 18.66 and 18.69 GiB at
    every step. So CUDA took only free pages, never the page cache, and the run shows nothing about
    whether CUDA takes from the page cache.
  - **Memory came back at once.** At the `spark make-room --all`, Qwen3.6's 35 GiB was back in
    `MemAvailable` while `/running` still showed it `stopping`. The embeddings model's and
    whisper's came back by the reading, 0.27 s apart, at which each left `/running`. There's no
    late rise to report.
  - **Why it isn't recorded.** Step 4 would record 90.50 as `allocatable_gib`, and it would bind.
    Beside the residents, `ceiling − committed` would be 90.5 − 44 = 46.5 GiB, under the reserve's
    117 − 44 − 17 = 56. Step 4's *never binds* assumed the script's floor and the reserve were the
    same, and since 2026-11-09 they aren't. `phase-2a`'s set would still pass, since the coder
    needs 41. But the `qwen4` branch's three Qwen4 sizes, 48 to 55 GiB, would be refused.
  - **Dan's decision: rerun down to the stack's reserve.** The script's least `--reserve` becomes
    the stack's, 17, which `test_the_least_reserve_is_the_stacks` ties to the registry. Its
    default stays the drills' 24. The rerun is Step 3 again, with the script run as `uv run
    --no-project stack/measure/cuda_ceiling.py --reserve 17`.
  - **What to expect.** About 400 steps, about 17 minutes, so *at least about 97.5 GiB*. It
    passes the warn line, 21, once, so the gate sends `memory_warning` once (read in `spark
    status`'s *recent* row and `make logs s=gate`). It stops 3 GiB above the brake's line.
  - **The page cache.** At 24 GiB in the first run, `cudaMemGetInfo`'s free was 5.54 GiB. So the
    rerun's last ~1.5 GiB have to come from the page cache. An out-of-memory `cudaMalloc` there,
    with that free under 1 GiB, is the page cache's signature, and Step 4 says **stop and ask
    Dan**.
  - **Step 4 records the rerun's figure, not the first run's.** At ~97.5 the ceiling term would
    still bind beside the residents, by about 2.5 GiB (97.5 − 44 = 53.5, against 56). The figure
    goes to Dan before it is recorded.
  - **The rerun,** 08:26 to 08:43 the same day, stopped `reserve` at 17, exit 0: CUDA gave
    **98.25 GiB** in 393 steps, every page touched, and `MemAvailable` fell 98.81, from 115.97.
    About 34 GiB of it came out of the page cache, which held about 49.5 GiB this time: from about
    the 250th step `cudaMemGetInfo`'s free stayed under about 4 GiB, near 2 from the 320th, with no
    CUDA error. So CUDA does take from the page cache, at this pace. `memory_warning` came once,
    at 08:42, with the brake's one warning line at 21.0 GiB. The brake held nothing, and memory
    came back at the `make-room --all` as in the first run.
  - **Dan's decision: Step 4 as written.** `allocatable_gib: 98.25`, `allocatable_measured: true`,
    a lower bound. It binds by 1.75 GiB: 54.25 GiB beside the residents, not 56, and 98.25, not
    100, with nothing loaded. That's CUDA's own ~0.8 GiB and idle `MemAvailable` at 116.2, not the
    registry's 117, not a limit CUDA showed. Render passes the 2a set: the coder needs 41, and
    13.25 is left beside it for the Qwen3-ASR models. `cosmicbboy-local-ai.md` had no `[adapted]`
    claim for this to promote, so its new §J holds the measurements as `[verified]`. On the `qwen4`
    branch, Qwen4's 512K size, estimated at 55, no longer fits beside the residents. Its entry
    becomes one that loads only after make-room (`needs_room`), until its deploy measures it.
- [ ] **Step 5: Commit.** **On the Spark:**

```bash
git add stack/measure/cuda_ceiling.py spark/tests/test_cuda_ceiling.py stack/models.yaml website/design/plan.md \
  CLAUDE.md README.md cosmicbboy-local-ai.md changelog.md
git commit -m "feat(stack): 🤖 measure the CUDA-allocatable ceiling, and the registry follows it" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 42 [Spark]: the coder swap — Qwen3.8-27B in the registry, apply, then the pull

*(2026-12-07, at Task 42's turn: the early swap did its steps, as Task 37's note said it would.
What follows records each step against what is now on the box.)*

- **Steps 1 and 2, the entry and its tests.** The entry came in with Dan's early swap,
  committed on `main` on 2026-10-08, at its full 262,144 tokens from 2026-10-15 (Task 37), and
  pinned at `acb953b` since 2026-12-06. `NATIVE_CTX` holds both of its files. The coder's own test,
  `test_the_coder_is_qwen3_8_27b_by_route_a`, came only now, with this note.
- **`test_the_old_coder_left_the_registry` is dropped.** Dan's decisions brought Qwen3.6-35B-A3B
  back on demand on 2026-10-16, and made it always loaded from 2026-11-09. So the new test checks
  that the coder role is Qwen3.8-27B's alone instead.
- **Steps 3 to 5, the push, the apply and the pull.**
  - Deployed from a `main` worktree on 2026-10-08, and pulled the same day: 17.6 GB, the cold load
    30.6 GiB at 163,840 tokens.
  - At full context with Task 37 on 2026-10-15.
  - `acb953b` applied and pulled on 2026-12-06, its cold load 36.8 GiB at 262,144 (the changelog).
- **Step 6, the clients.**
  - **The Mac:** `make clients` ran again on 2026-11-13, with Task 44l, and Pi, OpenCode and
    Hermes Agent each sent a request (the changelog).
  - **`agent`:** no record shows `agent`'s pi written again since the coder changed. Its
    command, as `agent`, is the step's own: `/opt/local-ai/app/.venv/bin/spark clients pi
    --write --registry /opt/local-ai/etc/models.yaml --http-idle-timeout-ms 900000`.
  - **Task 46** checks both pis with a real task.
- **The way back** isn't needed: Qwen3.6 is always loaded, and its entry is in the registry.
- **What stays open.** The coder's footprint, 41, is still estimated: Tasks 44 and 45 measure it.

**Files:**

- Modify: `stack/models.yaml`, `spark/tests/test_stack_registry.py`, `changelog.md`, `README.md`,
  `website/architecture.qmd` (the coder's label), `website/design/plan.md` (*Models*: the swap
  done)

**Interfaces:** the coder's entry, `qwen3.8-27b`: `capability: chat`, `roles: [coder]`, `label: the
coder`, `resident: false`, `engine: llama.cpp`, `source: {repo: unsloth/Qwen3.8-27B-GGUF, revision:
"4ca720788d1e01f1bff70c033e0d0028fd02e502", file: Qwen3.8-27B-UD-Q4_K_XL.gguf}`, `ctx: 262144`,
`parallel: 1`, `cache_ram_mib: 2048`, `footprint_gib: 41`, `footprint_measured: false`, `args:
[--load-mode, none, --spec-type, draft-mtp, --spec-draft-n-max, "3", --ctx-checkpoints, "8"]`
(today's draft length carried over; Task 44 reads its acceptance), with comments written fresh for
it: the footprint's parts (weights ~16.4, KV ~17.0 at 68 KiB a token, ~7.5 for the rest, 8
checkpoints of ~150 MiB) and that a soak replaces them. `qwen3.6-35b-a3b` leaves the registry; its
files stay on disk.

**Tests** (`spark/tests/test_stack_registry.py`):

- `NATIVE_CTX` gains the coder's file at 262144 (read from its header on 2026-10-07 by the council),
  so `test_every_llama_cpp_model_runs_at_its_full_context` covers it.
- `test_the_coder_is_qwen3_8_27b_by_route_a` — the `coder` role's model has that repo, revision
  and file, `--spec-type draft-mtp`, `--ctx-checkpoints 8`, `cache_ram_mib` 2048.
- `test_the_old_coder_left_the_registry` — no `qwen3.6-35b-a3b`.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail.
- [ ] **Step 2:** the entry; the tests pass; `make test lint`; render passes, 84 of the ceiling and
  50 beside the residents. Commit. **On the Spark:**

```bash
git add stack/models.yaml spark/tests/test_stack_registry.py
git commit -m "feat(stack): 🤖 Qwen3.8-27B becomes the registry's coder, by route A" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

- [ ] **Step 3: Push, so the Mac can follow.** *Before every push* with `phase-2a`; **Dan OKs**
  `git push`; CI is green. Step 6's `make clients` on the Mac needs this commit.
- [ ] **Step 4: Apply it, S17's way.** **[Dan, on the Spark, in tmux]**, since it may wait up to 15
  minutes and then ask: `make apply`. The diff shows the coder's change; the quiet wait; the
  restarts in Task 31's order, the brake, the gate, then llama-swap under the loaded residents,
  which stops every engine, the old coder included, while the front keeps running (the new name
  reaches it through the gate's events); the gate reloads the residents; `apply_restarted` on the
  phone. **[Dan, on the Mac]**,
  pi lists the old name until Step 6, and a request for it reads `model_not_found`'s words, naming
  `qwen3.8-27b`. **[Dan, on the phone]**, the web UI, asked for `qwen3.8-27b`, shows
  `not_downloaded`'s sentence. (pi lists real names only, so it can't ask by the role.)
- [ ] **Step 5 [Dan, on the Spark]:** `make pull` — 17.6 GB as `spark-pull`; follow it with
  `make logs s=pull` in another pane. Expected: `pull: qwen3.8-27b: Qwen3.8-27B-UD-Q4_K_XL.gguf → …`
  for the coder, and the residents' files already there.
- [ ] **Step 6: The clients, at once,** as the design's order has it (apply, the pull, then `make
  clients`), so neither pi goes without a coder for longer than the pull, and Tasks 43–45 measure
  in pi. **[Dan, as `agent`]**, on the Spark, Task 34's command:
  `/opt/local-ai/app/.venv/bin/spark clients pi --write --registry /opt/local-ai/etc/models.yaml
  --http-idle-timeout-ms 900000`. Expected: pi lists `qwen3.8-27b` and not `qwen3.6-35b-a3b`;
  `~/.pi/agent/settings.json` holds `httpIdleTimeoutMs` 900000. **On the Mac**, from the clone, by
  Dan:

```bash
git switch phase-2a && git pull && make clients
```

  Expected: `clients: wrote the 'spark' provider to …/.pi/agent/models.json`; with `make tunnel`
  running, pi lists `qwen3.8-27b` and not `qwen3.6-35b-a3b`.
- [ ] **The way back,** written now, used only if Dan chooses it at Task 44's or Task 45's
  stop-and-ask: a commit that restores Qwen3.6-35B-A3B's entry and its tests (`fix(stack): 🤖
  Qwen3.6-35B-A3B is the coder again`), `make apply` (S17's wait), the push with Dan's OK, and
  Step 6's two clients again. Its files are still on disk, so nothing is pulled. A plan revision
  records why.
- [ ] **Step 7: The record and commit.** **On the Spark:**

```bash
git add changelog.md README.md website/architecture.qmd website/design/plan.md
git commit -m "docs(machine): 🤖 Qwen3.8-27B is the coder, pulled, and both pis list it" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 43 [Spark]: the page-cache drill

**Files:**

- Create: `stack/measure/sample_memory.py`, `spark/tests/test_sample_memory.py`
- Modify: `website/design/plan.md` (rule 1's cache drop settled; *Page cache and the launch check*
  resolved; a Revisions line), `cosmicbboy-local-ai.md` (E.1, only if it is seen here),
  `changelog.md`

**Interfaces:** `sample_memory.py`, PEP 723 (no dependencies): `main(argv)` with `--out` (refused
inside the repo), `--hz` (10) and `--seconds`; `row(proc: Path, nvidia: Callable[[], str]) -> dict` —
`t`, `MemAvailable`, `MemFree`, `Cached` (GiB), and per engine (a `spark` process named
`llama-server` or `whisper-server`; keyed by its `--alias`, else `<comm>:<port>`) its `RssAnon` and
`nvidia-smi`'s figure, blank for `[N/A]`; one CSV row per sample.

**Tests** (`spark/tests/test_sample_memory.py`):

- `test_a_row_holds_each_field` — a stand-in `/proc` with `meminfo` and two engines, one with
  `--alias qwen3.8-27b` → a row with the three memory fields and each engine's `RssAnon` and
  `nvidia-smi` figure under its key.
- `test_it_samples_ten_times_a_second` — an injected clock: ten rows per simulated second.
- `test_it_refuses_to_write_inside_the_repo` — `--out` under the repo's root → exit 2.
- `test_nvidia_na_is_blank` — `[N/A]` → an empty cell.

**Steps:**

- [ ] **Step 1:** the failing tests; run them: they fail. The script; the tests pass; `make test
  lint`.
- [ ] **Step 2: Fill the page cache**, the coder not loaded, only until E.1's case holds: `MemFree`
  below what the coder's cold load takes (up to its 41 GiB footprint) and `Cached` high. The block
  fills what `MemFree` holds above 30 GiB, and nothing when it already holds less — likely, since
  that is the box's usual state (on 2026-10-07, `MemFree` 9 GiB and `Cached` 46 with three models
  loaded), so a fill of nothing is right, not a fault. **On the Spark**, in the tmux pane Step 3's
  `spark load` will run in, since `$f` lives in that shell:

```bash
grep -E '^(MemFree|MemAvailable|Cached):' /proc/meminfo
n=$(awk '/^MemFree:/ { m = int($2 / 1024) - 30 * 1024; print (m > 0 ? m : 0) }' /proc/meminfo)
f=$(mktemp -p ~ pagecache-fill.XXXXXX)
dd if=/dev/zero of="$f" bs=1M count="$n" status=none
cat "$f" > /dev/null
grep -E '^(MemFree|MemAvailable|Cached):' /proc/meminfo
```

  Expected, in the second reading: `MemFree` at about 30 GiB or under, `Cached` up by the fill, and
  `MemAvailable` nearly where it was, since the page cache counts as available.
- [ ] **Step 3:** in another tmux pane, `mkdir -p ~/samples && uv run stack/measure/sample_memory.py
  --out ~/samples/pagecache.csv --seconds 300`; in Step 2's pane, `spark load coder`, then `rm -f
  "$f"` there, so the fill file never stays behind.
- [ ] **Step 4:** read the samples against E.1's slow reclaim (`MemFree` pinned, the load stalled):
  how long the load took, and how `MemFree` and `Cached` moved. **[Dan]** decides rule 1's drop:
  nothing; `--load-mode dio`; or a root oneshot that polkit lets `spark` start by its exact name.
  Either of the last two is a plan revision with a task of its own; the samples stay outside the
  repo, their figures in the record.
- [ ] **Step 5: Commit.** **On the Spark:**

```bash
git add stack/measure/sample_memory.py spark/tests/test_sample_memory.py website/design/plan.md cosmicbboy-local-ai.md changelog.md
git commit -m "docs(plan): 🤖 the page-cache drill settles rule 1's cache drop" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 44 [Spark]: the coder's first measurements, and route A's speed

**Files:** `stack/models.yaml` (the coder's comments; `cold_load_gib`), `website/design/plan.md`
(~~Phase 5's~~ Phase 4's route A row, measured here; the load's deadline confirmed or revised; a
Revisions line), `cosmicbboy-local-ai.md` (only a claim this measures), `changelog.md`
*(2026-10-14, Dan's decision: Phases 4 and 5 swapped, the bake-off now 4 and the NAS 5)*

- [ ] **Step 1, in the design's order** (*What 2a measures first*), each sampled with
  `stack/measure/sample_memory.py`: (1) b11146 loads it and drafts with MTP — the acceptance rate
  from `spark logs coder`; (2) its load's peak, 10×/s, and its cold fall in `MemAvailable` at full
  context, `MemFree` first; (4) time to first token at 32K, 128K and 250K tokens, against pi's
  timeouts (the Mac's default and `agent`'s 900,000), and decode at long context — **[Dan, on the
  Mac]**, in pi with its `retry.enabled` set to false for the run, since pi retries an error whose
  text holds "timeout", which would start a new 250K prefill and spoil the timing (or with curl,
  the key on its stdin); (5) its load time, cold and warm, against the 180 s deadline; (6) a busy
  coder's stop time, for the brake's `GRACE_S`, by the only way 2a has to unload an engine that
  is answering: `spark unload` each resident (idle, they go at once); **[Dan, on the Mac]** a long
  generation on the coder; then Task 48's drill block, whose brake unloads the busy coder, its only
  model; the stop time read from the drill's journal and the sampler; then `make brake-release`,
  and `spark load` each resident back. (`spark unload` drains, so it waits for the request: timing
  it would time the drain.) Step (3), the soak, is Task 45's.
- [ ] **Stop and ask Dan** if b11146 doesn't load the file or doesn't draft with MTP (1), or if
  time to first token at 250K passes the Mac's pi's 300 s (4): what gives is his choice, the
  design's — Task 42's way back, or his full-context, f16 rule — and a plan revision records it.
  Nothing else in this task runs until he has chosen.
- [ ] **Step 2 [Dan, on the Mac]:** route A's decode, time to first token and prefill in pi, in
  ~~Phase 5's~~ Phase 4's order, recorded against ~~Phase 5's~~ Phase 4's table *(2026-10-14, the
  same)*.
- [ ] **Step 3:** the registry records the coder's `cold_load_gib`; private readings (load times,
  readings in context) go to Dan in the chat, for the vault.
- [ ] **Step 4: Commit.** **On the Spark:**

```bash
git add stack/models.yaml website/design/plan.md cosmicbboy-local-ai.md changelog.md
git commit -m "docs(plan): 🤖 Qwen3.8-27B's first measurements, and route A's speed" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Tasks 44a–44l [Spark] [Dan]: the usage meter's counter

*(Added 2026-11-09, Task 44k.)* These tasks are in a plan of their own, [the usage meter's
counter](usage-meter-counter.md): the front's rows, the gate's ledger, the units and bootstrap's
folders, doctor's checks and S26, OpenCode's and Hermes Agent's own keys, and the deploy. They run
after Task 44 and are finished, Task 44l's deploy included, before Task 45 starts, because nothing
deploys during the soak. So the soak below runs with the counter on.

*(Added 2026-11-12, the first numbers' Task U12.)* Between 44k and 44l come Tasks U1–U14 of [the
first numbers' plan](usage-meter-now-plan.md): `spark usage`, its price files and the summary, the
Mac's harvest of the by-hand engines' rows, and spark-menu's usage section. Task 44l deploys them
with the counter, and its steps gain U13's: its `make bootstrap` also makes
`/var/lib/local-ai/usage-sessions`, Dan writes the private file, and `make doctor` also passes
`usage sessions` and `meter prices`. So the soak runs with the summary on too.

*(2026-11-12: Task 44l and U13 are deployed, from `cfc0c7d`, and doctor passed 34 of 34. Task 44l's Steps 1–3, the
keys and the snapshots, ran just after the deploy, so after counting had begun. [The plan](plan.md)'s Revisions line
of that date says what that means for Phase 2b. Still to come: spark-menu's section, Task U14 on the Mac.)*

***

### Task 45 [Spark]: the soak — every footprint, and what RssAnon accounts for

*(2026-11-09, Dan's decision; plan.md's Revisions: once the next deploy is on the box, the
always-loaded chat model is Qwen3.6-35B-A3B, at two slots, and Gemma loads on demand. So Step 1's
residents through the web UI mean Qwen3.6, and this soak measures its footprint at two slots and
whether two slots work with `--spec-type draft-mtp` at b11146. Step 2's slot-choice counts read
Qwen3.6's log, at the same 0.5, not Gemma's, as long as it's the task model.)*

*(2026-11-09, Dan's decision; plan.md's Revisions: Step 3's "decides whether the reserve moves" has
moved already, to 17, with the brake's line at 14 and the warn line at 21, ahead of this soak and
replacing his decision to keep 24 until it. So this soak now says whether those lines hold against the
measured footprints, and Dan decides whether they stay.)*

**Files:** `stack/models.yaml` (each footprint, `footprint_measured: true`, `cold_load_gib`;
`gate.owed_reads_rss` as the evidence says), `spark/tests/test_stack_registry.py` (Task 4's
`test_owed_reads_rss_stays_off_until_the_soak`, rewritten to the evidence), `website/design/plan.md`
(rule 9's attribution checked; *To verify* resolved; the reserve's revisit put to Dan; a Revisions
line), `changelog.md`, `README.md`

- [ ] **Step 1:** every model at its full context: **[Dan, on the phone]** the residents through the
  web UI, the embeddings and speech; **[Dan, on the Mac]** the coder to about 250K tokens in pi,
  with edits, regenerations, tool calls and thinking (the design's step 3). Peak and steady state
  per model, from the sampler.
- [ ] **Step 2:** for each engine, its `RssAnon` growth against `MemAvailable`'s fall and
  `nvidia-smi`'s per-process figure. `owed_reads_rss` turns on, for an engine kind, only if
  `RssAnon` accounts for the growth `MemAvailable` shows for that kind.
  *(Added 2026-10-14, at Task 24, the controller's ruling on Gemma's `--slot-prompt-similarity`,
  0.5; reworded the same day at Task 24's review, the controller's ruling:)* the soak checks it too.
  Through Step 1's use of the web UI, Gemma's log (`spark logs gemma-4-26b-a4b`) shows each choice
  of slot by similarity as `selected slot by LCP similarity`, with its `f_sim_best` and `f_keep`
  (b11146's `tools/server/server-context.cpp:1601`). Record each one's `f_keep`, and how many tokens
  were then re-read: the next turn of the chat whose slot it took shows them, as its reply's
  `timings.prompt_n` or the engine's `prompt eval time = … / N tokens` line. A pick counts as wrong
  only when it cost a long chat its cache, that chat's next turn re-reading most of a long prompt;
  an `f_keep` under 0.5 alone isn't one, since the slot may have held only a short task call. Count
  the wrong picks, out of all Gemma's requests, and record them in plan.md, in the ruling's dated
  note in the Phase 2a line; if they are common, the value is weighed again, the controller's
  ruling (*Values the box decides*). *(Added 2026-10-14, at Task 24's review, the controller's
  ruling:)* the soak counts the costly least-recently-used picks too, `selected slot by LRU`
  (`server-context.cpp:1630`): at 0.5 every prompt that matches no slot goes there, a big paste or a
  task call, and can take an idle long chat's slot. For each eviction of a long chat's cache, by
  either kind of pick, record the pick's kind and the displaced chat's re-read on its next turn. A
  cache that couldn't be saved shows as the engine's `prompt state size … exceeds cache size limit
  …, skipping` warning (`server-task.cpp:1732`) just after the pick's line. plan.md's dated
  correction to the ruling names the levers if the count shows harm.
- [ ] **Step 2b: the usage meter's counter under the soak** *(added 2026-11-09, Task 44k; it needs
  Task 44l's deploy)*. **On the Spark**, read before anything restarts the front, its peak memory
  with the scanner, `systemctl show -p MemoryPeak --value local-ai-front.service`, recorded against
  its `MemoryMax=512M`. No rows dropped: no row of the soak's carries `dropped`, and `make status`
  never said *counting off*. And the rows checked against Pi's own counts: for the turns of Step 1's
  coder session in Pi, Pi's counts against the rows joined on the engine's response id (`resp_id`),
  by the design's §7 normalization. Recorded as a verdict only ("within N %"): no row's figures, and
  no total, go in the repo (the counter's *Global Constraints*).
- [ ] **Step 3:** the registry's footprints become the measured ones; render passes; **[Dan]**
  decides whether the reserve moves. **If render refuses the measured set** (a footprint over what
  the set leaves it), **stop and ask Dan**, as Task 44 does: Task 42's way back, or his
  full-context, f16 rule, with a plan revision.
- [ ] **Step 4: Commit.** **On the Spark:**

```bash
git add stack/models.yaml spark/tests/test_stack_registry.py website/design/plan.md changelog.md README.md
git commit -m "feat(stack): 🤖 every footprint measured by the soak, and what owed reads" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 46 [Spark]: both pis complete a real task with the coder

**Files (the record):** `changelog.md`, `README.md` (§Current state: `agent`'s pi; the Mac's
section: its pi).

The coder becomes the default for real work here, once Tasks 43–45 have measured it; both pis have
listed it since Task 42's Step 6. (Two tasks until the forward-and-back council, one for each pi.)

- [ ] **Step 1 [Dan, as `agent`]:** a real task with the coder, in tmux, completes.
- [ ] **Step 2 [Dan, on the Mac]:** with `make tunnel` running, a real task completes in pi with
  `qwen3.8-27b`; Dan tells the session. No Mac session is needed, and nothing in the repo changes
  on the Mac.
- [ ] **Step 3: The record and commit.** **On the Spark:**

```bash
git add changelog.md README.md
git commit -m "docs(machine): 🤖 both pis work with Qwen3.8-27B" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 47 [Spark]: the brake's timings, the lag, earlyoom's order and swap

*(2026-11-09, Dan's decision; plan.md's Revisions: from the next deploy the warn line is 21 and the
brake's line 14, and the hog's floor stays 24, so Step 1's readings all stop above both. Its "how far
below 28" becomes "how far above 21"; swap is measured down to 24 only, so the 14–24 band stays
unmeasured; and the hog can't reach the warn line or the brake at all. Reaching them needs one of two
things, and which is Dan's to decide: a raised line for the drill, as Task 48 already does for the
brake, or the hog taking a lower floor under a flag. `FLOOR_TOLERANCE_GIB`, too, is re-checked against
the 2 GiB now between the brake's line and earlyoom's. Everything in Step 2 stands.)* *(Added the same
day, at the set's review:)* this task also measures how long memory takes to come back after an unload,
not only that tolerance: a load overrunning its footprint at 2.5 GiB/s now has 1.2 s from its floor, 15,
to earlyoom, 12, against 4 s before, from 22.

**Files:**

- Modify: `spark/src/spark/brake.py` (`GRACE_S`, `FLOOR_TOLERANCE_GIB`, `FALL_WINDOW_S`,
  `UNLOAD_LEAD_S`, and `MIN_FALL_GIB` (added 2026-10-14, the controller's ruling, at Task 23's review: tuned from `MemAvailable`'s
  measured noise and the soak's growth bursts, Task 45), each with its measurement in its comment),
  `spark/tests/test_brake.py` (the
  tests that use them), `cosmicbboy-local-ai.md` (`[verified]` only where measured),
  `website/design/plan.md` (*The minimal brake's reach*; *To verify*: swap; a Revisions line),
  `changelog.md`; and, as the readings say, `stack/host/earlyoom.default` or a swappiness setting
  in `stack/host/bootstrap.sh`, each with its test first

*(Added 2026-10-15, at Dan's request: a real event for this task's tuning. Read from the
journal, `sar` and earlyoom's own lines. Nothing changed for it.)* On 2026-10-15, Phase 1's
brake fired three times, unattended, and each time the cause was a test run of the build session's
own, not a model. Every request and every model was idle; llama-swap logged only the brake's polls.
- **04:30–04:40.** Committed memory rose from 17.4 to 55.0 GB in one `sar` interval, and
  available fell from 49.7 GiB (earlyoom's 04:35:53 report) to 28.0 at 04:39:11, the warn line. At
  04:40:58 it was 19.9 GiB: the brake held and unloaded `qwen3.8-27b`. By 04:50 committed memory
  was back to 13.6 GB, so the process had ended. Which process it was isn't recorded. It came
  during a Task 32 build session's test runs, and matches the event below in every reading.
- **06:10–06:50.** Committed memory climbed about 25 GB every ten minutes, from 24 to 120 GB.
  The brake unloaded `gemma-4-26b-a4b` at 06:35:48 and `whisper-large-v3-turbo` at 06:45:48, each
  at 20.0 GiB available. Neither unload could stop it, because the brake unloads only models. At
  06:50:24 earlyoom, at 9.87% available (12.3 GiB), sent SIGTERM to a `pytest` process of Dan's
  account holding **107,882 MiB** of RSS. It exited in 0.1 s, and at 07:00 available was 117 GiB.
  It was a Task 33 build session's run. Its likeliest cause, unproven: a deliberate mutation that
  removed a read guard, so that a test's link to `/dev/zero` was read whole.
- **What it shows for this task:**
  - The line at 20 GiB held each time. At 04:40:58 the brake fired as available reached it, 107 s
    after the warning at 04:39:11.
  - The brake only buys time against a process that isn't a model. earlyoom's 12/9 GiB backstop is
    what ended it, about 5 minutes after the brake's last unload.
  - Phase 1's hold then stood until Dan released it, and refused `qwen3.8-27b` at 08:56:32.
  - A test run on this box shares the one memory pool with the models. ~~Capping test runs is
    proposed to Dan, not built.~~ *(Corrected 2026-10-15: built the same day, Dan's decision, at
    4 GiB. On the Spark, `make test` runs capped, and the tests refuse an uncapped run: Global
    Constraints, *Test runs are capped*. A scratch allocator run through the same `systemd-run`
    line was killed by the kernel inside its scope at 3.97 GiB of RSS, while available memory
    stayed at 113.9 GiB or more.)*

- [ ] **Step 1: Measure,** each with the sampler: a busy engine's stop time, by Task 44's method
  (the drill brake unloading the coder while it answers, the only model loaded); how long after an
  engine leaves `/running` its memory shows in `MemAvailable`; `MemAvailable`'s noise while models
  generate; the falls of Task 44's loads, for the rate-of-fall constants; the soak's growth bursts
  (Task 45) beside the noise, for `MIN_FALL_GIB` (added 2026-10-14, the controller's ruling, at Task
  23's review); earlyoom's order at the
  real thresholds, by its dry run; whether memory swaps on the way down to 24 GiB, the hog's
  floor. The record says swap was measured down to 24 GiB available only, the 20–24 band left
  unmeasured by choice, and plan.md's *To verify* entry says the same. Every reading that lowers
  memory uses Task 40's hog, its `--leave` set from `MemAvailable` read just before, never a fixed
  size and never under its floor, 24 GiB, with the brake running and Dan watching in tmux; the
  record says how far below 28 each went. The brake's own firing is drilled at raised thresholds
  (Task 48), not at 20.
- [ ] **Step 2:** the constants from the measurements, the controller's ruling, Dan told (*Values
  the box decides*); the tests changed with them, failing first; `make test lint`, whose pace tests
  for the hog and the ceiling script (Tasks 40 and 41) read the new constants: if one fails, that
  script's pace changes in this commit, with its files. **[Dan, on the Spark]** `make bootstrap` if
  earlyoom's arguments or swappiness change; **[Dan, on the Spark, in tmux]** `make apply`, which
  restarts the brake.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add spark/src/spark/brake.py spark/tests/test_brake.py cosmicbboy-local-ai.md website/design/plan.md changelog.md
git commit -m "feat(spark): 🤖 the brake's timings and rate-of-fall watch, from measurements" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

  (With `stack/host/earlyoom.default`, `stack/host/bootstrap.sh`, `stack/measure/hog.py`,
  `stack/measure/cuda_ceiling.py` and their tests, if Step 2 changed them.)

***

### Task 48 [Spark]: drill — S05, memory critically low

**Files:** `website/scenarios/s05-memory-critically-low.md` (`status: verified`, `verified:` the
date; `phase` stays 1), `changelog.md`, `website/design/plan.md` if anything differs from it.
*(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped, the
NAS phase now 5: S05's page gains a dated line saying its phone alerts are checked in Phase 5, with
Task 2, and that this drill verified the rest.)*

- [ ] **Step 1: The drill's brake.** The brake is drilled through Task 25's oneshot,
  `local-ai-brake-drill.service`, which runs `spark brake --once` as `spark`, with the brake's
  credential, against a drill copy of the registry whose thresholds sit just above what is
  available, as Phase 1's drill did; the registry, the gate and the running brake keep theirs.
  Each time the drill needs the brake to fire, **[Dan, on the Spark]** writes the copy from
  `MemAvailable` read then and starts the unit, which the polkit rule allows without sudo. **On
  the Spark:**

```bash
a=$(awk '/MemAvailable/ {print int($2/1048576)}' /proc/meminfo)
sed "s/warn_gib: 28/warn_gib: $((a + 10))/; s/brake_gib: 20/brake_gib: $((a + 5))/; s/reserve_gib: 24/reserve_gib: $((a + 6))/" /opt/local-ai/etc/models.yaml > /opt/local-ai/etc/brake-drill.yaml
chmod 0644 /opt/local-ai/etc/brake-drill.yaml
stat -c '%a' /opt/local-ai/etc/brake-drill.yaml
grep -E '(warn|brake|reserve)_gib:' /opt/local-ai/etc/brake-drill.yaml
systemctl start local-ai-brake-drill.service
journalctl -u local-ai-brake-drill.service -n 5 -o cat
```

  *(2026-11-09, Dan's decision; plan.md's Revisions: from the next deploy the deployed registry reads
  `warn_gib: 21`, `brake_gib: 14` and `reserve_gib: 17`, so the `sed` above changes its three patterns
  to those; the copy, raised above what's available, works as before, and the running lines are
  unchanged.)*

  Expected: `644`, so `spark` reads the copy whatever Dan's umask; the three thresholds at `a + 10`,
  `a + 5` and `a + 6`; then the drill's lines, `brake: holding new loads …` and `brake: unloaded
  <model> at … GiB available`. Each start unloads one model, as the brake does each tick, so a
  further unload is a further start, while the hold stands. After the drill, `rm
  /opt/local-ai/etc/brake-drill.yaml`, so the unit can't run again (`ConditionPathExists=`).

  The gate down, for the last check below (Dan's decision, 2026-10-07, after the forward-and-back
  council). `systemctl stop local-ai-gate.service` doesn't keep it down: its sockets stay, and the
  next connection starts it again within seconds. So the gate is made to fail at start while its
  sockets stay, the crash loop the design describes. **On the Spark** (Dan; sudo):

```bash
sudo mkdir -p /run/systemd/system/local-ai-gate.service.d
printf '[Service]\nExecStart=\nExecStart=/bin/false\n' | sudo tee /run/systemd/system/local-ai-gate.service.d/fail-drill.conf >/dev/null
sudo systemctl daemon-reload
sudo systemctl restart local-ai-gate.service
sudo -k
```

  And put back after. **On the Spark** (Dan; sudo):

```bash
sudo rm /run/systemd/system/local-ai-gate.service.d/fail-drill.conf
sudo systemctl daemon-reload
sudo systemctl restart local-ai-gate.service
sudo -k
```
- [ ] **Step 2: S05, message by message,** each checked word for word, on the phone, in pi and in
  `spark status`:
  - Task 40's hog, `--leave 26`, takes memory under the real warn line, 28: `memory_warning`, once;
    then Ctrl-C. *(2026-11-09, Dan's decision; plan.md's Revisions: from the next deploy the warn
    line is 21, so `--leave 26` stops above it and `memory_warning` doesn't fire, and the hog's floor,
    24, can't reach it. The gate reads its warn line from the deployed registry, so reaching it needs
    either a raised warn line in that registry for this step (a registry edit and `make apply`, as
    S01's drill does for its idle time), or the hog with a lower floor under a flag. Which is Dan's to
    decide; this step waits for it.)*
  - with the coder loading (`spark load coder` in another pane), the drill's brake: `brake_fired`,
    high, its line the drill's (`a + 5`), naming the loading engine; then one start of the unit per
    further unload, each a follow-up of the same episode naming the idle model it unloads;
  - a request meanwhile waits, then reads `held_by_brake`'s words; `spark status` shows *paused*;
  - memory back above the warn line for 5 minutes: the gate releases, `brake_released`, and the
    residents reload one at a time;
  - a second brake within the hour (the drill's brake again, its copy written afresh): no automatic
    release, ~~`brake_needs_release`~~ its `brake_fired` ending *It fired within an hour of the
    automatic release at <the release's time>, so they stay paused until you release them: on the
    Spark, `make brake-release`.*, and nothing more on the phone *(corrected
    2026-10-07, at Task 7, the controller's ruling)*, and `agent`'s requests meanwhile read
    `held_by_brake`'s words;
  - a hold left across a reboot (**[Dan]** reboots while it stands): it waits for Dan, with
    `brake_needs_release` at boot;
  - **[Dan]** `make brake-release`: `brake_released_by_dan`'s words, and the residents reload;
  - only then, `agent`'s request for the model that was loading reads `footprint_suspect`'s words,
    and its notification names `spark load coder`; Dan's request loads it;
  - with the gate made to fail at start (the block above), the drill's brake fires and sends its own
    `brake_fired`, waiting for curl before it exits; the gate, put back, doesn't send it twice.

  *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5.)* Unless Task 2 has run, which it won't have in 2a, nothing above reaches
  the phone, and the notification checks move to Phase 5's ntfy work (Task 2's note):
  `memory_warning`, `brake_fired` and its follow-ups, `brake_released`, `brake_needs_release`,
  `footprint_suspect`'s notification, and the brake's own `brake_fired` while the gate is down.
  The rest stays and is checked here: the refusals in pi and for `agent`, word for word
  (`held_by_brake`, `footprint_suspect`); `brake_released_by_dan`'s words; `spark status`'s
  *paused* row in both its forms, and the release in *recent*; the residents reloading one at a
  time (`make logs s=gate`); the hold waiting for Dan after the reboot; and the drill's journal
  lines. With the gate made to fail at start, the drill's brake fires, starts no curl, says in its
  journal that ntfy isn't set up (Task 23) and exits 0; the gate, put back, tries the alert itself,
  and records it as not sent.
- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add website/scenarios/s05-memory-critically-low.md changelog.md website/design/plan.md
git commit -m "docs(website): 🤖 S05 verified: the brake fires and releases within bounds; its phone alerts wait for Phase 5" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

  *(2026-10-14: the message read "… releases within bounds, and alerts without the gate", which
  holds once Task 2 has run.)*

***

### Task 49 [Spark]: drill — S14, and the crash-loop check as agent

**Files:** `website/scenarios/s14-gate-down.md` (`status: verified`, dated),
`website/design/plan.md` (*To verify*: `OnFailure=` under `Restart=`, and 9100 held through a crash
loop; a Revisions line), `changelog.md`, `README.md`

*(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped, the
NAS phase now 5.)* Unless Task 2 has run, which it won't have in 2a, no alert reaches the phone,
and this drill's notification checks move to Phase 5's ntfy work (Task 2's note): each `*_down`
alert on the phone, high, once, in Task 7's words; `back_up`; and one `front_down` per 5 minutes
through a crash loop. The rest stays. In their place, each failure is seen to start the failure
notifier, which does nothing, successfully (Task 26): **on the Spark**, `journalctl -u
'local-ai-notify@*' -o cat` holds one *ntfy isn't set up* line per failure, naming the unit and
its result in words, and `systemctl --failed` lists no notifier unit. That still verifies
`OnFailure=` under `Restart=`. S14's page says its phone alerts are checked in Phase 5.

- [ ] **Step 1 [Dan, on the Spark]: each service killed in turn**, `sudo systemctl kill
  --signal=SIGKILL local-ai-<name>.service` for the front, the gate, the brake and llama-swap: each
  alert on the phone, high, once, in Task 7's words; `back_up` a minute after each comes back;
  after llama-swap's, the residents reload one at a time, by themselves (Dan's decision,
  2026-10-07). `sudo kill -STOP "$(systemctl show -p MainPID --value local-ai-front.service)"`: its
  watchdog fires within 30 s, and it restarts after about 60 s, since the watchdog's SIGABRT waits
  on a stopped process until `TimeoutAbortSec=` (30 s, from `TimeoutStopSec=`) sends SIGKILL; its
  alert names it. A clean `sudo systemctl kill --signal=SIGTERM local-ai-llama-swap.service`: no
  alert, it comes back, and the residents reload. Gemma's engine killed, as earlyoom would: `sudo
  kill -9 "$(pgrep -u spark -f 'llama-server.*--alias gemma')"` → Gemma reloads by itself.
  *(2026-11-09, Dan's decision; plan.md's Revisions: from the next deploy the always-loaded chat
  model is Qwen3.6, so kill its engine instead, `--alias qwen3.6-35b-a3b`, for the same result; a
  killed Gemma, on demand, doesn't reload by itself.)* With
  the gate made to fail at start (Task 48's block, put back after), a loaded model answers and a
  load reads `gate_down`'s words; with llama-swap stopped past a key's wait, `llama_swap_down`'s.
  Then `sudo -k`.
- [ ] **Step 2: The crash-loop check.** **[Dan, on the Spark]** (sudo asks once), the front killed
  again and again, then made to fail at start:

```bash
for i in 1 2 3 4 5 6 7 8 9 10; do sudo systemctl kill --signal=SIGKILL local-ai-front.service; sleep 3; done
sudo mkdir -p /run/systemd/system/local-ai-front.service.d
printf '[Service]\nExecStart=\nExecStart=/bin/false\n' | sudo tee /run/systemd/system/local-ai-front.service.d/crash-drill.conf >/dev/null
sudo systemctl daemon-reload
sudo systemctl restart local-ai-front.service
```

  Meanwhile, **on the Spark, as `agent`**, Task 38's bind block for 9100, and this watch of who
  answers on it:

```bash
for i in $(seq 30); do curl -s -m 2 -o /dev/null -w '%{http_code} ' http://127.0.0.1:9100/health; sleep 1; done; echo
```

  Expected: `bound 9100 0 times in 30 s`; the watch reads `000` while the front fails at start, and
  `200` only from the front; the phone gets one `front_down` per 5 minutes, not one per crash. Then,
  **[Dan, on the Spark]**, the front put back:

```bash
sudo rm /run/systemd/system/local-ai-front.service.d/crash-drill.conf
sudo systemctl daemon-reload
sudo systemctl restart local-ai-front.service
sudo -k
```

- [ ] **Step 2b: what the usage meter's counter leaves behind** *(added 2026-11-09, Task 44k; it
  needs Task 44l's deploy)*. Read by field names and verdicts only: no row's figures go in the repo
  (the counter's *Global Constraints*). Each command is run by hand before it is relied on, the
  Phase 0 lesson. **[Dan, on the Spark]:**
  - **A SIGKILL leaves no row for the requests it kills.** A row is put as its request ends, so a
    request in flight when Step 1 or Step 2 kills the front leaves none, and rows still queued for
    the writer's thread are lost with the process. The gate's ledger marks the gap: a `stop` and
    then a `start`, each `who: front`.
  - **A SIGTERM leaves a row for each request still open.** With a stream running that outlasts the
    front's 20 s of grace, `sudo systemctl restart local-ai-front.service`: its row reads `end: cut`.
    A request still waiting on the gate when that grace ends, no answer begun, reads `end: gone`, not
    `cut`, since `gone` is how a request ends when nothing of an answer has gone.
  - **An unwritable folder never stops the front.** The usage folder's mode taken to `000`, then the
    front restarted, since a running front keeps its file open: it still answers `/health` and a
    chat, `make status` says *counting off since …*, and the ledger gains `counting_off`, `who:
    front`. The mode must be `000`, not `0500`: a front can still append to a month's file that
    exists in a folder it can't write to (a stand-in of the writer, 2026-11-09). Then the mode back
    to `2750`; after about 30 s the next request's row is written with `dropped` set, and the ledger
    gains `counting_on`. Then `sudo -k`.

- [ ] **Step 3: Commit.** **On the Spark:**

```bash
git add website/scenarios/s14-gate-down.md website/design/plan.md changelog.md README.md
git commit -m "docs(website): 🤖 S14 verified: each failure starts the notifier, and 9100 holds through a crash loop" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

  *(2026-10-14: the message read "each failure alerts once", which holds once Task 2 has run.)*

***

### Task 50 [Spark]: drills — S01's gate part, S02, S03 and S17

**Files:** `website/scenarios/s01-morning-start.md` (stays `planned`, with a dated note recording its
gate part), `s02-big-job.md`, `s03-doesnt-fit-interactive.md`, `s17-changing-models.md` (each
`status: verified`, dated), `changelog.md`, `website/design/plan.md` if anything differs from it.

- [ ] **Step 1: S01.** The coder idle-unloads after 60 minutes, or after the idle time lowered for
      the drill: a registry edit (`gate.idle_unload_min: 2`) and **[Dan, on the Spark, in tmux]**
      `make apply`, then another edit and apply to put it back: `unloaded`. A request from pi loads
      it: `load_started` and `loaded` arrive silently, and pi shows only a slower first reply.
      `spark pin coder 8h` answers in its words; `pin_ended` when it runs out (a short pin for the
      drill).
- [ ] **Step 2: S02.** `spark make-room 70G`: the list, one question, the room held. `agent`'s
  request for the coder waits its 10 minutes and reads `no_fit`'s `agent` text, naming the hold; a
  request of Dan's loads into the hold and shrinks it; `spark make-room --done` reloads Gemma, or
  sends `resident_waiting`. *(2026-11-09, Dan's decision; plan.md's Revisions: from the next deploy
  it reloads Qwen3.6, the always-loaded chat model.)*
- [ ] **Step 3: S03, and the runtime check of *Before Task 1*.** Task 40's hog, as Dan, with
  `--leave 48`: S03's moment, 48 GiB available, whatever the hog has to take to get there (about
  26 from the residents' 74; *from the next deploy, 2026-11-09's decision, 25 from their 73*). **[Dan, on
  the Mac]**, pi shows only its usual thinking for 30 s,
  *(2026-11-09, Dan's decision; plan.md's Revisions: from the next deploy the refusal's figures move
  with the reserve: 48 available less the reserve's 17 and the 6 owed is 25 free for a load, not 18,
  and the coder's 41 still doesn't fit, so the refusal stands.)*
  nothing added to the stream, then the refusal, `409: {"message":"The coder didn't load:
  …","code":"no_fit"}`, at 30 s and without retrying: `make logs s=front` shows one request from
  `dan-mac`, ending 409. **[Dan, on the phone]**, the web UI, asked the same, shows the sentence
  alone, with no retry. The phone gets `refused` once, and a burst collapses with its count. Then,
  with the gate made to fail at start (Task 48's block, put back after), a request for the coder
  reads `gate_down`'s words, a `503`, after pi's own retries, each a line in the front's log. The
  make-room walk then loads the coder. What pi and the web UI did is recorded against *Before Task
  1* and Review Focus 6. *(Added 2026-10-08, at Task 12's review, the controller's ruling:)* Then
  a cut. **[Dan, on the Mac]** pi asks the coder for a long reply; while it streams, **[Dan, on the
  Spark]** the coder's engine process is killed with `sudo kill`. pi shows an error, not a
  shorter answer as if whole, and `make logs s=front` shows that request ending `cut`, with why.
  What the web UI shows is recorded beside it. *(Added 2026-11-09, Task 44k; it needs Task 44l's
  deploy:)* the usage rows agree, read by field names and verdicts only, no row's figures in the
  repo: the cut request leaves a row with `end: cut`, and each refusal this step draws leaves one
  with `end: refused` and its code in `code` (`no_fit`, `gate_down`). A refusal past its key's
  per-minute limit is folded into that key's next row's `refused_n`, so a burst needn't leave a row
  each.
- [ ] **Step 4: S17.** A registry edit that changes llama-swap's config, with a request in flight;
  **[Dan, on the Spark, in tmux]** `make apply`: the diff; the quiet wait's words; Ctrl-C changes
  nothing; the deadline, shortened for the drill with `spark apply --deadline-s 60` (Task 32),
  offers "drain now"; `make apply-now` asks, naming the requests. Then the
  restarts, in their order (the brake, the gate, then llama-swap; the front only when its own
  files changed, *or, 2026-10-15, its key groups: Task 31's notes*), read from `make logs s=gate`
  and the units' start times; a request sent during
  them, through the gate's own restart, is held, and goes through once llama-swap answers again,
  or reads `restarting`'s words at its deadline, never `llama_swap_down`'s; the phone gets
  `apply_restarted` and no `llama_swap_down`.

  *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5.)* Unless Task 2 has run, which it won't have in 2a, no step above reaches
  the phone, and these notification checks move to Phase 5's ntfy work (Task 2's note): S01's
  `unloaded`, `load_started`, `loaded` and `pin_ended`; S02's `resident_waiting`; S03's `refused`
  and its burst; and S17's `apply_restarted` with no `llama_swap_down`. The rest of each step stays:
  what pi, the web UI, the commands, `spark status` (its *waiting* and *recent* rows among them) and
  the front's and the gate's logs show. Each page these drills verify gains a dated line saying its
  phone alerts are checked in Phase 5.
- [ ] **Step 5: Commit.** **On the Spark:**

```bash
git add website/scenarios/s01-morning-start.md website/scenarios/s02-big-job.md \
  website/scenarios/s03-doesnt-fit-interactive.md website/scenarios/s17-changing-models.md changelog.md website/design/plan.md
git commit -m "docs(website): 🤖 S02, S03 and S17 verified, and S01's gate part" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

### Task 51 [Spark]: close Phase 2a

**Files:** the scenario pages' statuses; `website/architecture.qmd` (every 2a part solid);
`README.md`; `changelog.md`; `CLAUDE.md` and README §Conventions (any rule 2a changed);
`website/design/plan.md` (the forward look, Revisions, Phase 2a's status line);
`website/design/phase-2a-qa.md` (any decision made since it was written);
`website/design/phase-2a-retro.md` (new); this plan's Progress note. *(2026-11-09, Task 44k: and,
for the usage meter's counter, `website/scenarios/s26-what-it-cost.md` and
`website/design/usage-meter-counter.md`, which Step 7's `git add` names.)*

*(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped, the
NAS phase now 5.)* **Phase 2a closes without ntfy** unless Task 2 has run, and says so: in the
Progress note, plan.md's Phase 2a status line and the retrospective, which name Task 2 and the
drills' notification checks as Phase 5's. On the architecture page, every 2a part turns solid but
ntfy, the phone's and the Mac's alerts, and the edges into ntfy, which stay dashed, labelled Phase
5. Step 2's `make doctor` passes with its one WARN, `ntfy: not set up (Task 2, Phase 5)` (Task 33),
and Step 5's forward look carries the watchdog's Compose file to Phase 5, with ntfy.

- [ ] **Step 1:** **on the Spark**, `uv run --frozen --project spark spark docs check-scenarios`,
  `spark docs stack --check` and `spark docs notifications --check`; the docs true against the box.
- [ ] **Step 2 [Dan, on the Spark]:** `llama-swap.env` removed, the rollback no longer needed, and
  `hf/tmp`, which nothing names any more: emptied as `spark`, its owner, and the empty folder then
  removed as root, so root never deletes through a folder `spark` controls. **On the Spark**
  (Dan; sudo):

```bash
sudo rm /etc/local-ai/secrets/llama-swap.env
sudo -u spark find /var/lib/local-ai/hf/tmp -mindepth 1 -delete
sudo rmdir /var/lib/local-ai/hf/tmp
sudo -k
```

  Then `make doctor` passes, and `spark doctor --full`.
- [ ] **Step 3 [Dan]:** the private findings (load times, readings in context, anything about the
  tailnet) listed in the chat for the vault, never in the repo.
- [ ] **Step 4: Council review,** four reviewers against plan.md's Phase 2a and this plan: goal-fit
  and scenarios; reliability; security and simplicity; toolstack. The fixes, one commit each.
- [ ] **Step 5: Forward look:** what 2a teaches 2b, 2c and later — the reserve, the journal
  question, pi's own retries, the engines' own user, the network namespace, LiteLLM against the
  front, the watchdog's Compose file, and the deferred notes' *For later phases* list at this
  plan's foot — into plan.md, with a Revisions line; and into `phase-2a-qa.md`, any decision made
  since it was written.
- [ ] **Step 6:** the retrospective.
- [ ] **Step 7: Commit.** **On the Spark:**

```bash
git add website/scenarios/s01-morning-start.md website/scenarios/s02-big-job.md \
  website/scenarios/s03-doesnt-fit-interactive.md website/scenarios/s05-memory-critically-low.md \
  website/scenarios/s14-gate-down.md website/scenarios/s17-changing-models.md \
  website/scenarios/s26-what-it-cost.md website/architecture.qmd \
  README.md changelog.md CLAUDE.md website/design/plan.md website/design/phase-2a-qa.md \
  website/design/phase-2a-retro.md website/design/phase-2a.md website/design/usage-meter-counter.md
git commit -m "docs(plan): 🤖 close Phase 2a: scenario statuses, the forward look, the retrospective" \
  -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

***

## ⇄ Switch point — Spark → Mac

- [ ] The Spark session runs *Before every push* with `phase-2a`; **Dan OKs** the push; **on the
  Mac**, `git switch phase-2a && git pull`.

***

### Task 52 [Mac]: the Mac check, the site and the merge

- [ ] **Step 1:** `make test lint docs`, on bash 3.2 and GNU make 3.81: the Makefile's new targets,
  the leak hooks, and the socket tests on the Mac's short paths; the site renders with no warnings,
  the notifications page among the reference pages. ~~Task 9's uid test and Task 19's tests over
  real sockets skip, with Task 9's reason (*SO_PEERCRED is Linux's, and the gate runs only on the
  Spark*), as expected, beside the skips for a tool the Mac lacks that a test names
  (`systemd-analyze`, say); any other skip is a finding.~~ A Mac difference is fixed here, with its
  test, and in this plan. *(Corrected 2026-10-08, at Task 9's review.)* Task 9 has four expected
  skips, each for a Linux-only fact:
  - the uid test and `test_a_tcp_request_carries_no_peer_cred`, for `SO_PEERCRED`;
  - `test_a_tcp_socket_from_systemd_keeps_tcp_nodelay`, for `SO_PROTOCOL`, without which
    `socket.socket(fileno=)` leaves a TCP socket's protocol 0 and asyncio sets no `TCP_NODELAY`;
  - `test_sd_notify_reaches_an_abstract_socket`, for the abstract socket namespace.

  Those four, Task 19's tests over real sockets (with Task 9's reason, *SO_PEERCRED is Linux's,
  and the gate runs only on the Spark*) and those for a tool the Mac lacks that a test names
  (`systemd-analyze`, say) are the expected skips; any other skip is a finding. *(Added 2026-11-09,
  Task 44k:)* the usage meter's Task 44d adds a `spark front` subprocess test that takes Task 9's
  reason, and is expected too. The counter's plan (*After the Mac round*, step 1) records that
  `test_bootstrap`, `test_brake`, `test_tested_against`, `test_tickets`, `test_launch`,
  `test_notifier_script` and `test_ntfy_records` failed on the Mac then, as they do at its base
  commit, from the Mac's environment: they come under *A Mac difference is fixed here*, above.
- [ ] **Step 1b: `make clients`, with the usage meter's keys** *(added 2026-11-09, Task 44k)*.
  **[Dan, on the Mac]**, once Task 44l's Step 1 has made OpenCode's and Hermes Agent's keys:
  `make clients` writes both providers on their own keys, and each answers through `make tunnel`
  with its own, as [OpenCode and Hermes Agent](../how-to/opencode-hermes.md) checks. Until those
  keys exist, `make clients` gives them 401s; that page's rollback commands point them back at
  `SPARK_API_KEY`.
- [ ] **Step 2: CI's parity** (workflows are the Mac's): `.github/workflows/ci.yml` gains `spark docs
  notifications --check` beside `spark docs stack --check`, and shellcheck of
  `stack/host/local-ai-notify` and `stack/host/local-ai-agent-oom` beside bootstrap's. Commit;
  *Before every push*; **Dan OKs** the push; CI is green. **On the Mac:**

```bash
git add .github/workflows/ci.yml
git commit -m "ci(repo): 🤖 check the notifications page and shellcheck 2a's host scripts" -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

- [ ] **Step 3: Merge,** with Dan's OK. **On the Mac:**

```bash
git switch main && git pull
git merge --no-ff phase-2a -m "chore(repo): 🤖 merge phase 2a" -m "Co-Authored-By: Claude Opus 5.5 (1M context) <noreply@anthropic.com>"
```

  Then *Before every push* with `main`, and **Dan OKs** `git push origin main`. **On the Spark**,
  as you and then as `agent`, each clone moves to `main`.

***

## Phase 2a is done when

- [ ] S01's gate part, S02, S03, S05, S14 and S17 are verified: their pages read *verified* with the
  date, but S01, which stays `planned` with a dated note recording its gate part until 2b's menu
  bar, and S05, which stays `phase: 1`. *(2026-10-14, Dan's decision: ntfy optional, moving with
  the NAS phase; Phases 4 and 5 swapped, the NAS phase now 5. Phone alerts are no longer a 2a
  item: they arrive with Phase 5, when Task 2 sets ntfy up, and each of these pages says its phone
  alerts are checked then.)*
- [ ] *(2026-10-14, the same:)* The stack runs without ntfy: the units start without its files,
  the failure notifier and the brake's own alert do nothing, successfully, and say so in the
  journal, and `spark status` and `make doctor` show *ntfy not set up (Task 2, Phase 5)*, the
  latter as a WARN.
- [ ] Qwen3.8-27B is the registry's coder, and pi completes a task with it from the Mac and from
  tmux as `agent`.
- [ ] The soak has measured every footprint, the coder's included, and the registry holds the
  numbers.
- [ ] The CUDA-allocatable ceiling is measured, and recorded as *at least* the figure reached when
  the method stops at the reserve.
- [ ] The brake's timings, `MemAvailable`'s lag, swap (down to 24 GiB available) and earlyoom's
  order are recorded.
- [ ] Route A's decode, time to first token and prefill are recorded against ~~Phase 5's~~ Phase 4's
  table *(2026-10-14, Dan's decision: Phases 4 and 5 swapped, the bake-off now 4 and the NAS 5)*.
- [ ] *(Added 2026-11-09, Task 44k:)* The usage meter's counter is deployed (Tasks 44a–44l, finished
  before Task 45) and counting through the soak: `make doctor` passes `usage records`, `gate ledger`
  and `counting`; Task 45 has recorded the front's peak memory with the scanner, under its 512M, with
  no rows dropped, and rows checked against Pi's own counts as a verdict only; Tasks 49 and 50 have
  seen the rows and ledger rows they name; and Task 52's `make clients` gives OpenCode and Hermes
  Agent their own keys. *(Added 2026-11-12, the first numbers' Task U12:)* With it, Tasks U1–U14's
  summary: `make doctor` also passes `usage sessions` and `meter prices`, and `make usage` prints
  the four periods.
- [ ] `make test lint` is clean on the Spark and `make test lint docs` on the Mac, and CI is green;
  README §Current state, the changelog and the architecture page are true; the council review is
  done and the forward look applied; `phase-2a` is merged to `main` with Dan's OK.

***

## How the command blocks were checked

Every command block above was run on 2026-10-07, before it went in:

- **Run for real, read-only, on the Spark:** Task 1's digest check (Docker Hub answered the pinned
  digest); Task 36's check block, again after the plan review added `launch/started` (on the box as
  it stands, before bootstrap: the users and folders missing, as expected); Task 38's ports block
  (it listed 9100 and 5800–5802 that day); Task 38's bind block, as you, for 9100 and 900 (`bound …
  0 times in 30 s` for each); Task 39's `lsmod`; Task 40's two lines, as you (your score is 0, and
  the second line succeeded: why the check tells a set floor from none); Task 49's watch loop,
  against 9100 and against a port nobody holds (`200` and `000`). Added with the forward-and-back
  council's fixes: Task 39's new check block (the engines' three pids the same on both lines, and
  the two units' times); Task 38's made-up-model request, against today's 9100, where Phase 1's
  llama-swap answered with its own 404; Task 40's tmux-server line, as you (0).
- **In a scratch clone of this repo on the Spark:** Task 38's rollback render check (it rendered
  `main`, `-listen 127.0.0.1:9100` and `llama-swap.env`) and its `git worktree` steps; Task 42's
  Mac block (the Mac's real-task check's until the plan review moved it), with a temporary `HOME`
  (it wrote the provider); every task's commit form, Task 40's and Task 52's new ones among them;
  Task 52's merge; Task 37's `main` worktree, its commit on `main` and the merge into `phase-2a`,
  and the worktree's removal.
- **With stand-ins that log their calls** for `sudo`, `systemctl`, `docker` and `make`, since the
  real ones would change the box: Task 38's rollback and cutover blocks; Task 37's container check;
  Task 49's crash-loop blocks; Task 48's drill block, against a copy of `stack/models.yaml` (the
  three thresholds written at `a + 10`, `a + 5` and `a + 6`, the copy `644` under a `0077` umask,
  and the copy loaded through the registry's own loader), with the deployed registry's three
  threshold lines read on the box and `/opt/local-ai/etc` read as `root:spark-admin 2775`; Task
  48's gate-down block and its put-back; Task 51's removals, on stand-in folders; and Task 38's
  cutover as two blocks, so a `make apply` that fails stops before the sockets and services start.
  Task 38's `PATH` link ran with a temporary `HOME`.
- **Smaller, in the scratchpad:** Task 43's fill: its `MemFree` arithmetic on the box's own
  `/proc/meminfo` (`MemFree` read 9.3 GiB that day, so it would fill nothing: E.1's case held
  already), and the fill itself with 64 MiB in place of the computed size, and with none. Task
  40's copy for `agent`, with a stand-in `hog.py`: the folder `755`, the file `644`, and `uv run
  --no-project` running it from another folder.
- **Not blocks:** the commands of the CLI this plan builds (`spark make-room`, `spark load`, `spark
  logs`, `spark clients … --http-idle-timeout-ms`) appear inline, since they can't run before their
  tasks; their tests pin them. So do `make` targets that need sudo (`make bootstrap`, `make
  install-units`), which exist and are run as Phase 1 ran them. Each runbook's blocks are run in the
  task that writes them, on stand-ins, and its report says how.
- **The pytest form** in *How a code task runs* was run on `spark/tests/test_registry.py` (108
  passed). *(2026-10-15: its new form, `make test ARGS="spark/tests/test_registry.py"`, was run
  on the Spark, under the cap: 174 passed, the file having grown since. The old form is now
  refused there.)*
- **ntfy's Compose file:** `docker compose config` with stand-in values read the file's shape this
  task's test pins (Docker's CLI needs no daemon for it): with the values it printed the service,
  a bcrypt hash's `$` kept; without them it stopped, naming `NTFY_BASE_URL`.
- **systemd 255 and ntfy's optional files** *(2026-10-14, for Task 25's note: ntfy optional, moving
  with the NAS phase)*: transient user units on the Spark (`systemd-run --user --wait --pipe`),
  with stand-in files in the scratchpad that hold no secret, each running a script that printed
  only whether the unit started, whether its credential existed and its size. `LoadCredential=` of
  a missing file alone: result 243. With `SetCredential=` for the same id: the default, 10 bytes
  for `not-set-up`; with the file there, the file's 16. An empty `SetCredential=` value: no start.
  `ImportCredential=` of a name in no store: started, no credential. `EnvironmentFile=-` of a
  missing file: started; without the `-`: no start. `systemd.exec(5)` at systemd 255 was read for
  `SetCredential=` and `ImportCredential=`.

***

## Deferred notes for implementers

The plan review (2026-10-07) found 1 Critical, 18 Important and 24 Minor items, and its re-check
5 Important and 11 Minor more, and its final check 2 Important and 5 Minor more. Every one is
fixed above (one Minor of the re-check, n-9, needed no change) but part of one Minor, the first
note here, and two of the final check's, f-2 and f-5, below; the others are what the fixes leave
for the tasks that meet them. The forward-and-back council's (0 Critical, 40 Important, 57 Minor)
are all fixed above, or in plan.md and the pages it names, but the Minors listed last here.

- **`brake/events.jsonl` grows.** The brake appends a few lines per brake episode and never trims
  the file (m-11). Keying on boot id and `seq` (Task 13) makes a removed or restarted file safe, so
  Task 23 may trim it at the brake's start check, keeping this boot's lines, if the file is ever
  large enough to matter; 2a doesn't need it.
- **The hog's and the ceiling script's pace** (Tasks 40 and 41) is set against Task 23's starting
  constants. Their `test_its_pace_stays_under_the_rate_watch` tests import the brake's constants,
  so Task 47's new ones re-check them; if one then fails, the pace changes with the constants, in
  the same commit.
- **A front restart inside apply cuts the requests it holds** (the final check's f-2). They are
  open connections, so when the front itself restarts (only when its own files change; *since
  2026-10-15, Task 31's review, also for the app's environment, the registry's key groups and
  `make restart-front`*), its held
  requests are cut, not answered `restarting`: pi retries a connection error, and the web UI shows
  one. plan.md says so; nothing more is planned for it.
- **Apply's hold beside a make-room hold** (f-5). Task 29 doesn't word a `held` row when both stand;
  put both on the row, apply's first, and add the case to its test.
- **`spark status`'s `waiting` words** (Task 29) cover the six reasons in `gateproto.WAITING_WHY`
  (seven since 2026-10-08, the controller's ruling, at Task 15: `draining`; eight since
  the controller's ruling, at Task 15's review: `swap_refused`; nine since the controller's ruling, at Task 15's re-review: `ticket`);
  a reason added later needs its line, and Task 29's test reads the tuple, so it fails until the
  line is written.
- **make-room starts from the gate's own figure** (added 2026-10-07, at Task 6's fix round 1, the
  controller's ruling; plan.md, rule 4's *What it frees*). Task 30's `spark make-room <size>`
  takes *free for a load* from the gate, rule 9's figure with its ceiling and starting terms, as
  `budget.make_room_plan`'s `free_now_gib`. It never works out `MemAvailable` less the reserve and
  the growth owed: where the CUDA ceiling binds, that count could find nothing to unload, and Dan's
  retry would be refused again.
- **A key label pi's retry list matches is refused at startup** (added 2026-10-07, at Task 6's fix
  round 2, the controller's ruling). The private key list's labels go into refusals (*Not loading
  the coder for <label>*, *<label> already has as many requests …*), and render never reads that
  file. Whichever task first loads `keys.yaml` at run time, the front's (Task 20) or the gate's,
  refuses at startup a label that `messages.pi_retry_match` matches, with a plain error naming the
  key, as `render.check_words` does for the registry. *(Done 2026-10-08, at Task 19:
  `registry.parse_keys` refuses it, naming the key, so `spark gate`, `spark front` (Task 21) and
  `load_keys` all do.)*
- **A brake with nothing loaded needs words** (added 2026-10-07, at Task 7's review, the
  controller's ruling), for Tasks 13 and 23. `brake_fired` refuses `unloaded=[]`, so a brake that
  pauses new loads with no model to unload (memory taken by something outside the stack) has no
  alert today. Whichever of the two first meets that case words it in `messages.py`, with its test:
  the reading, the line, *nothing of the stack's was loaded*, and the pause. *(Worded 2026-10-08, at
  Task 13: `brake_fired` with `unloaded=[]`, its first alert only, reads *… under the 20 GiB line.
  Nothing of the stack's was loaded, so there was nothing to unload; new loads are paused. …*; a
  follow-up still needs an unload.)* *(Sent 2026-10-08, at Task 14, the controller's ruling: the gate
  sends it once a `fired` has had no unload for `FIRED_ALONE_S` and the gate holds no model; with a
  model loaded, the `unload_unanswered` form instead.)*
- **`model_not_found` bursts key on the shown model** (added 2026-10-07, at Task 7's re-review),
  for Task 14. Keyed on the client's raw name, each varied unknown name would go at once and
  never collapse; key the burst on the model the words show (`_shown_model`'s, nothing for a name
  they don't show), so a stream of bad names collapses into one notification with a count. *(Done
  2026-10-08, at Task 14: the notifier keys it on `messages.shown_model`.)*
- **make-room with nothing loaded stops there** (added 2026-10-07, at Task 7's re-review), for
  Task 19. After *Nothing is loaded, so there is nothing to unload.*, the command ends: no
  `room_too_much` question and no `room_all` confirmation (*Unloaded everything …*) follow it.
  *(At Task 19, 2026-10-08: the gate unloads and holds nothing until `/v1/make-room` takes a plan's
  id. With nothing loaded, `/v1/make-room/plan` answers a plan whose `candidates` and `unload` are
  empty, which `room_list` reads as that sentence. So the stop is the command's own: Task 30's
  `spark make-room` posts no `/v1/make-room` after it. Left for Task 30, with its test.)*
- **CI checks the notifications page** (added 2026-10-07, at Task 7, the controller's ruling). Task
  7's `website/reference/notifications.md` is generated from the registry; `make docs` writes it,
  and `test_the_committed_notifications_page_is_current` fails while it is stale. Task 52, on the
  Mac (a workflow change the Spark's token can't push), adds `uv run --frozen --project spark spark
  docs notifications --check` to `.github/workflows/ci.yml`, beside the Stack page's check.
- **A recorded pid is checked by its start time** (added 2026-10-08, at Task 8's review, the
  controller's ruling), for Task 13. Task 8's `procs.engine_pid` takes a `recorded` pid that is
  alive and runs as `spark` as it is, so a pid the kernel handed to another `spark` process after
  the engine died would be read as the engine, and its `RssAnon` as the engine's growth. `Ticketed`
  records the engine's start time, `/proc/<pid>/stat` field 22, read after the line's last `)`
  (the name in parentheses before it can hold spaces and brackets; field 3 comes first after it,
  so field 22 is the 20th word, checked on the Spark, 2026-10-08), and `engine_pid` checks that it
  matches, so a reused pid is never read as the engine. *(Done 2026-10-08, at Task 13:
  `procs.start_time`, `Ticketed.start_time`, and `engine_pid`'s `recorded_start`.)*
- **An `RssAnon` the gate can't read credits no growth** (added 2026-10-08, at Task 8's review, the
  controller's ruling), for Tasks 15 and 18. `procs.rss_anon_gib` gives None for a process gone or
  a status without the line, and a `PermissionError` from `/proc` propagates. A None at either end
  (`ModelRecord.rss_anon_at_load_gib` at the load, or the reading now), or an exception reading
  it, credits **no** growth: *owed* stays the footprint less the load's fall, which errs safe.
  None is never read as 0, which would count the engine's whole `RssAnon` as growth on top of the
  fall that already measured it. Task 18's background read catches `PermissionError` and `OSError`
  on each read and reports it under `health`, so a failed read never ends its loop.

- **The v257 stand-in restarts on its port** (added 2026-10-08, at Task 12's review, the controller's
  ruling), for Tasks 17, 18 and 32. A test of the residents' return after a restart, apply's
  restart, or llama-swap answering again uses `await fake.restart(down_s)`: the stand-in's
  shutdown, nothing listening for `down_s`, then the same port serving with every engine stopped
  and its logs empty, as v257 starts. A second `serve_fake` would start on a new port, which the
  gate under test wouldn't follow.

- **doctor's example address is the front's from the cutover** (added 2026-10-08, at Task 10's
  review, the controller's ruling), for Task 33. `doctor.py`'s refusal of a `SPARK_LLAMASWAP_URL`
  that isn't an http(s) URL offers `http://127.0.0.1:9100` as an example, and `test_doctor.py`
  pins that string. Since Task 10, `paths.LLAMASWAP_URL` defaults to `http://127.0.0.1:900`, and
  from the cutover 9100 is the front's. Task 33's rewrite offers 900, or no address, and moves the
  test with it.

### Minors the forward-and-back council left for the tasks that meet them

- **`route_not_served` has no next step, and `loading` says "try again in a minute" with no
  `Retry-After`** (the docs reviewer's m8). Both are the design's words; Task 6 keeps them, and the
  close (Task 51) weighs a next step and a retry-after against pi's retry list.
- **A world-writable lock in the deployed tree** (the box reviewer's M-7):
  `/opt/local-ai/python/.lock` is `0666`, uv's. If `uv sync --frozen` takes it, `agent` could stall
  `make apply`'s sync while apply's hold is renewed; Task 35 checks whether it does, and if so
  bootstrap makes it `0664`. *(Checked 2026-10-15, at Task 35, with uv 0.12.18 on a copy of the
  deployed app and its Python, with `UV_PYTHON_INSTALL_DIR` and `UV_LINK_MODE=copy` as apply sets
  them, and `strace`: the sync runs under the hold whenever llama-swap or the front restarts
  (apply.py, after the drain). It never opened `/opt/local-ai/python/.lock` while the Python that
  `.python-version` names was installed: a sync with nothing to do, after a changed file, and with
  no venv. That lock guards installing a Python, which wasn't tried. Every sync took two others: the
  venv's, `/opt/local-ai/app/.venv/.lock`, and the project's in `/tmp`, `uv-<hash>.lock`, both made
  `0666` by uv itself, whatever the umask. A process holding the venv's made the sync wait,
  silently at uv's default verbosity, 300 s (uv's `UV_LOCK_TIMEOUT` default), after which uv synced
  without the lock and exited 0; the project's held the sync the same way, until it was let go, or
  until `UV_LOCK_TIMEOUT=2` ran out, when uv went on without it. `flock` takes an exclusive lock on
  a read-only file descriptor, so `0664` wouldn't stop `agent`: only a mode closed to others, or a
  lock out of its reach, would. deploy.md says what Dan sees, under Every later change, and that
  Ctrl-C ends the hold; the remedy is the controller's to rule on.)* *(Resolved 2026-10-15, the
  controller's ruling: no mode change. `make apply` runs the app's sync before taking its hold, so
  a lock another account holds can only delay apply, never hold every request. The sync is
  bounded at 3 minutes, `SYNC_TIMEOUT_S`, with uv's `UV_LOCK_TIMEOUT` set past it so uv never goes
  on without the lock first. One that hits the bound is stopped, says *the app's sync waited on a
  lock: <path>* (uv names it at `-v`), and exits 1, with nothing restarted and no hold taken.
  Task 32's note has the rest.)*
- **`agent`'s two curls in Task 38 Step 7 are prose** (the execution reviewer's m-9): written as a
  block there, run on stand-ins, when Task 38's runbook is.

### For later phases (Task 51's forward look)

From the later-phases reviewer's Minors, each for the phase named; none needs work in 2a:

- **2b:** `ssh brightroar spark status --json` won't find `spark`, since Dan's `.bashrc` returns
  before adding `~/.local/bin` for a non-interactive shell: the menu bar calls the absolute path,
  or bootstrap links a root-owned `/usr/local/bin/spark` (M-2). A menu-bar *stop-all* is
  `make-room --all`, which holds the whole box: the menu needs `--done` beside it, and the hold in
  its title (M-3). The notification list is closed: the watchdog's *box unreachable* and `agent`'s
  hooks need types of their own, the hooks' as typed messages with no free text, since an agent's
  text on the lock screen is a prompt-injection channel (M-4). The Mac's subscriber needs read
  tokens and a priority filter across the three topics (M-5). The watchdog can't reach the front's
  or the gate's health from off the box: an SSH forced command for `spark status --json`, with a
  key and an ACL grant of its own (M-6).
- **Phase 3:** the failure notifier covers four units, and Postgres or LiteLLM down need types and
  units of their own (M-11); a gated model's HF token on `spark-pull`, with the hf_xet log check
  still due (M-13).
- **Phase 4:** *(~~Phase 5~~ until 2026-10-14, Dan's decision: Phases 4 and 5 swapped, the
  bake-off now 4 and the NAS 5)* a container engine that runs as a non-root uid needs `spark`'s gid
  to read the cache (M-13).
- *(2026-10-14, Dan's decision: ntfy optional, moving with the NAS phase; Phases 4 and 5 swapped,
  the NAS phase now 5.)* **Phase 5:** the 2b items above that need ntfy move here with it: the
  watchdog's *box unreachable* type and its route to the front's and the gate's health (M-4, M-6),
  and the Mac's subscriber with its read tokens and priority filter (M-5). `agent`'s hooks' types
  (M-4) stay 2b's; what they post reaches a phone or the Mac from here.
- **Phase 6:** per-person keys make the front's journal, which names the key, a per-person usage
  log, and `GET /v1/models` shows every model to every key (M-9); caps are per key, and an event
  needs them per group (M-10).
