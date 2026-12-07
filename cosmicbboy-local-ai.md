# Notes: `cosmicbboy/local-ai` (Niels Bantilan)

Reference notes on **[github.com/cosmicbboy/local-ai](https://github.com/cosmicbboy/local-ai)**,
read at commit `d32fab0` on 2026-09-23.

**Framing:** that repo documents a **2× DGX Spark** cluster. Every `vllm serve` in it is
`--tensor-parallel-size 2 --nnodes 2`; there is no single-node config to copy. What transfers to a
single Spark is the **GB10 hardware knowledge and operational hygiene** — which is most of the
value. Section H lists what's deliberately excluded.

Confidence labels:

- **[verified]** — measured by Niels on real GB10 hardware, quoted from the repo.
- **[adapted]** — translated to one node here. Reasonable, but untested by anyone.

In §I, which isn't from Niels's repo, **[verified]** means measured on `brightroar`.

---

## A. Four hardware facts to internalize first

**[verified]**

1. **`nvidia-smi` reports `[N/A]` for memory.** GB10's GPU allocates from the same LPDDR5X pool as
   the CPU, so `nvidia-smi` cannot see it.

   ```bash
   free -g                       # the only real memory view on this box
   ```

   Stated three separate times across his runbooks — a fair signal of what it cost to learn.

2. **~121 GiB unified memory, total, for everything.** Weights, KV cache, OS, and any other
   process draw from one pool. There is no separate VRAM to fall back on.

3. **Compute capability 12.1 → `sm_121`.** Anything compiled from source needs this, or it
   silently builds for the wrong target:

   ```bash
   -DCMAKE_CUDA_ARCHITECTURES=121        # cmake
   TORCH_CUDA_ARCH_LIST=12.1a            # torch
   FLASHINFER_CUDA_ARCH_LIST=12.1a       # flashinfer
   CUTE_DSL_ARCH=sm_121a                 # cutlass DSL
   ```

4. **Base platform** on his boxes: Ubuntu 24.04 LTS, driver 580.x, CUDA 13.0, kernel
   `6.17.0-1014-nvidia`.

---

## B. First hour

```bash
# inventory
uname -r
nvidia-smi --query-gpu=name,driver_version --format=csv,noheader
free -g
df -h ~
nvidia-smi -L                              # expect: GPU 0: NVIDIA GB10 (UUID: ...)

# docker without sudo
sudo usermod -aG docker $USER
sudo systemctl restart docker
# log out / back in, then:
docker run --rm --gpus all nvcr.io/nvidia/vllm:25.11-py3 nvidia-smi -L
```

**[verified] Kill the memory competition first.** His known-issue #2, and it bites a single box
*harder* than a pair — on one Spark there is nowhere else for the memory to come from:

```bash
systemctl --user list-unit-files | grep -iE 'lmstudio|ollama'
systemctl --user disable --now lmstudio     # if present
systemctl --user disable --now ollama       # if present
```

He found `lmstudio.service` enabled at boot loading two models into unified memory before his
server started. Its `ExecStart` was even failing (203/EXEC) — but the model-loading
`ExecStartPre`s still ran.

**Headless access.** He drives the box from a Mac over Tailscale; `ufw` is active on his node:

```bash
sudo tailscale up
sudo ufw allow in on tailscale0 to any port 8888 proto tcp   # tailnet-only, not 0.0.0.0
```

**For a service that survives reboot with no login:**

```bash
loginctl enable-linger $USER
```

---

## C. What actually fits in 121 GiB

**[verified]** His model inventory, annotated for one Spark. Keep **≥6 GiB `MemAvailable`** free,
so budget ~105–110 GiB for weights + KV cache combined.

| Model | Size | One Spark? |
|---|---|---|
| `deepseek-ai/DeepSeek-V4-Flash-0731` (FP8) | 155 GB | **No** — this is why he bought the pair |
| `unsloth/Qwen3.8-Flash-Next-GGUF` | 111.3 GB | **No** — he confirms it cannot fit one |
| `Qwen/Qwen3-Next-80B-A3B-Thinking-FP8` | 76 GB | Yes, tight — little KV headroom |
| `Qwen/Qwen3.6-35B-A3B` | 66 GB | Yes |
| `unsloth/gpt-oss-120b` | 60 GB | Yes |
| `unsloth/Qwen3-Next-80B-A3B-Instruct-bnb-4bit` | 39 GB | Yes, comfortable |
| `unsloth/Qwen3.6-35B-A3B-MTP-GGUF` | 22 GB | Yes |
| `unsloth/Qwen3.8-27B-NVFP4` | 21 GB | Yes — his smoke-test model |
| `stabilityai/stable-diffusion-xl-base-1.0` | 6 GB | Yes |

**[verified] KV cache arithmetic:** each `0.01` of `--gpu-memory-utilization` ≈ **1.2 GiB** ≈
**165K KV tokens**. He runs `0.80`, notes `0.78` as a practical floor; `0.85` hit an
`ibv_reg_mr` ENOMEM on his older image.

**[verified] Reassuring data point:** two-node TP=2 was *slower* than single-node on a 22 GB
model, and he calls that "the correct and expected result — cross-node TP is for models that
don't fit on one Spark, not for speed." For anything in the table that fits, **one Spark is the
right answer**, not a compromise.

### Throughput calibration **[verified]**

Set expectations from his measurements — this is a memory-bandwidth-bound box, not an H100:

| Setup | Model | Decode |
|---|---|---|
| llama.cpp, single-node-ish | Qwen3.6-35B-A3B Q4 (21 GB) | **48 tok/s** |
| llama.cpp RPC across 2 Sparks | Qwen3.8-Flash-Next Q4 (111 GB) | **23.6 tok/s** |
| vLLM TP=2 + spec decoding | DeepSeek-V4-Flash (155 GB) | **~75 tok/s** code, 35 tok/s prose |

Note the 75 tok/s figure needs **both** Sparks *and* DSpark speculative decoding (k=5, mean accept
length ~4.7). Tens of tok/s is the realistic band for one Spark on a large MoE.

---

## D. Serving it

### Option 1 — vLLM in the NGC container **[adapted]**

His image is `nvcr.io/nvidia/vllm:25.11-py3`. Two-node flags stripped:

```bash
docker run -d --name vllm \
  --gpus all --network host --ipc host --shm-size 16g \
  --ulimit memlock=-1 --ulimit stack=67108864 \
  -v ~/.cache/huggingface:/root/.cache/huggingface \
  -e PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
  -e TORCH_CUDA_ARCH_LIST=12.1a \
  nvcr.io/nvidia/vllm:25.11-py3 \
  vllm serve unsloth/Qwen3.8-27B-NVFP4 \
    --served-model-name qwen-27b \
    --tensor-parallel-size 1 \
    --gpu-memory-utilization 0.80 \
    --max-model-len 8192 \
    --enable-prefix-caching --enable-chunked-prefill \
    --host 0.0.0.0 --port 8888

docker logs -f vllm
```

Dropped vs. his: `--distributed-executor-backend ray`, `--nnodes`, `--node-rank`, `--master-addr`,
all `NCCL_*` env, `--device /dev/infiniband`. Start with the 21 GB model to prove plumbing before
reaching for a 76 GB one.

**[verified] First startup takes minutes** — CUDA graph compile for `sm_121`. Not a hang.

### Option 2 — llama.cpp from source **[verified build, adapted serve]**

```bash
cd ~ && git clone --depth 1 https://github.com/ggml-org/llama.cpp
cd llama.cpp
export PATH=/usr/local/cuda/bin:$PATH
cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=121 \
      -DLLAMA_CURL=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release -j "$(nproc)" --target llama-server llama-cli
```

**[verified] Budget 15–25 min** — CC template instantiations dominate. (Skip `-DGGML_RPC=ON` and
the `ggml-rpc-server` target; those are for splitting across two boxes.)

### Option 3 — LM Studio

**[verified]** LM Studio's bundled llama.cpp is only a dead end for **multi-node** — no
`rpc-server`, and its `llama-server` is a 19 KB loader stub. For a single Spark it's fine, and he
keeps using it as a client of OpenAI-compatible endpoints. Per §B, don't leave it holding memory
while something else is serving.

---

## E. Two tricks worth stealing verbatim

### E.1 The `drop_caches` sidecar **[verified]**

His best operational find, and it applies fully to one node. Loading a large checkpoint wedges:
progress freezes at e.g. `Loading safetensors checkpoint shards: 10/48` for ~20 minutes, no
errors, `py-spy` showing 100% CPU in `cuMemcpyHtoDAsync_v2`. His note: *"GB10 driver does not
reclaim page cache fast enough; MemFree pinned at 8 GB."*

Run during model load **[adapted to one host]**:

```bash
docker run -d --rm --privileged --name dropcaches \
  --entrypoint sh nvcr.io/nvidia/vllm:25.11-py3 \
  -c 'while true; do sync; echo 3 > /proc/sys/vm/drop_caches; sleep 5; done'

# ... start your server, wait for it to come up ...

docker rm -f dropcaches
```

He wraps this with `trap ... EXIT` so the sidecar always gets cleaned up. Worth copying.

### E.2 Hardlinked HF cache **[verified]**

If a checkpoint lives in `~/models/` but a tool insists on the HF hub cache layout, hardlink
rather than copy — zero extra disk on a 155 GB checkpoint:

```bash
REV=<commit-sha>
SRC=$HOME/models/<your-model-dir>
REPO=$HOME/.cache/huggingface/hub/models--<org>--<name>
SNAP=$REPO/snapshots/$REV
mkdir -p "$SNAP" "$REPO/refs"
echo -n "$REV" > "$REPO/refs/main"
for f in "$SRC"/*; do b=$(basename "$f"); [ -e "$SNAP/$b" ] || ln "$f" "$SNAP/$b"; done
```

**Caveat he flags:** the two paths now share inodes. Editing a file in place changes both, and
deleting the source is not safe in the way you'd expect.

---

## F. Making it always-on

**[verified]** The design lesson, which is harness-agnostic:

- `systemd --user` unit, `Type=oneshot` + `RemainAfterExit=yes`, container restart policy `no`
  (systemd owns lifecycle, not dockerd).
- `loginctl enable-linger` so it starts at boot with no login.
- **`active (exited)` does not mean healthy.** It only means startup succeeded. His service died
  mid-run on 2026-09-19 and the unit still read `active` while the API was gone for hours.
- **HTTP 200 does not mean healthy either.** A wedged server still answers `GET /v1/models`. His
  watchdog runs two probes: liveness every 60 s, plus a real **generation probe**
  (`POST /v1/completions`, `max_tokens=8`, hard deadline) every 10 min.
- Give-up policy: 3 consecutive failures → cold restart; 3 restarts in 3 h → stop restarting and
  only report. Resets after 1 h healthy. Prevents restart-looping a broken box for days.

`dgx-spark/deepseek-v4-vllm/scripts/deepseek-v4-flash-watchdog.sh` (219 lines) is worth reading
even if not run as-is.

---

## G. Gotchas cheat sheet

| Gotcha | Detail |
|---|---|
| **`pkill -f <name>` over ssh kills your own session** | `-f` matches the ssh wrapper's own command line. Use a script file on the remote host, or `pkill -x <name>` (bare name). He calls this "responsible for the most confusing failures in all three runbooks." |
| **llama.cpp readiness wording** | Grep for `model loaded\|listening on http://` — the string `server is listening` never appears and will hang a wait-loop forever. |
| **Reasoning models eat your `max_tokens`** | Qwen3.x / DeepSeek-V4 consume the budget in `reasoning_content`, leaving `content` empty. Pass `"chat_template_kwargs":{"enable_thinking":false}` or raise `max_tokens`. |
| **`docker compose restart` ignores env changes** | Always stop, then start. |
| **Persist JIT caches** | Mount `~/.cache/huggingface` into the container. FlashInfer autotune is ~2 min on first boot, cached after. |
| **No API key by default** | vLLM binds `0.0.0.0` with no auth — anyone on your LAN/tailnet can use it. Set `VLLM_API_KEY`. His own known-risk #4; don't inherit it. |
| **Benchmark script** | `scripts/bench-dspark.py` is 29 lines, streaming, reports TTFT and decode tok/s separately. Takes `--model`, so it works against any OpenAI-compatible endpoint. Worth grabbing. |

---

## H. Deliberately excluded — revisit only with a second Spark

None of this can affect a single node:

- The **ConnectX-7 power-throttle bug** (hot-plugging QSFP → silent 13 Gb/s cap; fix is rebooting
  with the cable already in). His best find, but it's a NIC-fabric issue.
- **RoCE / NCCL setup** — GID index 3, `NCCL_IB_HCA`, `ib_write_bw`, MTU 9000, and the "200 Gb is
  aggregate across both ports, ~100 Gb/s per port is healthy" finding.
- **The `ibv_reg_mr_iova2` ~200 memory-region ceiling** and the `NCCL_MAX_NCHANNELS=8` workaround.
  An RDMA registration limit, reachable only when NCCL opens cross-node communicators.
- **Ray head/worker, NFS-exported HF cache, llama.cpp RPC, SGLang multi-node** — pair-only.
- **The `deepseek-v4-vllm/` service itself** — 155 GB checkpoint, needs both boxes.

If a second Spark ever arrives, `dgx-spark/dual-dgx/README.md` §0.3 is the first thing to read,
*before plugging anything in*.

---

## I. Measured on `brightroar` — the Phase 1 drills

Not from Niels's repo: numbers measured on this box, one GB10, on 2026-09-28 (Phase 1, Task 16),
with llama-swap v257 and llama.cpp b11146. **[verified]** here means measured on `brightroar`.
What each number sets in the brake is in `spark/src/spark/brake.py`'s comments. Phase 1's close
(Task 17) decides whether the settings change. *(Decided 2026-09-28, at Phase 1's close, from its
council: see* What Phase 1's close decided *below.)*

- **An idle engine stops fast.** The brake unloaded the idle coder, `qwen3.6-35b-a3b`, and its
  process was gone 0.6 s after the tick began. The brake waits up to 15 s (`GRACE_S`). A busy
  engine's stop was not measured. **[verified]**
- **How `MemAvailable` moves while the brake holds.** Polled every 250 ms for 60 s, with 93 GiB
  available: for the first 15 s, with nothing generating, it moved within ±0.02 GiB. Then a Gemma
  session generated, and it fell 4.1 GiB over 45 s in steps up to 0.58 GiB: 1 poll in 239 moved
  more than 0.5 GiB (`FLOOR_TOLERANCE_GIB` then; 1.0 GiB since 2026-09-28, below). **[verified]**
  By arithmetic, one of Gemma's context checkpoints, its sliding-window cache, is about 0.59 GiB
  (25 layers × 8 KV heads × 256 × K and V × 2 bytes, over 3,072 cells), so that step was probably
  an allocation, not noise. **Not verified.**
- **v257 stops an engine that is still starting.** Asked to unload it, llama-swap answered `200`
  in 0.01 s and left no process. The request that had started the load got a `500`. **[verified]**
- **What the OOM killers would pick.** With a throwaway process holding memory down to about
  45 GiB available, the engines' `oom_score` were Gemma 1370, the embedding model 1336 and whisper
  1334, against the hog's 860, so the kernel and earlyoom would pick an engine first. Swap barely
  moved: at most 312 KiB used, 312 KiB swapped out, none in. **[verified]**
- **What Phase 1's close decided from these** (2026-09-28, from its council; a decision, not a
  measurement). `GRACE_S` stays 15 s: the measured stop never reaches it, since an engine leaving
  `/running` ends the wait, and it costs nothing while memory is flat. `FLOOR_TOLERANCE_GIB` goes
  from 0.5 to 1.0 GiB. At 0.5, one Gemma checkpoint allocated during a slow stop would end the wait,
  and the brake would unload a second model, a resident. 1.0 GiB clears one checkpoint, and is
  still only 1/8 of the 8 GiB between the brake line (20 GiB) and earlyoom's (12 GiB). Not yet
  measured: a busy engine's stop, and how long after an engine leaves `/running` its memory shows
  in `MemAvailable`. The brake stops counting that memory as on its way the moment the engine
  leaves, so if it lags, the brake unloads a second model. Phase 2's drill measures both.
  *(The second measured 2026-12-07, §J: it doesn't lag.)*

---

## J. Measured on `brightroar` — Phase 2a

Not from Niels's repo, and no claim of his is promoted by these: numbers measured on this box, on
2026-12-07 (Phase 2a's Task 41), through llama.cpp b11146's CUDA runtime, 13.4, on the 13.0 driver.
**[verified]** here means measured on `brightroar`.

- **The CUDA-allocatable ceiling is at least 98.25 GiB.** `stack/measure/cuda_ceiling.py`, run on
  a cleared box, asked CUDA for 0.25 GiB every 2.5 s, `cudaMemset` over every step, each confirmed
  in `MemAvailable`. CUDA gave every step until `MemAvailable` was within a step of the stack's
  17 GiB reserve: 393 steps, 98.25 GiB, while `MemAvailable` fell 98.81, from 115.97. The method
  never allocates until failure, so this is a lower bound, and what lies above it is unmeasured. It
  was reported near 102 GiB. A first run earlier that day, stopped at the script's old floor, 24 GiB,
  reached 90.50 GiB there. **[verified]**
- **CUDA's allocations take memory back from the page cache.** `cudaMemGetInfo`'s free counts
  `MemFree` only. In the second run the page cache and the rest of what `MemAvailable` counts beyond
  `MemFree` came to about 49.5 GiB at the start. From about the 250th step, `cudaMemGetInfo`'s
  free stayed under about 4 GiB, and near 2 from the 320th, while each step still landed. About
  34 GiB came out of the page cache that way, with no CUDA error, every step showing in
  `MemAvailable` within the script's 5 s check. That was `cudaMalloc` at 0.1 GiB/s, not a
  checkpoint loading, so it neither confirms nor rules out the load wedge in §E.1. **[verified]**
- **An unloaded engine's memory doesn't lag.** At `spark make-room --all`, Qwen3.6's 35 GiB was
  back in `MemAvailable` while `/running` still listed it as stopping. The embeddings model's and
  whisper's were back by the reading, 0.27 s apart, at which each left `/running`. Seen at both
  runs. **[verified]**
- **Swap moved a little.** Between earlyoom's hourly lines either side of the second run, which took
  `MemAvailable` down to 17, swap use rose by about 0.2 GiB. **[verified]** That the run caused it
  is likely. **Not verified.**

---

## What makes his repo unusually good

Two things most runbooks lack, worth imitating in this one:

- **A "Ruled out on this hardware (don't re-tread)" table** — MTU, cable, link negotiation, QP
  tuning, CPU governor, each with measurements showing they *weren't* the cause. Negative results,
  recorded. That's the expensive part to learn and the first thing usually lost.
- **`config/DEPLOYED.env.dspark`** — the literal live config, 606 lines, with a separate
  `env-deltas.md` diffing it against upstream's example in 9 places. Ground truth you can diff
  against.
