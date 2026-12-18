#!/usr/bin/env python3
"""Scan notes/ for HTML files and write notes.json for the home page.

For each note it records:
  - title:   the page's <title> (falls back to the file name)
  - summary: the page's <meta name="description"> (optional)
  - subject: the first folder under notes/ ("General" if the file sits directly in notes/)
  - updated: date of the last git commit that touched the file (falls back to file mtime)

Run it from the repository root:  python3 scripts/build_index.py
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES_DIR = ROOT / "notes"
OUTPUT = ROOT / "notes.json"

TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
META_RE = re.compile(r"<meta\b[^>]*>", re.IGNORECASE)
ATTR_RE = re.compile(r'([a-zA-Z-]+)\s*=\s*("([^"]*)"|\'([^\']*)\')')


def clean(text: str) -> str:
    return " ".join(html.unescape(text).split())


def read_meta(source: str) -> tuple[str | None, str | None]:
    title = None
    match = TITLE_RE.search(source)
    if match:
        title = clean(re.sub(r"<[^>]+>", "", match.group(1))) or None

    summary = None
    for tag in META_RE.findall(source):
        attrs = {m[0].lower(): (m[2] or m[3]) for m in ATTR_RE.findall(tag)}
        if attrs.get("name", "").lower() == "description" and attrs.get("content"):
            summary = clean(attrs["content"])
            break
    return title, summary


def last_updated(path: Path) -> str:
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%cI", "--", str(path)],
            cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.strip()
        if out:
            return out[:10]
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass
    return dt.date.fromtimestamp(path.stat().st_mtime).isoformat()


def pretty_name(stem: str) -> str:
    return re.sub(r"[-_]+", " ", stem).strip().capitalize() or stem


def main() -> None:
    notes = []
    for path in sorted(NOTES_DIR.rglob("*.html")):
        rel = path.relative_to(ROOT)
        parts = path.relative_to(NOTES_DIR).parts
        subject = pretty_name(parts[0]) if len(parts) > 1 else "General"
        source = path.read_text(encoding="utf-8", errors="replace")
        title, summary = read_meta(source)
        notes.append({
            "title": title or pretty_name(path.stem),
            "summary": summary or "",
            "subject": subject,
            "path": rel.as_posix(),
            "updated": last_updated(path),
        })

    notes.sort(key=lambda n: (n["subject"].lower(), n["title"].lower()))
    OUTPUT.write_text(json.dumps(notes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Indexed {len(notes)} note(s) -> {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
