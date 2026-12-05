#!/usr/bin/env python3
"""Validate docs/agent-manifest.json against the skill's rules (stdlib only).

Usage: python3 validate_manifest.py <manifest.json> [--guide <AGENT_GUIDE.md>]
Exit 0 = valid, 1 = problems found, 2 = unreadable input.
"""
import json
import re
import sys

REQUIRED = ["app", "app_version", "schema_version", "agent_level", "guide",
            "commands", "exit_codes", "error_codes", "security", "human_only", "mcp", "sdk"]
KINDS = {"read", "write"}


def check(m):
    errs = []
    for k in REQUIRED:
        if k not in m:
            errs.append(f"missing key: {k}")
    if errs:
        return errs
    if not isinstance(m["agent_level"], int) or not 0 <= m["agent_level"] <= 4:
        errs.append("agent_level must be an integer 0-4")
    if not isinstance(m["schema_version"], int) or m["schema_version"] < 1:
        errs.append("schema_version must be an integer >= 1")
    names = set()
    has_write = False
    for i, c in enumerate(m["commands"]):
        n = c.get("name")
        where = f"commands[{i}]({n})"
        if not n:
            errs.append(f"commands[{i}]: missing name")
            continue
        if n in names:
            errs.append(f"{where}: duplicate name")
        names.add(n)
        if c.get("kind") not in KINDS:
            errs.append(f"{where}: kind must be read or write")
        if not c.get("json"):
            errs.append(f"{where}: json must be true")
        if c.get("kind") == "write":
            has_write = True
            if "destructive" not in c:
                errs.append(f"{where}: write command needs 'destructive'")
            if "dry_run" not in c:
                errs.append(f"{where}: write command needs 'dry_run'")
            if c.get("destructive"):
                if not c.get("dry_run"):
                    errs.append(f"{where}: destructive command must support dry_run")
                if not c.get("requires_yes"):
                    errs.append(f"{where}: destructive command must set requires_yes")
        elif c.get("destructive"):
            errs.append(f"{where}: read command cannot be destructive")
    lvl = m["agent_level"]
    if lvl >= 1 and not ({"status", "list"} & names):
        errs.append("level >= 1 needs at least status or list")
    if lvl >= 2 and not has_write:
        errs.append("level >= 2 needs at least one write command")
    if lvl >= 3 and "verify" not in names:
        errs.append("level >= 3 needs a verify command")
    if lvl >= 4 and not m["security"].get("audit_log"):
        errs.append("level 4 needs security.audit_log = true")
    sec = m["security"]
    if sec.get("default_scope") not in (None, "read"):
        errs.append("security.default_scope should be 'read'")
    if "scopes" not in sec:
        errs.append("security.scopes missing")
    for h in m["human_only"]:
        if not h.get("operation") or not h.get("reason"):
            errs.append("human_only entries need operation and reason")
    mcp = m["mcp"]
    if mcp.get("available"):
        for k in ("transport", "endpoint"):
            if not mcp.get(k):
                errs.append(f"mcp.available is true but mcp.{k} is empty")
        if mcp.get("tools_generated_from") not in ("cli-schema", "mapping-table"):
            errs.append("mcp.tools_generated_from must be cli-schema or mapping-table")
    if m["sdk"].get("available") and not m["sdk"].get("language"):
        errs.append("sdk.available is true but sdk.language is empty")
    return errs


def check_guide(m, path):
    try:
        text = open(path, encoding="utf-8").read()
    except OSError as e:
        return [f"cannot read guide: {e}"]
    errs = []
    for c in m["commands"]:
        if not re.search(r"`%s\b" % re.escape(c["name"]), text):
            errs.append(f"guide does not mention command: {c['name']}")
    return errs


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    try:
        m = json.load(open(argv[0], encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"cannot read manifest: {e}")
        return 2
    errs = check(m)
    if not errs and "--guide" in argv:
        errs += check_guide(m, argv[argv.index("--guide") + 1])
    if errs:
        print("INVALID")
        for e in errs:
            print(f"- {e}")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
