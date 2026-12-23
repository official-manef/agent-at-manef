"""UTF-8 context protocol for shell and script consumers."""
import argparse
import sys

from . import context, core


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise context.Problem("arguments")


def parse(argv):
    p = Parser(prog="agent-at-manef context", allow_abbrev=False)
    sub = p.add_subparsers(dest="action", required=True)
    for action in ("resolve", "get", "list", "inspect", "render", "reconcile", "save", "save-core"):
        cmd = sub.add_parser(action, allow_abbrev=False)
        cmd.add_argument("--workspace", required=True)
        cmd.add_argument("--backend", default="local")
        if action == "save-core":
            cmd.add_argument("--core-owner", required=True, help="Explicit core ID after owner review")
        else:
            cmd.add_argument("--instance")
            cmd.add_argument("--project")
            cmd.add_argument("--role", help="Exact core ID with --project")
        if action in ("get", "save", "save-core"):
            cmd.add_argument("--path", required=True)
        if action == "get":
            cmd.add_argument("--layer", choices=("core", "overlay"), default="overlay")
        if action == "resolve":
            cmd.add_argument("--known-revision")
        if action in ("render", "reconcile"):
            cmd.add_argument("--target", required=True)
        if action in ("save", "save-core"):
            cmd.add_argument("--from-file", required=True)
            cmd.add_argument("--expected-sha256", required=True)
            cmd.add_argument("--expected-revision")
        if action in ("save", "save-core", "render", "reconcile"):
            cmd.add_argument("--apply", action="store_true")
    options = [x.split("=")[0] for x in argv if x.startswith("--")]
    context.require(len(options) == len(set(options)), "arguments")
    return vars(p.parse_args(argv))


def main(argv):
    try:
        result = context.request(**parse(argv))
    except context.Problem as exc:
        code = str(exc)
    except core.LockConflict:
        code = "conflict"
    except FileNotFoundError:
        code = "incomplete"
    except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        code = "invalid"
    else:
        sys.stdout.buffer.write(core.json_bytes(result))
        return 0
    sys.stderr.buffer.write(core.json_bytes({"ok": False, "error": code}))
    return {"arguments": 2, "conflict": 3, "incomplete": 4, "unsupported_backend": 5}.get(code, 1)
