#!/usr/bin/env python3
"""Offline check of relative links and #anchors in Markdown files.

Part of scripts/ci.sh (shared standard, repository-checks.md sections 2 and 4).
Usage: check_links.py <tree>. Prints one line per broken link.
Exit codes: 0 no broken link, 1 at least one broken link, 2 bad input.

Scope: inline links and images `[text](target)`, reference definitions `[id]: target`,
and HTML `href`/`src` attributes, outside fenced code blocks and inline code. Targets with a
URL scheme (https:, mailto:, ...) are external and not checked. Anchors are checked only for
Markdown targets, using GitHub's heading slugs plus explicit `id`/`name` attributes.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote

FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_ATX = re.compile(r"^ {0,3}#{1,6}[ \t]+(.*?)[ \t]*#*[ \t]*$")
SETEXT = re.compile(r"^ {0,3}(=+|-+)[ \t]*$")
INLINE_CODE = re.compile(r"(`+)(.+?)\1")
INLINE_LINK = re.compile(r"!?\[(?:[^\[\]]|\[[^\[\]]*\])*\]\(\s*(<[^>]*>|[^\s()]*(?:\([^\s()]*\)[^\s()]*)*)")
LINK_END = re.compile(r"\]\(([^()\s]+)\)")
REF_DEF = re.compile(r"^ {0,3}\[[^\]]+\]:\s*(<[^>]*>|\S+)")
HTML_ATTR = re.compile(r"""\b(?:href|src)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
HTML_ID = re.compile(r"""\b(?:id|name)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)
SCHEME = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*:")
MD_LINK_TEXT = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
HTML_TAG = re.compile(r"<[^>]+>")


def prose_lines(text: str) -> list[tuple[int, str]]:
    """Lines outside fenced code blocks, with inline code removed."""
    out: list[tuple[int, str]] = []
    fence: str | None = None
    for number, line in enumerate(text.splitlines(), start=1):
        match = FENCE.match(line)
        if fence is None and match:
            fence = match.group(1)[0] * len(match.group(1))
            continue
        if fence is not None:
            stripped = line.strip()
            if stripped.startswith(fence) and set(stripped) <= {fence[0]}:
                fence = None
            continue
        out.append((number, INLINE_CODE.sub("", line)))
    return out


def github_slug(heading: str) -> str:
    text = MD_LINK_TEXT.sub(r"\1", heading)
    text = HTML_TAG.sub("", text)
    text = text.replace("`", "").strip().lower()
    kept = []
    for char in text:
        category = unicodedata.category(char)
        if char in "-_ " or category[0] in ("L", "N") or category == "Mn":
            kept.append(char)
    return "".join(kept).replace(" ", "-")


def anchors_of(path: Path, cache: dict[Path, set[str]]) -> set[str]:
    if path in cache:
        return cache[path]
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    lines = prose_lines(path.read_text(encoding="utf-8"))
    previous = ""
    for _, line in lines:
        heading = None
        match = HEADING_ATX.match(line)
        if match:
            heading = match.group(1)
        elif SETEXT.match(line) and previous.strip():
            heading = previous.strip()
        if heading is not None:
            slug = github_slug(heading)
            seen = counts.get(slug, 0)
            anchors.add(slug if seen == 0 else f"{slug}-{seen}")
            counts[slug] = seen + 1
        anchors.update(HTML_ID.findall(line))
        previous = line
    cache[path] = anchors
    return anchors


def targets(line: str) -> list[str]:
    found = [m.group(1) for m in INLINE_LINK.finditer(line)]
    ref = REF_DEF.match(line)
    if ref:
        found.append(ref.group(1))
    found.extend(HTML_ATTR.findall(line))
    # A link whose text is wrapped over two lines has only its `](target)` part on this line.
    found.extend(t for t in LINK_END.findall(line) if t not in found)
    return [t[1:-1] if t.startswith("<") and t.endswith(">") else t for t in found]


def main(argv: list[str]) -> int:
    if len(argv) != 2 or not Path(argv[1]).is_dir():
        print("usage: check_links.py <tree>")
        return 2
    root = Path(argv[1]).resolve()
    cache: dict[Path, set[str]] = {}
    problems: list[str] = []
    for source in sorted(root.rglob("*.md")):
        if ".git" in source.relative_to(root).parts:
            continue
        rel_source = source.relative_to(root).as_posix()
        for number, line in prose_lines(source.read_text(encoding="utf-8")):
            for target in targets(line):
                if not target or SCHEME.match(target):
                    continue
                path_part, _, anchor = target.partition("#")
                path_part = unquote(path_part.split("?", 1)[0])
                if path_part.startswith("/"):
                    resolved = (root / path_part.lstrip("/")).resolve()
                elif path_part:
                    resolved = (source.parent / path_part).resolve()
                else:
                    resolved = source
                where = f"{rel_source}:{number}: {target}"
                if resolved != root and root not in resolved.parents:
                    problems.append(f"{where} (outside the repository)")
                    continue
                if not resolved.exists():
                    problems.append(f"{where} (missing file)")
                    continue
                if anchor and resolved.is_file() and resolved.suffix.lower() == ".md":
                    if unquote(anchor).lower() not in {
                        a.lower() for a in anchors_of(resolved, cache)
                    }:
                        problems.append(f"{where} (missing anchor)")
    for problem in problems:
        print(problem)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
