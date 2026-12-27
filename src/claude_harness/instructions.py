"""Resolve the CLAUDE.md memory chain the way Claude Code loads it.

Claude Code reads every memory file from the repository root down to the
working folder, so each directory can contribute several files: CLAUDE.md,
.claude/CLAUDE.md and the personal, untracked CLAUDE.local.md. Files can pull
in others with ``@path`` imports. The harness mirrors that order, resolves
imports inside the project, and enforces a byte budget so instructions stay
short enough to be followed.
"""

import os
import re
from pathlib import Path

from .workspace import safe

PROJECT_FILES = ["CLAUDE.md", ".claude/CLAUDE.md"]
LOCAL_FILE = "CLAUDE.local.md"
IMPORT = re.compile(r"(?:^|(?<=\s))@((?:~/|\.{1,2}/)?[\w.\-/]+)")
FENCE = re.compile(r"^\s*(```|~~~)")
MAX_DEPTH = 5


def home():
    return Path(os.getenv("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))


def imports(body):
    """Return @path references outside code fences and inline code."""
    found = []
    fenced = False
    for line in body.splitlines():
        if FENCE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        line = re.sub(r"`[^`]*`", "", line)
        found += [m for m in IMPORT.findall(line) if "/" in m or "." in m]
    return found


def expand(root, path, label, result, depth, personal_root=None):
    body = path.read_text()
    result[label] = body
    if depth >= MAX_DEPTH:
        return
    for ref in imports(body):
        if ref.startswith("~/"):
            # Home imports are personal. Load them only for the personal view.
            if personal_root is None:
                continue
            target = (Path.home() / ref[2:]).resolve()
            key = ref
        else:
            target = (path.parent / ref).resolve()
            if target.is_relative_to(root):
                key = target.relative_to(root).as_posix()
            elif personal_root and target.is_relative_to(personal_root):
                key = "~/.claude/" + target.relative_to(personal_root).as_posix()
            else:
                raise ValueError(f"import outside project: {ref} in {label}")
        if key in result:
            continue
        if not target.is_file() or target.is_symlink():
            raise ValueError(f"missing import {ref} in {label}")
        expand(root, target, key, result, depth + 1, personal_root)


def discover(root, folder=".", settings=None, personal=False, local=False):
    """Return {label: text} in load order: personal, then root to folder.

    ``local`` includes untracked CLAUDE.local.md files. The API runner never
    sets it, so personal notes stay on the developer's machine.
    """
    options: dict = settings or {}
    root = root.resolve()
    target = (root / folder).resolve()
    parts = target.relative_to(root).parts
    if target.exists() and not target.is_dir():
        raise ValueError("missing instruction directory")
    dirs = [root]
    for part in parts:
        dirs.append(dirs[-1] / part)
    fallbacks = options.get("fallback_filenames", [])
    for n in fallbacks:
        if Path(n).name != n:
            raise ValueError("fallback must be a filename")
    result: dict[str, str] = {}
    home_root = home().resolve() if personal else None
    if home_root:
        p = home_root / "CLAUDE.md"
        if p.is_file() and p.read_text().strip():
            expand(root, p, "~/.claude/CLAUDE.md", result, 0, home_root)
    for d in dirs:
        if not d.exists():
            continue
        names = PROJECT_FILES + ([LOCAL_FILE] if local else [])
        found = False
        for n in names:
            p = safe(d, n)
            if p.exists() and p.read_text().strip():
                found = True
                expand(root, p, p.relative_to(root).as_posix(), result, 0, home_root)
        if not found:
            for n in fallbacks:
                p = safe(d, n)
                if p.exists() and p.read_text().strip():
                    expand(
                        root, p, p.relative_to(root).as_posix(), result, 0, home_root
                    )
                    break
    if sum(len(x.encode()) for x in result.values()) > options.get("max_bytes", 40000):
        raise ValueError(
            "instruction budget exceeded: move detail into skills or linked docs, "
            "or raise instructions.max_bytes"
        )
    return result
