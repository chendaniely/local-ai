---
title: "OpenCode and Hermes Agent on the Mac"
description: "The Spark's models in OpenCode and Hermes Agent: one command writes both providers from the registry, with your key by reference."
---

*(Added 2026-10-14, with the `spark clients opencode` and `spark clients hermes` generators.)*

[Pi, the coding agent](pi.md) sets up what all [the harnesses](../architecture.qmd#harnesses)
share: your shell exports `SPARK_API_KEY`, and `make tunnel` forwards the Spark's models to
`127.0.0.1:9100`. This page adds OpenCode and Hermes Agent to that. Both reach the Spark the way
Pi does, through the tunnel, with the key by reference, never written into their files.

*(Changed 2026-10-23, Task 44h.)* OpenCode and Hermes each have a key of their own, so the usage
meter can tell them apart from Pi, which keeps `SPARK_API_KEY`. OpenCode's is `SPARK_OPENCODE_KEY`
and Hermes's `SPARK_HERMES_KEY`. Make them (next section) before `make clients`, or the two
clients send an empty key. The Spark accepts the two new keys only after the usage meter's deploy (Task 44l), so
until then `make clients` with the new defaults makes OpenCode and Hermes get 401s; point them back with
`--key-env SPARK_API_KEY` ([rolling back](#rolling-back-to-phase-1) shows the commands). *(Since 2026-11-12 the Spark
accepts both: Task 44l's Step 1, run just after its deploy.)*

## 0. Make their keys

Do these in order, once per client. The commands are OpenCode's; for Hermes use
`SPARK_HERMES_KEY` and a key name of your own for it in the Spark's lists.

1. **On the Mac,** make the key in `~/.secrets`. The `grep` counts the lines that set it; run the
   `printf` only if it prints `0`, since a second line would replace the first one's value:

   ```bash
   grep -c '^export SPARK_OPENCODE_KEY=' ~/.secrets
   ```

   ```bash
   printf 'export SPARK_OPENCODE_KEY=%s\n' "$(openssl rand -hex 32)" >> ~/.secrets
   ```

2. **On the Mac,** send the Spark only the key's digest, never the key:

   ```bash
   ( . ~/.secrets; printf '%s' "$SPARK_OPENCODE_KEY" | shasum -a 256 | cut -d' ' -f1 ) | ssh brightroar 'umask 077; cat > ~/.spark-digest-in'
   ```

3. **On the Spark,** add the digest to the digests file with the digest-only command in
   [Secret files](secret-files.md) (step 19, "a key can also reach the Spark as its digest alone"),
   which checks the copy is 64 hex characters. Then add the key's line to the key list as step 20
   does, with the group `dan` and a label Pi's retry list won't match (none with `503`, `timeout`
   or `rate limit` in it), and follow its restart steps (`make restart-front`).

4. **On the Mac,** the shell you made the key in never read it. Open a new terminal, then check
   that the variable is exported, which prints only `True` or `False`, never the key (if it prints
   `False`, the key's line is missing from your secrets file, or lacks `export`):

   ```bash
   python3 -c "import os; print(bool(os.environ.get('SPARK_OPENCODE_KEY')))"
   ```

   Then check the key without it touching a command line. Put the front's URL where
   `<front URL>` is; it should print `200`, and `401` means the Spark doesn't know the key yet:

   ```bash
   printf 'Authorization: Bearer %s\n' "$SPARK_OPENCODE_KEY" | curl -s -o /dev/null -w '%{http_code}\n' -H @- <front URL>/v1/models
   ```

5. **On the Mac,** only then write the providers, with `make clients` as the next section does.

The two key list ids you chose in step 3 are private (the key list's names never go in this repo),
so add those ids to the denylist on both machines (`~/.config/local-ai/denylist`), by hand. Don't
add the variable names `SPARK_OPENCODE_KEY` and `SPARK_HERMES_KEY`, or the words `opencode` and
`hermes`: these docs contain them, so the leak hook and the pre-push scan would fail on the repo's
own files.

## 1. Write the providers

**On the Mac**, from your clone of this repo:

```bash
make clients
```

It writes the `spark` provider for Pi, OpenCode and Hermes from the registry: each chat model by its
real name, with its context window; and since 2026-10-19 Posit Assistant's `openai-compatible`
provider too ([Posit Assistant on the Mac](posit-assistant.md)). For one harness alone:
`make clients-pi`, `make clients-opencode`, `make clients-hermes` or `make clients-posit`.
Each keeps everything else in its file, keeps the
previous file beside it as a `.bak` with the same permissions, and says which.

- **opencode:** `~/.config/opencode/opencode.json`, provider `spark`, key `{env:SPARK_OPENCODE_KEY}`.
  Each model gets its context and output limits, so opencode knows how much context is left, and
  the reasoning efforts it can be sent (below, under *opencode's reasoning effort*). A
  config with comments in it (JSONC) is refused, not rewritten: then copy the provider in by hand
  from what `uv run --frozen --project spark spark clients opencode` prints.
- **Hermes:** `~/.hermes/config.yaml`, under `providers.spark`, with `key_env: SPARK_HERMES_KEY`.
  Hermes keeps the default model it had. The file is rewritten from its settings, so comments in it
  don't survive; the `.bak` keeps them. If Hermes's own `model` block reaches the Spark too, its
  `base_url` the front's tunnel URL with a `key_env` of its own, that `key_env` becomes
  `SPARK_HERMES_KEY` as well, and `make clients` says so, naming the variable it replaced. A
  `base_url` elsewhere, the by-hand coder's port among them, keeps its key. *(Added 2026-11-12, after
  the usage meter's deploy: until then the command left that block alone. Dan's had `provider:
  custom`, the tunnel URL and `key_env: SPARK_API_KEY`, so Hermes's default model went on sending
  Pi's key, and its usage counted under Pi's, until he fixed it by hand.)*

## 2. Pick a model

- **opencode:** `/model`, then a `spark/…` model, such as `spark/qwen3.8-27b`.
- **Hermes:** `/model custom:spark:qwen3.8-27b` in a chat. To make a Spark model Hermes's default
  instead, **on the Mac**, from your clone:

  ```bash
  uv run --frozen --project spark spark clients hermes --write --default qwen3.8-27b
  ```

The tunnel has to be open while you use them: `make tunnel` in a spare terminal.

**Hermes's reasoning effort.** Hermes sends its own reasoning effort with every request, and
Qwen3.8's chat template takes only `xhigh`, its default, `medium` and `low`: anything else, such as
Hermes's `max` or `ultra`, comes back as an error 500 naming the effort. So `make clients` sets
`xhigh` for each Spark model, under `agent.reasoning_overrides` in Hermes's config, and your other
providers keep your global setting. For quicker, shorter thinking in one session, `/reasoning
medium` or `/reasoning low`; leave out `--global`, which would change it for every provider.

**opencode's reasoning effort.** opencode gives each model a list of efforts to pick from and sends
the one you pick. For a provider like this one its own list is `low`, `medium` and `high`, and
Qwen3.8's template refuses `high`: `Error: Unexpected reasoning effort high`. So `make clients` gives
each Spark model its own list, `low`, `medium` and `xhigh`, which replaces opencode's. **Default**
sends no effort at all, and the template then uses its own default, `xhigh`, the most thinking: so
*default* and `xhigh` are the same. Gemma's template ignores the effort. *(Added 2026-10-14, checked
with opencode 2.0.25 against a stand-in server that recorded what each choice sent: `high` is now
refused inside opencode, before anything is sent.)* *(2026-12-06, with Qwen4 on the `qwen4` branch, not
yet deployed: Qwen4's template takes `xhigh`, `high`, `low` and `off`, and refuses `medium`, so `make
clients` gives its three sizes `low`, `high` and `xhigh`, and there **Default** means `high`, its
template's default, not `xhigh`. Every other model keeps the list above.)*

## If opencode says Unauthorized, or that the Spark doesn't know the key

opencode 2 runs one **background service**, and every opencode window you open hands its requests
to it. The service has the environment it started with. A key you added to `~/.secrets` after it
started isn't in it, so opencode sends an empty key, and the Spark answers 401: opencode shows
`Error: Unauthorized`. A new terminal doesn't help, because the new window uses the same old
service. Restarting the service from a shell that has the key does.

*(Added 2026-11-12.)* Since the front (2026-10-16) the 401 reads `Error: That API key isn't one the
Spark knows.`, then which key to check, not `Unauthorized`. And the key needn't be new: an opencode
command that finds the service slow to answer starts another, and if an app opened from the Dock ran
that command, the new service has no key. Seen 2026-11-12 with opencode 2.2.7: Obsidian's OpenCode
plugin ran `opencode api get` about every 1.5 s and kept replacing the service with one that had no
`SPARK_API_KEY`, once only 2½ minutes after a restart, while the same key worked from a terminal. So
the restart holds only once nothing like that is running: the plugin was uninstalled, and the
restart after that held. *(Later the same day the usage meter's deploy gave OpenCode a key of its
own: its variable is now `SPARK_OPENCODE_KEY`, and the same goes for it.)*

**On the Mac**, in a terminal opened after the key went into `~/.secrets`:

```bash
opencode service restart
```

Then start `opencode` again. Other opencode windows were using the old service: start one again if it
stops answering. `opencode service status` shows the service's address when it's running, and
`opencode --standalone` runs one window with a private service of its own, leaving the shared one
alone. *(Seen 2026-10-14: the service had started that morning, before the fast coder's key was
made, and a new terminal still got 401 until the restart.)*

## If Hermes says 401

The key is wrong or missing. Hermes reads `SPARK_HERMES_KEY` from its environment, so start it from a
shell that exports it. **On the Mac**, check it without showing it; this prints `True` only when the
variable is exported, not merely set, and never the value *(corrected 2026-10-23: this said Pi's page had the check
with this name, but Pi's page checks `SPARK_API_KEY`)*:

```bash
python3 -c "import os; print(bool(os.environ.get('SPARK_HERMES_KEY')))"
```

An earlier version of
`make clients` wrote a placeholder line, `SPARK_API_KEY=your-llama-swap-key-here`, into Hermes's `.env` file, and
Hermes sends that instead of your key. `make clients` now says if that line is still there: delete
that one line in your editor. The file holds your other keys, so don't print it.

## Rolling back to Phase 1

Phase 1's llama-swap doesn't know the new keys. After [the rollback](deploy.md), **on the Mac**,
put both clients back on `SPARK_API_KEY`. These are also the commands to run before Task 44l's deploy, while the box
knows only that one key *(deployed 2026-11-12, so now they are the rollback's alone)*. The second also puts Hermes's
own `model` block back on `SPARK_API_KEY`, if it reaches the Spark:

```bash
uv run --frozen --project spark spark clients opencode --write --key-env SPARK_API_KEY
```

```bash
uv run --frozen --project spark spark clients hermes --write --key-env SPARK_API_KEY
```

Then restart both: `opencode service restart`, and start Hermes again from a shell that exports
`SPARK_API_KEY`.

## Not for Claude

Claude Code and Claude Desktop never use these providers: the repo's first rule keeps the Claude
path untouched.
