import re
from pathlib import Path

from spark import brake
from spark.budget import check_set, free_for_a_load
from spark.registry import ClientKey, load_keys, load_registry
from spark.versions import load_versions

STACK_REGISTRY = Path(__file__).resolve().parents[2] / "stack" / "models.yaml"
STACK_VERSIONS = STACK_REGISTRY.with_name("versions.yaml")
STACK_KEYS_EXAMPLE = STACK_REGISTRY.with_name("keys.example.yaml")
LLAMA_CPP_BATCH_DEFAULT = 2048  # llama-server b11146's --batch-size default; it caps --ubatch-size
LLAMA_CPP_UBATCH_DEFAULT = 512  # and its --ubatch-size default
# Each pinned GGUF's own context_length, read from its header on 2026-09-28, by (repo, revision, file). Every model runs
# at its maximum (Dan's decision, 2026-09-28): a model added, swapped or moved to a new revision needs its entry here,
# read the same way. Qwen3.8-27B's was read from its header by Phase 2a's council, on 2026-10-07. Qwen3.6-35B-A3B left
# the registry on 2026-10-08, and its entry stays for the way back. (It came back on demand on 2026-10-16, and is
# always loaded since 2026-11-09, Dan's decision.)
NATIVE_CTX = {
    ("google/gemma-4-26B-A4B-it-qat-q4_0-gguf", "d1c082be9cf3c8a514acf63b8761f4b41935842e",
     "gemma-4-26B_q4_0-it.gguf"): 262144,
    ("Qwen/Qwen3-Embedding-0.6B-GGUF", "370f27d7550e0def9b39c1f16d3fbaa13aa67728",
     "Qwen3-Embedding-0.6B-Q8_0.gguf"): 32768,
    ("unsloth/Qwen3.6-35B-A3B-MTP-GGUF", "5bc3e238d916f48a861bac2f8a1990a0e9b7e98d",
     "Qwen3.6-35B-A3B-UD-Q4_K_XL.gguf"): 262144,
    ("unsloth/Qwen3.8-27B-GGUF", "4ca720788d1e01f1bff70c033e0d0028fd02e502",
     "Qwen3.8-27B-UD-Q4_K_XL.gguf"): 262144,
    # Unsloth's Dynamic v3.1 re-upload of the same file (committed 2026-11-11), the coder's revision since 2026-11-16
    # (Dan's decision): read from its header that day by a range request on the resolve URL and the gguf package
    # (architecture qwen35, nextn_predict_layers 1). The 4ca7207 entry above stays for the way back.
    ("unsloth/Qwen3.8-27B-GGUF", "acb953b129cc8c4f412388eef58489503e5eabe8",
     "Qwen3.8-27B-UD-Q4_K_XL.gguf"): 262144,
    # Qwen3-ASR's two, read from their headers on 2026-10-23 (architecture qwen3vl).
    ("ggml-org/Qwen3-ASR-1.7B-GGUF", "36a678687ba7d07a74ca70ccb0e36902e005fb80", "Qwen3-ASR-1.7B-Q8_0.gguf"): 65536,
    ("ggml-org/Qwen3-ASR-0.6B-GGUF", "928ab958557df9aa2ef1c93e0e83c7ad0933fae2", "Qwen3-ASR-0.6B-Q8_0.gguf"): 65536,
    # Qwen4-35B-A3B's first shard, read from its header on 2026-12-06 by range requests on the resolve URL (architecture
    # qwen4exp, nextn_predict_layers 1); the second shard, its n-gram table, holds one tensor and no context.
    ("unsloth/Qwen4-35B-A3B-GGUF", "93903a4ac761af2b3f55e5f42e42a5264031f542",
     "UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf"): 1048576,
    # Unsloth's "Official Qwen4 MTP update" of that shard (2026-12-07), Qwen4's revision since 2026-12-13 (Dan's
    # decision): its header, read that day by a range request on the resolve URL, has every key of 93903a4's, so the
    # same context, architecture and MTP layer; only the MTP layer's weights changed. The entry above stays for the way
    # back.
    ("unsloth/Qwen4-35B-A3B-GGUF", "9bf175881f7277a5721b020e78d42b0983b07cb1",
     "UD-Q4_K_XL/Qwen4-35B-A3B-UD-Q4_K_XL-00001-of-00002.gguf"): 1048576,
}
# Qwen3.8-27B, the coder, was held at 163,840 by an exception here from its early swap on 2026-10-08 until render's
# corrected budget check reached main the same day (Dan's decision), which let it run at all 262,144.
# The exceptions, by name, each to its context and its twin at the full context over the same files: Qwen3-ASR at 32K,
# which fits beside the coder, for when other work is running (Dan's decisions, 2026-10-23).
# Qwen4 at its three sizes, with no twin at the full context: its native 1,048,576 tokens, about 69 GiB, don't fit
# beside the always-loaded models (Dan's decisions, 2026-12-06), so None in a twin's place.
BELOW_FULL = {"qwen3-asr-1.7b-32k": (32768, "qwen3-asr-1.7b-64k"), "qwen3-asr-0.6b-32k": (32768, "qwen3-asr-0.6b-64k"),
              "qwen4-35b-a3b-256k": (262144, None), "qwen4-35b-a3b-384k": (393216, None),
              "qwen4-35b-a3b-512k": (524288, None)}


CAUSAL_VISION = {"qwen4-35b-a3b-256k", "qwen4-35b-a3b-384k", "qwen4-35b-a3b-512k"}


def flag(args: tuple[str, ...], *spellings: str) -> int | None:
    for i, word in enumerate(args[:-1]):
        if word in spellings:
            return int(args[i + 1])
    return None


def option(args: tuple[str, ...], *spellings: str) -> str | None:
    for i, w in enumerate(args[:-1]):
        if w in spellings:
            return args[i + 1]
    return None


def test_vision_models_decode_a_whole_image_in_one_ubatch():
    # llama.cpp decodes an image's tokens with non-causal attention, all in one micro-batch, and an image with more
    # tokens than --ubatch-size aborts the whole engine (GGML_ASSERT in llama-context.cpp): Gemma 4 died on every
    # phone photo at the default 512 (2026-09-28). b11146 gives a gemma4v image up to 1120 tokens, so each vision
    # model pins its image budget, and a micro-batch that holds it. An audio projector's tokens decode causally, split
    # across batches (b11146's mtmd.cpp, mtmd_decode_use_non_causal: not Qwen3-ASR's qwen3a), so only chat models'.
    # Qwen4's projector, qwen3vl_merger, decodes an image causally, split across micro-batches (b13005's mtmd.cpp,
    # mtmd_decode_use_non_causal, 2026-12-06), so its images need no such micro-batch.
    vision = [m for m in load_registry(STACK_REGISTRY).models.values()
              if m.source.mmproj and m.capability == "chat" and m.name not in CAUSAL_VISION]
    assert vision
    for model in vision:
        image_tokens = flag(model.args, "--image-max-tokens")
        ubatch = flag(model.args, "-ub", "--ubatch-size")
        batch = flag(model.args, "-b", "--batch-size") or LLAMA_CPP_BATCH_DEFAULT
        assert image_tokens is not None and ubatch is not None, model.name
        assert image_tokens <= min(ubatch, batch), model.name


def test_every_llama_cpp_model_runs_at_its_full_context():
    models = load_registry(STACK_REGISTRY).models
    llama = [m for m in models.values() if m.engine == "llama.cpp"]
    assert llama
    for model in llama:
        if model.name in BELOW_FULL:
            ctx, twin = BELOW_FULL[model.name]
            assert model.ctx == ctx and (twin is None or models[twin].source == model.source), model.name
            assert ctx < NATIVE_CTX[(model.source.repo, model.source.revision, model.source.file)], model.name
            continue
        assert model.ctx == NATIVE_CTX[(model.source.repo, model.source.revision, model.source.file)], model.name


def test_the_coder_is_qwen3_8_27b_by_route_a():
    # Phase 2a's Task 42 (the early swap, Dan's decision of 2026-10-08; its pin acb953b since 2026-12-06): the coder role's
    # model is Qwen3.8-27B's Unsloth GGUF, drafting with its own MTP layer, 8 context checkpoints and a 2 GiB prompt
    # cache, at its full context (test_every_llama_cpp_model_runs_at_its_full_context). Qwen3.6-35B-A3B, the coder before
    # it, came back on demand on 2026-10-16 and always loaded on 2026-11-09 (Dan's decisions), so it isn't the coder.
    coders = [m for m in load_registry(STACK_REGISTRY).models.values() if "coder" in m.roles]
    assert [m.name for m in coders] == ["qwen3.8-27b"]
    coder = coders[0]
    assert (coder.source.repo, coder.source.revision, coder.source.file) == (
        "unsloth/Qwen3.8-27B-GGUF", "acb953b129cc8c4f412388eef58489503e5eabe8", "Qwen3.8-27B-UD-Q4_K_XL.gguf")
    assert option(coder.args, "--spec-type") == "draft-mtp"
    assert option(coder.args, "--ctx-checkpoints") == "8"
    assert coder.cache_ram_mib == 2048 and coder.ctx == 262144 and coder.parallel == 1


def test_an_embedding_model_pools_its_last_token_or_holds_its_whole_context_in_one_ubatch():
    # llama-server b11146 splits an input across micro-batches only when the model pools its last token (its KV cache
    # carries the rest: server-context.cpp, can_split). Otherwise an input longer than the micro-batch is refused, and
    # the micro-batch is the smaller of --ubatch-size and --batch-size (llama-context.cpp).
    embed = [m for m in load_registry(STACK_REGISTRY).models.values() if m.capability == "embeddings"]
    assert embed
    for model in embed:
        if option(model.args, "--pooling") == "last":
            continue
        ubatch = flag(model.args, "-ub", "--ubatch-size") or LLAMA_CPP_UBATCH_DEFAULT
        batch = flag(model.args, "-b", "--batch-size") or LLAMA_CPP_BATCH_DEFAULT
        assert min(ubatch, batch) >= model.ctx, model.name


def test_each_engine_runs_from_the_folder_of_its_pinned_version():
    # A version bump leaves the old version's folder in place, so a bump that edits only versions.yaml would go on
    # running the old engine while versions.yaml, the Stack page and README named the new one (Phase 1's council,
    # toolstack I2). Each engine's path names its version, as the llama-swap unit's does.
    registry, versions = load_registry(STACK_REGISTRY), load_versions(STACK_VERSIONS)
    assert set(registry.engines) == {"llama.cpp", "whisper.cpp"}
    for engine, path in registry.engines.items():
        assert f"/{versions[engine].version}/" in path, (engine, path, versions[engine].version)


def test_every_chat_model_caps_its_context_checkpoints():
    # llama-server keeps a chat's context checkpoints in host memory, after admission, 32 per slot unless capped: a
    # footprint can count them only when they're capped (Phase 1's council, reliability I2).
    chat = [m for m in load_registry(STACK_REGISTRY).models.values()
            if m.engine == "llama.cpp" and m.capability == "chat"]
    assert chat
    for model in chat:
        assert flag(model.args, "-ctxcp", "--ctx-checkpoints", "--swa-checkpoints") is not None, model.name


# Phase 2a's Task 4: the values the plan's Global Constraints rule, in the deployed registry.

def test_the_stack_registrys_waits_are_30s_for_dan_and_10_minutes_for_agent():
    groups = load_registry(STACK_REGISTRY).key_groups
    assert set(groups) == {"dan", "agent"}
    assert groups["dan"].wait_s == 30 and groups["agent"].wait_s == 600


def test_the_stack_registrys_groups_give_2as_behaviour():
    # The design's one `dan` flag, as five settings apart (Dan's decision, 2026-10-07): today's two groups give 2a's
    # behaviour exactly.
    groups = load_registry(STACK_REGISTRY).key_groups

    def behaviour(name):
        g = groups[name]
        return g.queue, g.uses_hold, g.reloads_marked, g.words, g.names_processes

    assert behaviour("dan") == (0, True, True, "dan", True)
    assert behaviour("agent") == (1, False, False, "agent", False)


def test_the_stack_registrys_caps_are_the_rulings():
    groups = load_registry(STACK_REGISTRY).key_groups
    assert (groups["dan"].max_waiting, groups["dan"].max_open) == (8, 32)
    assert (groups["agent"].max_waiting, groups["agent"].max_open) == (4, 32)


def test_on_demand_models_idle_unload_after_60_minutes():
    assert load_registry(STACK_REGISTRY).gate.idle_unload_min == 60


def test_owed_reads_rss_stays_off_until_the_soak():
    # The gate counts an engine's RssAnon growth as memory a model already holds only once the soak has shown that it
    # follows that engine's growth (plan.md, rule 9). Task 45 changes this test, with the soak's evidence.
    registry = load_registry(STACK_REGISTRY)
    assert registry.gate.owed_reads_rss == {engine: False for engine in registry.engines}


PLAN_PRIORITIES = {  # the Global Constraints' list, all on
    "brake_fired": "high", "brake_needs_release": "high", "gate_down": "high", "front_down": "high",
    "llama_swap_down": "high", "brake_down": "high", "back_up": "default", "refused": "default",
    "footprint_suspect": "default", "load_failed": "default", "brake_released": "default",
    "room_hold_ended": "default", "resident_waiting": "default", "apply_restarted": "default", "load_started": "low",
    "loaded": "low", "unloaded": "low", "waiting": "low", "pin_ended": "low", "memory_warning": "low",
}


def test_every_notification_is_on_at_the_plans_priority():
    notifications = load_registry(STACK_REGISTRY).notifications
    assert notifications == PLAN_PRIORITIES
    assert "off" not in notifications.values()


def test_the_stack_registrys_labels_are_the_plans_words():
    models = load_registry(STACK_REGISTRY).models
    assert {name: m.label for name, m in models.items()} == {
        "gemma-4-26b-a4b": "Gemma",
        "qwen3-embedding-0.6b": "the embeddings",
        "whisper-large-v3-turbo": "whisper",
        "qwen3.8-27b": "the coder",
        "qwen3.6-35b-a3b": "Qwen3.6",  # back on demand beside the coder (Dan's decision, 2026-10-16)
        # Qwen3-ASR, on demand, each at two contexts (Dan's decisions, 2026-10-23)
        "qwen3-asr-1.7b-32k": "Qwen3-ASR 1.7B at 32K",
        "qwen3-asr-1.7b-64k": "Qwen3-ASR 1.7B at 64K",
        "qwen3-asr-0.6b-32k": "Qwen3-ASR 0.6B at 32K",
        "qwen3-asr-0.6b-64k": "Qwen3-ASR 0.6B at 64K",
        "whisper-large-v3": "whisper large-v3",  # on demand, no role (Dan's decision, 2026-11-09; issue #35)
        # Qwen4, on demand at three sizes, no role (Dan's decisions, 2026-12-06): spark-menu shows each by its label
        "qwen4-35b-a3b-256k": "Qwen4 at 256K",
        "qwen4-35b-a3b-384k": "Qwen4 at 384K",
        "qwen4-35b-a3b-512k": "Qwen4 at 512K",
    }
    assert {name: m.used_by for name, m in models.items() if m.used_by} == {
        "qwen3.6-35b-a3b": "the web UI uses it for its background tasks"}  # Gemma's until 2026-11-09 (Dan's decision)


def test_qwen36_is_the_always_loaded_chat_model_and_gemma_goes_on_demand():
    # Dan's decision, 2026-11-09: Gemma's thinking mode kept ending in loops for him, and he had stopped using it. Qwen3.6
    # takes its place, the web UI's background tasks included; Gemma stays, on demand, keeping the vision role until a
    # real photo test of Qwen3.6's own vision file. Its two slots share its one context (render's --kv-unified), and 4
    # context checkpoints a slot are its 8 in all, the number its footprint's estimate counts. The footprint at two
    # slots isn't measured yet, so it stays unmeasured here.
    models = load_registry(STACK_REGISTRY).models
    assert {name for name, m in models.items() if m.resident} == {
        "qwen3.6-35b-a3b", "qwen3-embedding-0.6b", "whisper-large-v3-turbo"}
    assert sum(m.footprint_gib for m in models.values() if m.resident) == 44
    qwen, gemma = models["qwen3.6-35b-a3b"], models["gemma-4-26b-a4b"]
    assert qwen.roles == ("small",) and gemma.roles == ("vision",)
    assert (qwen.ctx, qwen.parallel, qwen.footprint_measured) == (262144, 2, False)
    assert flag(qwen.args, "--ctx-checkpoints") == 4
    assert not gemma.resident and gemma.used_by is None
    assert gemma.args == ("--load-mode", "none", "--ubatch-size", "2048", "--image-max-tokens", "1120",
                          "--ctx-checkpoints", "4", "--slot-prompt-similarity", "0.5")


def test_whisper_large_v3_is_on_demand_with_turbos_files_and_args():
    # Dan's decision, 2026-11-09 (GitHub issue #35): vid2sub's first choice for Japanese and Korean. On demand, with no
    # role: stt stays on the turbo model, so the web UI and doctor are unchanged. The same pinned repo revision and args
    # as turbo's; its footprint is an estimate scaled from turbo's, not measured, and it isn't downloaded yet.
    models = load_registry(STACK_REGISTRY).models
    large, turbo = models["whisper-large-v3"], models["whisper-large-v3-turbo"]
    assert (large.capability, large.engine, large.resident) == ("transcription", "whisper.cpp", False)
    assert large.roles == () and turbo.roles == ("stt",)
    assert large.source.file == "ggml-large-v3.bin"
    assert (large.source.repo, large.source.revision) == (turbo.source.repo, turbo.source.revision)
    assert (large.ctx, large.parallel, large.cache_ram_mib) == (1, 1, 0)
    assert (large.footprint_gib, large.footprint_measured) == (5, False)
    assert large.args == turbo.args


def test_the_memory_lines_are_dans_of_2026_11_09():
    # Dan's decision, 2026-11-09, replacing his of 2026-10-07 to keep 24 until 2a had measured the footprints: the reserve
    # at 17, the brake at 14 and the warn line at 21, unmeasured until Tasks 45 and 47; earlyoom stays at 12 and 9. His
    # reason: every Qwen3-ASR model then fits beside SGLang, which holds about 45 outside the stack.
    registry = load_registry(STACK_REGISTRY)
    # Guards first, so a wrong shipped value fails on what it breaks: an admitted load's floor stays at or above the
    # brake's line, and the brake acts before earlyoom's first signal.
    assert registry.budget.reserve_gib - brake.LOAD_FLOOR_MARGIN_GIB >= registry.brake.brake_gib
    earlyoom = re.search(r"-M (\d+),", (STACK_REGISTRY.parents[1] / "stack/host/earlyoom.default").read_text())
    assert registry.brake.brake_gib > int(earlyoom.group(1)) / 1024**2  # -M takes KiB
    assert (registry.budget.reserve_gib, registry.brake.brake_gib, registry.brake.warn_gib) == (17, 14, 21)
    models = registry.models
    residents = sum(m.footprint_gib for m in models.values() if m.resident)
    asr = [m for name, m in models.items() if name.startswith("qwen3-asr-")]
    assert len(asr) == 4

    def free(*, committed, outside=0):
        return free_for_a_load(available=registry.budget.idle_available_gib - committed - outside, reserve=17, owed=0,
                               ceiling=registry.budget.allocatable_gib, committed=committed, starting=0, held=0)

    # Beside the always-loaded models: 56 by the reserve, but 54.25 since the ceiling was measured, 2026-12-07, at least
    # 98.25 (Task 41; Dan's decision to record it as its Step 4 says, which binds by 1.75).
    assert free(committed=residents) == 54.25
    coder = residents + models["qwen3.8-27b"].footprint_gib
    assert free(committed=coder) == 13.25  # and the coder, 15 by the reserve: all four fit
    assert free(committed=residents, outside=45) == 11  # beside SGLang: the 1.7B at 64K only just
    for model in asr:
        assert model.footprint_gib <= free(committed=coder), model.name
        assert model.footprint_gib <= free(committed=residents, outside=45), model.name


def test_qwen4_at_512k_loads_only_after_make_room():
    # Dan's decision, 2026-12-07: the measured ceiling, at least 98.25, leaves 54.25 beside the always-loaded models, and
    # Qwen4 at 512K, estimated at 55, doesn't fit there, so it sets needs_room until its deploy measures it. The other
    # two sizes still fit beside them, and render passes the set.
    registry = load_registry(STACK_REGISTRY)
    models = registry.models
    sizes = [name for name in models if name.startswith("qwen4-35b-a3b-")]
    assert [name for name in sizes if models[name].needs_room] == ["qwen4-35b-a3b-512k"]
    residents = sum(m.footprint_gib for m in models.values() if m.resident)
    beside = free_for_a_load(available=registry.budget.idle_available_gib - residents, reserve=registry.budget.reserve_gib,
                             owed=0, ceiling=registry.budget.allocatable_gib, committed=residents, starting=0, held=0)
    assert [name for name in sizes if models[name].footprint_gib > beside] == ["qwen4-35b-a3b-512k"]
    assert check_set(registry).errors == []


def test_the_budget_records_idle_memavailable():
    budget = load_registry(STACK_REGISTRY).budget
    assert budget.idle_available_gib == 117
    # Task 41's measurement, 2026-12-07: at least 98.25, a lower bound, the run having stopped at the stack's reserve.
    assert (budget.allocatable_gib, budget.allocatable_measured) == (98.25, True)


def test_the_example_key_list_loads_and_names_no_real_key():
    # The real list is /etc/local-ai/keys.yaml, on the Spark only; the example shows its shape with placeholder names.
    keys = load_keys(STACK_KEYS_EXAMPLE, load_registry(STACK_REGISTRY).key_groups)
    assert keys and all(name.startswith("example-") for name in keys)
    assert keys["example-mac"] == ClientKey("example-mac", "dan", "pi on the Mac", None)
    assert keys["example-web-ui"] == ClientKey("example-web-ui", "dan", "the web UI", None)
    assert keys["example-agent"] == ClientKey("example-agent", "agent", "agent", "agent")


def test_whisper_writes_its_temporary_files_outside_the_hf_cache():
    # Its own folder, which llama-swap's sandbox opens (ReadWritePaths=), and not the Hugging Face cache, which moves to
    # spark-pull and which spark only reads (Phase 2a; paths.WHISPER_TMP).
    whisper = [m for m in load_registry(STACK_REGISTRY).models.values() if m.engine == "whisper.cpp"]
    assert whisper
    for model in whisper:
        assert option(model.args, "--tmp-dir") == "/var/lib/local-ai/whisper-tmp", model.name


def test_whisper_decodes_each_window_without_the_text_before_it():
    # Dan's decision, 2026-11-10: by default whisper.cpp carries the text of a request's earlier 30 s windows into the
    # next as context, so one bad window feeds the next. On about 45 minutes of TV drama the stretches where one line
    # repeated came to 11 at the defaults and to none at 0. The cost: a request's prompt is dropped too, unless it
    # sends max_context itself, since whisper-server v1.9.4 starts each request from these defaults.
    whisper = [m for m in load_registry(STACK_REGISTRY).models.values() if m.engine == "whisper.cpp"]
    assert whisper
    for model in whisper:
        assert option(model.args, "-mc", "--max-context") == "0", model.name


def test_every_models_own_build_is_one_the_code_was_checked_against():
    # A model's own llama.cpp build (Qwen4's, 2026-12-06) runs under render's flag tables and the front's reading of
    # its answers: each must name the build's component in its TESTED_AGAINST, so a new build can't skip that check
    # (the review of 96a1459). test_tested_against.py then holds them to stack/versions.yaml.
    from spark import render
    from spark.front import upstream
    versions = load_versions(STACK_VERSIONS)
    builds = [m for m in load_registry(STACK_REGISTRY).models.values() if m.build is not None]
    assert builds
    for model in builds:
        [component] = [c.name for c in versions.values()
                       if (c.name == "llama.cpp" or c.name.startswith("llama.cpp-")) and c.version == model.build]
        for module in (render, upstream):
            assert module.TESTED_AGAINST.get(component) == model.build, (module.__name__, model.name)
