# local-ai

Personal local-AI stack for a **single DGX Spark (GB10)**, reached from a MacBook or other devices
over Tailscale (the primary path), the home LAN, or WireGuard (for a device on another tailnet).
Design settled on 2026-09-23. Phase 0 is built: the leak-guard hooks and CI, the `spark` CLI's leak
check and docs tools, the host bootstrap (applied to the box on 2026-09-24), and the docs site with
its runbooks and scenario pages. Phase 1 is built too (2026-09-29): since 2026-09-28 the box serves
its four models through llama-swap, with Open WebUI served to the tailnet over HTTPS and Pi on the
Mac and as `agent`. [Its retrospective](website/design/phase-1-retro.md) records what Phase 2
inherits; the plan's Phase 2 line says what comes next. Orca and the web UI on the Mac came in
between, as docs, not a phase (2026-09-30). Phase 2a's cutover (2026-10-16, its Task 38) put a front
and a gate in front of llama-swap, which moved to 127.0.0.1:900; the rest of Phase 2a is still being
built on the `phase-2a` branch.

**The machine is a GIGABYTE AI TOP ATOM** (`ATAGB10-9002` rev 1.0), hostname `brightroar` — an OEM
DGX Spark variant, **not** NVIDIA's Founders Edition. In this repo "the Spark" always means this
box. GB10 silicon is identical, so all the GB10 material applies; anything vendor-specific
(recovery media, firmware, support) comes from GIGABYTE, not NVIDIA. Full spec:
[`README.md`](README.md#hardware).

**Read [the plan](website/design/plan.md) before proposing any architecture.** It holds the goals,
the constraints, the decisions with Dan's reasoning, the design, the phases, and the open items and
risks; its Revisions list records every change to it. It replaced `planning.md`, the initial plan,
on 2026-09-23 — the original is in git history (`git show f62d2c7:planning.md`).
[`README.md`](README.md#current-state) §Current state records how the machines actually stand,
[`cosmicbboy-local-ai.md`](cosmicbboy-local-ai.md) holds the GB10 hardware facts, and
[`changelog.md`](changelog.md) logs what changed on the machine and when.

## Non-negotiable constraints

- **Claude Code and Claude Desktop stay untouched.** No gateway, proxy, `ANTHROPIC_BASE_URL`, or
  globally-installed MCP servers anywhere in the Claude path. The Spark is a *separate* mode for
  the harnesses (Pi, OpenCode, Posit Assistant (`pa`) and Hermes Agent, as
  [the Architecture page](website/architecture.qmd#harnesses) defines them), my own pipelines and
  apps, and a web UI. Violating this defeats
  the repo's primary goal. Hooks that only report — copying a session's events to an app on my own
  machines that passes none of them on, as Orca's status hooks do — are allowed, as long as they
  exit 0 and print nothing or `{}` (no decision, no added context, no changed tool input) and
  change nothing about Claude's endpoint, login, model, permissions or flags. Such an app adds
  only its own hook entries to `~/.claude/settings.json`, and no Claude that Orca starts or resumes
  runs with `--dangerously-skip-permissions` or any other bypass (2026-09-28; the plan's *Claude
  is untouched* constraint has the full wording).
- **One Spark, not two.** The reference repo is a 2-node cluster. Do **not** apply its RoCE, NCCL,
  Ray, or `TP=2` material here — none of it can affect a single node. `cosmicbboy-local-ai.md` §H
  lists exactly what's excluded and why.
- **Secrets by reference only** — `${VAR}` expanded at call time, values in `~/.secrets`, never
  committed or printed. Every config file added here must stay secret-free — see the publishing rule below.

## ⛔ Public repo — history is permanent

`github.com/chendaniely/local-ai` is **public**. Anything committed is world-readable from the
moment it is pushed, and **a later commit that deletes it does not remove it**. It remains in the
history, in every clone and fork, and in GitHub's dangling objects, which stay reachable through
the API long after no branch references them.

**So the check happens before `git add`, never after.** A follow-up "remove secret" commit is not
a fix and must never be treated as one.

Never write into this repo:

- **Credentials of any kind** — keys, tokens, passwords. Names only (`${VLLM_API_KEY}`), never
  values.
- **Tailnet IPs (`100.x`) or full LAN addresses.** A bare last octet (`.200`) is fine where the
  subnet is not also stated.
- **The home connection's public addresses** — its public IPv4 address and its IPv6 prefix. Either
  one identifies the household.
- **MAC addresses, serial numbers, or other per-unit identifiers.**
- **Personal hostnames or DDNS names that resolve from outside**, including the Synology and
  YouTrack ones.
- **Unread terminal paste.** `env`, `ip addr`, `tailscale status`, `docker inspect` and
  `nvidia-smi` output all carry identifiers. Read it before it goes in.
- **Any live figure from the usage meter** (added 2026-11-09, from its design): a row, a count, a
  total, a spend, the payback or the break-even date, on the site and in a commit message too. Its
  fixtures and examples are invented, and a check against real rows prints only a verdict ("within
  N %"), never the figures.

Internal hostnames (`brightroar`, `heartsbane`) and the GB10 hardware facts are deliberate
exceptions — they are documented because the repo is useless without them.

**Where that material goes instead.** Banning it here does not make it unnecessary — the MACs, the
full addresses, the serial and the purchase record still have to be written down somewhere. They
live in the Obsidian vault, in `zettelkasten/local-ai/`. The entry note is
`brightroar Local AI Stack.md`, which records the split explicitly — what belongs in this repo
versus what belongs there — and holds the slots for the full factory hostname, both NIC MACs, the
full LAN and tailnet addresses, the serial/service tag, the purchase record, and the accounts
created during first-time setup. That vault has no git remote.

Phase 0 added a few more private files, all outside the repo: one secret file per service on the
Spark, the denylist the leak-check hooks read (one on each machine), and the Tailscale ACL policy.
A private values file holding the NAS and LAN addresses the configs need is still to come. The
vault's entry note records each one when it is created. Phase 2a adds the private key list,
`/etc/local-ai/keys.yaml` on the Spark (2026-10-15): the client keys' names, groups and labels,
private but not secret, and never in this repo. The usage meter adds a snapshot of the Mac's
harness session stores (2026-10-23), `~/.local/state/local-ai/usage-snapshots/2026-10-23/` on the
Mac, `0700`: where the meter's lifetime baseline reads everything from before its counter started
(the design's §7). It holds full chat text, so nothing from it enters this repo but numbers.
The meter's first numbers add two more, on the Spark (2026-11-12, ~~built; it deploys with Task 44l (not yet deployed)~~
deployed with Task 44l the same day):
the private file `~/.config/local-ai/meter.yaml`, `0600`, holding the Spark's all-in price and Dan's time
zone, never in this repo and checked by presence only; and `/var/lib/local-ai/usage-sessions`, Dan's,
group `spark-admin`, `2750`, the rows imported from the Mac's OpenCode. Nothing from either enters this
repo but a verdict. The counter's own two folders are on the Spark since the same deploy:
`/var/lib/local-ai/usage`, the front's rows, `spark-front:spark-admin 2750`, and `/var/lib/local-ai/gate-ledger`, the
gate's, `spark:spark-admin 2750`. Their rows hold numbers, times, model names and, in the front's, the key's name, so
they are Dan's to read and nothing from them enters this repo but a verdict. Task 44l's snapshots, taken just after counting began (2026-11-12; their folders are dated
2026-11-13, by UTC), add three more, each holding full chat text:
- Open WebUI's database, a root-only copy, `0600`, in `/var/backups/local-ai-usage` on the Spark, `root:root 0700`.
  It also holds password hashes and users' keys.
- `agent`'s Pi sessions, as an archive, in Dan's `~/.local/state/local-ai/usage-snapshots/2026-11-13/` on the Spark,
  `0700`.
- A fresh copy of Hermes's `state.db` in the Mac's `~/.local/state/local-ai/usage-snapshots/2026-11-13/`.

Nothing from them enters this repo but numbers.

⚠️ **Somewhere else is not permission to write values down.** Credentials stay by reference in the
vault too, exactly as in *Non-negotiable constraints* above — which secret exists, where its value
lives, and the variable it is referenced as; never the value, never a masked prefix. The vault
syncs to a NAS and across several machines, so a leaked vault must not be a leaked credential.

**If something sensitive does get pushed:** rotate the credential *first* — that is the only step
that actually closes the exposure — then rewrite history with `git filter-repo` and force-push.
Treat the rewrite as cleanup, not remediation; assume the value is already compromised.

## ⛔ Docs must be true

This repo is **almost entirely documentation** — right now the docs *are* the product, not a
description of one. That makes a wrong doc worse than a missing one: it gets believed, acted on,
and copied into the next decision before anyone checks it. The damage is never local, because
every file here feeds the next.

**Fix the doc in the same change that makes it wrong** — not "later", not in a follow-up commit.
If a change makes a sentence untrue, correcting that sentence is part of the change, and the
change is not done until it is.

**The architecture diagrams are kept true first** (Dan's rule, 2026-09-30). The diagrams on
[`website/architecture.qmd`](website/architecture.qmd) are the quickest way for a person to see
what is running and how a request gets through — for Dan, easier than any page of prose — so a
wrong one misleads more than any wrong sentence. A change that adds, moves or removes a part or a
path (a service, a port, an account, a link between machines), or builds a planned part (dashed
turns solid), updates the diagrams and the page's scenario table in the same commit; the change
isn't done until they match. When unsure whether a change touches them, open the page and check.
Diagrams live only there: other pages link to them rather than drawing their own copy. The one
exception is the overview (Dan's decision, 2026-10-14): the simple picture of the tools and how a
request reaches a model lives in one file, `website/_overview.qmd`, which the Architecture page and
the site's home page both include, never copy. It is one of the Architecture page's diagrams and is
kept true with them; any part or path it shows changes there in the same commit.

These files are not independent. Known sync obligations:

| When this changes | This must change with it |
|---|---|
| Anything about the box — hostname, network, installs, OS | `changelog.md` gains the dated entry **and** `README.md` §Current state gains the new *current* state |
| An open item gets settled | the plan's Requirements or Design gain the decision, its "Open items and risks" entry is marked resolved with the date, **and** a Revisions line records it |
| A hardware fact is corrected | `README.md` §Hardware, plus any number in the plan derived from it |
| The stack's behaviour changes | its page under `website/scenarios/` **and** its `spark doctor` check, in the same commit |
| A part or a path of the stack changes — a service, a port, an account, a link between machines, or a planned part that gets built | `website/architecture.qmd`'s diagrams (a built part turns from dashed to solid), the overview in `website/_overview.qmd` too when it shows that part, **and** its scenario table, in the same commit |
| Something learned affects a later phase | the plan and its Revisions, the affected scenario pages, **and** `changelog.md` if the box changed |
| A claim gets measured on this box | `cosmicbboy-local-ai.md` `[adapted]` → `[verified]` — never without the actual measurement |
| A harness is added or removed | `website/architecture.qmd`'s *Harnesses and clients* first, then its diagrams and the overview, this file's first constraint, **and** `README.md` §Design in one line — other pages say "the harnesses" and link there (Dan's decision, 2026-10-23) |
| Something another project relies on: the refusals in `spark/src/spark/messages.py`, the `Makefile`'s `tunnel` or `clients`, the names, roles or `resident` flags in `stack/models.yaml`, the key defaults in `spark/src/spark/clients.py`, the speech service's port or hosts in `stack/speech/serve.py`, `STATUS_SCHEMA`, or a `spark` verb spark-menu calls | `website/reference/projects.md`: its contract row if that part changed, **and** a notice to each project that relies on it: an issue in this repo labelled `notice/<project>`, which that project's own session closes (Dan's decision, 2026-11-10: "yes all your recommendations look good"); for my Python apps, `website/how-to/python-apps.md` in the same change. A project that starts or stops relying on the stack gains or loses its row. Each phase end re-checks the page against the projects (Dan's decision, 2026-11-10: "make sure all projects are aligned, and know of each other so changes do not break other things"). `spark/tests/test_contract.py` pins every one of these (2026-11-13): a change fails `make test`, naming the value, until its `CONTRACT`, the page and the notices are updated in the same change |
| A rule changes | This file, **and** the `README.md` §Conventions summary of it |
| Where private material lives | This file, `README.md` §My environment, and the vault's own entry note |

**Correct, don't delete.** Superseded material gets annotated with what replaced it and when. A
dated correction is information — it records what was believed and why it was wrong. A silent
deletion destroys that and invites the same mistake again.

**Keep unverified things marked unverified.** `README.md`'s factory-reset procedure is transcribed
from NVIDIA's docs and flagged *not yet performed on this box*; the GIGABYTE route is flagged
*reported but not verified*. Those markers are load-bearing. Never quietly upgrade one — promote it
only when something was actually done or measured, same as `[adapted]` → `[verified]`.

## GB10 gotchas that cause wrong work

- **`free -g`, never `nvidia-smi`** — the GPU shares the CPU's LPDDR5X pool and `nvidia-smi`
  reports `[N/A]` for memory.
- **~121 GiB unified memory total**, ~105–110 GiB usable for weights + KV cache. Models over ~110 GB
  do not fit at all. 128 GB is soldered — it is a permanent ceiling, not an upgrade path. The plan
  budgets against the CUDA-allocatable ceiling instead (~~reported near 102 GiB; to be measured~~ at least 98.25 GiB, measured 2026-12-07; the last note below) and
  keeps ~~≥24 GiB~~ ≥17 GiB (~~from the next deploy~~ since 2026-11-12's deploy; the last note below) free on admission. *(Phase 2a's design, 2026-10-07, approved by Dan the same day:
  the plan's rule 9. Render's half is built on the `phase-2a` branch (2026-10-07): `spark render`
  refuses always-loaded models that don't fit idle `MemAvailable` less the reserve and, since Task
  5's review, the ceiling too, and an on-demand model that doesn't fit beside them (one marked
  `needs_room`, with nothing loaded), each by the gate's formula at idle; and it only warns when
  every model loaded at once would pass the ceiling or leave memory under the warn line. This note
  first said the check would become the set's footprints within the ceiling; Dan made that a
  warning after the implementation plan's forward-and-back council, the same day. Not yet built,
  the gate's half: each load keeping the reserve free and holding back the growth the loaded
  models are still owed. ~~The reserve stays ≥24 GiB.~~ The design first lowered it to 22, and this
  note said so; after the design's council Dan put it back to 24 the same day, until 2a has
  measured the footprints.)*
  *(2026-10-08, Dan's decision: `spark render` on `main` has Phase 2a's corrected budget check,
  rule 9 in the plan on the `phase-2a` branch. It refuses always-loaded models that don't fit idle
  `MemAvailable` (117 GiB, the registry's `idle_available_gib`) less the reserve, within the
  ceiling, and an on-demand model that doesn't fit beside them with the reserve kept; it only warns
  when every model loaded at once would pass the ceiling or leave memory under the brake's warn
  line. Until then render summed every footprint against allocatable − reserve, 78 GiB, which
  counted the reserve twice. The launch check, live `MemAvailable` capped at the ceiling, less the
  reserve, at each load, and the brake are unchanged.)*
  *(2026-10-16, at Phase 2a's cutover, its Task 38: the gate's half is built and running. The gate
  admits each load by rule 9's formula, one at a time, keeping the reserve free and holding back
  the growth the loaded models are still owed, and `spark launch` starts nothing without the gate's
  ticket, keeping its own check as a backstop. The reserve is 24 GiB; the ceiling is still the
  reported 102 GiB, not yet measured (Task 41).)*
  *(2026-11-09, Dan's decision, replacing his of 2026-10-07 to keep 24 until 2a had measured the
  footprints: the reserve comes down to 17 GiB, the brake's line to 14 and the warn line to 21, in
  the registry from the next deploy; earlyoom stays at 12 and 9. His words: "yes the machine has
  been stable so far. let's drop down the reserve RAM to 15GB"; the registry refuses a reserve at or
  under the brake's line, so he chose 17, 14 and 21 from three options, because every Qwen3-ASR
  model then fits beside SGLang. These lines are unmeasured until Tasks 45 and 47.)*
  *(Deployed 2026-11-12, with the usage meter's counter, Task 44l: `make status` reads the brake's line as 14 and
  the reserve as 17.)*
  *(2026-12-07, Phase 2a's Task 41: the ceiling is measured, **at least 98.25 GiB**, a lower bound. Asked for
  0.25 GiB steps, every page touched, CUDA gave every one until `MemAvailable` was within a step of the reserve, 17,
  about 34 GiB of it taken back from the page cache; the method never allocates until failure. The registry records
  it as Task 41's Step 4 says (Dan's decision, the same day), so it binds by 1.75 GiB: 54.25 GiB is free for a load
  beside the always-loaded models, not 56. A first run, stopped at the script's old floor of 24, reached 90.50 and
  wasn't recorded. Deployed the same day; `spark status` reads the ceiling as 98.25 and binding.)*
- **Only 1 TB of NVMe**, and weights, the HF cache and NGC container images all share it. That is
  single-digit large models on disk. Don't plan a model zoo; the plan keeps weights local and puts
  cold storage on the Synology in its backlog.
- **One memory pool — nothing loads unless it fits.** Decided 2026-09-23: llama-swap supervises the
  engines and `spark-gate` admits a load only if it fits in free memory; it never evicts, never
  substitutes, and every refusal explains itself (the plan, *Admission and memory rules*). Don't
  design anything that loads models around the gate.
- **Overcommitting memory can hard-freeze the box** — no OOM kill, just a power cycle (reported;
  open NVIDIA driver issue #1358). The admission reserve and the brake exist for this; don't loosen
  them casually. *(Loosened on purpose on 2026-11-09, Dan's decision: the note above, on the reserve.)* *(Phase 2a's design, 2026-10-07, approved by Dan the same day; not yet built,
  loosens the brake on purpose, within bounds: its hold lifts by itself once memory has stayed above
  the warn line for 5 minutes and the reloads fit, at most once an hour; a hold found after a reboot
  waits for Dan; and the model that was loading when it fired doesn't reload by itself. The brake
  stays a unit of its own. The plan's rule 5.)* *(2026-10-16, at Phase 2a's cutover, its Task 38:
  built and running, the release in the gate, and in the brake its idle-first order and its watch on
  the rate of fall. Not yet seen acting on the box: Task 47 measures its timings, and Task 48's
  drill, S05, checks it.)* *(2026-11-09: its journal shows it pausing new loads on 2026-10-23 and 2026-10-26, outside any
  drill; what it unloaded isn't recorded there. Tasks 47 and 48 still stand.)*
- ~~**Never reload llama-swap while models are loaded**~~ **A llama-swap restart stops every model**
  *(heading changed 2026-10-16, at Phase 2a's cutover: 2a's `make apply` restarts it with models
  loaded, as the last note below says)* — in v257 a config reload stops every engine.
  Changes go through `make apply`, ~~which refuses to restart llama-swap while models are loaded~~
  *(Phase 1's, until 2026-10-16: since the cutover it waits for a quiet minute, as the last note
  below says)*; `make apply-now` restarts it anyway, when you choose to. (Corrected 2026-09-28,
  from Phase 1's council: this said `spark apply` "waits for idle or asks", which it never did.) *(Phase 2a's
  design, 2026-10-07, approved by Dan the same day; not yet built, replaces this rule once built:
  `make apply` restarts llama-swap with models loaded, once no request has been in flight for ~60 s
  by the front's counts, waiting 15 minutes at most before it offers "drain now" and then `make
  apply-now`, and the gate reloads the residents; without Dan's say (`make apply-now`), no request
  in flight is cut off, though a restart of the front itself cuts the requests it holds. Until 2a is
  built, the rule above stands. The plan's *Deploy workflow*.)* *(2026-10-16, at Phase 2a's
  cutover, its Task 38: built and deployed, so 2a's rule replaces the one above. The quiet wait
  hasn't yet run on the box: the cutover's own `make apply` ran with llama-swap stopped, and Task
  50's drill, S17, checks it. A bare `systemctl restart local-ai-llama-swap` still stops every
  model; at the cutover's check as `agent`, the gate saw llama-swap start anew with no apply
  announced and reloaded the three always-loaded models by itself, within 7 s. That reload has a
  bound: after such an unplanned restart each always-loaded model reloads by itself at most once an
  hour. After a second one within the hour the gate leaves them for Dan's `spark load`, and says so
  in its log and in one `resident_waiting` notification ("… have each used their one automatic
  reload this hour"), which reaches nothing until ntfy is set up; while the brake's hold stands,
  the reloads wait for its release; and a model the brake marked or was loading when it fired, or
  that Dan unloaded this boot, isn't reloaded.)*
- **Tens of tok/s is the realistic band** on a large MoE. Don't promise more: the reference repo's
  75 tok/s needed *two* Sparks **and** speculative decoding.
- **`sm_121`** — from-source builds need `CMAKE_CUDA_ARCHITECTURES=121` and
  `TORCH_CUDA_ARCH_LIST=12.1a`, or they silently target the wrong arch. NVIDIA's own llama.cpp
  playbook uses `121a-real`; which is right gets verified in Phase 1. *Checked 2026-09-28 (Phase 1,
  Tasks 11 and 13):* whisper.cpp built with `CMAKE_CUDA_ARCHITECTURES=121a-real` holds only
  `sm_121a` code (`cuobjdump --list-elf`), and it transcribes on this GPU. ggml's CMake itself turns
  a detected `121-real` into `121a-real`. So `121a-real` builds native code that runs here. No `121`
  build was made, so this says nothing about whether `121` fails.
- **The GPU set moves as one, and only on upgrade day.** The kernel, the NVIDIA modules built for
  it, the driver and CUDA are held together (`apt-mark showhold` lists them). Never unhold or
  upgrade part of the set, while debugging or otherwise: a kernel with no matching NVIDIA module
  boots without a GPU. It moves on upgrade day, as one, following `website/how-to/updates.md`, and
  `make hold-gpu` holds it again.

## Conventions

- `cosmicbboy-local-ai.md` labels every claim **`[verified]`** (measured on real GB10 hardware by
  Niels) or **`[adapted]`** (my untested translation to one node). Preserve these labels. Never
  promote `[adapted]` → `[verified]` without an actual measurement on this box.
- Reference repo: <https://github.com/cosmicbboy/local-ai> — Niels Bantilan's 2× Spark stack, read
  at commit `d32fab0`.
- Work here is self-contained (no external stakeholder, no deadline), so it tracks locally in the
  plan (`website/design/plan.md`) — not YouTrack.
- **The harnesses go by their official names in prose** (Dan's decision, 2026-10-23): **Pi**,
  **OpenCode**, **Posit Assistant (`pa`)** and **Hermes Agent** (Hermes after the first mention),
  as each tool's own documentation writes them; Posit Assistant takes `(pa)` after it, the command
  that starts it. Commands, paths and file names stay lowercase in code: `pi`, `opencode`, `pa`,
  `hermes`, `~/.pi/`, `pi.md`. Pages written before then are renamed in one commit after
  `phase-2a` merges (the plan's Backlog); new text uses the names now.
- **A client key's name is never reused** (added 2026-11-09, from the usage meter's design, §6). A
  usage row records the name of the key it came with, so a name given to a second client would run
  two clients' histories together. When a key retires, its name goes into a private list of its own,
  which holds no digest, since a line in the key list needs one and would leave the key working.
  Nothing retires in Phase 2a; the design's §6 has the steps.
- **Markdown under `website/`: a mid-document horizontal rule is `***`, never `---`.** Pandoc can
  read a `---` line anywhere in a document, not only at the top, as the start of a YAML metadata
  block, and then the Quarto render fails. The front matter's own `---` lines are fine.
- **Every command in the docs says where it runs** (Dan's rule, 2026-09-25). The paragraph right
  above a command block names the machine in bold — **On the Mac:** or **On the Spark:**, or
  github.com, the Tailscale console and so on — and a step that moves between machines says so at
  each move. Never as a `# on the …` comment inside the block: pasted into the Mac's zsh, which
  doesn't treat a `#` line as a comment, it prints `command not found: #` (seen 2026-09-25). In a
  phase plan, the task's label (**[Spark]**, **[Mac]**, **[Dan]**) says where its steps run, and a
  step that runs elsewhere names the machine. The same goes for any `#` in a shell block that runs
  on the Mac, a trailing comment included (added 2026-09-26; Dan's rule since 2026-09-27): that zsh
  passes the `#` and every word after it to the command, and a quote in them leaves the line open.
  What a comment would say goes in the prose above the block. Dan's Spark shell is bash, where
  comments work; a block holding a config file's text, not shell commands, keeps that file's own
  comments.

## Building it

- **Work runs on the Spark by default** (changed 2026-09-25). A Claude Code session as Dan, in tmux
  on `brightroar`, does everything that doesn't need the Mac: code with its tests, config templates
  and render tests, the Makefile, bootstrap, the leak hooks, the docs, and anything touching the GPU,
  memory, systemd or Docker, including `spark doctor`. Only three kinds of work stay on `heartsbane`
  (the Mac): the Mac-side clients and their config; changes under `.github/workflows/`, which the
  Spark's repository-only GitHub token can't push (a merge that brings one in included, into `main`
  or from `main` into a branch after a Dependabot Actions bump); and rendering the site
  (`make docs`) until Quarto is installed on the Spark. What the Mac also runs — the Makefile's
  shared targets and the leak hooks — gets its Mac check (bash 3.2, GNU make 3.81) at the next Mac
  step, as the lessons below require. Dan: sudo, interactive logins, secret values, the Synology's
  settings. Every task in an implementation plan is labelled **[Spark]**, **[Mac]** or **[Dan]**;
  from the Mac, touch the Spark only with read-only SSH checks Dan has OK'd. (Until 2026-09-25 the
  Mac wrote the code, tests, CI and docs, and the Spark ran only what touched its GPU, memory,
  systemd or Docker.)
- **Nothing deploys from a phase branch the running stack can't run** (Dan's decision, 2026-10-07,
  for Phase 2a): from `phase-2a`, no `make apply`, `make apply-now` or `make install-units` until
  its cutover task; an urgent fix is committed on `main`, deployed from a `main` worktree, pushed
  with Dan's OK and merged into the phase branch. Dependabot's `spark/` bumps wait unmerged until
  the phase merges. The phase plan's *Global Constraints* say which tasks. That holds until the
  phase's cutover. *(2026-10-16, Dan's decision, at Phase 2a's cutover: from then the same rule runs
  the other way. The box runs `phase-2a`'s stack, and `main` renders Phase 1's layout, the rollback.
  So until `phase-2a` merges into `main`, nothing runs `make apply`, `make apply-now` or `make
  install-units` from `main` or a `main` worktree; every deploy, an urgent fix's included, is
  committed on `phase-2a`, deployed from the `phase-2a` clone, pushed with Dan's OK, and reaches
  `main` with the phase's merge. Only Task 38's rollback deploys from `main`.)*
- **One session at a time.** The active session owns the phase branch; at a switch it commits, the
  branch is pushed with Dan's OK, and the other machine pulls.
- **Commit along the way.** A checkpoint commit after each task, on a branch per phase; a phase
  merges to `main` after its council review and Dan's OK. **Push only with Dan's explicit OK.**
- **Check work often, then look forward.** Each task ends with its tests plus a check against the
  plan and its scenarios; each phase ends with a council review. If anything learned affects a later
  step, update the plan (and its Revisions) before continuing.
- **Python through uv, the `Makefile` as the front door.** No system Python, no pip; the Makefile
  calls `uv run --frozen spark …`; standalone scripts carry PEP 723 inline metadata. One Python
  minor version everywhere, pinned in `spark/.python-version`: it has to live in `spark/`, because
  uv looks for it only in the project directory. uv's own interpreters only: `spark/pyproject.toml`
  sets `python-preference = "only-managed"`, so uv never builds the venv on a system Python (Dan's
  decision, 2026-09-26, after the Spark's venv turned out to run Ubuntu's 3.12.3). The lock takes
  only releases at least seven days old: `exclude-newer = "7 days"` there, a rolling window, and
  Dependabot's uv PRs wait as long (Dan's decision, 2026-09-27). An urgent fix gets a per-package
  exception, taken out once the release is a week old; `website/how-to/updates.md` has the steps.
  The same seven days apply to every version set by hand in `stack/versions.yaml` — the engines,
  llama-swap, the container images, the tools: pin a release only once it is a week old, unless an
  urgent fix needs it sooner, and say so in the commit (Dan's decision, 2026-09-28, at Phase 1's
  close: llama.cpp and llama-swap went in 4–5 days after release).
- **Test runs on the Spark are capped at 4 GiB, through `make test`** (Dan's decision, 2026-10-15).
  There `make test` runs pytest in a user scope with `MemoryMax=4G` and no swap, so the kernel kills
  a runaway run, never the models' memory; `make test ARGS="spark/tests/test_x.py -k name"` runs
  some tests. The tests' `conftest.py` refuses an uncapped run on the Spark before any test starts,
  for every account, `agent` and subagents included, so a bare `uv run --frozen --project spark
  pytest …` stops there; no variable or flag turns it off. A session whose user manager doesn't
  answer gets a line from `make test` saying to log in again, never an uncapped run. The size is
  `spark/tests/memory_cap.py`'s `CAP_GIB`, which the Makefile reads: a full suite run peaked at
  346 MiB, and on 2026-10-15 a runaway one reached 107,882 MiB, while the brake unloaded three
  models and earlyoom ended it. The Mac and CI run as before.
- **The `agent` user never gets Dan's credentials** — no sudo, no docker group, no GitHub token, no
  access to Dan's home or `~/.secrets`. It holds only credentials of its own: its Claude Code login
  and, from Phase 1, its own llama-swap key (since Phase 2a's cutover, 2026-10-16, a client key that
  the front checks). (Corrected 2026-09-25: this said `agent` never gets credentials at all, which
  stopped being true when it got its own Claude Code login.)
- **Never bypass the leak hooks** — no `git commit --no-verify` in this repo once `.githooks` exists
  (Phase 0).
- **Stage files by explicit path** (`git add <paths>`), never `git add -A` or `git add .` — a broad
  add stages whatever else is lying in the tree, such as a leak drill's file or a test's stand-in.
- **Never read the denylist.** `~/.config/local-ai/denylist` is Dan's: a session checks only that it
  exists (`test -f`) and uses it only through the leak check, which prints 3-character excerpts.
  Whatever a session reads enters its context.

### Lessons from Phase 0 — rules that prevent rework

Each of these cost Phase 0 at least one review loop; the story is in
[`website/design/phase-0-retro.md`](website/design/phase-0-retro.md).

- **Before every push, scan everything going out with the denylist** — the outgoing patches and
  messages, the tracked files and gitleaks, as *Before every push* in
  [`website/how-to/leak-guards.md`](website/how-to/leak-guards.md) gives them. The hooks can't see
  commits made before `make hooks`, a merge git completes by itself, rebased or cleanly
  cherry-picked content, or terms added to the denylist later, and CI has no denylist; this was
  Phase 0's only Critical finding.
- **Run every code block before it goes into a plan**, and keep the listing byte-identical to the
  tested code — implementers copy plans faithfully, bugs included.
- **Test shell, Makefile, `ps` and apt/dpkg behaviour on the Mac (bash 3.2, GNU make 3.81) and on
  Ubuntu 24.04 (bash 5.2, GNU make 4.3, procps-ng 4)** — a throwaway `ubuntu:24.04` container
  works; `make -n -C`, `ps -o oom_score_adj` and dpkg's hold letter each behaved differently there.
- **See every test and check fail once, and make fakes change state as the real tool does** — a
  check against a file that didn't exist, tests that matched no line, and a fake `apt-mark` that
  never set the hold letter all passed while broken.
- **Never assert a box fact from the Mac** — mark it unverified and let the Spark session check it;
  the login name, `~/.secrets` and DGX OS's package names were all wrong guesses.
- **Root never writes, `chown`s or `chmod`s through a path `spark` or `agent` controls** — `agent`'s
  files are written by `agent` (`sudo -u`, `runuser -u`), and temporary files go in `mktemp -d`,
  never a fixed `/tmp` name; a planted symlink turns root's write into theirs.
- **No secret on a command line, and no check that can print one** — values travel through `printf`
  (a builtin) or a file, and a check prints only a verdict, even in the case it exists to catch;
  argv shows in the process list.
- **No `sudo` inside a piped `ssh`** — it has no terminal to ask for the password; `scp` the file,
  then run `sudo` in an interactive session.
- **A held dpkg package reads `hi`, not `ii`** — count both as installed, and compare package
  states without the hold letter, or a held set looks empty and every comparison differs.
- **A GRUB check reads what `grub.cfg` will boot** — entry 0's `linux` line, the `default=` lines
  and `grub-editenv list` — not only `/etc/default/grub`: reading the settings missed
  `GRUB_TOP_LEVEL`, `GRUB_FLAVOUR_ORDER` and indented or exported lines. No GRUB id goes in the
  repo: it carries the root filesystem's UUID.
- **Review permissions, secrets and network exposure in the task that changes them** — Phase 0's
  security lens came at the phase-end council, after bootstrap had run, and left box steps pending.
- **A step comes after everything it uses** — tools, aliases, the tailnet, the session that runs
  it; the Spark session was first scheduled after the task that ran in it.
- **Re-read every sentence a fix touches against the code before committing** — a fix's review
  usually found wording the fix itself had made untrue.
- **Write plans and runbooks with file tools, not shell heredocs** — the secrets hook refuses shell
  commands that name a secret path. **A commit message with a body, or with backticks, `$` or `*`
  in it, goes in a file first** (a file tool, or a quoted `<<'EOF'` heredoc), **then
  `git commit -F <file>`**: shell expansion garbled one message. A subject and the trailer as two
  `-m`s, as the phase plans' commit steps give them, are fine.
- **A subagent's commit carries the exact trailer its phase plan's commit steps give**
  (`Co-Authored-By: …`), **and is never amended without Dan's OK** — one went in with another
  model's trailer.

## Commits

[Conventional Commits](https://www.conventionalcommits.org/): `type(scope): description`.

Types in use here: `docs`, `chore`, `feat`, `fix`, `refactor`, `build`, `ci`. Scope is the area
touched — `plan`, `readme`, `changelog`, `machine`, `repo`, and, as code arrives, `stack`, `spark`,
`clients`, `website`. (`planning` was the scope for the retired `planning.md`.)

**A commit written by an AI/LLM carries a 🤖 immediately after the `type(scope):` prefix:**

```
docs(planning): 🤖 record wired network state and DHCP reservations
chore(repo): 🤖 harden gitignore for public repo
```

Human-written commits use the same format without the 🤖. The marker describes who wrote the
commit, so it applies to anything the model authored — including work a human asked for.

## Environment

- The Bash tool's cwd resets between calls; use absolute paths or `git -C ~/git/hub/local-ai`.
