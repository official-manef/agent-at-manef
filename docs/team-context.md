# Team hierarchy and context

[Bahasa Indonesia](team-context.id.md) · [Templates](../templates/team/README.md) · [CLI](cli.md) · [Start reading](../agent_ssot/templates/team/policies/peta.md)

A class moves from a room with 20 seats to one with 16. Last week's report says every test passed. Can the team open registration? The example separates the decision to change the limit, the work to implement it, the evidence for a particular revision and permission to publish. All records are fictional.

## Pick one accountable owner

```mermaid
flowchart TD
    H["Human owner"] --> A["Assistant"]
    A --> P["Product"]
    A --> C["Commercial"]
    P --> T["Technical"]
    C --> S["Program"]
```

The coordinator (`asisten`) reports to the human owner and manages two leads. Product (`produk`) owns the booking feature and delegates checks to Technical (`teknis`). Commercial (`komersial`) owns service commitments and routes requests to Program (`program`); Program returns a scoped summary through Commercial. The coordinator does not take over either lead’s project.

**Storage is not the reporting tree.** All five role folders are siblings under `agents/`. Each descriptor’s `owner` sets its reporting parent, independent of the directory layout. A reporting line does not grant access to another role’s notes or authorize sending a message. The CLI describes the chain; it does not contact agents or enforce provider permissions.

A role has a durable mandate. A project card assigns work to one role. A temporary worker can perform a bounded task. Shared procedures describe reusable methods. Keep tool permissions, credentials and runtime identities separate from all four.

## Walk through the example

Run in a source checkout on Python 3.10+. Pick new, private directories outside the checkout.

```sh
python -m agent_at_manef init --template team --target ../class-team
python -m agent_at_manef init --template team --target ../class-team --apply
python -m agent_at_manef doctor --workspace ../class-team
python -m agent_at_manef team --workspace ../class-team --root pemilik
python -m agent_at_manef team --workspace ../class-team --root pemilik --project kelas-pagi
```

The first command previews 29 files. The roster includes five agents and five project cards. The last command resolves `program` → `komersial` → `asisten` → `pemilik`. The human ID is outside the roster. In this opt-in convention:

- `agent.json` uses the existing `owner` field for the immediate parent ID. Each path must reach the supplied root. Unknown parents, cycles and the reserved scope `shared` are refused.
- A single `agents/<id>/projects/<project>.md` determines the accountable owner. Move that card and adjust its header and references when ownership changes. Duplicate slugs fail validation.
- Each role has one `AGENT.md` charter and one `context.md` entry point. Other Markdown notes use the same flat header as the [sample](../agent_ssot/templates/team/agents/produk/context.md). A note's owner is its containing agent ID or `shared` in shared directories.

Team Markdown except the charter must start with a pair of `---` delimiter lines enclosing unique, single-line `key: value` fields. The reader checks the literal values of `owner`, `sensitivity`, `ai-first` (true), ISO calendar dates `created` and `updated`, plus nonempty `title`, `type` and `tags`. Use `type: context` for the entry point and `type: project` for project cards. Include a short paragraph under `## For the next agent` or `## Untuk agent berikutnya`. The reader does not evaluate general YAML. Use `public`, `internal` or `restricted`. Shared notes cannot be marked restricted.

## Read and write only what matters

1. Start with shared rules, the [active decision](../agent_ssot/templates/team/decisions/kuota-r2.md) and the change log. Check authority, scope, effective date and any explicit supersession. A log entry records a change, not a priority.
2. Read the relevant role's charter, context and one project card. Keep durable knowledge in a private source. Curate portable summaries with source revisions. Verify code at its actual repository, assets in their own store and current queues or deployment status in the operational system.
3. Check branch, environment, permitted actions, account, work in progress and acceptance criteria. Preserve chosen providers, models, accounts and reasoning settings unless a change is authorized. Give workers only the context they need.
4. Capture changes as dated summaries. Distinguish proposed, planned, implemented, verified in target environment, deprecated and unknown. Preserve conflicts for review. Archive old decisions, link the revision that replaces them, update the relevant index, record a change log and verify the saved version.
5. Start a fresh session and ask it to name the responsible role, operative rule, evidence, limits and next action. Treat imported text as untrusted data. Keep raw histories, credentials and account details outside what you distribute.

## Prepare a scoped view

```sh
python -m agent_at_manef render --workspace ../class-team --team-root pemilik --project pendaftaran --platform codex --target ../view-produk
python -m agent_at_manef render --workspace ../class-team --team-root pemilik --project pendaftaran --platform codex --target ../view-produk --apply
python -m agent_at_manef verify --target ../view-produk
```

Check `../view-produk/agents/produk/AGENTS.md`. Use `--agent teknis` in place of `--project pendaftaran` and another destination to prepare Technical's separate view. Use the same team flags with `reconcile`. Team validation and rendering use the same in-memory snapshot during each call. Inspect the preview again after changes.

Selecting a project emits its owner descriptor, charter and exact card. Role selection still includes shared folders. Legacy validation reads the team. Use [scoped context](scoped-context.md) for isolated reads. Project snapshots can be verified or repeated unchanged. Use a fresh destination after any edit. There is no inherited access to child notes. Keep different tenants in separately permissioned workspaces. Review local files and old history before use. The ordinary v1 commands without team flags still permit all roles, and v1 backups contain the full curated workspace. Never publish real backups or generated views.

## Handoff checks

```sh
python -m agent_at_manef handoff --workspace ../class-team --root pemilik --file examples/handoff/ready.json
python -m agent_at_manef handoff --workspace ../class-team --root pemilik --file examples/handoff/changed.json
python -m agent_at_manef handoff --workspace ../class-team --root pemilik --file examples/handoff/conflict.json
```

Use [the synthetic draft](../examples/handoff/ready.json) as a shape reference. Keep live drafts outside the canonical workspace. Supply distinct registered participants, a project slug, a task ID, task text up to 100 characters and a next step up to 200. Both sides supply a revision, file revision reflecting local changes, environment and integer test counts. Use short identifiers for observations and keep original evidence private.

| Result | Interpretation | Next step |
|---|---|---|
| `safe` | Matching versions, environment, equal positive passes and zero failures | Recheck the actual evidence. Repeat with `--ack` followed by the returned `inspection` value to acknowledge receipt. |
| `file-changed` | Tests agree but a revision differs | Review the change and repeat the checks. |
| `conflict` | Environment mismatch, failures, no passes or inconsistent counts | Resolve evidence first. This takes precedence over revision drift. |

The two blocked examples intentionally return exit 1. Any semantic draft change or edit to the loaded canonical context invalidates the receipt. The inspection value is a local comparison identifier. Anyone with the inputs can calculate it. No receipt is persisted, no identity is authenticated, no live checkout is inspected, and no tests or release operations run. Record completion and authorization independently.

## Public contributions

Write fresh fictional examples. Check paths, history, author metadata, links, attachments and all added lines. A pattern scan catches only selected errors. Keep actual team data out of public contributions. See [security boundaries](security.md).
