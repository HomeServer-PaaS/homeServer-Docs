#!/usr/bin/env python3
"""Validate repository Markdown files and their relative file links."""

from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
CONFLICT = re.compile(r"^(?:<<<<<<< |=======\s*$|>>>>>>> )", re.MULTILINE)


def main() -> int:
    errors = []
    documents = sorted(ROOT.rglob("*.md"))
    if not documents:
        errors.append("No Markdown files found")

    for document in documents:
        text = document.read_text(encoding="utf-8")
        relative = document.relative_to(ROOT)
        if not text.strip():
            errors.append(f"{relative}: empty document")
        if CONFLICT.search(text):
            errors.append(f"{relative}: unresolved merge conflict")

        for match in LINK.finditer(text):
            destination = match.group(1).strip().split(maxsplit=1)[0].strip("<>")
            parsed = urlsplit(destination)
            if parsed.scheme or parsed.netloc or not parsed.path:
                continue
            target = (document.parent / unquote(parsed.path)).resolve()
            if not target.is_relative_to(ROOT) or not target.is_file():
                line = text.count("\n", 0, match.start()) + 1
                errors.append(f"{relative}:{line}: missing local link: {destination}")

    if errors:
        for error in errors:
            print(error)
        return 1

    print(f"Validated {len(documents)} Markdown files and local links")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
