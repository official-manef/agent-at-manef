# Shared cores and project instances

The optional schema-2 [manifest](../examples/scoped/instances.json) adds a local context interface. Keep [workspace.json](../examples/scoped/workspace.json) and any legacy agent descriptors at v1. A workspace owner reviews one map. The engine never follows reporting lines, Markdown links or directory parents to add permissions or dependencies.

```mermaid
flowchart TD
  M["instances.json"] --> B["frontend-booking"]
  M --> C["frontend-catalog"]
  B --> F["Frontend Expert"]
  C --> F
  B --> X["Booking overlay"]
  C --> Y["Catalog overlay"]
  X --> D["Booking decision"]
  Y --> E["Catalog decision"]
  F --> R["Rules and methods"]
```

## Contract

- Each core has a stable **id** and explicitly listed Markdown **resources**. The required resource ID is `charter`. Instance rows add **core_agent_id**, **project_id** and resources including the required `context` ID. One instance per exact project and core pair. Role means core ID. No implicit fallback. A project without a role or instance is insufficient.
- Paths are `cores/<folder>/<path>` and `instances/<folder>/<path>`. Each optional folder slug defaults to its row ID. Folder identity stays with the row ID. A resource ID is the stable row ID plus its local ID, separated by a slash. Change the locator and move the existing file under owner review to rename it. Keep aliases in the knowledge graph. An old locator or alias never selects a context.
- Lowercase ASCII slugs and portable lowercase Markdown locators are deliberate. Case and Unicode variants cannot select neighbors. The engine validates the routing keys globally and validates resource lists and content only for selected layers. Each layer supports 240 resources, each file up to 1 MiB, both layers together up to 32 MiB. The map has its own 1 MiB limit. Keep sensitive labels out of the common map. Separate permission domains require separate workspaces.
- A reviewed local mirror may carry an optional resource `origin` with `provider` set to `drive`, plus opaque `file_id` and `revision` strings. These are provenance assertions. A local hash only proves the bytes read. Mirrors refuse saves. No provider access, account check or atomic remote comparison is implemented.
- A stable workspace ID belongs to one workspace. Issue a new ID for independent copies. Only owners change the map, move files or assign new IDs. A writable map is a trust boundary. File checks cannot authenticate the mapping.

## Use

From a checkout run these commands. Installed users may replace `python -m agent_at_manef` with `agent-at-manef`.

```sh
python -m agent_at_manef context list --workspace examples/scoped --instance frontend-booking
python -m agent_at_manef context inspect --workspace examples/scoped --project booking --role frontend
python -m agent_at_manef context resolve --workspace examples/scoped --instance frontend-booking
python -m agent_at_manef context get --workspace examples/scoped --instance frontend-booking --path design.md
python -m agent_at_manef context get --workspace examples/scoped --instance frontend-booking --layer core --path charter.md
python -m agent_at_manef context render --workspace examples/scoped --instance frontend-booking --target ../booking-snapshot
```

The equivalent library entry point is `agent_ssot.context.request("resolve", "examples/scoped", instance="frontend-booking")`. Exceptions inherit from ordinary local I/O and validation errors. Use the CLI for redacted JSON at a process boundary.

List and inspect return scoped metadata. Get returns only the requested record and its UTF-8 content with original line endings. All read the selected closure to prove completeness. Each response identifies the workspace, core and applicable project and instance. Resources carry a locator, stable ID, size, source and SHA-256. The engine hashes sorted metadata with the raw-byte digests per layer. The effective revision binds both layers to their selected identities. Unrelated rows are excluded. The shared map is parsed on each pass, so cost grows with map size plus selected bytes. Sibling content is never traversed.

Request fresh context before every task or material decision. Use `--known-revision` on resolve only if the host holds the exact complete prior result. A match returns `not_modified` and an empty list. A mismatch returns a full replacement, including any changed notes. The host can compare per-ID digests for a delta. Without proof request the full result. Loading a new result into a live session is a host action.

## Writes and recovery

Copy the example to a dedicated temporary folder before editing. Create a reviewed, nonempty UTF-8 Markdown (.md) file outside the workspace. Replace the uppercase variables below with digest values from the appropriate fresh get. See the [offline walkthrough](../skills/agent-at-manef/README.md) for a fully runnable synthetic edit.

```sh
python -m agent_at_manef context save --workspace ../demo --instance frontend-booking --path design.md --from-file ../reviewed.md --expected-sha256 FILE_SHA --expected-revision EFFECTIVE_SHA
python -m agent_at_manef context save-core --workspace ../demo --core-owner frontend --path charter.md --from-file ../reviewed-core.md --expected-sha256 CHARTER_SHA
```

Review the preview. Add `--apply` only for that approved scope. The save receipt describes the previous generation and candidate digest. Resolve again after writing. A guarded no-op writes no content. Use `ABSENT` only to fill a vacant, predeclared slot in an existing folder. Ordinary reads fail while a required file is missing. Add a new slot through reviewed map maintenance. For save-core the optional expected revision is the core_revision from a scoped get. The core-owner selector is an explicit declaration. Verify actual authority separately.

Two complete reads detect drift, including edits preserving mtime and size. The local writer takes an exclusive cooperative lock, rechecks the map and selected bytes, then replaces one file atomically. Creation uses an exclusive hard link followed by removal of the staging name. Unsupported filesystems fail closed. A crash may leave a lock or staging file. Inspect ownership and recovery copies manually. Readers return an error during contention. Re-read after bounded retry. Uncooperative last-instant writers, hostile same-user processes, crash durability and an editor changing files after the final read require host controls.

Render and reconcile both create fresh snapshots only. Use a new target outside all sources and indexed knowledge folders. The hidden scope receipt binds the snapshot to the selected generation. Never import history, modify the generated copy or combine it with an old runtime target. Activation, authority, credentials and source backups stay separate.

The legacy reader refuses the extension and reserved roots. V1 backups cannot silently omit v2. Restore accepts only its existing v1 archive contract. Keep separate owner-managed recovery copies for extended workspaces. To migrate, prepare a new workspace in isolation, review exact core and overlay assignments, inspect the map with list, resolve each instance and preview rendering. Keep the original intact. Legacy team validation can still read the whole team. Its project view now emits only the owner descriptor, charter and requested card.

Success uses UTF-8 JSON on stdout. Failures use redacted JSON on stderr. Codes are 1 for invalid data, scope or I/O, 2 for usage, 3 for conflict, 4 for incomplete context and 5 for unsupported backends. Some simultaneous lock races can return a refusal before the file is opened. Never treat an error as a deletion. The pattern checks cannot guarantee removal of personal data. Inspect every export.

Run `python scripts/benchmark_context.py --repeats 20` for fresh-process and warm timings, hash and read costs, unrelated opens and unchanged response size. The comparison is a one-pass in-memory copy and hash of all files. Cold measurements include interpreter startup with OS caching. No model or network is used.
