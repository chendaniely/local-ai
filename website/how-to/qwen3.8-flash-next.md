---
title: "Qwen3.8-Flash-Next, by hand"
description: "The box's biggest model, served by hand with the stack's models stopped: a 78 GiB 3-bit file, an optional MTP speed-up, what to measure, and the restore."
---

*(Added 2026-10-13. Revised 2026-10-14 after its council review, Dan's decisions that day: the
3-bit `UD-IQ3_XXS` file instead of the 2-bit one, the shards' real folder, the memory flags the
registry gives every model, a memory budget and a stop rule, the brake as it really behaves, the
download before the stack stops, a restore for today's box, and MTP from a mainline release
instead of a fork. **Not yet run on this box.** It is the stopgap until the plan's Phase 4a puts
Flash-Next in the registry on Phase 2a's gate, and it is written for today's Phase 1 stack.)*

*(Added 2026-10-15, the first run: it has now run on this box, and it serves. 31.7 tokens a second
without MTP and 41.7 with it, about 81 GiB at a 32K context, and it worked in opencode once
opencode was told the model's context is 128K. The numbers, the commands as run and what they don't
tell are on [Speed tests](../reference/speed-tests.md#flash-next-by-hand-with-and-without-mtp).
The notes below, dated the same day, correct what the run showed.)*

*(2026-10-16: Phase 2a's cutover is done, its Task 38, so the box runs Phase 2a's stack. Where
this page says *today's* stack or box, it means Phase 1's, before that day; its *from Phase 2a's
cutover* notes are how it runs now.)*

*(2026-11-16, Dan's decision: new files. Unsloth re-uploaded `UD-IQ3_XXS` on 2026-11-04, its Dynamic
v3.1 quants, and they replace the ones the 2026-10-15 run used. The download is pinned now, at
revision `084c631ac221016019d6e0a863afe92d90edd3b0` (2026-11-07); the old files were `766911a`, by
the download's own metadata. The new files are four shards, `…-00001-of-00004.gguf` first, 77.9 GiB
to the old three's 76.3. Their headers, read by range requests, have the same metadata,
architecture and 1,224 tensors as the old ones; 49 tensors changed quantization type, and three
expert tensors (`ffn_down_exps` in blocks 8, 10 and 13) use `Q2_0`, a type both llama.cpp builds
here have CUDA kernels for, by their libraries: not yet run. The vision projector and the MTP head
are the same files. So the memory figures below are the old files', and each run should leave about
1.5 GiB less available. The commands below name the new files; [Speed
tests](../reference/speed-tests.md#flash-next-by-hand-with-and-without-mtp) keeps them as run.)*

Qwen3.8-Flash-Next is 125B parameters with 6B active per token, plus 51B of n-gram embeddings and
a 4B MTP head. It is a vision model (image-text-to-text) with hybrid thinking. This is **not the
stack**: it lives in `~/scratch`, runs as you, and needs no new packages. The runs also measure
what Phase 4a needs ([What to record](#what-to-record)).

Run everything on the Spark, as you, inside tmux (`tmux new -As scratch`), unless a step says Mac.
*(Added 2026-10-15, the first run: two plain SSH terminals work as well, one for the server and one
for the checks. The server then stops if its SSH session drops, when the Mac sleeps for instance;
nothing breaks, and it just needs starting again.)*

## Run it again {#run-it-again}

*(Added 2026-10-15, Dan's decision: as on [the fast coder's page](qwen3.8-27b-sglang.md#run-it-again),
Flash-Next stays usable by hand while Phases 2a and 4a are built. It needs the files from step 1,
step 5's b11330 build for MTP, both kept in `~/scratch` on 2026-10-15, and the `spark-flash-next`
provider in opencode ([step 4](#connect-from-the-mac)).)*

*(Added 2026-10-15, Dan's decision: `make flash-next` is the short way, **on the Spark**, in the
clone. It runs steps 1 and 2: it stops llama-swap, or from the cutover holds it down, clears the
page cache, waits up to about 2 minutes for 110 GiB available, refusing without it, and starts the
128K run; `make flash-next MTP=1` starts the MTP run at 64K instead. `make flash-next DO=wait` is
step 3, and `make flash-next DO=stop` step 5: it stops the server and waits up to about 2 minutes
for the memory to come back, going no further without it. Then it releases the brake if it's
holding and starts llama-swap, as step 5 does; from the cutover it ends the hold-down first, then
releases the brake. It's temporary: it goes when Phase 4a puts Flash-Next in the registry.)*

**Ask the Spark's build session first:** Phase 2a's box tasks need the box as they left it, as on
the fast coder's page. **Flash-Next takes the box:** every model the stack serves stops until the
restore, and the fast coder can't run at the same time.

**1. Stop the stack and clear the page cache, on the Spark:**

```bash
systemctl stop local-ai-llama-swap
sync && echo 1 | sudo tee /proc/sys/vm/drop_caches > /dev/null
free -g
```

Available should be near 117. From Phase 2a's cutover, hold llama-swap down in place of the first
line, as [Deploy the stack](deploy.md#keeping-llama-swap-stopped) says.

**2. Start it, on the Spark**, in tmux or a terminal you'll keep open. Pick one of the two:

- **For long opencode sessions: 128K, without MTP.** Measured on 2026-10-15: 31.7 tokens a second,
  with 34 GiB available. It answers as `qwen3.8-flash-next`, opencode's 128K entry.

  ```bash
  choom -n 1000 -- /opt/local-ai/bin/llama.cpp/b11146/llama-server \
    -m ~/scratch/models/qwen3.8-flash-next/UD-IQ3_XXS/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf \
    --mmproj ~/scratch/models/qwen3.8-flash-next/mmproj-F16.gguf \
    --alias qwen3.8-flash-next \
    --host 127.0.0.1 --port 8080 \
    --gpu-layers all --ctx-size 131072 --parallel 1 \
    --load-mode none --lazy-mode off --cache-ram 1024 --ctx-checkpoints 8 \
    --no-slots --jinja 2>&1 | tee -i ~/scratch/flash-next-$(date +%F-%H%M).log
  ```

- **For faster writing: MTP at 64K.** About 41.7 tokens a second. At 128K, MTP left 27 GiB
  available, under the brake's 28 GiB warn line, so this run halves the context *(from the next
  deploy the warn line is 21, Dan's decision of 2026-11-09, so 27 is above it; `make flash-next` stops
  at 21 too, the controller's ruling the same day, and this run still halves the context)*. 64K hasn't run
  yet: its first run measures it, and it should leave about 29–30. It answers as
  `qwen3.8-flash-next-mtp`, opencode's 64K entry.

  ```bash
  choom -n 1000 -- ~/scratch/llama.cpp-b11330/build/bin/llama-server \
    -m ~/scratch/models/qwen3.8-flash-next/UD-IQ3_XXS/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf \
    --mmproj ~/scratch/models/qwen3.8-flash-next/mmproj-F16.gguf \
    --alias qwen3.8-flash-next-mtp \
    --host 127.0.0.1 --port 8080 \
    --gpu-layers all --ctx-size 65536 --parallel 1 \
    --load-mode none --lazy-mode off --cache-ram 1024 --ctx-checkpoints 8 \
    --no-slots --jinja \
    --spec-draft-model ~/scratch/models/qwen3.8-flash-next/mtp-Qwen3.8-Flash-Next-Q8_0.gguf \
    --spec-type draft-mtp --spec-draft-n-max 3 2>&1 | tee -i ~/scratch/flash-next-mtp-$(date +%F-%H%M).log
  ```

**3. Check it, on the Spark**, from a second terminal. It loads in about a minute:

```bash
until curl -sf http://127.0.0.1:8080/health > /dev/null; do sleep 5; done; date +%T
free -g
```

If the first terminal shows an error and returns to its prompt, press Ctrl-C here. **Stop it if
available is under 28:** *(21 from the next deploy; the note on the warn line above.)* Ctrl-C in its terminal, or `pkill -INT -f 'alias qwen3.8-flash-next'` from
this one, which stops either run.

**4. Connect from the Mac**, with the one tunnel both by-hand models use, left running, **on the
Mac**:

```bash
ssh -N -L 8990:127.0.0.1:990 -L 8080:127.0.0.1:8080 brightroar
```

In opencode, pick the entry that matches the run with `/model`, under "Spark Flash-Next (by hand)":
`qwen3.8-flash-next` for 128K, `qwen3.8-flash-next-mtp` for MTP at 64K. Leave the effort on
default. Each entry's limit has to match its run's context: a bigger one lets opencode run past the
server's context, and a too-small one most likely made every turn a full re-read at 32K
([step 4](#connect-from-the-mac)). The MTP entry
goes beside the first one, inside `"models"`, and keeps back 16,384 tokens for the answer instead of
32,768, so that a 64K context still leaves opencode about 48,000 for its prompt:

```json
"qwen3.8-flash-next-mtp": {
  "name": "qwen3.8-flash-next-mtp",
  "limit": {
    "context": 65536,
    "output": 16384
  },
  "variants": {
    "low": { "reasoningEffort": "low" },
    "medium": { "reasoningEffort": "medium" },
    "xhigh": { "reasoningEffort": "xhigh" }
  }
}
```

**5. Stop it and restore the stack, on the Spark**, from the second terminal:

```bash
pkill -INT -f 'alias qwen3.8-flash-next'
free -g
/opt/local-ai/app/.venv/bin/spark status
```

Once available is back near 117, release the brake if `spark status` says it's holding:
`/opt/local-ai/app/.venv/bin/spark brake --release`. Then start the stack, **on the Spark**:

```bash
systemctl start local-ai-llama-swap
sleep 5; /opt/local-ai/app/.venv/bin/spark status
```

`spark status` should read `loaded nothing`, with no problem line; asked in the first second, it
says llama-swap is unreachable. From the cutover, end the hold-down here instead, before releasing
the brake, as [Deploy the stack](deploy.md#keeping-llama-swap-stopped) says. **On the Mac:** Ctrl-C
where the tunnel runs.

## Why by hand, for now

Beside the always-loaded models it doesn't fit. Rule 9's room for an on-demand model is
min(117 − 43 − 24, 102 − 43) = 50 GiB, and this model needs about 80. On an empty box the room is
min(117 − 24, 102) = 93 GiB, but today's launch check allows only 78 there (`MemAvailable` capped
at the ceiling, less the reserve), so llama-swap would refuse it even alone. So it runs by hand,
with llama-swap stopped. Phase 4a (after Phase 2a) makes it a registry model that loads after
`spark make-room` clears the others, which only Dan can run; this page retires then.

*(2026-11-09, Dan's decision, from the next deploy: Qwen3.6, 33 GiB, replaces Gemma, 32, among the
always-loaded models, and the reserve comes down to 17 by the same day's decision, so that room is
min(117 − 44 − 17, 102 − 44) = 56 GiB; the model still doesn't fit beside them. On an empty box the
room becomes min(117 − 17, 102) = 100, not 93.)* *(2026-12-07, Phase 2a's Task 41: the ceiling is
measured, at least 98.25 GiB, a lower bound, and the registry records that. Beside the always-loaded
models the room becomes min(56, 98.25 − 44) = 54.25 GiB, and on an empty box min(100, 98.25) =
98.25.)*

## What fits

File sizes from the model's repository, 2026-10-14. The budget is 93 GiB with the stack stopped,
and the file is only part of it ([The budget](#the-budget)).

| Quant | File | On this box? |
|---|---:|---|
| UD-IQ1_S, UD-IQ1_M | 67.6 / 69.4 GiB | fits; lower quality |
| UD-Q2_K_XL | 73.5 GiB | fits; the fallback |
| **UD-IQ3_XXS** | **76.3 GiB** | **fits: the choice** |
| UD-Q3_K_XL | 83.8 GiB | leaves memory under the brake's warn line |
| UD-IQ4_XS, UD-Q4_K_XL | 87.3 / 103.7 GiB | no |
| Q8_0, BF16 | 175 / 330 GiB | never |

*(2026-11-16: `UD-IQ3_XXS` is 77.9 GiB since Unsloth's re-upload of 2026-11-04; the other rows are
still the 2026-10-14 sizes.)*

Unsloth's own measurements put `UD-IQ3_XXS` clearly ahead of `UD-Q2_K_XL` for 2.9 GiB more: mean
KL divergence 0.165 against 0.225, and the same top token 85.4% of the time against 82.7%.

## The budget

With llama-swap stopped, about 117 GiB is free, and the reserve keeps 24 of it: 93 GiB for the
model. *(From the next deploy, Dan's decision of 2026-11-09: the reserve keeps 17, so 100.)* What it takes, by arithmetic until the first run measures it:

| Part | GiB |
|---|---:|
| Weights, `UD-IQ3_XXS` | 76.3 |
| Vision projector | 0.8 |
| KV cache at 32K tokens (about 27 KiB a token) | 0.8 |
| Prompt cache (`--cache-ram 1024`) | 1.0 |
| Compute buffers and context checkpoints | a few; measured on the first run |
| **Total** | **about 80–83** |

So `free -g` should show about 34–37 GiB available once it's loaded. **Stop the server if
available falls under 28 GiB**, the brake's warn line *(21 from the next deploy, Dan's decision of
2026-11-09; ~~`make flash-next` keeps 28 for now~~ `make flash-next` stops at 21 then too, the
controller's ruling the same day)*. Each further 32K of context costs about
0.8 GiB more, so there's room to raise `--ctx-size` once the first run shows the real numbers.

*(Added 2026-10-15, the first run, measured as how far available memory fell from 117 GiB: at 32K,
37 GiB available once loaded, about 80 GiB taken, and 36 after long answers, about 81. At 131,072
tokens, 34 once loaded, about 83: the bigger context cost about 3 GiB, not 2.4. With MTP at
131,072, 28 once loaded and 27 after the runs, about 90.)*

*(2026-11-16: those are the old files'. The new ones' weights are 77.9 GiB, about 1.5 more, so
expect about 1.5 GiB less available in each case, by arithmetic until a run measures it: still above
the warn line of 21.)*

## 1. Check the disk, then download

The stack keeps running while this downloads. **On the Spark:**

```bash
df -h /
```

It needs about 90 GB free. Then, **on the Spark:**

```bash
mkdir -p ~/scratch/models/qwen3.8-flash-next
uvx --from huggingface_hub hf download unsloth/Qwen3.8-Flash-Next-GGUF \
  --revision 084c631ac221016019d6e0a863afe92d90edd3b0 \
  --local-dir ~/scratch/models/qwen3.8-flash-next \
  --include "UD-IQ3_XXS/*" \
  --include "mmproj-F16.gguf" \
  --include "mtp-Qwen3.8-Flash-Next-Q8_0.gguf"
```

That is the model in three shards under `UD-IQ3_XXS/`, its vision projector, and the MTP head for
[step 5](#mtp-optional): 5 files, 87.0 GB (checked with `--dry-run`, `hf` 2.2.0, 2026-10-14). The
repository isn't gated, so no token is needed. *(2026-11-16: at the pinned revision, four shards and
6 files, 88.7 GB, by the repository's sizes. Over an earlier download the vision projector and the
MTP head are the same files, which `hf` skips when their checksums match, so only the new shards
should come down, 83.6 GB, beside the old three. Keep the old ones until the new ones have run; then,
**on the Spark**, this removes them, 82 GB:)*

```bash
rm ~/scratch/models/qwen3.8-flash-next/UD-IQ3_XXS/Qwen3.8-Flash-Next-UD-IQ3_XXS-0000?-of-00003.gguf
```

## 2. Stop the stack

**On the Spark:**

```bash
systemctl stop local-ai-llama-swap
free -g
```

This stops every model: Open WebUI, [the harnesses](../architecture.qmd#harnesses) and
`agent`'s Pi get no answers until
[the restore](#restore-the-stack). Available should be back near 117.

*(Added 2026-10-15, Phase 2a's Task 35: from Phase 2a's cutover, stopping llama-swap by hand isn't
enough, since any start of the front starts it again, through the front's `Wants=`: a crash's
restart, or a connection to 9100. Hold it down instead, and end the hold-down at the restore, as
[Deploy the stack](deploy.md#keeping-llama-swap-stopped) says; never stop the front's socket. Until
the cutover, this step is unchanged.)*

The download left the files in the page cache, and on GB10 reclaiming a full page cache during a
load has stalled other Sparks for minutes (the plan's open risk *Page cache and the launch check*).
Clear it before the load, and note `buff/cache` before and after. **On the Spark:**

```bash
free -g
sync && echo 1 | sudo tee /proc/sys/vm/drop_caches > /dev/null
free -g
```

While llama-swap is stopped, **the brake keeps running but can't unload this server**: it unloads
only through llama-swap. If available falls under 20 GiB *(14 from the next deploy, Dan's decision
of 2026-11-09)* it writes its hold, which blocks the
stack's loads after the restore until you release it. earlyoom is the last net, at 12 GiB, and
kills `llama-server` first.

## 3. Serve it

**On the Spark**, with the stack's pinned build, which already knows this architecture
(`qwen4exp`, read in its source; not yet run):

```bash
choom -n 1000 -- /opt/local-ai/bin/llama.cpp/b11146/llama-server \
  -m ~/scratch/models/qwen3.8-flash-next/UD-IQ3_XXS/Qwen3.8-Flash-Next-UD-IQ3_XXS-00001-of-00004.gguf \
  --mmproj ~/scratch/models/qwen3.8-flash-next/mmproj-F16.gguf \
  --alias qwen3.8-flash-next \
  --host 127.0.0.1 --port 8080 \
  --gpu-layers all --ctx-size 32768 --parallel 1 \
  --load-mode none --lazy-mode off --cache-ram 1024 --ctx-checkpoints 8 \
  --no-slots --jinja 2>&1 | tee ~/scratch/flash-next-$(date +%F-%H%M).log
```

- `-m` names the first shard; the server finds the other two beside it.
- `choom -n 1000` makes it the kernel's first choice if memory runs out, as `spark launch` does for
  the stack's on-demand models. If `choom` is missing, drop it: earlyoom picks `llama-server` first
  anyway. *(Corrected 2026-10-14, Phase 2a's Task 28: true only until Task 36's bootstrap takes
  `--prefer` out of earlyoom's arguments. After that, a `llama-server` started without `choom` runs
  at 0, and earlyoom takes the stack's engines, and any job of `agent`'s, before it. Keep `choom`:
  it's util-linux's, on every Ubuntu box.)*
- `--load-mode none` reads the weights into memory instead of mapping the files, as the registry
  does for every model: loads are faster here, and `free -g` then shows what the model really
  holds. `--lazy-mode off` keeps the 51B n-gram table in memory too. Its default reads that table
  from disk on demand, which saves memory but hides it in the page cache; upstream's DGX Spark run
  used it (`-lzm on`), so it's worth a second run once this one is measured.
- `--parallel 1`, `--cache-ram 1024` and `--ctx-checkpoints 8` cap what the server can grow into
  after the load; its defaults would let the prompt cache alone take 8 GiB.
- `--no-slots` keeps its `/slots` page off, as the stack does: it shows each request's prompt size
  to anyone on the box. `--host 127.0.0.1` keeps it to the Spark; the Mac gets in through the SSH
  tunnel.
- The log goes to `~/scratch`; it records the memory each part took ([What to record](#what-to-record)).

*(Added 2026-10-15, the first run: b11146 loads this model and serves it, in about a minute from a
dropped page cache. The run changed three things in the command above, and the log didn't record
the memory each part took: at its default log level, b11146 printed no buffer sizes ([What to
record](#what-to-record)).)*

- **For opencode, start at `--ctx-size 131072`.** opencode's own prompt is about 20,000 tokens, and
  at 32K each turn read the whole prompt again, 37–41 s, most likely because opencode ran out of
  room and trimmed its history every turn ([step 4](#connect-from-the-mac)). The bigger context costs about 3 GiB more,
  leaving about 34 available.
- **End the line with `tee -i` instead of `tee`,** so the log keeps writing while the server stops.
- **Stop it gently from another terminal,** **on the Spark**: `pkill -INT -f 'alias
  qwen3.8-flash-next'`. It matches only this server, by its alias.

Leave it running in its tmux window (detach with Ctrl-b d). **On the Spark**, from a second window:

```bash
curl -s http://127.0.0.1:8080/v1/models | jq -r '.data[].id'
watch -n 2 free -g
```

The first prints `qwen3.8-flash-next`. Keep the second open while you use the model, and stop the
server (Ctrl-C in its window) if available goes under 28 *(21 from the next deploy)*.

*(Added 2026-10-15, the first run: to know when the load is done, the run waited on the server's
health check instead, **on the Spark**, in the second window, then read memory once:
`until curl -sf http://127.0.0.1:8080/health > /dev/null; do sleep 5; done; date +%T`, then
`free -g`.)*

## 4. Connect from the Mac

**On the Mac**, open a tunnel and leave it running:

```bash
ssh -N -L 8080:127.0.0.1:8080 brightroar
```

Then chat in a browser at <http://localhost:8080> (llama-server's own page), or add an
OpenAI-compatible provider to any client, opencode and pi included: base URL
`http://localhost:8080/v1`, model `qwen3.8-flash-next`, any non-empty API key (this server checks
none).

*(Added 2026-10-15, the first run: the tunnel may print `setsockopt TCP_NODELAY: Invalid argument`,
a harmless warning from macOS's ssh, as on [the fast coder's page](qwen3.8-27b-sglang.md). For
opencode, a client's context limit decides whether the server can reuse its work between turns.
Told 32,768 tokens with 16,384 kept for the answer, opencode had about 16,000 left for a prompt that
was already 20,000. Each turn's prompt then matched only about 90% of the one before, and the
server, which reuses only a matching start, read the whole prompt again each time: 37–41 s before
writing a word. Most likely opencode was trimming its history to fit. Told 131,072, with the server
started at that context too (both changed at once, so the run doesn't separate them), later turns
read only what was new, 30 to 1,347 tokens, in under 3 s.)*

**opencode**, as it ran on 2026-10-15: a provider in `~/.config/opencode/opencode.json`, beside the
`spark` one, inside `"provider"`. It needs the tunnel above, and fails while the tunnel is closed:

```json
"spark-flash-next": {
  "npm": "@ai-sdk/openai-compatible",
  "name": "Spark Flash-Next (by hand)",
  "options": {
    "apiKey": "not-needed",
    "baseURL": "http://localhost:8080/v1"
  },
  "models": {
    "qwen3.8-flash-next": {
      "name": "qwen3.8-flash-next",
      "limit": {
        "context": 131072,
        "output": 32768
      },
      "variants": {
        "low": { "reasoningEffort": "low" },
        "medium": { "reasoningEffort": "medium" },
        "xhigh": { "reasoningEffort": "xhigh" }
      }
    }
  }
}
```

- **The limit matches the server's `--ctx-size`.** Start the server at 131,072 for opencode
  ([step 3](#serve-it)); at 32K, set `"context": 32768` and expect the re-reading above.
- **The efforts.** The chat template takes `low`, `medium` and `xhigh`, as the 27B coder's does; its
  refusal names only those, so opencode's own `high` would fail (not tried with this model). The
  `variants` replace opencode's list with those three, and
  *default* sends no effort, so the template uses `xhigh`. To check the template, **on the Mac**,
  with the tunnel open:

  ```bash
  curl -s http://localhost:8080/props | jq -r '.chat_template' | grep -oE 'Supported types are[^.]*' | head -1
  ```

  It printed `Supported types are xhigh (default), medium, and low`.
- **`make clients` keeps it:** it rewrites only the `spark` provider and leaves the others.
- **After adding or changing it,** quit opencode and run `opencode service restart` **on the Mac**
  before starting `opencode` again. Its one background service keeps the environment it started
  with, and maybe its settings too; the run restarted it to be sure. The restart also closes any
  other opencode windows.

**Sampling.** It's a hybrid thinking model, with thinking on by default. Unsloth's settings:

| | Thinking | Instruct |
|---|---:|---:|
| temperature | 1.0 | 0.7 |
| top_p | 0.95 | 0.8 |
| top_k | 20 | 20 |
| presence_penalty | 0.0 | 1.5 |

To start the server with thinking off, add `--chat-template-kwargs '{"enable_thinking":false}'`.

**Speed.** llama.cpp's own benchmark on a DGX Spark, with the 4-bit `UD-IQ4_XS` file and one
request at a time, measured about 28 tokens a second, and about 44 with MTP (PR #29761, reported,
not measured here). The log prints each request's speed (`eval time … tokens per second`).
*(Added 2026-10-15, the first run, with this page's 3-bit `UD-IQ3_XXS` file: 31.7 tokens a second
without MTP and 41.7 with it, on one prompt; about 28 in opencode at 20,000 tokens of context,
without MTP. Reading a prompt ran at about 450–540 tokens a second.)*

## 5. MTP, optional {#mtp-optional}

MTP (multi-token prediction) drafts a few tokens at a time for the model to check. The pinned b11146
has no MTP for this model; mainline gained it in PR #29761, merged 2026-10-01, and the first
release with it is **b11330** (2026-10-02). It's built in `~/scratch`, not installed. **On the
Spark:**

```bash
mkdir -p ~/scratch && cd ~/scratch
git clone --depth 1 --branch b11330 https://github.com/ggml-org/llama.cpp llama.cpp-b11330
cd llama.cpp-b11330
cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=121a-real -DLLAMA_OPENSSL=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release -j "$(nproc)" --target llama-server
```

Then run step 3 again with `~/scratch/llama.cpp-b11330/build/bin/llama-server` in place of the
pinned one, and these three lines added before the `2>&1`:

```
  --spec-draft-model ~/scratch/models/qwen3.8-flash-next/mtp-Qwen3.8-Flash-Next-Q8_0.gguf \
  --spec-type draft-mtp --spec-draft-n-max 3 \
```

- The head is the self-contained 3.9 GiB one, downloaded in step 1. Mainline can't use the smaller
  "shared" heads, which borrow the model's own embeddings.
- `--spec-draft-n-max 3` is what PR #29761 measured with, and what the stack's coder uses.
- The head adds about 4 GiB, so available should settle near 30–33. If it goes under 28 *(21 from
  the next deploy)*, use
  `UD-Q2_K_XL` for MTP runs, or a shorter context.

*(Corrected 2026-10-15, the first run: "these three lines" are the two shown, and the `2>&1 | tee …`
follows the second; [Speed tests](../reference/speed-tests.md#flash-next-by-hand-with-and-without-mtp)
has the whole command as run. The build finished by 16:40, and its `llama-server` ran this model with
MTP. At a 131,072-token context the head took about 6 GiB, not 4: available was 34 without it, 28
once loaded with it and 27 after the speed runs, under the 28 line. So stop it after measuring, and
for longer use try a 65,536-token context (not tried yet) or `UD-Q2_K_XL`. Measured: 41.7 tokens a
second against 31.7 without, with 55% of the drafted tokens kept, 2.65 a step on average.)*

## What to record

Keep each run's log. Phase 4a's settings come from these numbers, measured here:

- `buff/cache` before and after the drop, and how long the load took.
- `free -g` available once loaded, and again after a long answer.
- From the log: the model, KV, compute and checkpoint buffer sizes.
- Tokens a second, with and without MTP.
- Whether the brake held: the restore's status check says.

*(Added 2026-10-15, the first run: b11146 printed none of the buffer sizes at its default log level
(verbosity 3), and no memory breakdown when stopped, even with `tee -i` keeping the log open; so
`free -g` gave only the totals. A higher log level (`-lv`, above 3) may print them; not tried. For each
request the log does print `prompt eval time` and `eval time`, and with MTP `draft acceptance`;
`grep` for those.)*

## Restore the stack

**On the Spark**, stop the server (Ctrl-C in its tmux window, or `pkill -u "$USER" -x llama-server`),
then check the memory came back and the brake isn't holding:

```bash
free -g
/opt/local-ai/app/.venv/bin/spark status
```

Available should be back near 117. If the brake line says it's holding, release it once memory is
back, **on the Spark**: `/opt/local-ai/app/.venv/bin/spark brake --release`. (The deployed app,
not the clone: the clone is on `phase-2a`, whose `make status` misreads today's box. *Since the
cutover, 2026-10-16, it reads the box rightly too.*) Then, **on the Spark:**

```bash
systemctl start local-ai-llama-swap
```

Nothing loads yet: today's stack loads each model on its first request, so `free -g` stays near
117 until something asks. *(Since the cutover, 2026-10-16, the gate loads the always-loaded models
by itself once llama-swap is back, so available falls, to 83 GiB with the three loaded at the
cutover's check; the coder still waits for its first request. It does so at most once an hour
for each: if llama-swap started anew within the last hour, after which the gate already reloaded
them, they wait for `spark load`, as `make logs s=gate` says. While the brake's hold stands, they
wait for its release.)*

*(Added 2026-10-15, the first run: check `spark status` before starting llama-swap even when the
server never came near the brake. That day the brake had been holding since 04:40:58, hours before
the run, from the build session's own test runs (phase-2a's plan, Task 47, records it), and had
refused the coder at 08:56:32; the status check found it, and `spark brake --release` cleared it. Asked in
the first second after `systemctl start local-ai-llama-swap`, `spark status` says llama-swap is
unreachable; a few seconds later it answers, with nothing loaded.)*

*(Added 2026-10-15, Phase 2a's Task 35's review: from Phase 2a's cutover, end the hold-down here
instead, as [Deploy the stack](deploy.md#keeping-llama-swap-stopped) says, and do it before you
release the brake. While the drop-in stands, `systemctl start local-ai-llama-swap` exits 0 and
starts nothing; the hold-down's undo starts llama-swap itself. Until the cutover, this step is
unchanged.)*

## Clean up

Keep the files if Phase 4a is close and the disk has room; otherwise:

*(Added 2026-10-15, the first run: Dan kept the model's files and the b11330 build, and opencode's
`spark-flash-next` provider, for the next run.)*

**1. On the Spark, delete the model and the build:**

```bash
du -sh ~/scratch/models/qwen3.8-flash-next ~/scratch/llama.cpp-b11330 2>/dev/null
rm -rf ~/scratch/models/qwen3.8-flash-next ~/scratch/llama.cpp-b11330
```

The pinned `/opt/local-ai/bin/llama.cpp/b11146/` belongs to the stack: never delete it.

**2. On the Spark, delete what the download cached.** Both are download caches, so deleting them
is safe:

```bash
rm -rf ~/.cache/huggingface/xet
uv cache clean huggingface-hub
```

**3. Close the tunnel (Mac):** Ctrl-C where `ssh -N -L 8080…` runs, and remove the
`http://localhost:8080/v1` provider from any app you added it to.

**4. On the Spark, check the disk:** `df -h /`.
