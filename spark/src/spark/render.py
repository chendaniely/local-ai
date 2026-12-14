"""`spark render` — stack/models.yaml + stack/versions.yaml + stack/templates → deployable files."""

from __future__ import annotations

import argparse
import os
import re
import secrets
import stat
from pathlib import Path

import yaml

from spark import schema
from spark.budget import check_set
from spark.messages import duration, pi_retry_match
from spark.registry import Model, Registry, Source, load_registry
from spark.versions import Component, load_versions

# The releases render's output was written for: llama-swap's config, and each engine's options (SPELLINGS and
# REFUSED, below). test_tested_against.py fails once stack/versions.yaml moves one on without this: check render
# against the new release, then move it.
TESTED_AGAINST = {"llama-swap": "v257", "llama.cpp": "b11146", "whisper.cpp": "v1.9.4", "llama.cpp-qwen4": "b13005"}
# llama.cpp-qwen4, Qwen4's own build (2026-12-06): b13005's common/arg.cpp, against b11146's, spells every option the
# same way in the same groups, but drops --defrag-thold (-dt), which render neither passes nor lists, and adds 16,
# none of which render lists, so each is refused as unlisted. Those that open a tunnel (--connect), reach private
# addresses (--media-allow-private-urls, --ui-mcp-proxy-allow-private-urls) or serve tools without a key
# (--allow-unauthenticated-tools) are all off by default. --spec-type still takes draft-mtp (common/speculative.cpp).
TEMPLATES = Path("stack/templates")
DEPLOY = "/opt/local-ai"
HF_HOME = "/var/lib/local-ai/hf"
SPARK_BIN = f"{DEPLOY}/app/.venv/bin/spark"
# llama-swap's keys from the cutover: one per caller, the front, the gate and the brake, each reaching its caller by
# LoadCredential= and llama-swap from its EnvironmentFile=. The client keys reach only the front, as digests, and
# LLAMASWAP_KEY_SPARK retires: Dan's commands need no key (plan.md, *The keys*).
INTERNAL_KEY_ENVS = ("LLAMASWAP_KEY_FRONT", "LLAMASWAP_KEY_GATE", "LLAMASWAP_KEY_BRAKE")
# Below 1024, so no unprivileged account can take either while llama-swap restarts; the front holds 9100 from the
# cutover (plan.md, Phase 2a). v257 hands each model whose cmd holds ${PORT} a port from startPort, one each in their
# names' sorted order (internal/config/macros.go:150-186): the gate's core and the brake find the engines from this
# constant (their engine_ports), so the three can't drift.
LLAMASWAP_LISTEN = "127.0.0.1:900"
ENGINE_START_PORT = 800
# llama-swap's one deadline for a start, after which it kills the engine: 180 s in 2a, down from Phase 1's 600, since
# nothing waits inside cmd any more and it has only a load to cover (plan.md, the session's ruling). The gate's load
# call waits it plus 20 s (llamaswap_async.load_timeout_for), and a started record counts for twice it (tickets.py).
HEALTH_CHECK_TIMEOUT_S = 180
# Every unit render writes, in the order bootstrap installs them (its ROOT_UNITS). 2a's: the front's socket and service,
# the gate's two sockets and its service, the failure notifier, a template OnFailure= starts, and the S05 drill's
# oneshot brake.
UNITS = ("local-ai-llama-swap.service", "local-ai-brake.service", "local-ai-compose.service", "local-ai-pull.service",
         "local-ai-front.socket", "local-ai-front.service", "local-ai-gate-status.socket",
         "local-ai-gate-control.socket", "local-ai-gate.service", "local-ai-notify@.service",
         "local-ai-brake-drill.service")
# The services spark-admin starts, stops and restarts without sudo: the polkit rule's list, in
# stack/host/50-local-ai.rules, which test_polkit.py ties to this. No socket, since stopping the front's would free 9100
# for any account to bind, and not the notifier, which only OnFailure= starts.
POLKIT_UNITS = ("local-ai-llama-swap.service", "local-ai-brake.service", "local-ai-compose.service",
                "local-ai-pull.service", "local-ai-front.service", "local-ai-gate.service",
                "local-ai-brake-drill.service")
# The failure notifier's priorities, which its unit carries, by the variable its script reads (Task 26): the registry's
# for the four `*_down` types (docs.NOTIFIER_TYPES), so a change to one takes `make install-units` after `make apply`.
NOTIFIER_PRIORITIES = {"NOTIFY_FRONT": "front_down", "NOTIFY_GATE": "gate_down", "NOTIFY_BRAKE": "brake_down",
                       "NOTIFY_LLAMA_SWAP": "llama_swap_down"}
# The S05 drill's unit is the brake's but for its own lines: every line of the brake's [Service] after this one, to the
# section's end, render copies into the drill's ({brake_shared}), so the two can't drift.
BRAKE_UNIT, BRAKE_DRILL_UNIT = "local-ai-brake.service", "local-ai-brake-drill.service"
BRAKE_SHARED = f"# Shared with the S05 drill's unit, {BRAKE_DRILL_UNIT}: every line below, to this section's end."
# What root runs is root's own copy, in folders only root can write: `make install-units` (sudo)
# installs the rendered units and Compose project there, and `spark apply` only stages them.
UNIT_DIR = "/etc/systemd/system"
COMPOSE_DIR = "/etc/local-ai/compose"
# A registry's args may set only the options in ALLOWED, below; any other is refused. Some are refused with a reason
# of their own, checked first: an engine takes the last value a flag is given, and args come after render's own, so
# args may not set a flag render passes a model (read from the command engine_cmd builds, so the list can't drift),
# nor one in REFUSED, each in all its spellings. Keys stay out of commands because llama-swap shows each whole at
# GET /running, and the process list shows an engine's argv.
# Each engine's spellings of a flag, from its own option table: llama.cpp b11146's common/arg.cpp (the options
# llama-server takes) and whisper.cpp v1.9.4's examples/server/server.cpp. Every flag render passes has an entry,
# even with one spelling, so a test fails until a flag it starts passing is looked up there; any other flag needs an
# entry only when it has more than one spelling.
SPELLINGS = {
    "llama.cpp": (
        ("--host",), ("--port",), ("-m", "--model"), ("-a", "--alias"), ("-mm", "--mmproj"), ("-c", "--ctx-size"),
        ("-np", "--parallel"),
        ("-ngl", "--gpu-layers", "--n-gpu-layers"), ("-cram", "--cache-ram"), ("--embedding", "--embeddings"),
        ("--offline",), ("-hft", "--hf-token"), ("-hf", "-hfr", "--hf-repo"), ("-hff", "--hf-file"),
        ("--spec-draft-hf", "-hfd", "-hfrd", "--hf-repo-draft"), ("-mu", "--model-url"), ("-mmu", "--mmproj-url"),
        ("-dr", "--docker-repo"), ("--mmproj-auto", "--no-mmproj", "--no-mmproj-auto"),
        ("-kvu", "--kv-unified", "-no-kvu", "--no-kv-unified"), ("--cache-idle-slots", "--no-cache-idle-slots"),
        ("--slots", "--no-slots"), ("--ui", "--webui", "--no-ui", "--no-webui"),
    ),
    "whisper.cpp": (("--host",), ("--port",), ("-m", "--model"), ("--inference-path",)),
}
_BIND = "render binds every engine to 127.0.0.1, on the port llama-swap gives it"
_FILES = "render passes the model files the registry pins in source"
_KEY = "an engine takes no key: llama-swap checks the keys, and shows every command at GET /running"
_DOWNLOAD = "an engine loads only what the registry pins: a download bypasses the pinned revision"
_SET = ("render sets it, and an engine takes the last value it's given: the model would run other than as it was "
        "admitted")
_POOL = "a model's slots share its whole context, and pi is told one request can use all of it"
# What an engine is never given, whether or not render passes it. The downloads are every option llama-server
# b11146 takes that fetches weights at start (-hf's projector switch included); whisper-server v1.9.4 has none.
REFUSED = {
    "llama.cpp": {
        "--host": _BIND, "--port": _BIND, "--model": _FILES, "--mmproj": _FILES,
        "--api-key": _KEY, "--api-key-file": _KEY, "--hf-token": _KEY, "--kv-unified-per-slot": _POOL,
        **dict.fromkeys(("--hf-repo", "--hf-file", "--hf-repo-draft", "--model-url", "--mmproj-url", "--docker-repo",
                         "--mmproj-auto", "--embd-gemma-default", "--fim-qwen-1.5b-default", "--fim-qwen-3b-default",
                         "--fim-qwen-7b-default", "--fim-qwen-7b-spec", "--fim-qwen-14b-spec",
                         "--fim-qwen-30b-default", "--gpt-oss-20b-default", "--gpt-oss-120b-default",
                         "--vision-gemma-4b-default", "--vision-gemma-12b-default"), _DOWNLOAD),
    },
    "whisper.cpp": {"--host": _BIND, "--port": _BIND, "--model": _FILES},
}
# The engine options a registry's args may set, each in every spelling its engine's --help gives (llama-server b11146,
# whisper-server v1.9.4): what the registry and the test fixture set on 2026-09-28. Any other is refused, naming it
# (Dan's decision, 2026-09-28, from Phase 1's council). A list of what to refuse can't keep up with the engines:
# llama-server alone can serve a folder unkeyed (--path, --media-path), run built-in tools that include a shell
# command (--agent, --tools), read any file its user can (--chat-template-file) and log at full verbosity (--verbose),
# which can take in what it's sent; whisper-server can serve a folder (--public). A flag goes on this list only once
# what it does is checked.
ALLOWED = {
    "llama.cpp": (
        ("-lm", "--load-mode"), ("-ub", "--ubatch-size"), ("--image-max-tokens",),
        ("-ctxcp", "--ctx-checkpoints", "--swa-checkpoints"), ("--pooling",), ("--spec-type",), ("--spec-draft-n-max",),
        # How much of a new prompt an idle slot's cache must hold for the prompt to take that slot, before the least
        # recently used one is taken (b11146's tools/server/server-context.cpp:1561-1633); added 2026-10-14, at Task 24.
        ("-sps", "--slot-prompt-similarity"),
    ),
    "whisper.cpp": (
        ("-l", "--language"), ("--convert",), ("--tmp-dir",), ("-t", "--threads"),
        # How many tokens of a request's earlier text whisper.cpp keeps as context for its next 30 s window, its
        # n_max_text_ctx (v1.9.4's examples/server/server.cpp parses it at 215 and applies it at 937); added
        # 2026-11-10, checked there.
        ("-mc", "--max-context"),
    ),
}
_UNLISTED = ("render allows only the engine options on its list (ALLOWED, in spark/src/spark/render.py): check what "
             "it does before adding it there")
# llama-swap splits a command as a POSIX shell does, so a word with one of these reaches the engine as other words:
# `--ho\st` as --host, `a.bin --host 0.0.0.0` as three.
_SPLITS = re.compile(r"[\s'\"\\]")


class RenderError(ValueError):
    pass


def installed_path(rel: str) -> str | None:
    """Where root's copy of a rendered file lives; None for a file `spark apply` deploys itself."""
    if rel.startswith("systemd/"):
        return f"{UNIT_DIR}/{rel.removeprefix('systemd/')}"
    if rel.startswith("compose/"):
        return f"{COMPOSE_DIR}/{rel.removeprefix('compose/')}"
    return None


def model_path(source: Source, file: str) -> str:
    org, name = source.repo.split("/", 1)
    return f"{HF_HOME}/hub/models--{org}--{name}/snapshots/{source.revision}/{file}"


def _flag(arg: str) -> str:
    """The flag an engine reads `arg` as: without an `=value`, and with a long flag's `_` as `-`, as llama-server reads
    it, so neither `--host=0.0.0.0` nor `--api_key` slips past."""
    flag = arg.split("=", 1)[0]
    return flag.replace("_", "-") if flag.startswith("--") else flag


def _engine(model: Model) -> str:
    return "whisper.cpp" if model.engine == "whisper.cpp" else "llama.cpp"


def _refused(model: Model, own: list[str]) -> dict[str, str]:
    """Every spelling of each flag `model`'s args may not set, with the reason: each flag in `own`, the words render
    itself passes the engine, and each flag in REFUSED."""
    engine = _engine(model)
    reasons = dict.fromkeys((word for word in own[1:] if word.startswith("-")), _SET)
    reasons.update(REFUSED[engine])
    spellings = {flag: group for group in SPELLINGS[engine] for flag in group}
    return {spelling: why for flag, why in reasons.items() for spelling in spellings.get(flag, (flag,))}


def engine_cmd(model: Model, registry: Registry) -> list[str]:
    binary = registry.binary(model)  # the engines table's, or the model's own llama.cpp build (Qwen4's, 2026-12-06)
    main = model_path(model.source, model.source.file)
    if model.engine == "whisper.cpp":
        cmd = [binary, "--host", "127.0.0.1", "--port", "${PORT}", "--model", main,
               "--inference-path", "/v1/audio/transcriptions"]
    else:
        cmd = [binary, "--host", "127.0.0.1", "--port", "${PORT}", "--model", main,
               # A reply names its model as the registry does, not by its file (Phase 1's close), and the memory
               # sampler and the drills find the engine by it. b11146 splits --alias at commas; a registry name holds
               # none (registry.NAME).
               "--alias", model.name,
               "--ctx-size", str(model.ctx), "--parallel", str(model.parallel),
               "--gpu-layers", "all", "--cache-ram", str(model.cache_ram_mib),
               # Defense in depth: a download option the refusals miss still fetches nothing (llama.cpp b11146's
               # common/arg.cpp:3927). whisper-server has no such option.
               "--offline",
               # An engine takes no key (llama-swap checks them), and any account on the box reaches 127.0.0.1. By
               # default b11146 serves /slots, each slot's in-flight request (its prompt's size, its sampling
               # settings, the token it last sampled), and its own web UI: neither, so another account learns nothing
               # of a request it didn't send (Phase 1's council, 2026-09-28). whisper-server serves neither.
               "--no-slots", "--no-webui"]
        if model.parallel > 1:
            # One KV pool for all the slots, so any one request can use the whole context rather than ctx / parallel
            # (Dan's decision, 2026-09-28). Two long requests at once share it. With a shared pool, b11146 saves idle
            # slots to the prompt cache and clears them whenever a task starts, and a long chat outgrows the cache, so
            # Open WebUI's task calls after each turn would cost the chat its cache. Without that, an idle slot keeps
            # its cache until the pool runs short (server-context.cpp, try_clear_idle_slots).
            cmd += ["--kv-unified", "--no-cache-idle-slots"]
        if model.source.mmproj:
            cmd += ["--mmproj", model_path(model.source, model.source.mmproj)]
        if model.capability == "embeddings":
            cmd += ["--embedding"]
    refused = _refused(model, cmd)
    allowed = {spelling for group in ALLOWED[_engine(model)] for spelling in group}
    for arg in model.args:
        if not arg.startswith("-"):
            continue  # a value; a flag hidden in one by an escape is refused later, as a word llama-swap would unescape
        flag = _flag(arg)
        why = refused.get(flag) or (None if flag in allowed else _UNLISTED)
        if why:  # named as written, without an =value: that could be a key
            raise RenderError(f"{model.name}: args may not set {arg.split('=', 1)[0]}: {why}")
    return cmd + list(model.args)


def check_budget(registry: Registry) -> list[str]:
    """Rule 9's checks of the registry (budget.check_set): the first error refuses it, as a RenderError; the warnings
    come back, for `spark render` to say."""
    check = check_set(registry)
    if check.errors:
        raise RenderError(check.errors[0])
    return check.warnings


def check_words(registry: Registry) -> None:
    """Refuse registry text that pi's retry list matches (messages.PI_RETRY_PATTERNS). Refusals show a model's name,
    label and role, and a key group's wait, and pi retries every refusal whose text matches, three times, each retry
    a new wait: the plan's 409s would reach Dan only after the retries. Key groups' names are checked too."""
    def refuse(where: str, what: str, text: str) -> None:
        if (found := pi_retry_match(text)) is not None:
            raise RenderError(f"{where}: its {what} holds {found!r}: pi's retry list matches it, so pi would retry "
                              "every refusal that shows it, three times; choose another")

    for m in registry.models.values():
        refuse(m.name, f"name {m.name!r}", m.name)
        refuse(m.name, f"label {m.label!r}", m.label)
        for role in m.roles:
            refuse(m.name, f"role {role!r}", role)
    for g in registry.key_groups.values():
        refuse(f"key_groups: {g.name}", f"name {g.name!r}", g.name)
        refuse(f"key_groups: {g.name}", f"wait, {g.wait_s} s, reads {duration(g.wait_s)!r}, which",
               duration(g.wait_s))


def _one_word_and_nothing_filled_in(name: str, words: list[str]) -> list[str]:
    """`words`, once each is sure to reach the engine as itself: one word, with nothing for llama-swap to fill in but
    render's own ${PORT}. llama-swap v257 fills in ${env.…} anywhere in its config, a key included."""
    for word in words:
        if _SPLITS.search(word):
            raise RenderError(f"{name}: {word!r} wouldn't reach the engine as written: llama-swap splits and unescapes "
                              "a command as a POSIX shell does, so whitespace, quotes and backslashes are refused")
        if "${" in word.replace("${PORT}", ""):
            raise RenderError(f"{name}: {word!r} holds a ${{…}} llama-swap would fill in, and GET /running shows every "
                              "command whole; only render's own ${PORT} may appear")
    return words


def check_ports(registry: Registry) -> None:
    """Refuse a registry whose engines' ports would reach llama-swap's own: v257 hands one to each model, from
    ENGINE_START_PORT, in their names' order."""
    listen = int(LLAMASWAP_LISTEN.rsplit(":", 1)[1])
    last = ENGINE_START_PORT + len(registry.models) - 1
    if last >= listen:
        raise RenderError(f"{len(registry.models)} models would take engine ports {ENGINE_START_PORT} to {last}, "
                          f"reaching llama-swap's own port, {listen}: it hands one to each model from "
                          f"{ENGINE_START_PORT}, so at most {listen - ENGINE_START_PORT} fit below it")


def check_schema(config: dict, templates: Path = TEMPLATES) -> None:
    """Refuse a llama-swap config its own schema rejects, read as spark.schema reads it. The schema is vendored beside
    the templates, at stack/llama-swap/config-schema.<version>.json, the version TESTED_AGAINST names."""
    version = TESTED_AGAINST["llama-swap"]
    path = Path(templates).parent / "llama-swap" / f"config-schema.{version}.json"
    problems = schema.check(config, _load(f"llama-swap {version} schema", path, lambda p: schema.load(p.read_text())))
    if problems:
        raise RenderError(f"llama-swap's config doesn't pass its {version} schema ({path}):\n"
                          + "\n".join(f"  {problem}" for problem in problems))


def llama_swap_config(registry: Registry) -> dict:
    check_ports(registry)
    models = {}
    for m in registry.models.values():
        cmd = _one_word_and_nothing_filled_in(m.name, [SPARK_BIN, "launch", m.name, "--", *engine_cmd(m, registry)])
        for role in m.roles:
            if "${" in role:
                raise RenderError(f"{m.name}: role {role!r} holds a ${{…}} llama-swap would fill in, anywhere in its "
                                  "config; a role is a name, and only apiKeys refer to a key")
        models[m.name] = {
            "cmd": " ".join(cmd),
            "proxy": "http://127.0.0.1:${PORT}",
            "checkEndpoint": "/health",
            "ttl": 0,
            "aliases": list(m.roles),
        }
    return {
        "healthCheckTimeout": HEALTH_CHECK_TIMEOUT_S,
        "captureBuffer": 0,
        "globalTTL": 0,
        "startPort": ENGINE_START_PORT,
        "logLevel": "info",
        # Only llama-swap's own lines reach the journal: the engines' output, a refused start's reason (`spark
        # launch`'s stderr) and an engine's crash included, stays in its in-memory buffer, which every restart wipes.
        # v257's values are proxy (its default), upstream, both and none: the enum in its embedded
        # config-schema.json. Dan's decision, 2026-09-28, reversing the same day's "both" before it was deployed:
        # whisper-server logs each upload's file name and its ffmpeg conversion's metadata report, which the journal
        # would keep. Phase 2 revisits it with a check that covers speech.
        "logToStdout": "proxy",
        "apiKeys": [f"${{env.{name}}}" for name in INTERNAL_KEY_ENVS],
        "models": models,
        "routing": {"router": {"use": "group", "settings": {"groups": {"stack": {
            "swap": False, "exclusive": False, "persistent": True, "members": sorted(models)}}}}},
    }


def _only(registry: Registry, what: str, match) -> str:
    names = [m.name for m in registry.models.values() if match(m)]
    if len(names) != 1:
        raise RenderError(f"need exactly one {what}, found {names}")
    return names[0]


def _component(versions: dict[str, Component], name: str) -> Component:
    if name not in versions:
        raise RenderError(f"{name}: not in the versions file, and render needs it")
    return versions[name]


def _image(c: Component) -> str:
    if not c.image or not c.pin:
        raise RenderError(f"{c.name}: image and pin are required to deploy")
    if not c.pin.startswith("sha256:"):  # versions.yaml's git:<40 hex> pins a source build; Compose takes a digest
        raise RenderError(f"{c.name}: an image is pinned by its sha256: digest, not {c.pin}")
    return f"{c.image}:{c.version}@{c.pin}"


def brake_shared(brake: str) -> str:
    """The lines the S05 drill's unit takes from the brake's rendered unit: every line after BRAKE_SHARED, to the end of
    its [Service] section, trailing blank lines left out."""
    lines = brake.splitlines()
    if lines.count(BRAKE_SHARED) != 1:
        raise RenderError(f"{BRAKE_UNIT} needs the line {BRAKE_SHARED!r} once, above the lines its S05 drill shares")
    mark = lines.index(BRAKE_SHARED)
    if [line for line in lines[:mark] if line.startswith("[")][-1:] != ["[Service]"]:
        raise RenderError(f"{BRAKE_UNIT}: the line {BRAKE_SHARED!r} belongs in its [Service] section")
    shared = []
    for line in lines[mark + 1:]:
        if line.startswith("["):
            break
        shared.append(line)
    while shared and not shared[-1]:
        shared.pop()
    return "\n".join(shared)


def check_builds(registry: Registry, versions: dict[str, Component]) -> None:
    """Refuse a model's own llama.cpp build that stack/versions.yaml doesn't name as a llama.cpp component, or names
    by one not marked deployed: a build is pinned like any engine, `spark apply` refuses a deployed component with no
    pin (versions.unpinned), and doctor checks the build against it (Qwen4's, Dan's decision, 2026-12-06). Marked
    otherwise, a build would deploy unpinned, past the seven-day rule (the review of 96a1459)."""
    builds = {c.version: c for c in versions.values() if c.name == "llama.cpp" or c.name.startswith("llama.cpp-")}
    for model in registry.models.values():
        if model.build is None:
            continue
        component = builds.get(model.build)
        if component is None:
            raise RenderError(f"{model.name}: build {model.build} isn't in stack/versions.yaml: add it as a llama.cpp "
                              "component (llama.cpp-<what it's for>), as website/how-to/updates.md says")
        if not component.deployed:
            raise RenderError(f"{model.name}: build {model.build}'s component, {component.name}, must be deployed: "
                              "true, so `spark apply` refuses it until it is pinned")


def render(registry: Registry, versions: dict[str, Component], registry_text: str,
           templates: Path = TEMPLATES) -> dict[str, str]:
    check_budget(registry)
    check_words(registry)
    check_builds(registry, versions)
    fields = {
        "llama_swap_version": _component(versions, "llama-swap").version,
        "llamaswap_listen": LLAMASWAP_LISTEN,
        "open_webui_image": _image(_component(versions, "open-webui")),
        "searxng_image": _image(_component(versions, "searxng")),
        "task_model": _only(registry, "model with the 'small' role", lambda m: "small" in m.roles),
        "embedding_model": _only(registry, "embeddings model", lambda m: m.capability == "embeddings"),
        # By the role since Qwen3-ASR made whisper one transcription model of several (2026-10-23).
        "stt_model": _only(registry, "model with the 'stt' role", lambda m: "stt" in m.roles),
        "notifier_priorities": " ".join(f"{name}={registry.notifications[kind]}"
                                        for name, kind in NOTIFIER_PRIORITIES.items()),
    }
    fields["brake_shared"] = brake_shared((templates / BRAKE_UNIT).read_text().format(**fields))
    config = llama_swap_config(registry)
    check_schema(config, templates)
    files = {
        "llama-swap.yaml": yaml.safe_dump(config, sort_keys=False),
        "models.yaml": registry_text,
        "compose/compose.yaml": (templates / "compose.yaml").read_text().format(**fields),
        "compose/searxng/settings.yml": (templates / "searxng-settings.yml").read_text(),
    }
    for unit in UNITS:
        files[f"systemd/{unit}"] = (templates / unit).read_text().format(**fields)
    return files


def write_atomic(path: Path, data: str | bytes) -> None:
    """Write `path` whole: into a new file in its folder, then renamed over it. A reader sees the old file or the new
    one, never part of one (`spark launch` reads the deployed registry on every load), and a link where the file
    goes is replaced, not written through. A file replaced keeps its mode; a new one gets what an ordinary write
    would give it, 0666 less the umask. Text is encoded as Path.write_text would encode it."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        was = os.lstat(path)
    except FileNotFoundError:
        was = None
    tmp = path.with_name(f".{path.name}.{secrets.token_hex(8)}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o666)
    try:
        with open(fd, "wb" if isinstance(data, bytes) else "w") as f:
            f.write(data)
        if was is not None and stat.S_ISREG(was.st_mode):
            os.chmod(tmp, stat.S_IMODE(was.st_mode) & 0o777)
        os.replace(tmp, path)
    except BaseException:
        tmp.unlink(missing_ok=True)
        raise


def write_tree(files: dict[str, str], out: Path) -> None:
    """Each file under `out`, making its folders, each written whole (write_atomic)."""
    for rel, content in files.items():
        write_atomic(Path(out) / rel, content)


def register(subparsers) -> None:
    p = subparsers.add_parser("render", help="render the deployable config into a directory")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--registry", type=Path, default=Path("stack/models.yaml"))
    p.add_argument("--versions", type=Path, default=Path("stack/versions.yaml"))
    p.set_defaults(func=run)


def _load(what: str, path: Path, load):
    """load(path), or a RenderError that names the file, as `spark launch` does: YAML's own message says only
    "<unicode string>", and a decoding error names no file at all."""
    try:
        return load(path)
    except (OSError, ValueError, yaml.YAMLError, RecursionError) as err:  # RecursionError: YAML nested too deep
        raise RenderError(f"the {what} {path} won't load: {err}") from err


def run(args: argparse.Namespace) -> int:
    registry = _load("registry", args.registry, load_registry)
    versions = _load("versions file", args.versions, load_versions)
    files = render(registry, versions, _load("registry", args.registry, Path.read_text))
    write_tree(files, args.out)
    print(f"render: {len(files)} files → {args.out}")
    for warning in check_budget(registry):  # render() refused the registry on any error, so only the warnings are left
        print(f"render: warning — {warning}")
    return 0
