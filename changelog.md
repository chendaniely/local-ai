# Machine changelog — `brightroar`

What changed on the box, newest first. [`README.md`](README.md#current-state) §Current state
records the *current* state; this records how it got there.

> This file is public. Per [`CLAUDE.md`](CLAUDE.md): no addresses beyond a last octet, no MACs,
> no serials, no credentials. Paste command lines, not their output.

---

## 2026-12-13 — Qwen4 deployed, on b13005 and at Unsloth's MTP update

**On the Spark,** by the Spark session as Dan, as [Phase 1's Task 11, Step 3](website/design/phase-1.md) did b11146,
with the build number and CUDA 13.5 in place of 13.4: llama.cpp b13005's prebuilt arm64 CUDA build and its CUDA runtime,
into `/opt/local-ai/bin/llama.cpp/b13005/` (963 MB), beside b11146. Both tarballs matched the digests GitHub publishes,
every library was found, `llama-server --version` names build 13005, `--list-devices` lists the GB10, so the CUDA 13.5
runtime runs on the 580 driver, and `libggml-cuda.so` holds `sm_121a` code. `stack/versions.yaml` pins it
(`llama.cpp-qwen4`), the seven-day rule met on 2026-12-12. Not checked here: `agent` reaching the GPU through it, the
step's last line, which needs sudo; `agent` runs no engine.
- **Qwen4 is pinned at `9bf1758`** (Dan's decision, under his override of 2026-12-06): Unsloth's "Official Qwen4 MTP
  update" of 2026-12-07 replaced the first shard, the same size. Its header is identical to `93903a4`'s, every key and
  all 911 tensors' types and shapes. By range requests on the first MiB of 90 tensors, the MTP layer's 30 (`blk.40`)
  changed and the 60 sampled from the main model are the same. The n-gram shard and the vision projector are `93903a4`'s.
- **Deployed** by the Spark session, from the `phase-2a` clone at `1d6c85c`, PR #61's merge, with `make apply` and then
  `make pull`. `make apply` found nothing in flight, restarted the brake, the gate, the front and llama-swap, and the
  gate reloaded the three always-loaded models. `make install-units` wasn't needed: nothing of root's changed.
- **The pull,** 20:27 to 21:20: only Qwen4's files came down, both shards and the vision projector at `9bf1758`, about
  37 GB by the repository's sizes. 440 GB of disk left (`df -h /`).
- **Checked:** `make doctor` 34 of 34, with ntfy's one WARN; `make status` lists the three sizes. `spark load
  qwen4-35b-a3b-256k` loaded it on b13005 in 14 s, from the page cache the download had just filled, and
  `MemAvailable` fell 43.9 GiB, from 78.8 to 34.9, against the registry's estimate of 48, still its figure. Its log
  shows the MTP draft context created against the target and the vision projector loaded, at 262,144 tokens on one
  slot. Its speed, and 384K's and 512K's footprints, aren't measured yet. *(2026-12-14: its speed is, 82.7 tok/s
  at 256K with MTP, on [Speed tests](website/reference/speed-tests.md#qwen4-at-256k-through-the-stack); the two
  footprints still aren't.)*

---

## 2026-12-07 — The CUDA-allocatable ceiling, measured: at least 98.25 GiB

Phase 2a's Task 41, run by Dan **on the Spark**, from the `phase-2a` clone, with `spark make-room --all` clearing and
holding the box, and `spark make-room --done` reloading the three always-loaded models afterwards. Nothing was
installed or changed on the box. `stack/measure/cuda_ceiling.py` asked CUDA for 0.25 GiB every 2.5 s, every page
touched, each step confirmed in `MemAvailable`, never until failure.
- **The first run,** 00:51 to 01:07, stopped at the script's own floor, 24 GiB, exit 0, with 90.50 GiB from CUDA.
  Recorded, that would have bound 9.5 GiB under idle `MemAvailable` less the reserve, 17, so it wasn't recorded.
  Dan's decision: rerun down to the reserve. `3137695` lets the script go that low.
- **The rerun,** 08:26 to 08:43, with `--reserve 17`, stopped at the reserve, exit 0. CUDA gave 98.25 GiB in 393
  steps, while `MemAvailable` fell 98.81, from 115.97. About 34 GiB of it came out of the page cache: CUDA's own count
  of free memory stayed under about 4 GiB for the last ~140 steps, and near 2 for the last 75, with no CUDA
  error.
- **Neither run made the brake act.** The rerun passed the warn line once: the gate's `memory_warning`, 08:42, and
  the brake's one warning line, at 21.0 GiB. The brake held nothing and unloaded nothing, and earlyoom acted on
  nothing. Swap use rose about 0.2 GiB between earlyoom's hourly lines either side of the rerun.
- **Memory came back without lag.** At each `make-room --all`, an engine's memory was back in `MemAvailable` by the
  reading at which `/running` dropped it, and Qwen3.6's while it was still stopping.
- **Recorded,** by Dan's decision, as Task 41's Step 4 says: `stack/models.yaml`'s `allocatable_gib` is 98.25, where
  it was the reported 102, with `allocatable_measured: true`, a lower bound. ~~Committed on `phase-2a`, not yet
  deployed.~~ **Deployed** by the Spark session at 10:15, with `make apply` from the `phase-2a` clone at `f96417f`,
  which restarted the brake and the gate only; the always-loaded models stayed loaded. ~~Once `make apply` deploys
  it,~~ 54.25 GiB is free for a load beside the always-loaded models, not 56: `spark status` reads the ceiling as
  98.25 and binding. `make doctor`: 34 of 34, with ntfy's one WARN; `make apply-dry-run` has nothing to change.

---

## 2026-12-06 — The coder's new file, deployed; Flash-Next's new shards, checked

**Deployed** by the Spark session, **on the Spark**, from the `phase-2a` clone at `890170c`, with `make apply` and then
`make pull`, as the 2026-11-16 entry below planned (`make pull` reads the deployed registry, so it runs second). First
Dan stopped the fast coder, which had run by hand since 2026-11-17, by its runbook's *Stop it*; that freed the box
for Phase 2a's Task 41 too.
- **What restarted:** the brake, the gate and llama-swap, at 23:09 by the Spark's clock. Nothing was in flight, so
  `make apply` didn't wait, and the gate reloaded the three always-loaded models.
- **The pull,** 23:09 to 23:35: only the coder's `Qwen3.8-27B-UD-Q4_K_XL.gguf` at `acb953b` came down, 17.66 GB by
  the repository's size; every other file was already in the cache. The `4ca7207` file stays there for the way back.
  476 GB of disk left (`df -h /`).
- **Checked** by the Spark session afterwards: `make apply-dry-run` has nothing to change; `make doctor` 34 of 34,
  with its one WARN, ntfy's. `spark load qwen3.8-27b` loaded the new file on b11146 in 6 s, from the page cache the
  download had just filled, and `MemAvailable` fell 36.8 GiB: the coder's first cold load measured at its full
  262,144 tokens. The registry's 41 is its most after admission, still unmeasured. `spark unload` followed.
- **Flash-Next's four new shards** at `084c631` were already in `~/scratch/models/qwen3.8-flash-next/UD-IQ3_XXS/`,
  dated 2026-11-17, a download not recorded until now. Each matches the repository's SHA-256 at that revision
  (checked 2026-12-06), so nothing was downloaded. The old three stay until the new ones have run, as
  [its runbook](website/how-to/qwen3.8-flash-next.md) says; whether they have run isn't recorded.

---

## 2026-12-06 — Qwen4 committed on the `qwen4` branch, not yet on the box

`stack/models.yaml` gains Qwen4-35B-A3B on demand at three sizes, `qwen4-35b-a3b-256k`, `-384k` and `-512k`, pinned
at `93903a4` by Dan's override of the seven-day rule for its files, and running its own llama.cpp, b13005, beside the
stack's b11146 ([the plan's Revisions](website/design/plan.md#revisions)). Nothing on the box has changed: its files
aren't downloaded, and b13005 isn't installed. It waits for the seven-day rule on the build: from 2026-12-12, b13005
is pinned and installed in `/opt/local-ai/bin/llama.cpp/b13005/`, the branch merges into `phase-2a`, and `make apply`
and `make pull` (about 34.6 GiB, both shards and the vision projector) put it on the box. *(2026-12-07, on the same
branch: with the CUDA ceiling measured, the entry above, `-512k` loads only after make-room, `needs_room: true`, since
its estimated 55 GiB passes the 54.25 left beside the always-loaded models.)* *(2026-12-13: b13005 pinned and
installed, and the files repinned at `9bf1758`: that day's entry.)*

---

## 2026-11-16 — New files for the coder and Flash-Next, committed, not yet on the box

`stack/models.yaml` pins the coder, Qwen3.8-27B, at `acb953b`: Unsloth's Dynamic v3.1 re-upload of
`Qwen3.8-27B-UD-Q4_K_XL.gguf`, committed 2026-11-11, 16.45 GiB to `4ca7207`'s 16.35. Its header, read by a range request,
has the same context (262,144), architecture and MTP layer ([the plan's Revisions](website/design/plan.md#revisions)).
~~Nothing on the box has changed yet: `make pull` and `make apply` wait for the seven-day rule, until 2026-11-18.~~
*(Deployed 2026-12-06, and Flash-Next's shards found already downloaded: the entry above.)*
- **Flash-Next**, run by hand, moves to Unsloth's re-upload of `UD-IQ3_XXS` (2026-11-04), pinned at `084c631`: four
  shards, 77.9 GiB. Its start script names the new first shard, so it won't start until Dan has downloaded them, as
  [its runbook](website/how-to/qwen3.8-flash-next.md)'s step 1 does; the old three stay until the new ones have run.

---

## 2026-11-13 — Every model priced

**Deployed** by Dan, **on the Spark**, in tmux, with `make apply` from the `phase-2a` clone at `88dc874`, the merge of
`meter-every-model`, as Task E6 of [its plan](website/design/usage-meter-every-model-plan.md). Speech and embeddings
are priced now, each by a hosted proxy ([Model prices](website/reference/model-prices.md)): Whisper by the audio
minute, Qwen3-ASR and the embeddings by the token. On a transcription by Whisper the front asks for `verbose_json`,
so each row has the recording's length, and answers `json` and `text` as Whisper itself would have. `make prices`
lists every model's proxy and price. The meter stores counts and lengths, never dollars, so the rows already counted
are priced the same way. No figure from the meter is recorded here (CLAUDE.md).
- **Before the deploy:** `make test` on the branch at `5e4e373`: 4286 passed, none skipped. Dan sent whisper.cpp's
  11-second sample, `samples/jfk.wav`, through the front to `whisper-large-v3-turbo` three times, as `json`, as
  `text`, and as `json` with `max_len=20`, and kept each answer's body and headers.
- **What restarted:** the brake, the gate and the front, at 09:06 by the Spark's clock. llama-swap kept running, so no
  model unloaded. `make apply-dry-run` afterwards has nothing to change.
- **Checked** by the Spark session afterwards:
  - The same three requests again: each body is identical to its saved one (`cmp`), and so is every header but
    `date`, content type included. Times, one run each: 0.52, 0.46 and 0.46 s before; 0.30, 0.34 and 0.36 s after.
    So at this length the conversion's cost is lost in the noise; this is not a benchmark.
  - The three new transcription rows have `audio_s` (their field names read, `jq -c keys`), each within 1 % of the
    file's length and none estimated: a verdict only.
  - `make doctor`: 34 of 34, and `spark doctor --full` from the clone's root: 36 of 36, run twice, each with the one
    WARN, `ntfy: not set up (Task 2, Phase 5)`. `--full`'s 170 MB upload, sent as `json` and so converted, has the
    recording's length on its row, within 1 %.
  - The front's memory during `--full` (`systemctl show -p MemoryPeak local-ai-front.service`): 211 MiB at its peak,
    from 37 MiB before, within the unit's `MemoryMax=512M`. Sampled every half second through the second run, the
    unit's `memory.stat` put all of the rise in file pages: anonymous memory stayed at 34 MiB, while file pages rose
    by 162 MiB as the upload was spooled and fell back to 0 when the request ended. That run's Whisper answer was
    small, so it doesn't measure the held-answer bound that `spark/src/spark/front/app.py`'s step 6 leaves
    unmeasured on the Spark (144 MiB in the worst shape, by tracemalloc on the Mac).
  - `make usage` runs and shows the audio minutes.
  - Qwen3-ASR rows without counts, by a count-only `jq` check: none. No Qwen3-ASR row had been written before the
    deploy, so none is left unpriced for want of counts.
- **Not yet:** ~~the notices to the projects that rely on the stack (a comment on #55 for spark-menu, and notices under
  `notice/vid2sub`, `notice/skills` and `notice/recordings`), with Dan's OK~~ (posted the same morning with Dan's OK:
  a comment on #55, and #56, #57 and #58 under those labels); and ~~spark-menu's `spark-menu-by-model`
  branch, merged and reloaded on the Mac~~ (done the same morning: Dan merged spark-menu's `spark-menu-by-model`
  branch into his dotfiles' main and reloaded it on the Mac).

---

## 2026-11-12 — The meter prices the chat models by size

**Deployed** by Dan, **on the Spark**, in tmux, with `make apply` from the `phase-2a` clone at `1a816fa`, the merge of
`meter-proxies`, a little after the meter's own deploy that evening. The meter's mapping changed, by Dan's decision
recorded in [the meter's decisions](website/design/usage-meter-qa.md): the coder, the fast coder and Flash-Next are
priced as Sonnet, and Qwen3.6 and Gemma as Haiku. Until then every chat model was priced as Opus. The meter stores
tokens, never dollars, so the change reprices every row already counted too. [Model prices](website/reference/model-prices.md)
shows the mapping and the prices as a table.
- **What restarted:** the gate and the brake only, at 22:13 by the Spark's clock. The front and llama-swap kept
  running, so no model unloaded. The sync also brought the deployed `spark clients` its Hermes fix from earlier that
  evening.
- **Checked** by the Spark session afterwards: the deployed `mapping.yaml` is the repo's; `make apply-dry-run` has
  nothing to change; `make doctor` 34 of 34, with one WARN, `ntfy: not set up (Task 2, Phase 5)`, its `meter prices`
  line among the passes.

---

## 2026-11-12 — The usage meter's counter and first numbers (Phase 2a, Tasks 44l and U13)

**Deployed** by Dan, **on the Spark**, from the `phase-2a` clone at `cfc0c7d`, in the evening, as Task 44l of
[the counter's plan](website/design/usage-meter-counter.md) and Task U13 of [the first numbers'
plan](website/design/usage-meter-now-plan.md) give them. It was the first deploy since 2026-10-16's (`03d36b1`), so it
carried everything `phase-2a` had built for the box since then, not only the meter. No figure from the meter is
recorded here (CLAUDE.md).
- **`make bootstrap`** made the meter's three folders, read afterwards with `stat` by the Spark session:
  `/var/lib/local-ai/usage`, `spark-front:spark-admin 2750`; `/var/lib/local-ai/gate-ledger`, `spark:spark-admin
  2750`; and `/var/lib/local-ai/usage-sessions`, Dan's, group `spark-admin`, `2750`. Its apt step upgraded three
  packages from Ubuntu's archive: git and git-man from `1:2.43.0-1ubuntu7.3` to `7.4`, and tmux from `3.4-1ubuntu0.1`
  to `0.2`.
- **`make apply`, `make install-units`, `make apply`, `make pull`, `make status`.** Root's units gained the meter's
  paths (`ReadWritePaths`, `UMask`, `InaccessiblePaths`), and the Compose file the web UI's new task model. llama-swap's
  unit changed, so every model stopped and the gate loaded the always-loaded ones again.
- **The registry Dan decided on 2026-11-09 and 2026-11-10 is now on the box** (the plan's Revisions of those dates). Every
  page's note that says "from the next deploy" about those decisions means this deploy. Qwen3.6-35B-A3B is always
  loaded, on two slots with MTP drafting, and takes the web UI's background tasks; Gemma loads on demand, with the vision
  role alone. Whisper large-v3 and Qwen3-ASR 1.7B and 0.6B, each at 32K and 64K, load on demand; Qwen3-ASR was decided
  on 2026-10-23 and wasn't on the box until now. whisper-server runs with `--max-context 0`. The reserve is 17 GiB, the
  brake's line 14 and the warn line 21; earlyoom stays at 12 and 9. Checked by the Spark session afterwards: `make
  status` lists ten models, with the embeddings, whisper and Qwen3.6 loaded and nothing pinned. It reads the brake's
  line as 14 and the reserve as 17. Counted without printing command lines: Qwen3.6's engine runs with `--parallel 2`
  and MTP drafting, so Task 44l's fallback to one slot wasn't needed, and whisper-server runs with `--max-context 0`.
- **The meter** counts from this deploy on. The front writes a row per request into `/var/lib/local-ai/usage`. The
  gate writes a row per decision into `/var/lib/local-ai/gate-ledger`. `spark usage` reads them, with the imported rows
  in `usage-sessions`, which has none yet. Dan wrote the private file, `~/.config/local-ai/meter.yaml`, mode `600`, and
  checked its zone against tzdata. `make doctor`: 34 of 34, with one WARN, `ntfy: not set up (Task 2, Phase 5)`.
  `make usage` printed the four periods, and its prices matched Dan's check by hand. A request each from Pi, OpenCode
  and Hermes Agent left a row under each one's own key, checked by field names only (`p`, `o` and `from` among them).
- **Out of order: Task 44l's Steps 1–3 ran after the deploy, so after counting had begun.** Step 1 gave OpenCode and
  Hermes Agent their own keys: their digests in `client-keys.sha256` and their lines in the key list, then `make
  restart-front`. Doctor's key list then loaded 5 keys, and `make clients` ran on the Mac. Steps 2 and 3 took the
  snapshots, each in a folder dated 2026-11-13, the date by UTC:
  - Open WebUI's database, as a root-only copy, `0600`, in `/var/backups/local-ai-usage`, `root:root 0700`;
  - `agent`'s Pi sessions, as an archive, in Dan's `~/.local/state/local-ai/usage-snapshots/2026-11-13/` on the Spark,
    `0700`;
  - Hermes's `state.db`, a fresh read-only copy, in the Mac's `usage-snapshots/2026-11-13/`.

  For Open WebUI and Pi this changes nothing: Phase 2b's baseline prices them per message, and the seam already splits
  messages. Hermes keeps only session totals, which grow in place, so a session that ran across the seam has its later
  growth in that copy too, growth the front also counted. Phase 2b's baseline has to allow for it; the plan's Revisions
  line of this date says how.
- **A gap found after Step 1, fixed by hand on the Mac:** `spark clients hermes` set the `spark` provider's key to
  Hermes's own but left Hermes's own model block on `SPARK_API_KEY`. So Hermes's default model sent Pi's key, and its
  requests until the fix count under Pi's key. *(`spark clients hermes` now moves that block's key too, and says so:
  [OpenCode and Hermes Agent](website/how-to/opencode-hermes.md).)*
- **Unchanged:** the by-hand SGLang coder runs on, started 2026-10-26, without `--enable-cache-report`. Counted again
  that evening: five processes, none with the flag. The by-hand script gives it the flag at its next start.
- **Not yet:** ~~spark-menu's usage section, Task U14 on the Mac; the vault's entry note, Dan's. Two parts of the
  plan's open item *44l changes what projects rely on* are still to do. Its contract test, which was to come before
  this deploy, isn't written. 44l's deploy was also to comment on each project's notice that its change is live, which
  waits for Dan's OK, since the repo is public.~~ *(All done by 2026-11-13. The same night: the usage section merged
  into Dan's dotfiles and reloaded on the Mac, with #55 opened under `notice/spark-menu`; the vault's entry note; and
  44l's comments, posted with Dan's OK on #43, #45 and #48. The next day: the contract test,
  `spark/tests/test_contract.py`, pushed on `phase-2a` at `9ae3eac`, and the Spark's `make test` passed it.)*

---

## 2026-11-09 — The speech service's first runs, by hand

`make speech` ran for the first time, as Dan, in tmux, outside the gate (the design, `website/design/speech-service.md`).
Times by the Spark's clock. Qwen3.6 was unloaded first; the by-hand SGLang coder stayed up.

- **First start, 21:09:** both models in about 45 s, `MemAvailable` from 65.0 GiB to 56.8.
- **The 161 s test clip through it:** 12.2 s, 3.4 GiB more, and vid2sub's parser (the copy in the tests) kept 489 of 489
  words, with the text the same as the earlier test's.
- **Two runs of a ~~47-minute~~ 45½-minute *(corrected 2026-11-10: its audio runs 45 min 35 s)* TV-drama episode from
  vid2sub on the Mac:** 29:16 and 28:39. `MemAvailable` never fell below
  51.5 and 51.2 GiB, and the brake logged nothing in either. **The result isn't usable, and the done test isn't met:** 12
  of 32 chunks ran to the 4,096-token limit, ~~the same ones~~ 11 of them the same *(corrected 2026-11-10, from the service's log)* with and without vid2sub's prompt, and came back invented or
  nearly empty, so the transcript was about 2,700 characters. The design's *The answer* has what's known about the cause.
- **The brake fired three times earlier that day,** before any of this, each time unloading a model and pausing new
  loads: 15:46:59, the embeddings at 28.6 GiB available, its cause not looked into; 16:53:33, whisper at 32.4 GiB; and
  16:55:17, Qwen3.6 at 34.6 GiB. The last two came from loading the aligner beside Qwen3.6 in a throwaway test, which is
  why a run now starts only with 48 GiB available. Whisper came back by itself; Qwen3.6 stays out while the service runs.

---

## 2026-11-09 — What the box had been doing for three weeks (read, nothing changed)

Read by the Spark session, on the box and from its journal, after three weeks away from Phase 2a. It
is up since Task 39's cold boot, on the deploy of 2026-10-16, with five models, and the front, gate,
brake and llama-swap report OK. Times by the Spark's clock.
- **The by-hand SGLang coder** has run since 2026-10-26 at 14:55:27, in its container, and is
  Dan's default. `spark status` counts about 42 GiB as other processes. It's outside the stack, so the
  gate and the brake can't manage it.
- **Gemma isn't loaded,** though it is always-loaded; last used 2026-10-23 at 16:12. Qwen3.6 is
  pinned, with no end set. About 30 GiB is available, so nothing else can load.
- **The brake paused new loads twice:** 2026-10-23 at 09:57:38, and 2026-10-26 at 14:55:43, 16 s
  after SGLang started. Its journal says only that it paused them, so what it unloaded isn't
  recorded. No alert left the box, ntfy not being set up.

---

## 2026-10-19 — Posit Assistant, the TUI `pa` and Positron, as Mac clients (Dan's decision)

**On the Mac; nothing changes on the Spark.** The front already serves the OpenAI-compatible
routes — `GET /v1/models` and `POST /v1/chat/completions`, key-checked — so `pa` and Positron
reach the models over `make tunnel`, as pi and opencode do. The decision is in the plan's
*Requirements*; the runbook is [Posit Assistant on the Mac](website/how-to/posit-assistant.md).
- **`pa`**: Posit's TUI, a development build from its install script (updated 2026-10-19; it
  rebuilds as Posit merges), in `/usr/local/bin`.
- **Positron 1.138.0** ships the assistant as its `posit.assistant` 1.7.0 bootstrap extension.
- **The provider**: `make clients-posit` (new in PR #30) writes the built-in
  `openai-compatible` entry into `~/.posit/ai/providers.json` from the registry: the chat models,
  with their windows and capabilities, and an allow list that keeps the embeddings model and
  whisper out of the picker. The built-in form, because a custom entry has no key path that works
  in both surfaces: a custom `openai-compatible` entry has no key field, ignores the environment
  key, and its only key mechanism, `apiKeyHelper`, breaks Positron, which reads the same file.
  Checked against the live JSON schema and verified with the front, 2026-10-19.
- **The key**: one line in `~/.secrets`, `OPENAI_COMPATIBLE_API_KEY` by reference to
  `SPARK_API_KEY`, for the TUI; Positron's credential store for Positron. The file holds none.
  A legacy block that pointed the Ollama provider at 9100 left
  `~/.posit/assistant/settings.json` — the Ollama protocol is not what the front serves — and the
  file's own migration note says the block can go once no older version reads it. After
  Positron's own save of it the same day, that file remembers the model picked in its picker
  under its `preferredModel` key (Gemma); the TUI takes its model per session with `-m`.
- **Checked**: the TUI end to end, `pa -m openai-compatible/gemma-4-26b-a4b` answered through the
  tunnel on 2026-10-19, and a model outside the allow list is refused by `pa` itself, before
  anything reaches the front. Positron's side checked the same day: a first conversation
  answered through it with Gemma.

---

## 2026-10-16 — `agent`'s OOM score, tested as `agent` (Phase 2a, Task 40)

Nothing on the box changed: this records Task 40's checks. Task 28's hook and drop-in, installed by
Task 36's bootstrap, give `agent`'s SSH logins and its user manager `oom_score_adj` 1000, set by
root.

**Checked** by Dan, **on the Spark**, as `agent`, after a fresh SSH login (the cold boot had ended
`agent`'s old tmux server):
- **The score and its floor:** `/proc/self/oom_score_adj` read 1000, outside tmux and in a new one,
  and the tmux server's read 1000 too. Lowering it by one was refused, `PermissionError: [Errno 13]
  Permission denied`, outside tmux and in it. Every process of `agent`'s read 1000: its user
  manager, sshd's session process, its shell.
- **The plan's first check line printed nothing,** which proved nothing. `open(...).write(...)`
  buffers the write until Python throws the file away, and outside dev mode CPython drops an error
  from that close silently. As Dan, writing -500 that way exited 0 with no output. The corrected line
  closes the file itself and reads the score back. Task 40's Step 3 now gives it.
- **earlyoom's choice:** a copy of the drills' memory hog, run as `agent` in that tmux with `--leave
  39.9`, held 9.75 GiB at 40.04 GiB available. earlyoom's dry run (`--dryrun -r 1 -M
  125829120,125829110 -s 100,100`, with `earlyoom.default`'s `--avoid` and no `--prefer`) would have
  sent SIGKILL to `agent`'s `python`, badness 1380, VmRSS 10,002 MiB, and to no engine. Ctrl-C then
  ended the hog: *stopped by Ctrl-C, and freed everything it held*.
- **A first dry run, too early,** while the hog held about 4.6 GiB and was still growing, named
  Qwen3.6's `llama-server` instead: badness 1356, VmRSS 4,911 MiB. Qwen3.6's engine holds about
  4.8 GiB of its own, not the ~2.6 GiB Task 28's arithmetic took for an engine. So a job of
  `agent`'s outscores an on-demand engine only once it holds more than that engine's RSS, about
  5 GiB against Qwen3.6's. Both run at 1000, and earlyoom takes the bigger.

**Built, the same day:** the drills' one memory hog, `stack/measure/hog.py`. It is sized from
`MemAvailable` at the time, takes 0.25 GiB every 2.5 s with every page written, reads the floor
every 0.25 s, frees everything on every way out, refuses a floor under 24 GiB or a faster pace, and
was reviewed twice.

---

## 2026-10-16 — Qwen3.6-35B-A3B back on demand, beside the coder (Dan's decision)

**Deployed** by the Spark session, **on the Spark**, from the `phase-2a` clone at `03d36b1`, with
`make apply`, by the rule that deploys go from `phase-2a` since the cutover. The registry gains
`qwen3.6-35b-a3b` again, labelled *Qwen3.6*: Phase 1's coder until the swap of 2026-10-08, its
entry Phase 1's, at its full 262,144 tokens with MTP drafting, its footprint estimated at 33 GiB.
It loads on demand, has no role (pi's coder stays `qwen3.8-27b`), and every key can ask for it by
name. Why (Dan): a fast model to compare with Gemma, for jobs such as finding text in a day's email.
- **The first `make apply`, 13:00–13:15,** was the first real run of Phase 2a's wait for a quiet
  moment. Dan's Mac key was using Gemma and the coder throughout, in requests of 60 to 173 s, so no
  minute was quiet. At 15 minutes it asked whether to drain now, read no answer, there being no
  terminal, and changed nothing: *No quiet minute in 15 minutes. … there's no terminal to answer on,
  so that's a no*.
- **The second, at 13:17,** once Dan had stopped the Mac's request: a quiet minute, the app synced,
  the front held new requests, llama-swap restarted (the coder, loaded at the time, went with it),
  and the gate reloaded Gemma, the embeddings and whisper. `make status` then read 84 GiB available,
  free for a load 50 GiB.
- **The weights:** `make pull` fetched nothing; Qwen3.6's file was still in the cache at its pinned
  revision, kept since the swap.
- **The ports:** llama-swap numbers the engines by name, so Qwen3.6 has 802, the coder 803 when it
  loads, and whisper 804, where it was on 803.
- **First load,** through the front with Dan's key: a cold load and 600 tokens, every one of them
  thinking (both chat models think by default), in 26.1 s, at 78.1 tokens/s. `MemAvailable` went
  from 84 to 54 GiB.
- **Against Gemma,** warm, thinking off (`chat_template_kwargs: {"enable_thinking": false}`), one
  request each:
  - five lines from a short prompt: Qwen3.6 93 tokens at 71.1 tokens/s, Gemma 88 at 76.5;
  - a 10,000-token log, asked to find dates in it: Qwen3.6 read it at 2,100 tokens/s and answered
    at 85.1; Gemma read it at 3,185 and answered at 57.3. Wall times 6.5 s and 4.9 s.

  One request each, so a first reading, not a measurement: neither answer was checked for quality.
- **Not yet:** `make clients` on the Mac and as `agent`, for pi's list. The web UI lists it by
  itself. The coder and Qwen3.6 don't fit at once beside the residents, so the gate refuses
  whichever is asked for second until the other unloads.

---

## 2026-10-16 — A cold boot under llama-swap's sandbox (Phase 2a, Task 39)

**Power-cycled** by Dan, **on the Spark** (`sudo poweroff`, then the power button), so nothing from
the last boot had `nvidia-uvm` loaded. Up at 11:53:29 by the Spark's clock. Nothing changed on the
box: this records what the boot did.

**Checked,** in the first minutes after boot. Times are seconds after boot, from the journal:
- **`nvidia-uvm`:** loaded (`lsmod` counts 1). udev loaded it, not an engine. The rule is
  `71-nvidia.rules`, from `nvidia-kernel-common-580`: it runs `modprobe nvidia-uvm` when the NVIDIA
  driver binds. `/dev/nvidia-uvm` was made about 9 s after boot. `nvidia-cdi-refresh` found it
  already there at 12.8 s and skipped it.
- **The order:** `nvidia-cdi-refresh` finished at 12.9 s, and llama-swap started at 13.4 s, as
  Task 24's `After=` orders them.
- **The engines on the GPU:** the three engines run as `spark` (`pgrep`), and `nvidia-smi` lists
  the same three pids as compute apps. So none fell back to the CPU, and CUDA started under
  `NoNewPrivileges=yes` and a bounding set of `CAP_NET_BIND_SERVICE` alone.
- **The always-loaded models,** loaded by the gate one after another, from disk with the page cache
  cold: Gemma from 13.9 s to 30.2 s, the embeddings by 32.5 s, whisper by 34.8 s.
- **`make status`:** 84 GiB available of 121; free for a load 51 GiB; Gemma, the embeddings and
  whisper loaded; the coder not loaded; health `front ok · gate ok · brake ok (key checked 11:53)
  · ntfy not set up (Task 2, Phase 5)`.
- **`make doctor`:** 29 of 29, with one WARN, `ntfy: not set up (Task 2, Phase 5)`. Its *stack
  units* line says llama-swap took the brake's key at 11:53:41.
- **The front and the gate started at boot** from their enabled sockets and services, with no step
  by hand.

---

## 2026-10-16 — The cutover: the front, the gate, and llama-swap on 900 (Phase 2a, Task 38)

**Cut over** by Dan, **on the Spark**, from the `phase-2a` clone at `b614532`, as Task 38 in
[Phase 2a's plan](website/design/phase-2a.md) and *Moving a Phase 1 box to Phase 2a* in
[Deploy the stack](website/how-to/deploy.md) give it. Times by the Spark's clock:
- **Before anything moved:** the rollback's check passed: `main` renders Phase 1's layout,
  llama-swap on 9100 with `llama-swap.env`. The coder check read `1`, then `0`: the clone deploys
  `qwen3.8-27b`, not `qwen3.6-35b-a3b`. `make apply` staged root's ten new or changed unit files and
  stopped. New: the front's service and socket, the gate's service and its status and control
  sockets, the failure notifier (`local-ai-notify@`) and the brake's drill. Changed: the brake,
  llama-swap and the pull. The compose unit was unchanged.
- **10:14:01:** `make install-units`, with systemd reloaded at 10:14:03. Nothing new started.
- **10:16:32:** the brake and llama-swap stopped, and Gemma, the one model loaded, went with them.
  `make apply` then deployed `phase-2a`'s config, registry and app, and exited 0.
- **10:18:02:** the three sockets started (sudo, then `sudo -k`). At 10:18:21–22: llama-swap, now
  on 127.0.0.1:900, the brake, the front and the gate. So 9100 was free from 10:16:33 to 10:18:02,
  89 s, the cutover's one window.
- **The always-loaded models,** loaded by the gate one after another: Gemma from 10:18:22 to
  10:18:26, the embeddings by 10:18:28, whisper by 10:18:31.
- **Bare `spark` on Dan's `PATH`:** `~/.local/bin/spark` links to
  `/opt/local-ai/app/.venv/bin/spark`, the deployed app's, as deploy.md's *`spark` on your PATH*
  gives it.

**Checked,** from 10:18:
- **`make doctor`:** 29 of 29, with one WARN, `ntfy: not set up (Task 2, Phase 5)`. (28 at the
  first run, until `make hooks` set the clone's `core.hooksPath` back to `.githooks`: the hooks
  were on throughout.)
- **`make status`:** 83 GiB available of 121, 63 above the brake's 20 GiB line; free for a load
  50 GiB, that is 83.8 available less the 24 GiB reserve and 9.8 GiB still owed. Gemma (up to
  32 GiB), the embeddings (8) and whisper (3) loaded, always loaded; the coder, `qwen3.8-27b`, not
  loaded, up to 41 GiB, loads when asked. Health: `front ok · gate ok · brake ok (key checked
  10:18) · ntfy not set up (Task 2, Phase 5)`.
- **`make logs s=gate`:** the residents loading one after another. Without ntfy, the gate logs one
  line at its start that ntfy isn't set up for it, then a warning for each notification it would
  have sent.
- **The accounts** (`systemctl show`): the front as `spark-front`, in `spark-users`; the gate, the
  brake, llama-swap and the drill as `spark`, with no supplementary group; the pull as
  `spark-pull`; the notifier with `DynamicUser=yes`. The status socket is `spark:spark-users 660`,
  the control socket `root:spark-admin 660`. The front's socket and service allow `127.0.0.0/8
  ::1/128` and deny `0.0.0.0/0 ::/0`. `systemd-analyze security`: the front 4.7 (OK) and the gate
  8.3 (EXPOSED), equal to their offline baselines.
- **Listening ports:** 800, 801, 803, 900 and 9100 among them, and no 5800.
- **The engines' capability:** llama-swap's unit has `AmbientCapabilities=` and
  `CapabilityBoundingSet=` set to `cap_net_bind_service`, and `NoNewPrivileges=yes`. Each engine,
  two llama-server and one whisper-server, reads `CapEff` and `CapAmb` `0000000000000400`,
  CAP_NET_BIND_SERVICE alone; `net.ipv4.ip_unprivileged_port_start` is 1024; and they hold 800, 801
  and 803.
- **The three internal keys:** the front's, by pi on the Mac answering through `make tunnel` at
  10:25 (Gemma, HTTP 200) and the web UI chatting at 10:26; the gate's, by `make status` showing
  the residents' states, with no 401 in the gate's log; the brake's, by `brake ok (key checked
  10:18)`.
- **`make logs s=front`:** one line per request, with the key's name, the model, the status and
  the time, and no key, header or body; and *the gate answers the front's events call* at 10:18:22,
  and again after the front's restart at 10:28:07, a call the gate answers only for `spark-front`'s
  uid.
- **A made-up model** through the front, with Dan's key on curl's stdin: HTTP 404,
  `model_not_found`, its words naming the four models.
- **The web UI on the phone:** it chats, searches and transcribes (Dan).
- **As `agent`,** 10:27–10:30, Dan in `sudo -iu agent`:
  - binding 127.0.0.1:9100 failed every time for 30 s while Dan restarted the front, at 10:28:07:
    PID 1 held the socket through the front's restart;
  - binding 127.0.0.1:900 failed every time for 30 s while Dan restarted llama-swap, at 10:29:17:
    900 is below 1024, and `agent` has no CAP_NET_BIND_SERVICE;
  - that restart stopped the three residents, and the gate reloaded them by itself from 10:29:18,
    saying llama-swap had started anew with no apply announced; all three were loaded by 10:29:25;
  - `agent`'s `spark status` answered through the status socket, its *recent* row reading
    `nothing` while Dan's showed the refusals of 10:18–10:21, all made with Dan's own key, by
    doctor's probes and the made-up model's request;
  - `spark make-room --done` was refused at the control socket, which only `spark-admin`'s members
    can use;
  - `/unload` through 9100, with `agent`'s key: HTTP 404, `route_not_served`;
  - `agent`'s key at llama-swap's `http://127.0.0.1:900/running`: HTTP 401.

**Kept for the rollback,** until Phase 2a's close (Task 51): Phase 1's `llama-swap.env`, with the
client keys and the brake's Phase 1 key. Nothing reads it now.

**Not set up:** ntfy, Phase 5's. No notification leaves the box; what one would say shows in
`spark status` and `make doctor`.

---

## 2026-10-15 — The web containers drop their capabilities, and the coder gets its full context (Phase 2a, Task 37)

**Deployed** by Dan, **on the Spark**, from a `main` worktree at `586f884`, as an urgent fix is, before
Phase 2a's cutover: `make apply`, `make install-units`, `make apply`, at 22:39. What changed:
- **Open WebUI and SearXNG** run with `cap_drop: [ALL]`, so neither can bind a free port below
  1024, which 2a's llama-swap takes at the cutover.
  - Open WebUI gets one back, `DAC_OVERRIDE`: it runs as root (`docker top`), and its data folder on
    the host is `spark:spark 0750` with root's files in it. Checked on the box before the deploy.
  - SearXNG gets none: it runs as root without switching user, its server listens on 8888, and it
    doesn't use its cache folder.
- **SearXNG's `request_timeout`** is 6.0 s, up from 3.
- **`main`'s registry and app since 2026-10-08:**
  - the coder, `qwen3.8-27b`, at its full 262,144 tokens (its footprint estimated at 41 GiB, not
    yet measured);
  - render's corrected budget check;
  - the clients' opencode and Hermes support.
  - llama-swap and the brake restarted. No model was loaded at the time.

**Checked:**
- Both containers answer health checks (Open WebUI `/health`, SearXNG `/healthz`: 200).
- In each, binding 127.0.0.1:900 fails with `PermissionError: [Errno 13] Permission denied`.
- A web search in the web UI works from the Mac.
- SearXNG's two start-up warnings, `/etc/searxng` not owned by `searxng:searxng` and no
  `X-Forwarded-For`, appear at every start since 2026-09-28, so they are not new.

**Seen, not caused by this change:**
- DuckDuckGo answered the box's searches with a CAPTCHA, and Brave errored once.
- Open WebUI once failed to make a chat title (`KeyError: 'model'`).

**Not yet measured:** the coder's cold load at 262,144 tokens.

---

## 2026-10-15 — Bootstrap's Phase 2a re-run, and 2a's secret files (Phase 2a, Task 36)

**Run** by Dan, **on the Spark**, from the `phase-2a` clone at `74f556e`. The brake and llama-swap
were stopped first, since the cache's move refuses while anything runs as `spark`. Then:
`make bootstrap-dry-run`, `make bootstrap`, and the stack started again. A second SSH session
stayed open until fresh logins worked: Dan's, and `agent`'s, which read `1000` from
`/proc/self/oom_score_adj`, so the new hook ran. sshd's old PAM file is kept in `/var/backups`.

What changed:
- **New accounts:** `spark-front` and `spark-pull`, system users that can't log in. `spark-front`
  is in `spark-users`, and `spark-admin` still holds only Dan.
- **The model cache** `/var/lib/local-ai/hf` is now `spark-pull:spark 2750`. The engines read it
  through the group, and no file is unreadable to it. It holds 55G: `qwen3.8-27b`'s files and
  `qwen3.6-35b-a3b`'s, which are kept. `hf/tmp` stays `spark:spark 755` until the cutover.
- **New folders:**
  - the gate's, launch's (with `tickets`, `started` and `refusals`) and whisper's temporary
    folder, each `spark:spark 750`;
  - the pull's cache, `spark-pull:spark-pull 750`;
  - the brake's folder, `spark:spark-admin 2770`.
- **Root's scripts:** the failure notifier (`/usr/local/libexec/local-ai-notify`) and `agent`'s OOM
  hook (`/usr/local/libexec/local-ai-agent-oom`) are installed.
- **`agent`'s OOM score:** sshd's PAM stack runs the hook at line 19, before its first session
  line, at login only (`type=open_session`). A drop-in for `agent`'s user manager sets the same
  score. `/etc/cron.deny` names `agent`.
- **earlyoom** runs without `--prefer`, with its other arguments as before.
- **The polkit rule** covers seven `local-ai-*` services: llama-swap, the brake, Compose, the
  pull, the front, the gate and the brake's drill.
- **The secrets folder** is `root:root 0700`, every file in it `0600 root:root`.
  - Phase 2a's files, made by Dan through secret-files.md's steps 11–13: `front.key`, `gate.key`,
    `brake.key`, `internal-keys.env` and `client-keys.sha256`.
  - Phase 1's files stay for the rollback: `llama-swap.env`, `open-webui.env`, `searxng.env` and
    `hf.env`.
  - No ntfy file yet: Phase 5's.
- **The private key list,** `/etc/local-ai/keys.yaml`, is `0640 root:spark-admin`. It names
  three keys, in the `dan` and `agent` groups. Its names match the digests file's: secret-files.md's
  step 18 says so, and doctor's *key list* check passes when run alone.

The stack still serves in Phase 1's layout until the cutover (Task 38). Until then, `make pull`
can't add to the cache: root's copy of the pull's unit still runs as `spark`.

---

## 2026-10-15 — Flash-Next, run by hand

**Already there** when the run began, **on the Spark**: Qwen3.8-Flash-Next's files in
`~/scratch/models/qwen3.8-flash-next`, from the download step of [Qwen3.8-Flash-Next, by
hand](website/how-to/qwen3.8-flash-next.md) (on `phase-2a` until Phase 2a merges), run before this
entry and not recorded until now: the `UD-IQ3_XXS` model in three shards, its vision projector
`mmproj-F16.gguf` and the MTP head `mtp-Qwen3.8-Flash-Next-Q8_0.gguf`, 82 GiB (`du`).

**Added** by Dan, **on the Spark**: llama.cpp **b11330**'s `llama-server`, built from the release tag
in `~/scratch/llama.cpp-b11330` (CUDA, `121a-real`), as the page's step 5 gives it, and not
installed: the first release with MTP for this model, out since 2026-10-02, so outside the
seven-day window.

**Ran** by Dan, times by the Spark's clock: `systemctl stop local-ai-llama-swap`, then the page
cache dropped with `sync` and `echo 1 | sudo tee /proc/sys/vm/drop_caches`. Flash-Next served by
hand on 127.0.0.1:8080 only, as Dan, under `choom -n 1000`: with the stack's b11146 at a 32K
context from 15:54, again at 128K from 16:24, and with b11330 and MTP at 128K, ready at 16:42;
used from the Mac through an SSH tunnel and opencode; each stopped with `pkill -INT`. Measured:
31.7 tok/s without MTP and 41.7 with it, about 81 GiB at 32K and about 90 with MTP at 128K
([Speed tests](website/reference/speed-tests.md), on `phase-2a` until it merges).

**Released** by Dan, at the restore: `spark status` showed the brake holding since 04:40:58 that day,
with 19.9 GiB available then, and had refused the coder at 08:56:32; the run never went below 27.
The cause was the build session's own test runs, which Task 47 in `phase-2a`'s plan records. Once
memory was back, `/opt/local-ai/app/.venv/bin/spark brake --release`, then `systemctl start
local-ai-llama-swap`: nothing loaded, 117 GiB available, no hold. Nothing runs Flash-Next now, and
nothing starts it. The files and the build stay, for the next run and Phase 4a; the page's *Clean
up* removes them.

**On `heartsbane`, not the Spark** — recorded because it was the same day's work: opencode's
config gained a hand-added `spark-flash-next` provider for the tunnel on port 8080, with a
131,072-token limit; the file before it is kept as `~/.config/opencode/opencode.json.flash-next.bak`.

## 2026-10-14 — The fast coder, run once by hand

**Added** by Dan, **on the Spark**, following [The fast coder, by hand](website/how-to/qwen3.8-27b-sglang.md)
(on `phase-2a` until Phase 2a merges): the image `lmsysorg/sglang:v0.5.21`, with `sudo docker pull`,
whose digest, `sha256:b1259f3e…f469`, is hasso5703's; the model `RadixArk/Qwen3.8-27B-NVFP4` at
`52d1adc` and the drafter `maurienne-ai/Qwen3.8-27B-DFlash2-NVFP4-RTNcal` at `bd7a934`, with
`hf download` into `~/sglang/hf`, 22 GiB; the engine's key file, `~/sglang/secrets/engine.yaml`,
written from the Mac and readable by Dan alone; and `~/sglang/scratch`, the container's only
writable folder, which keeps its boot logs. `df -h /` showed 591 GiB free after.

**Ran** by Dan, once: `systemctl stop local-ai-llama-swap`, then the page's `docker run` (`--rm`,
one port, 990, on 127.0.0.1 only), used from the Mac through an SSH tunnel and opencode; then
`sudo docker stop -t 20 qwen38-coder` and `systemctl start local-ai-llama-swap`. Measured: 41.7
tok/s against 23.8 for the deployed coder, about 45 GiB, and about 3 minutes to start
([Speed tests](website/reference/speed-tests.md), on `phase-2a` until it merges). Nothing of it is
left running, and nothing starts it: no unit, no restart policy. The files stay for Phase 4a; the
page's *Clean up* removes them.

## 2026-10-14 — DCGM's host engine masked (Dan's decision)

**Found** by Dan, **on the Spark**: NVIDIA's DCGM, `datacenter-gpu-manager` 1:3.3.9, is installed,
with btop, by `apt install btop datacenter-gpu-manager` (apt's own log). PR #9, never merged, dated
that install 2026-10-13; the date isn't checked here. The host engine's service, `nvidia-dcgm`, was
already disabled at boot.

**Changed** by Dan, **on the Spark**: `sudo systemctl disable --now nvidia-dcgm`, then
`sudo systemctl mask nvidia-dcgm`. Checked after: `systemctl is-active nvidia-dcgm` says it is
inactive, and `pgrep -a nv-hostengine` finds no host engine. Why (Dan's decision; the plan's Phase
2b): the host engine runs as root and takes commands from any account on the box, `agent`
included, among them GPU diagnostics that take GPU memory without asking the gate, and clock and
power settings. The GPU is watched with `nvidia-smi` instead. `sudo systemctl unmask nvidia-dcgm`
undoes the mask. btop stays.

## 2026-10-08 — The coder is Qwen3.8-27B, at 160K for now (Dan's decision)

**Deployed** by Dan, **on the Spark**, from a `main` worktree: the apply restarted llama-swap with
the new registry at 16:24, and `make pull` fetched `Qwen3.8-27B-UD-Q4_K_XL.gguf` (17.6 GB) at its
pinned revision, done at 16:28. The coder is `qwen3.8-27b`, at 163,840 of its 262,144 tokens, so
the four footprints fill the 78 GiB budget (32, 8, 3 and 35); Phase 2a's Task 42 gives it its full
context. `qwen3.6-35b-a3b` left the registry, and its files stay on disk.

**Checked**, by the Phase 2a session: one short chat request to `qwen3.8-27b` through llama-swap
loaded it and answered. With nothing else loaded, `MemAvailable` fell 30.6 GiB across the cold load
(120.0 → 89.4 GiB), inside the 35 GiB estimate; the file was still in the page cache from the pull,
so the load took about 6 s. Not yet measured: the footprint under a long request, and whether its
MTP drafting runs. The residents load on their first request after the restart, as in Phase 1.

## 2026-10-05 — Dependabot's hatchling bump deployed (recorded 2026-10-07)

**Deployed** at 03:19 by a `make apply` from the clone, and not recorded until the
forward-and-back council of Phase 2a's implementation plan found it: the app's
`spark/pyproject.toml`, with hatchling's new build requirement (Dependabot's 16efba8, merged
2026-09-30), synced to `/opt/local-ai/app`, its venv rebuilt, and the brake restarted. Nothing else
changed.

**Checked** 2026-10-07: `make status` reads "llama-swap took its key at 2026-10-05T03:19:36", the
brake unit's start; `make doctor` 15 of 15; `make apply-dry-run` has nothing to change.

## 2026-09-28 — Phase 1's council fixes deployed (Phase 1, Task 17)

**Deployed** by Dan, **on the Spark**, at 21:19: `make apply` staged the new config and the two
units (comment-only changes), `make install-units` installed root's copies, and `make apply-now`
restarted llama-swap and the brake. What changed: the engines run with `--no-slots` and
`--no-webui`; a registry's `args` may set only listed engine options; `spark launch` gives the
resident engines `oom_score_adj` 900 and on-demand ones 1000; the coder keeps at most 8 context
checkpoints; the footprints are now 32, 8, 3 and 33 GiB (76 of 78); the brake's floor tolerance is
1.0 GiB; and the brake checks at start, in a thread of its own, that llama-swap takes its key.
llama-swap stays at its default logging (Dan's decision that evening, before the deploy).

**Checked.** `make status`: "llama-swap took its key at 2026-09-28T21:19:22", the first time the
brake unit's own key was seen to work. `make doctor`: 15 of 15, its `stack units` line covering
that check. `ps`: the coder at `oom_score_adj` 1000 (`oom_score` 1354), the two residents loaded at
900 (1286 and 1270), so the kernel would pick the coder first. Each engine now answers `/slots`
with `501` and its web root with `404`. Dan's earlyoom dry run picked the coder's engine
(`oom_score_adj` 1000, badness 1650) over the two residents, as the brake would.

## 2026-09-28 — Every model at its full context (Dan's decision)

**Deployed** by Dan, **on the Spark**, at 17:23: `make apply-now` restarted llama-swap and the
brake. Every model now runs at its GGUF's own maximum context: 262,144 tokens for Gemma and the
coder, and 32,768 for the embedding model. Gemma's two slots share one KV pool
(`--kv-unified`) and keep their cache while idle (`--no-cache-idle-slots`). Each keeps at most 4
context checkpoints (`--ctx-checkpoints 4`).

**Checked the same evening.** Each engine logged its new context: Gemma `n_slots = 2,
n_ctx_slot = 262144, kv_unified = 'true'`, the coder 262144 and the embedding model 32768.
Cold loads took 24.7 GiB for Gemma, 6.3 for the embedding model and 29.8 for the coder. All were
under the estimates (26 for Gemma before its checkpoints' 5, then 7 and 32), so the registry
stays as it is. Gemma read a 125,951-token prompt in 66 s, about 1,900 tokens a second, and the
coder a 116,302-token one in 72 s, about 1,600. The embedding model embedded 26,710 tokens,
splitting them across micro-batches.

**A long chat keeps its cache.** In a 126,000-token Gemma chat, each later turn re-read only its
38 to 48 new tokens, in about 0.27 s against 66 s for the whole. That held after an Open
WebUI-sized task call of 249 tokens, which went to Gemma's other slot. `MemAvailable` fell about
0.9 GiB over seven turns. One turn missed its cache, because of the test: its 26-token task call
matched the chat's slot. llama-server gives a new prompt the slot whose cached start matches more
than 10% of it, and every Gemma prompt opens with the same few template tokens. So a very short
new chat can take a long chat's slot, as it could before; Task 17 weighs a higher threshold.

**The clients.** Pushed, then Dan ran `make clients` on the Mac, and `spark clients pi --write`
ran as `agent`. Both pi configs now list Gemma and the coder at 262,144 tokens. In the web UI,
checked in the Mac's browser, a chat's *Advanced Params* offer `max_tokens` and
*Reasoning Effort*, and the admin's *Interface* settings have *Context Compaction*, which Dan
keeps off.

## 2026-09-28 — The Phase 1 drills (Phase 1, Task 16)

**The brake, at raised thresholds (S05).** The Spark session loaded the coder and ran one brake
tick against a copy of the registry whose thresholds sat just above the memory available: 65 GiB,
against a warn line of 75, a brake line of 70 and a reserve of 71. The brake held new loads and
unloaded the coder, the only on-demand model, at 65.3 GiB available. The two residents then
loaded, Gemma and whisper, stayed (the embedding model wasn't loaded until Step 3), and
`make status` read HOLDING. While the hold stood, the coder's start was refused with a `500`
and `make status` named the hold. `make brake-release` released it, and the coder answered again.

**Measured along the way** (`cosmicbboy-local-ai.md` §I, `brake.py`'s comments). The idle
coder's process was gone 0.6 s after the tick began; the brake waits up to 15 s. While the brake
held, with 93 GiB available, `MemAvailable` moved within ±0.02 GiB poll to poll for the first 15 s,
while nothing generated. Then a Gemma session generated, and it fell in steps up to 0.58 GiB: 1 poll
in 239 moved more than the 0.5 GiB tolerance. That step matches one of Gemma's context checkpoints
by arithmetic (about 0.59 GiB), so it was probably an allocation, not noise; not verified. And
v257 stops an engine that is still starting as soon as it's asked, failing the request that
started it. Whether the 15 s and the 0.5 GiB stay is for Task 17 to decide.

**A load that doesn't fit is refused, and nothing is unloaded (S03, previewed).** The three
residents were loaded, and a throwaway process held memory down to about 45 GiB available: above
the brake's warn line, so no hold. The coder's load was refused, and `make status` said why: it
needs 29.0 GiB, 45.5 GiB was available, and the 24 GiB reserve left it 7.5 GiB short. Nothing was
unloaded. The engines' `oom_score` were Gemma 1370, the embedding model 1336 and whisper 1334,
against the hog's 860: the kernel and earlyoom would pick an engine first. Swap barely moved: at
most 312 KiB used, 312 KiB swapped out, none in. Once the hog was killed, the coder loaded.

**A fresh clone reproduces the deploy.** Dan, on the Spark: a fresh clone of `phase-1` in a
temporary folder, then `make bootstrap`, which finished and restarted none of the stack's units.
`make apply` printed `apply: nothing to change` and `make install-units-dry-run` found nothing to
install: the running stack, root's copies included, is what the repo describes.

**A routine upgrade.** Dan, on the Spark: `sudo apt update && sudo apt upgrade` at 13:16. apt moved
21 packages, among them apparmor, libexpat1, libevent, python3-requests, gnome-shell, FreeRDP's
libraries and linux-firmware-amd-graphics. needrestart restarted avahi-daemon, cups, cups-browsed,
lldpd and polkit, deferred dbus, and left the `local-ai-*` units alone, as the repo's override
tells it to. llama-swap, the brake and the web services kept their start times, all four models
stayed loaded, and `make doctor` passed 15 of 15. **This half proves less than it could:** apt
moved none of `libc6`, `libstdc++6`, `libgcc-s1` or `libgomp1`, and neither the engines nor
llama-swap links a library it did move (`ldd`). It is repeated after the next upgrade that moves
`libc6` or `libstdc++6`. Docker didn't move either, so the check that an upgrade leaves the web
services running waits for an upgrade that moves `docker-ce` or `containerd.io`.

**A reboot (S23).** Dan: `sudo reboot`. The box was back at 13:21. llama-swap and the brake went
active at 13:21:51 and the web services at 13:21:53, with no unit started by hand. `make status`
showed nothing loaded, since llama-swap preloads nothing, and no hold. `make doctor` passed 15 of
15, loading the embedding model on the way. `tailscale serve` survived: the web UI loaded and
answered on Dan's phone over the tailnet.

## 2026-09-28 — pi on the Mac and for `agent` (Phase 1, Task 15)

**The Mac's pi** was installed at 0.85.1 (`website/how-to/pi.md`), with `make clients` and
`make tunnel`. Through the tunnel, the coder, `qwen3.6-35b-a3b`, served a real pi task. pi 0.85.1
expands `"${SPARK_API_KEY}"` in its `models.json`, so no key's value sits in either machine's
pi config. Homebrew's pi, 0.87.1, has since taken over the Mac's `pi` command, and it stays:
Dan's decision (plan.md's Revisions).

**`agent`'s Claude Code got the secrets guard first,** before `agent` held any key: the same hook
script and 35 deny rules as Dan's Spark session, paths moved to `/home/agent`, and a `CLAUDE.md`
holding only Dan's secrets rule. Checked: `agent`'s `claude` refused an existence check on its
secrets file.

**Node 22,** by Dan, **on the Spark**: he read NodeSource's `setup_22.x` script, then ran it with
sudo and installed `nodejs` 22.23.3-1nodesource1, with npm 10.9.9. The repository is in
`/etc/apt/sources.list.d/nodesource.sources`, so apt updates it. Ubuntu's own `nodejs` is 18.19,
and pi 0.85.1 needs Node 22.19 or later.

**`agent`'s key and tools.** Root read only `agent`'s llama-swap key from the service secrets and
wrote it, as `agent` and never displayed, into `agent`'s `~/.secrets` as `SPARK_API_KEY`;
`agent`'s `~/.bashrc` loads it first. As `agent`: uv 0.12.19, from its installer, which takes the
latest (the repo records 0.12.18), and pi 0.85.1, both in `~/.local/bin`, and a clone of `phase-1`
in `~/work/local-ai`, used only for `spark clients`. uv built that clone's environment on its own
CPython 3.12.14, and `spark clients pi --write` wrote pi's `spark` provider. Checked: after a new
login, the key loads; pi, in tmux, ran a task on the coder (requests at 12:40–12:43, all `200`);
the session survived a detach, a logout and a reattach; and `claude` starts logged in in a second
window.

**An update took pi to 0.87.1,** the newest release and the last in the range reported to crash
llama-server. `agent`'s pi went back to 0.85.1, and `pi.md` now says to check the version after any
update. The Mac's stays on Homebrew's 0.87.1. Its requests at 12:17–12:18 crashed no engine; its
four `400`s were a 45,822-token conversation sent to Gemma, whose requests top out at 16,384
tokens.

## 2026-09-28 — The web UI on the phone (Phase 1, Task 14)

**Served on the tailnet.** Dan, **on the Spark**:
`sudo tailscale serve --bg --https=443 http://127.0.0.1:3000`. Open WebUI answers over HTTPS on the
Spark's tailnet name, on Dan's phone at home and on mobile data; the address stays out of this
repo. Dan logged in with his admin account. A private tab offers no sign-up at all, and the API
refuses one: a sign-up request to `/api/v1/auths/signup` on the Spark got `403`. The embedding
and speech-to-text models are hidden from the chat picker.

**S09 and S20 passed on 2026-09-28**, on the phone: chat, dictation and voice mode (about 0.25 s
per transcription), a photo question once the fix below was in, and web search answered with its
sources.

**A photo aborted Gemma's engine,** big or small, and so did every later message in that chat,
since each resends the photo. The engine died on `GGML_ASSERT` "non-causal attention requires
n_ubatch >= n_tokens" in `llama-context.cpp`, reached from `mtmd_helper_decode_image_chunk`.
llama.cpp b11146 gives a Gemma 4 image up to 1120 tokens, about 2.6 MP, scaling bigger images
down to that, and decodes an image in one micro-batch, which was the default 512. The registry now
gives Gemma `--ubatch-size 2048` and `--image-max-tokens 1120`. Dan deployed it with
`make apply-now` at 02:30: llama-swap restarted, so every model stopped and loaded again on its
next request. A 3000×2000 test image then came to 1,105 prompt tokens and was described in 4 s.

**Gemma's footprint,** measured again: 18.7 GiB on a cold load, against 17.6 at a micro-batch of
512, and about 1.2 GiB more once it has read its first image. So the registry's estimate rose from
19 to 20 GiB. It reaches the box with the next `make apply`, which restarts only the brake.

## 2026-09-28 — The stack runs (Phase 1, Task 13)

**On the Spark**, in a new Claude session. Dan had logged out and back in, so the session had his
llama-swap key: he sent it from the Mac, and `~/.bashrc` loads it. The session started llama-swap
and the brake at 01:17. It started the web services at 01:20, once Dan's tunnel from the Mac was
open, because the first account made in Open WebUI becomes its admin. Dan made his account at
once, and Open WebUI now reports sign-up closed. Everything listens on 127.0.0.1: llama-swap on
9100 (`/health` answers without a key, `/running` refuses a call without one), the engines on
5800–5803, Open WebUI on 3000, SearXNG on 8888.

**First loads,** one request per model from nothing loaded. `MemAvailable` is given before each
request and at its lowest while it ran. Beforehand, `free -g` showed 70 GiB free and 48 GiB of
page cache, left by the pull.

| Model | Load and answer | Before → lowest (GiB) | Footprint (GiB) | Registry estimate |
|---|---|---|---|---|
| `gemma-4-26b-a4b` | 9 s | 117.8 → 100.2 | 17.6 | 19 |
| `qwen3-embedding-0.6b` | 2 s | 100.2 → 96.9 | 3.3 | 1.5, raised to 4 |
| `whisper-large-v3-turbo` | 2 s | 96.9 → 94.4 | 2.5 | 3 |
| `qwen3.6-35b-a3b` | 10 s | 94.4 → 68.0 | 26.4 | 29 |

The embedding had 1024 dimensions. Whisper transcribed the JFK sample on the GPU, with word
timings. Both chat models think by default, with no limit. On the test's 512-token cap each spent
every token thinking and returned no text; given room, Gemma answered after about 2,200 tokens.
They generated at 78 tokens/s (Gemma) and 93 (the coder). Each reply names its model by the GGUF
file's path, which is what llama-server does without `--alias`.

**What runs, as whom.** Each engine runs as `spark`, with `oom_score_adj` 1000. Their RSS was 1.6,
0.6, 0.4 and 2.1 GiB (Gemma, embeddings, whisper, coder). `nvidia-smi`, which does report
per-process memory here, gave 16.3, 2.8, 2.0 and 24.5 GiB. Their `oom_score`s were 1340, 1336, 1334
and 1343. So a model's GPU memory doesn't count toward its engine's RSS. Dan's earlyoom dry run
would kill Gemma's engine. That's an engine, as intended, but a resident model ahead of the
on-demand coder, the opposite of the brake's order. By then Gemma's RSS had grown to 5.7 GiB.
`make doctor`: 15 of 15. llama-swap's and the pull's journals hold no permission error. SearXNG
searches: 26 results, then 35 once warm; duckduckgo times out, taking 2.7 s from here against a
3 s limit. Its log holds no permission error, and its two ownership warnings are expected.

**Two changes at 01:51.** Dan ran `make apply`, `make install-units` and `make apply` again. The
embedding model's `footprint_gib` rose from 1.5 to 4. And Open WebUI's task calls now run without
thinking: `TASK_MODEL_PARAMS` in root's Compose file, Dan's decision (plan.md's Revisions). The
brake and the web services restarted; llama-swap and the loaded models didn't. A new chat's title
then came back in 1.2 s, 997 bytes, while the chat itself streamed 7.4 s of thinking and answer.

## 2026-09-27 — Deployed, and the models pulled (Phase 1, Task 12)

**Bootstrap re-run,** by Dan, **on the Spark**, from the clone on `phase-1`:
`make bootstrap-dry-run`, then `make bootstrap`. `/var/lib/local-ai` is now root's
(`root:root 755`), and `spark` has two cache folders, `/var/lib/local-ai/cache` and
`/var/lib/local-ai/cuda-cache` (`spark:spark 750`). earlyoom avoids `sshd.*`:
`/etc/default/earlyoom` matches the repo's. needrestart's override is in
`/etc/needrestart/conf.d/local-ai.conf`. The polkit rule is the narrowed one: `spark-admin` starts,
stops and restarts the four `local-ai-*` units, by exact name, and nothing more. It has no
`reload-daemon`, which `pkcheck` confirmed by answering `2`. The GPU set stayed held, 151 packages
of 151, and upgrade day's release list is exactly the hold list. `make doctor`: 10 of 15, its three
bootstrap lines now passing; the other five waited for the deploy.

**The GRUB check,** Dan's, with sudo (`updates.md` step 5): passed. The newest kernel is
`7.0.0-1019-nvidia`, and entry 0's `linux` line boots it. The `default=` lines are the stock two,
so GRUB starts entry 0, and `grub-editenv list` is empty. The installed kernels are
`linux-image-6.11.0-1016-nvidia` and `linux-image-7.0.0-1019-nvidia`, each named with the version
`uname -r` prints.

**Root's own copies.** Dan ran `make apply`, which staged them, and `make install-units`. The four
units are in `/etc/systemd/system/local-ai-*.service` and the Compose project in
`/etc/local-ai/compose`, `root:root`, files 644 and folders 755. llama-swap, the brake and the web
services are enabled; the pull unit is `static`. A second `make apply` deployed `llama-swap.yaml`,
`models.yaml` and the app in `/opt/local-ai/app`, and started nothing.

**The models.** `make pull` ran 11 min 38 s as `spark` and downloaded five files, about 36 GiB,
into `/var/lib/local-ai/hf`. Each is at its pinned revision and at the path the config gives its
engine, and none of the repos is gated. 752 GiB of disk is left. The pull's cgroup peaked at
39.9 GiB, which is page cache: `free -g` then showed 43 GiB of it (plan.md, *Page cache and the
launch check*).

## 2026-09-27 — The engines, at their pins (Phase 1, Task 11)

Installed **on the Spark**, as Dan, following Task 11 of
[the Phase 1 plan](website/design/phase-1.md). Nothing runs them yet; Task 12 deploys the config
and starts the stack. The driver was **580.178.04** and `nvcc` **13.0**, the GPU set as bootstrap
held it.

- **llama-swap v257** → `/opt/local-ai/bin/llama-swap/v257/llama-swap`. The release tarball
  matched the checksum already pinned in `stack/versions.yaml`; `-version` reports `v257 (f00d375)`.
- **llama.cpp b11146**, the prebuilt `ubuntu-cuda-13.4-arm64` build and its `cudart-` companion,
  → `/opt/local-ai/bin/llama.cpp/b11146/`. *(Added 2026-09-28, from Phase 1's council: b11146 is
  the build that llama.cpp's formal release v0.5.0, of 2026-09-23, names in its `nightly-tag.txt`.
  GitHub marks every bNNNNN build a prerelease.)* Both tarballs matched the sha256 digests GitHub
  publishes for the release's assets; the binaries' tarball is the pin
  (`sha256:4e00496a…`, in full in `stack/versions.yaml`). `--version` reports build 11146, commit
  `7fe450e19`; `--list-devices` shows the GB10 as `CUDA0`. `libggml-cuda.so` loads the CUDA
  runtime (it reports 13.4) and cuBLAS copied beside it; of its CUDA libraries, only the driver's
  `libcuda.so.1` comes from the system. Dan then checked that `agent` reaches the GPU without
  docker: `sudo -u agent /opt/local-ai/bin/llama.cpp/b11146/llama-server --list-devices` lists the
  same `CUDA0`, the GB10.
  `cuobjdump --list-elf libggml-cuda.so` lists `sm_86`, `sm_89`, `sm_120a` and **`sm_121a`** —
  native code for this GPU, so a first load needn't compile PTX.
- **whisper.cpp v1.9.4**, built from source (there's no CUDA prebuilt) at commit `927cfce3…`
  (the pin, in full in `stack/versions.yaml`), → `/opt/local-ai/bin/whisper.cpp/v1.9.4/whisper-server`.
  CMake ran with `-DGGML_CUDA=1 -DCMAKE_CUDA_ARCHITECTURES=121a-real -DBUILD_SHARED_LIBS=OFF`
  and reported `Using CMAKE_CUDA_ARCHITECTURES=121a-real`, with no warning about an unsupported
  architecture (its three warnings were no ccache, `-mcpu=native`, and no NCCL, which matters
  only with several GPUs). Checked with `cuobjdump --list-elf` on `whisper-server`: it lists
  **`sm_121a`** alone, and `--list-ptx` lists nothing. That it *runs* on the GPU is Task 13's
  check. Unlike llama.cpp it uses the **system's CUDA 13.0 runtime**
  (`/usr/local/cuda-13.0`, found through `ld.so.conf` and the binary's runpath), so it moves with
  the held GPU set: `updates.md`'s upgrade-day check (step 7) now checks that it still finds its
  libraries, and says to rebuild it if not.
  The clone stays in `~/src/whisper.cpp`; its `samples/jfk.wav` is Task 13's speech test.

Each engine's path in `stack/models.yaml` names the version pinned in `stack/versions.yaml`
(checked by hand; `spark render` doesn't cross-check them). *(Since 2026-09-28, from Phase 1's
council, a test on the repo's registry checks it: `spark/tests/test_stack_registry.py`.)*

## 2026-09-26 — `spark/`'s environment on uv's own Python

The clone's `spark/.venv` had been built on Ubuntu's Python 3.12.3. `spark/pyproject.toml` now
sets `python-preference = "only-managed"`, so uv uses only its own interpreters. uv installed
CPython 3.12.14 for Dan, which also linked `python3.12` in `~/.local/bin`, and the environment was
rebuilt on it. **On the Spark**, in the clone:

```bash
uv python install 3.12
rm -rf spark/.venv && uv sync --frozen --project spark
```

The tests, lint and the leak check then passed on it.

## 2026-09-25 — Before Phase 1: keys-only SSH, a GitHub token for this repo, the session's guard

Phase 0 left these for the box
([its retrospective](website/design/phase-0-retro.md#carried-to-phase-1)), and Phase 1's switch
point wants them before anything faces the network.

**Keys-only SSH**, following [SSH from the Mac](website/how-to/ssh.md#keys-only), steps 1 to 5.
The drop-in `/etc/ssh/sshd_config.d/10-local-ai.conf` matches the runbook's byte for byte. sshd
accepts keys only, and `agent`'s sessions never get a forwarded SSH agent. Step 4's checks passed
from the Mac: the three aliases logged in with keys, over the tailnet and the LAN, and a login
without a key ended in `Permission denied (publickey).` The one-time public IPv6 check is done
too; its result goes in the vault.

**GitHub: a token for this repository only**, following
[The Spark session](website/how-to/spark-session.md#github-a-token-for-this-repository-only).
`gh` holds a fine-grained token for `chendaniely/local-ai` alone. But the clone's `origin` was
SSH, and the Spark's SSH key (`~/.ssh/id_ed25519`) was on Dan's GitHub account, so `git push`
went around the token and could reach every repository Dan can. `origin` moved to https, where
`gh` hands git the token. **On the Spark:**

```bash
git -C ~/git/hub/local-ai remote set-url origin https://github.com/chendaniely/local-ai.git && gh auth setup-git
```

Checked on the Spark after the switch: a dry-run push to this repository passes, and one to
another of Dan's repositories is refused with a 403. Dan then removed the Spark's key from Dan's
GitHub account, on github.com, and `ssh -T git@github.com` from the Spark now ends in
`Permission denied (publickey).`

**The Spark's Claude session** has the Mac's global rules and secrets guard
([The Spark session](website/how-to/spark-session.md#before-the-first-session), steps 2 and 3):
`~/.claude/CLAUDE.md` and `~/.claude/hooks/block-secret-access.sh` match the Mac's copies by
SHA-256, `~/.claude/settings.json` carries the hook and 35 deny rules, and the session is refused
`test -e ~/.secrets && echo present || echo absent`.

**Recorded:** Tailscale **1.102.4**, the kernel's release string `7.0.0-1019-nvidia`, and
OpenSSH **1:9.6p1-3ubuntu13.19** (Ubuntu's `openssh-server`). **On the Spark:**

```bash
tailscale version
uname -r
dpkg-query -W openssh-server
```

## 2026-09-24 — Phase 0 bootstrap: headless, users, firewall, tailnet, secrets

**Wired NIC on `.201`**, bounced from a session on the Wi-Fi address:

```bash
sudo nmcli device disconnect <wired-iface> && sudo nmcli device connect <wired-iface>
```

**Bootstrap applied, then re-run once** (no errors, nothing duplicated), following
[`website/how-to/bootstrap.md`](website/how-to/bootstrap.md):

```bash
make bootstrap
```

- Packages installed or confirmed: the stack's, plus the repo's tools and Dan's own (the list is in
  `stack/host/bootstrap.sh`).
- The GPU set held: kernel, NVIDIA modules, driver and CUDA, 151 packages.
- Users `spark` and `agent`, and groups `spark`, `spark-users` and `spark-admin`. Dan joined
  `spark-admin`, `spark-users` and `adm`. Both homes are 0700.
- `/opt/local-ai`, `/etc/local-ai`, `/etc/local-ai/secrets`, `/var/lib/local-ai` and its subfolders,
  and `/home/agent/work`.
- Boots to a console (`multi-user.target`); the display manager is stopped.
- earlyoom installed, configured from `stack/host/earlyoom.default`, and running. systemd-oomd is
  inactive, so there's one out-of-memory killer.
- ufw on: deny incoming, allow OpenSSH (IPv4 and IPv6).
- The polkit rule for `local-ai-*` units.

**agent**: its own SSH key from the Mac, and Claude Code installed as agent:

```bash
sudo install -d -m 700 -o agent -g agent /home/agent/.ssh && sudo tee -a /home/agent/.ssh/authorized_keys < ~/agent-key.pub >/dev/null && sudo chown agent:agent /home/agent/.ssh/authorized_keys && sudo chmod 600 /home/agent/.ssh/authorized_keys && rm ~/agent-key.pub
curl -fsSL https://claude.ai/install.sh | bash    # as agent
```

The live checks passed. agent can't enter Dan's home, is refused by Docker, and `nvidia-smi` as
agent names the GPU (`NVIDIA GB10`). `sudo docker ps -a` lists no containers.

**Tailscale** installed and joined, following
[`website/how-to/tailscale.md`](website/how-to/tailscale.md). In the admin console, MagicDNS and
HTTPS certificates are on. The allow-all policy was replaced: Dan's devices reach each other, and
reach `tag:spark` on 22 and 443. ~~There is no route home, by choice.~~ *(2026-11-11: there is one,
to the whole home LAN, from a home machine that isn't the Spark, and Dan keeps it; when it was added
isn't recorded. Nothing on the Spark changed.)* The Spark is tagged, so its
key doesn't expire:

```bash
curl -fsSL https://tailscale.com/install.sh | sh
sudo tailscale up
sudo tailscale up --advertise-tags=tag:spark
```

**Secret files** for Phase 1 created in `/etc/local-ai/secrets/` (`llama-swap.env`,
`open-webui.env`, `searxng.env`, `hf.env`; `640 root:spark`), following
[`website/how-to/secret-files.md`](website/how-to/secret-files.md). The Hugging Face token is a
fine-grained, read-only one. Values are never displayed; the vault records the names.

**Verified afterwards (Phase 0, Task 11)**:
- Memory, headless (`free -g`): 121 total, 2 used, 118 available.
- earlyoom received its regexes without quotes.
- A dry run of earlyoom picks a desktop helper to kill, never anything on the avoid list.
- Starting a transient `local-ai-probe` unit without a password is refused, so the polkit rule
  doesn't reach transient units.
- Dan's sessions can't list `/etc/local-ai/secrets`.

## 2026-09-24 — gitleaks 8.30.1 replaces the archive build

**gitleaks 8.30.1**, the upstream release binary, installed to `/usr/local/bin` for the repo's
leak-check hooks, following [`website/how-to/leak-guards.md`](website/how-to/leak-guards.md). The
release's checksum is verified before anything is installed:

```bash
cd "$(mktemp -d)"
curl -fsSLO https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_arm64.tar.gz &&
  curl -fsSLO https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_checksums.txt &&
  sha256sum --ignore-missing -c gitleaks_8.30.1_checksums.txt &&
  tar xzf gitleaks_8.30.1_linux_arm64.tar.gz gitleaks &&
  sudo install -m 0755 gitleaks /usr/local/bin/
cd -
```

gitleaks isn't in the Snap Store (checked the same day), so the release binary is the only way to
get a current version on this box.

**Ubuntu's gitleaks 8.16.0 removed**, so only one gitleaks is on the box. It was too old for the
hooks, and with both installed, which one ran depended on `PATH`:

```bash
sudo apt remove gitleaks
```

`gitleaks version` now prints `8.30.1`; shellcheck 0.9.0 stays, from Ubuntu's archive. The Spark's
clone has the leak-check hooks on (`make hooks`), and they refuse the planted private address in
`leak-guards.md`'s drill.

**Bootstrap now installs every apt package the box relies on**, rather than assuming DGX OS ships
it: `git`, `curl`, `openssl`, `shellcheck` and `gh` for the repo and runbooks, and `python3-dev`,
`r-base` and `r-base-dev` for Dan's own work, beside the stack's own packages. All were already
installed here, so adding them to the list changes nothing on this box.

**Wi-Fi always reconnects.** Wi-Fi is the out-of-band path, so it must come back by itself: retry
without limit, and no power saving, which can drop a headless box's link. The connection's name is
private (it is the network's name), so it is a placeholder here:

```bash
sudo nmcli connection modify <wifi-connection> connection.autoconnect-retries 0 802-11-wireless.powersave 2
sudo nmcli connection up <wifi-connection>
```

`autoconnect-retries 0` means retry forever; `powersave 2` turns power saving off.

## 2026-09-23 — arrival and first setup

**Hardware.** GIGABYTE AI TOP ATOM (`ATAGB10-9002` rev 1.0) unboxed and powered on. Full
specification in the [README](README.md#hardware).

**Hostname.** Renamed from the factory name — the product name plus a suffix derived from the
wired NIC's MAC — to `brightroar`. The old `.local` name no longer resolves.

**DGX OS update.** Applied from the NVIDIA web interface. The box rebooted and came back with
SSH listening. The reboot also cleared a stale DHCP lease, which is how the first reservation
finally took effect.

**Networking.**

- Started on the Wi-Fi 7 module: ~78 ms RTT from `heartsbane`, ~9 ms jitter.
- Moved to wired 10GbE: **~1.5 ms RTT, ~0.3 ms jitter** — roughly 50× better, and far steadier.
- Router reservations added, one per NIC: Wi-Fi `.200`, Ethernet `.201`. Wi-Fi is kept
  deliberately as an out-of-band path rather than being disabled.
- **A reservation does not dislodge a live lease.** Both NICs held older pool addresses until the
  interface was bounced or the machine rebooted. Assume a stale lease before suspecting the
  router.
- Not yet joined to the tailnet, so the home LAN is currently the only path in.

**Claude Code** installed with the official installer:

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

Version **2.1.281**, installed to `~/.local/bin/claude`. This is the native installer rather than
the npm package, so it self-updates through `claude update`.

The installer warns that `~/.local/bin` is not on `PATH` and suggests appending the export to
`~/.bashrc`. That is correct for the intended use — `ssh brightroar`, then run `claude`
interactively. Ubuntu's `~/.profile` sources `~/.bashrc` for login shells, so the export applies.

Worth knowing only if that ever changes: Ubuntu's default `.bashrc` opens with an early `return`
for non-interactive shells, so an export appended to the *end* of the file does not apply to
`ssh brightroar 'claude ...'` — the one-shot command form would fail with
`claude: command not found`. If Claude Code is ever driven that way from `heartsbane`, or from
cron, move the export above that guard or use the absolute path.

**Why it is there:** to debug directly on the box, and to have Claude on hand when cloning a
repo onto the Spark to investigate something. It runs on the existing subscription, so there is
no reason not to.

This does **not** conflict with the repo's first constraint. That rule protects the Claude setup
on `heartsbane`, which stays pointed straight at Anthropic with nothing in the path; a second
client on another machine, on the same subscription, changes nothing about it. The distinction
that matters: **Claude Code on the Spark talking to Anthropic is just a client.** Claude Code
pointed at a *local* model is the separate, deliberate mode that [the plan](website/design/plan.md)
parks as `claude-dgx`, and would get its own command so the default is never altered.

**Google Chrome** installed on the Spark through the DGX Dashboard web interface.

Worth flagging for this box specifically: **RAM is VRAM here.** A browser with a few tabs open
holds 1–3 GiB of the same unified pool that model weights and KV cache come out of (see the
plan's [admission and memory rules](website/design/plan.md#admission-and-memory-rules)). On an
ordinary server nobody would think about it; on GB10 it is
worth closing before a large model load, and worth checking with `free -g` if a model that should
fit suddenly does not. The same goes for any desktop session left running.

**uv** installed with Astral's standalone installer:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Version **0.12.18** (`aarch64-unknown-linux-gnu`), installing `uv` and `uvx` to `~/.local/bin`.
That is the same directory as `claude`, so the `PATH` export above already covers it, along with
the same caveat about non-interactive `ssh brightroar '...'` commands. Like Claude Code, it
self-updates, through `uv self update`.

**R** installed from Ubuntu's own archive:

```bash
sudo apt install r-base r-base-dev
```

That gives **R 4.3.3** (`4.3.3-2build2`), the version frozen into Ubuntu 24.04, not the current
CRAN release. `r-base-dev` brings the compiler toolchain and headers, so packages build from
source. On arm64 that is the normal path anyway, because CRAN publishes no Linux binaries. If a
newer R is ever needed, the route is CRAN's own Ubuntu apt repository (or `rig`), not this
package.

**Python headers** installed from Ubuntu's archive. *(Added 2026-09-24: this was missing here; apt's
own log shows the install on 2026-09-23.)*

```bash
sudo apt install python3-dev
```

**gitleaks** and **shellcheck** installed from Ubuntu's archive, for the repo's leak-check hooks:

```bash
sudo apt install gitleaks shellcheck
```

That gives **gitleaks 8.16.0** (`8.16.0-1ubuntu0.24.04.3`) and **shellcheck 0.9.0**. Ubuntu's gitleaks
build doesn't report its version — `gitleaks version` prints "Version is set by build process" — and 8.16
predates the `gitleaks git` and `gitleaks stdin` commands (added in 8.19) that the hooks use. So the hooks
also need the upstream release binary, 8.30.1, installed to `/usr/local/bin` so it wins in every shell,
interactive or not (Phase 0, Task 9).

**GitHub CLI** installed from Ubuntu's archive, so Dan can push from the Spark:

```bash
sudo apt install gh
```

Ubuntu 24.04 carries **gh 2.45.0** (`2.45.0-1ubuntu0.3` in noble-updates on 2026-09-23), far behind
GitHub's own releases — the MacBook has 2.101.0. That is enough for its one job here: `gh auth login`
in Dan's account, which also sets git up to push over HTTPS (Phase 0, `how-to/spark-session.md`). If
a newer subcommand is ever needed, GitHub's own apt repository carries current releases. With no
keyring on a headless box, gh keeps its token in a plain file under `~/.config/gh/`, guarded only by
Dan's 0700 home — one more reason the `agent` user never shares that account.

**On `heartsbane`, not the Spark** — recorded because it was the same day's work: NVIDIA Sync and
NVIDIA AI Workbench installed. Workbench's prompt to set up a container runtime concerned its
local macOS context, which has no NVIDIA GPU behind it. Details in
[`README.md`](README.md#current-state) §Current state.

### Open threads from this day

- Join the tailnet; today the LAN is the only reach path, and it has no ACL in front of it.
  Scheduled for Phase 0 of the plan.
- Confirm whether NVIDIA Sync establishes its own connection path. *Answered from NVIDIA's
  documentation, 2026-09-23:* it runs over SSH, with key auth set up once and port forwards that
  exist only while it is connected — not a separate path. Not yet checked against this setup.
- Decide the model-swapping strategy *before* installing any inference engine (originally
  `planning.md` §5.1) — it is the decision everything else hangs off. *Decided 2026-09-23:*
  llama-swap plus `spark-gate`, loading a model only when it fits and never evicting or substituting
  ([the plan](website/design/plan.md)).
