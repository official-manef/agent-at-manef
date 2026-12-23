"""Explicit local context. A registry selects dependencies, never permissions."""
from __future__ import annotations

from contextlib import nullcontext
import os
from pathlib import Path
import re
import stat
import tempfile
import unicodedata

from . import core


class Problem(core.Refusal):
    """Machine-readable errors without caller-controlled text."""


def require(condition, code="invalid"):
    if not condition:
        raise Problem(code)


def _text(data):
    text = core.checked(data)
    require(text.strip())
    require(not re.search(
        r"(?i)\bbearer\s+[\w.+/=-]{10,}|\b(?:xox[baprs]-|AIza|gh[pousr]_|github_pat_|sk-)[\w-]{12,}"
        r"|(?:access[_-]?token|refresh[_-]?token|api[_-]?key|password|secret)[\"']?\s*[:=]\s*[\"']?[\w+./=-]{8,}"
        r"|-----BEGIN [A-Z ]*PRIVATE KEY-----", text))
    return text


def _stamp(st):
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns, st.st_nlink


def _read(path, stamps=None):
    core.no_links(path)
    st = path.lstat()
    require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1 and st.st_size <= core.MAX_FILE)
    with path.open("rb") as f:
        require(os.path.samestat(st, os.fstat(f.fileno())), "incomplete")
        data = f.read(core.MAX_FILE + 1)
    require(len(data) == st.st_size, "incomplete")
    _text(data)
    if stamps is not None:
        stamps[path] = _stamp(st)
    return data


def _key(name):
    return unicodedata.normalize("NFKC", name).rstrip(" .").casefold()


def _locate(root, name, seen):
    """Match the spelling on disk too, including on case-insensitive hosts."""
    path = root
    for part in core.relative(name).parts:
        core.no_links(path)
        if path not in seen:
            names = {}
            for child in os.listdir(path):
                names.setdefault(_key(child), []).append(child)
            seen[path] = names
        require(seen[path].get(_key(part), [part]) == [part])
        path = path / part
    core.no_links(path)
    return path


def _path(name):
    parts = core.relative(name).parts
    require(len(name) <= 180 and len(parts) <= 6 and name.endswith(".md"))
    require(not core.excluded(name))
    for part in parts:
        require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}(?:\.md)?", part))
        require(not re.search(
            r"private|runtime|session|credential|token|secret|password|cookie|auth|backup|"
            r"service-account|history|transcript|keychain|oauth|^env\b|^id_rsa", part))
    require(all("." not in p for p in parts[:-1]))
    return name


def _index(data):
    m = core.obj(data)
    require(isinstance(m, dict) and set(m) == {"schema_version", "workspace_id", "cores", "instances"})
    require(type(m["schema_version"]) is int and m["schema_version"] == 2)
    workspace = core.slug(m["workspace_id"])
    ids, pairs = set(), set()
    groups = []
    for kind in ("cores", "instances"):
        rows = m[kind]
        require(type(rows) is list and 0 < len(rows) <= 4096)
        entries, folders = {}, set()
        fields = {"id", "resources"}
        if kind == "instances":
            fields.update(("core_agent_id", "project_id"))
        for row in rows:
            require(type(row) is dict and fields <= row.keys() <= fields | {"folder"})
            ident = core.slug(row["id"])
            folder = core.slug(row.get("folder", ident))
            require(ident not in ids and folder not in folders)
            ids.add(ident)
            folders.add(folder)
            if kind == "instances":
                pair = (core.slug(row["project_id"]), core.slug(row["core_agent_id"]))
                require(pair not in pairs and pair[1] in groups[0])
                pairs.add(pair)
            entries[ident] = row
        groups.append(entries)
    return workspace, *groups


def _resources(row, layer):
    notes = row["resources"]
    require(isinstance(notes, list) and 0 < len(notes) <= 240)
    paths, ids = {}, set()
    for note in notes:
        require(type(note) is dict and {"id", "path"} <= note.keys() <= {"id", "path", "origin"})
        if "origin" in note:
            source = note["origin"]
            require(type(source) is dict and set(source) == {"provider", "file_id", "revision"})
            require(source["provider"] == "drive" and all(
                type(v) is str and re.fullmatch(r"[a-zA-Z0-9_-]{1,160}", v) for v in source.values()))
        ident = core.slug(note["id"])
        path = _path(note["path"])
        require(ident not in ids and path not in paths)
        paths[path] = note
        ids.add(ident)
    require(("charter" if layer == "core" else "context") in ids)
    core.path_tree(paths)
    return paths


def _snapshot(root, instance, project, role, owner, creating, writing):
    seen, stamps = {}, {}
    config = core.obj(_read(_locate(root, "workspace.json", seen), stamps))
    require(type(config) is dict and type(config.get("schema_version")) is int and
            config == {"schema_version": 1, "kind": "agent-ssot-workspace"})
    index = _read(_locate(root, "instances.json", seen), stamps)
    workspace, cores, instances = _index(index)
    if owner is not None:
        require(instance is project is role is None and owner in cores, "scope")
        layers = [("core", "cores", cores[owner])]
        binding = {"workspace_id": workspace, "core_agent_id": owner}
    else:
        if instance is None:
            matches = [i for i, r in instances.items()
                       if r["project_id"] == project and r["core_agent_id"] == role]
            require(len(matches) == 1, "scope")
            instance = matches[0]
        require(instance in instances, "scope")
        row = instances[instance]
        require(project in (None, row["project_id"]) and role in (None, row["core_agent_id"]), "scope")
        layers = [("core", "cores", cores[row["core_agent_id"]]), ("overlay", "instances", row)]
        binding = dict(workspace_id=workspace, instance_id=instance,
                       project_id=row["project_id"], core_agent_id=row["core_agent_id"])
    records, revisions, bodies = [], {}, {}
    total = 0
    for layer, directory, row in layers:
        folder = directory + "/" + row.get("folder", row["id"])
        items = []
        for path, note in sorted(_resources(row, layer).items()):
            locator = folder + "/" + path
            target = _locate(root, locator, seen)
            try:
                data = _read(target, stamps)
            except FileNotFoundError:
                require(creating and (layer, path) == writing, "incomplete")
                data = None
            total += len(data or b"")
            require(total <= core.MAX_TOTAL)
            record = dict(id=row["id"] + "/" + note["id"], folder_id=row["id"], layer=layer,
                          path=path, locator=locator, source="local", size=len(data or b""),
                          sha256=core.digest(data) if data is not None else "ABSENT")
            if "origin" in note:
                record["origin"] = note["origin"]
            items.append(record)
            bodies[locator] = data
        records.extend(items)
        revisions[layer + "_revision"] = core.digest(core.json_bytes(items))
    revision = core.digest(core.json_bytes([2, binding, revisions]))
    report = dict(schema_version=2, **binding, **revisions, effective_revision=revision)
    # Compare the complete map between passes, but exclude sibling rows from the receipt.
    require(all(_stamp(path.lstat()) == stamp for path, stamp in stamps.items()), "incomplete")
    return core.digest(index), report, records, bodies


def _publish(path, data, creating, recheck):
    fd, temp = tempfile.mkstemp(prefix=".context-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        recheck()
        if creating:
            # Link into a vacant name atomically. No rename fallback on unsupported hosts.
            try:
                os.link(temp, path)
            except FileExistsError:
                raise Problem("conflict") from None
        else:
            os.replace(temp, path)
    finally:
        Path(temp).unlink(missing_ok=True)


def _hash(value):
    return isinstance(value, str) and bool(re.fullmatch("[0-9a-f]{64}", value))


def request(action, workspace, *, instance=None, project=None, role=None, core_owner=None,
            path=None, layer="overlay", known_revision=None, from_file=None,
            expected_sha256=None, expected_revision=None, apply=False, target=None, backend="local"):
    """Resolve a complete generation. Only save, save-core, render and reconcile can write."""
    saving = action in ("save", "save-core")
    rendering = action in ("render", "reconcile")
    require(saving or rendering or action in ("get", "resolve", "list", "inspect"))
    require(type(apply) is bool and (not apply or saving or rendering))
    require(backend == "local", "unsupported_backend")
    require((action == "save-core") == (core_owner is not None), "scope")
    require(layer in ("core", "overlay") and (action == "get" or layer == "overlay"))
    if action == "save-core":
        layer = "core"
    if saving or action == "get":
        _path(path)
    else:
        require(path is None)
    require(known_revision is None or (action == "resolve" and _hash(known_revision)))
    require(expected_revision is None or (saving and _hash(expected_revision)))
    require((target is not None) == rendering)
    require((from_file is not None) == saving and (expected_sha256 is not None) == saving)
    require(not saving or expected_sha256 == "ABSENT" or _hash(expected_sha256))
    root = core.location(workspace)
    require(root.is_dir(), "incomplete")
    lock = root / core.LOCK
    require(not os.path.lexists(lock), "conflict")

    def read_generation():
        if not apply:
            require(not os.path.lexists(lock), "conflict")
        result = _snapshot(root, instance, project, role, core_owner,
                           expected_sha256 == "ABSENT", (layer, path))
        if not apply:
            require(not os.path.lexists(lock), "conflict")
        return result

    with core.locked(root) if apply else nullcontext():
        initial = read_generation()
        _, report, records, bodies = initial

        def recheck():
            require(read_generation() == initial, "conflict" if saving else "incomplete")

        if saving or action == "get":
            records = [r for r in records if (r["layer"], r["path"]) == (layer, path)]
            require(len(records) == 1, "scope")
        if saving:
            rec = records[0]
            require("origin" not in rec, "unsupported_backend")
            guard = report["core_revision" if core_owner else "effective_revision"]
            require(expected_sha256 == rec["sha256"] and expected_revision in (None, guard), "conflict")
            candidate = core.location(from_file)
            require(root not in candidate.parents and not core.excluded(candidate.name))
            require(candidate.suffix == ".md" and not candidate.name.startswith("."))
            protected = core.PRIVATE_DIRS | {"runtime", ".obsidian", ".aws", ".gnupg", ".config"}
            require(not any(_key(part) in protected for part in candidate.parts))
            data = _read(candidate)
            require(sum(len(b or b"") for b in bodies.values()) - rec["size"] + len(data) <= core.MAX_TOTAL)
            changed = data != bodies[rec["locator"]]
            if apply and changed:
                _publish(root / rec["locator"], data, expected_sha256 == "ABSENT", recheck)
            else:
                recheck()
            return dict(ok=True, mode="apply" if apply else "preview", changed=changed,
                        written=apply and changed, before=report, resource=rec,
                        candidate_sha256=core.digest(data))
        recheck()
        if rendering:
            dest = core.separate(target, root)
            for parent in dest.parents:
                require(_key(parent.name) not in core.PRIVATE_DIRS | {".obsidian", "runtime"})
                require(not any(os.path.lexists(parent / marker) for marker in
                                (".obsidian", ".context-scope.json", core.STATE)))
            files = {r["layer"] + "/" + r["path"]: bodies[r["locator"]] for r in records}
            files[".context-scope.json"] = core.json_bytes(dict(**report, resources=records))
            core.fresh(dest, files, apply)
            return dict(ok=True, mode="apply" if apply else "preview", **report, resources=records)
        unchanged = known_revision == report["effective_revision"]
        if not unchanged and action in ("resolve", "get"):
            records = [dict(r, content=bodies[r["locator"]].decode("utf-8")) for r in records]
        return dict(ok=True, **report, not_modified=unchanged, resources=[] if unchanged else records)
