"""Optional team conventions over a normal v1 workspace. No runtime or network access."""
from __future__ import annotations

from datetime import date
from pathlib import Path, PurePosixPath
from types import MappingProxyType
import re

from . import core


def _note(data, owner, kind=None):
    """Check the template's small, flat header format, without interpreting YAML."""
    lines = data.decode("utf-8").splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise core.Refusal("Team notes require a bounded header")
    end = lines.index("---", 1)
    fields = {}
    for line in lines[1:end]:
        key, sep, value = line.partition(": ")
        if not sep or not re.fullmatch(r"[a-z][a-z0-9_-]*", key) or key in fields or not value.strip():
            raise core.Refusal("Use unique, flat team note fields")
        fields[key] = value.strip()
    required = {"title", "type", "owner", "sensitivity", "created", "updated", "tags", "ai-first"}
    if not required <= fields.keys() or fields["owner"] != owner or fields["ai-first"] != "true":
        raise core.Refusal("Review required fields and scope owner")
    if kind and fields["type"] != kind:
        raise core.Refusal("Wrong note type")
    if fields["sensitivity"] not in ("public", "internal", "restricted"):
        raise core.Refusal("Unknown note sensitivity")
    if owner == "shared" and fields["sensitivity"] == "restricted":
        raise core.Refusal("Restricted notes cannot be shared")
    for key in ("created", "updated"):
        if date.fromisoformat(fields[key]).isoformat() != fields[key]:
            raise core.Refusal("Expected calendar date")
    if fields["created"] > fields["updated"]:
        raise core.Refusal("Invalid note chronology")
    headings = ("## Untuk agent berikutnya", "## For the next agent")
    body = lines[end + 1:]
    index = next((i for i, line in enumerate(body) if line in headings), None)
    intro = next((line.strip() for line in body[index + 1:] if line.strip()), "") if index is not None else ""
    if not intro or intro.startswith("#"):
        raise core.Refusal("Missing orientation for next agent")


def _index(files, agents, root):
    """An owner's ID is a reporting edge, never a grant of the owner's files."""
    if core.slug(root) in agents or root == "shared" or "shared" in agents:
        raise core.Refusal("Root and shared scope must be distinct from agents")
    parents = {aid: core.slug(agent["owner"]) for aid, agent in sorted(agents.items())}
    reached = {root}
    for aid in parents:
        path = set()
        node = aid
        while node not in reached:
            if node in path or node not in parents:
                raise core.Refusal("Unresolved or cyclic reporting line")
            path.add(node)
            node = parents[node]
        reached.update(path)

    projects = {}
    for name, data in sorted(files.items()):
        parts = PurePosixPath(name).parts
        if not name.endswith(".md"):
            continue
        if parts[0] != "agents":
            _note(data, "shared")
            continue
        aid = parts[1]
        if parts[2] == "projects":
            if len(parts) != 4:
                raise core.Refusal("Use one project card per slug")
            project = core.slug(parts[3][:-3])
            if project in projects:
                raise core.Refusal("Project has multiple owners")
            projects[project] = aid
            _note(data, aid, "project")
        elif parts[2:] != ("AGENT.md",):
            _note(data, aid, "context" if parts[2:] == ("context.md",) else None)
    return parents, projects


def init(target, apply=False):
    """Install only the reviewed synthetic template, never a user-selected directory."""
    if type(apply) is not bool:
        raise core.Refusal("Use an explicit boolean")
    source, files, agents = core.load_workspace(Path(__file__).parent / "templates" / "team")
    _index(files, agents, "pemilik")
    return core.fresh(core.separate(target, source), files, apply)


def inspect(workspace, root, project=None):
    _, files, agents = core.load_workspace(workspace)
    parents, projects = _index(files, agents, root)
    result = {"ok": True, "root": root, "permissions_verified": False}
    if project is None:
        return {**result, "reports_to": parents, "projects": projects}
    if core.slug(project) not in projects:
        raise core.Refusal("Unknown project")
    owner = projects[project]
    line = [owner]
    while line[-1] != root:
        line.append(parents[line[-1]])
    return {**result, "project": project, "owner": owner, "reporting_line": line}


def select_view(workspace, root, target, agents=None, project=None):
    """Resolve one role on the same bytes that will be rendered."""
    snapshot = core.snapshot(workspace)
    _, projects = _index(snapshot.files, snapshot.agents, root)
    if project is not None:
        if agents is not None or core.slug(project) not in projects:
            raise core.Refusal("Select a registered project or an agent")
        owner = projects[project]
        agents = [owner]
        # Legacy roles have no declared reusable methods. Exclude all implicit folders.
        prefix = f"agents/{owner}/"
        names = ("agent.json", "AGENT.md", f"projects/{project}.md")
        files = {prefix + n: snapshot.files[prefix + n] for n in names}
        scope = core.digest(core.json_bytes([str(snapshot.root), owner, project]))
        snapshot = core.WorkspaceSnapshot(snapshot.root, MappingProxyType(files),
                                          MappingProxyType({owner: snapshot.agents[owner]}), scope)
    if not agents or len(agents) != 1 or agents[0] not in snapshot.agents:
        raise core.Refusal("Choose one team role per view")
    dest = core.separate(target, snapshot.root)
    state = core.get_state(dest)
    if dest.exists() and not state["files"] and any(dest.iterdir()):
        raise core.Refusal("Use a dedicated destination")
    for name in state["files"]:
        parts = PurePosixPath(name).parts
        if ((parts[0] == "agents" and parts[1] != agents[0])
                or (parts[0] == ".claude" and PurePosixPath(name).stem != agents[0])):
            raise core.Refusal("A different role used this target")
    return snapshot, agents


def _evidence(value):
    fields = {"revision", "file_revision", "environment", "passed", "failed"}
    if type(value) is not dict or set(value) != fields:
        raise core.Refusal("Incomplete evidence")
    for key in ("revision", "file_revision", "environment"):
        if not isinstance(value[key], str) or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9._-]{0,127}", value[key]):
            raise core.Refusal("Use short evidence identifiers")
    for key in ("passed", "failed"):
        if type(value[key]) is not int or not 0 <= value[key] <= 2**53 - 1:
            raise core.Refusal("Invalid test count")
    return value


def handoff(workspace, root, file, acknowledge=None):
    """Compare two declared observations without echoing text or granting authority."""
    _, files, agents = core.load_workspace(workspace)
    _, projects = _index(files, agents, root)
    draft = core.obj(core.read(Path(file)))
    keys = {"schema_version", "task_id", "project", "from", "to", "task", "next_step", "reported", "observed"}
    if (type(draft) is not dict or set(draft) != keys
            or type(draft["schema_version"]) is not int or draft["schema_version"] != 1):
        raise core.Refusal("Invalid handoff format")
    core.checked(core.json_bytes(draft))
    core.slug(draft["task_id"])
    if core.slug(draft["project"]) not in projects:
        raise core.Refusal("Unknown handoff project")
    for key in ("from", "to"):
        if core.slug(draft[key]) not in agents:
            raise core.Refusal("Unknown participant")
    if draft["from"] == draft["to"]:
        raise core.Refusal("Choose two distinct agents")
    for key, limit in (("task", 100), ("next_step", 200)):
        value = draft[key]
        if not isinstance(value, str) or not value.strip() or len(value) > limit:
            raise core.Refusal("Use a bounded task and next action")

    sent, seen = (_evidence(draft[k]) for k in ("reported", "observed"))
    if (sent["failed"] or seen["failed"] or not sent["passed"]
            or sent["passed"] != seen["passed"] or sent["environment"] != seen["environment"]):
        decision = "conflict"
    elif sent["revision"] != seen["revision"] or sent["file_revision"] != seen["file_revision"]:
        decision = "file-changed"
    else:
        decision = "safe"
    # A receipt is about this exact draft and context. Never persist an approval bit.
    snapshot = core.digest(core.json_bytes({
        "draft": draft, "root": root, "context": {n: core.digest(d) for n, d in files.items()}
    }))
    if acknowledge is not None and (decision != "safe" or acknowledge != snapshot):
        raise core.Refusal("Acknowledge only a current matching inspection")
    return {"ok": decision == "safe", "decision": decision, "owner": projects[draft["project"]],
            "inspection": snapshot, "acknowledged": acknowledge is not None,
            "evidence_verified": False, "release_authorized": False}
