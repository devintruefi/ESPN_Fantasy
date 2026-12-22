#!/usr/bin/env python3
"""Keeps Claude's instructions for a project small and in working order.

Everything counted here loads at the start of every Claude session, so it costs
usage each time and crowds out the task. Long text belongs in a file CLAUDE.md
names by path, in a skill, or in a .claude/rules/ file with a `paths:` block.

    python3 scripts/check_claude_setup.py [folder]
"""
import json
import re
import sys
from pathlib import Path

LIMIT = 50_000    # bytes loaded at the start of every session
WARN = 30_000
MAX_LINES = 200   # CLAUDE.md
MAX_DEPTH = 5     # how deep Claude Code follows @imports

FENCE = re.compile(r"^(```|~~~).*?^\1", re.M | re.S)
IMPORT = re.compile(r"(?:^|(?<=\s))@([~\w./-]+)")


def imports(text):
    text = re.sub(r"`[^`\n]*`", "", FENCE.sub("", text))
    return [m.rstrip(".") for m in IMPORT.findall(text)]


def loaded_files(root):
    """Every file Claude reads at the start of a session: {path: bytes}."""
    found, missing = {}, []

    def visit(path, depth):
        path = path.resolve()
        if path in found:
            return
        text = path.read_text(encoding="utf-8", errors="replace")
        found[path] = len(text.encode())
        if depth < MAX_DEPTH:
            for name in imports(text):
                target = Path(name).expanduser() if name.startswith("~") else path.parent / name
                if target.is_file():
                    visit(target, depth + 1)
                elif "/" in name and target.suffix:
                    missing.append(f"{path.name} imports @{name}, which isn't there")

    for name in ("CLAUDE.md", ".claude/CLAUDE.md"):
        if (root / name).is_file():
            visit(root / name, 0)
    for rule in sorted((root / ".claude/rules").rglob("*.md")):
        head = re.match(r"---\n(.*?)\n---", rule.read_text(encoding="utf-8", errors="replace"), re.S)
        if not (head and re.search(r"^paths:", head[1], re.M)):
            visit(rule, 0)
    return found, missing


def check(root):
    root = Path(root).resolve()
    files, warns = loaded_files(root)
    fails = []
    if not files:
        return ["there is no CLAUDE.md"], warns, 0

    total = sum(files.values())
    if total > WARN:
        biggest = sorted(files.items(), key=lambda f: -f[1])[:3]
        names = ", ".join(f"{p.relative_to(root) if p.is_relative_to(root) else p} {n // 1000} KB" for p, n in biggest)
        line = f"{total // 1000} KB loads at the start of every session (limit {LIMIT // 1000} KB). Biggest: {names}"
        (fails if total > LIMIT else warns).append(line)

    guide = root / "CLAUDE.md"
    if guide.is_file() and (n := len(guide.read_text(encoding="utf-8").splitlines())) > MAX_LINES:
        warns.append(f"CLAUDE.md is {n} lines (aim for under {MAX_LINES})")

    settings = root / ".claude/settings.json"
    if settings.is_file():
        try:
            json.loads(settings.read_text(encoding="utf-8"))
        except ValueError as e:
            fails.append(f".claude/settings.json isn't valid JSON, so none of it applies: {e}")

    for folder in sorted(p for p in (root / ".claude/skills").glob("*") if p.is_dir()):
        skill = folder / "SKILL.md"
        text = skill.read_text(encoding="utf-8", errors="replace") if skill.is_file() else ""
        head = re.match(r"---\n(.*?)\n---", text, re.S)
        if not (head and re.search(r"^description:\s*\S", head[1], re.M)):
            fails.append(f".claude/skills/{folder.name} has no SKILL.md with a description, so it never fires")
    return fails, warns, total


if __name__ == "__main__":
    fails, warns, total = check(sys.argv[1] if len(sys.argv) > 1 else ".")
    for line in warns:
        print("WARN ", line)
    for line in fails:
        print("FAIL ", line)
    print(f"Claude setup: {total // 1000} KB at session start, {len(fails)} failed, {len(warns)} warnings")
    sys.exit(bool(fails))
