# Getting started

[README](../README.md) · [Migration](migration.md) · [CLI reference](cli.md)

## 1. Separate tooling from your context

Clone this public toolkit. Keep your own agent workspace in a separate private directory or private repository. A public fork is suitable for improving generic code; it is not a safe default place for your personal agent knowledge.

The CLI needs Python 3.10 or newer. It uses only the Python standard library. Commands below run from the toolkit checkout; alternatively install that source with `python -m pip install -e .` and use the `agent-ssot` command. No PyPI release is assumed.

```sh
python --version
python -m agent_at_manef --help
python -m agent_at_manef init --target ../my-agent-context
python -m agent_at_manef init --target ../my-agent-context --apply
python -m agent_at_manef doctor --workspace ../my-agent-context
```

The preview returns JSON and leaves the requested destination absent. The apply creates `workspace.json`, a fictional researcher charter/descriptor/context and shared operating rules. Doctor returns `ok: true`, the canonical agent IDs and file count. It does not check accounts or a running model.

On Windows use `py -3` in place of `python` when needed. In PowerShell, enter examples with shell line continuations as a single line. Use normal absolute or relative paths, not a path to an existing global `.hermes`, `.codex` or `.claude` directory. On macOS/Linux `python3` may be the correct command.

## 2. Define a real role deliberately

Edit the researcher files or add another identity. Choose a stable lowercase ID, one accountable owner and a bounded mission.

```sh
python -m agent_at_manef new --workspace ../my-agent-context --id writer --name Writer --owner editorial --mission "Draft source-backed documentation for review"
python -m agent_at_manef new --workspace ../my-agent-context --id writer --name Writer --owner editorial --mission "Draft source-backed documentation for review" --apply
```

`--credential-name` may be repeated for verified runtime variable names, never values. There is no automatic Gmail account, provider account, model assignment or parent credential inheritance. See [agent specification](agent-spec.md).

Fill the charter's responsibilities, non-goals and acceptance. Curate project context with dates and source references. Add shared Markdown policies, decisions and procedures only when needed. Empty headings are not complete knowledge.

## 3. Render a platform view

```sh
python -m agent_at_manef render --workspace ../my-agent-context --platform gemini --target ../gemini-view
python -m agent_at_manef render --workspace ../my-agent-context --platform gemini --target ../gemini-view --apply
python -m agent_at_manef verify --target ../gemini-view
```

Use `--agent writer` to select one agent, or repeat it for several. The generated per-agent directory contains its own canonical files plus shared policies/decisions/skills. It does not include unrelated agents' personal context, although shared documents must themselves be appropriately scoped.

Open the generated agent directory in the actual runtime. Follow [platform instructions](platforms.md). A filesystem output is not a native application registration, process, or account login.

## 4. Accept before using for consequential work

Ask the agent to identify its owner, mission, scope, sources, unresolved context, and permitted actions. Perform one authorized read-only service test, then one bounded task. Start a second session and verify the same identity/context and required state. Record results using [acceptance](acceptance.md).

If the platform has no filesystem, load reviewed files through its authorized connector or attachment interface and report context-loaded mode. Never claim a local install occurred in a chat-only surface.

## 5. Update an existing installation

A change on main does not update an installed package, extracted skill or generated view. Identify which copy your host actually uses. The same version string can describe different source revisions.

1. Keep the existing private canonical workspace and a reviewed, separate recovery copy. Use the [v1 backup workflow](backup-restore.md) only for v1; extended schema-2 workspaces need a separate owner-managed recovery copy.
2. Prepare a fresh tool-only checkout at the exact reviewed commit of the verified repository. Do not switch repository owners during an unverified transfer, reset local work, or put private context in the public checkout. Record `git rev-parse HEAD`, `python -m agent_at_manef --version` and `python -m agent_at_manef capabilities` from the new checkout. Capabilities is a declaration, not a live runtime check.
3. For the source CLI, run from that checkout. If your host uses an installed Python command, use a fresh isolated environment and the approved source-install method, `python -m pip install -e .`, or install an exact verified wheel prepared from that revision. Check the installed command outside the checkout; do not assume the package is published to a registry. Keep the prior environment until acceptance.
4. For the [portable skill](../skills/agent-at-manef/README.md), build from reviewed committed code with `python scripts/build_skill.py --output ../context-updated.zip` (choose a new output), or obtain the exact approved archive. Verify its trusted SHA-256 before extracting to a new directory. In the extraction, compare `python -I scripts/context.py --receipt` against the approved commit, tree and context schema. Load the new skill in the actual host; keep the old extraction until acceptance.
5. Refresh the selected output only. For an existing v1 view, preview `python -m agent_at_manef reconcile --workspace ../my-agent-context --platform codex --target ../my-codex-agents` with your original selection. Review the plan, stop on conflicts, repeat with `--apply` only when approved, then run `python -m agent_at_manef verify --target ../my-codex-agents`. For schema 2, [resolve fresh](scoped-context.md) using `python -m agent_at_manef context resolve --workspace ../my-scoped-context --instance frontend-booking`, then preview `python -m agent_at_manef context render --workspace ../my-scoped-context --instance frontend-booking --target ../booking-snapshot-next`. Review the preview, repeat with `--apply` only when approved, then explicitly load the fresh snapshot in the host. Never recycle the old snapshot or use v1 init/backup for an extended workspace.

Use your own approved paths and platform. Confirm the actual host loaded the new version and correct scoped context in a new session, then perform the [acceptance checks](acceptance.md). No automatic login, native profile installation, provider setup or model changes occur.
