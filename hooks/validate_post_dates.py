#!/usr/bin/env python3
"""Pre-commit hook: ensure post filename date matches front matter date."""

import re
import sys
from pathlib import Path

DATE_PATTERN = re.compile(r"^(\d{4}-\d{2}-\d{2})-")
FRONT_MATTER_PATTERN = re.compile(r"^---\s*\n(.*?)\n---", re.DOTALL)
DATE_SCALAR_PATTERN = re.compile(r"^date:\s*(\d{4}-\d{2}-\d{2})\s*$", re.MULTILINE)
DATE_DICT_PATTERN = re.compile(
    r"^date:\s*\n(?:(?:[ \t]+\S.*\n))*?[ \t]+created:\s*(\d{4}-\d{2}-\d{2})\s*$",
    re.MULTILINE,
)


def extract_front_matter_date(content: str) -> str | None:
    """Return the post date from front matter.

    Supports both the scalar form (``date: 2026-06-22``) and the dict form
    used by the Material blog plugin (``date: {created, updated}``).
    """
    fm_match = FRONT_MATTER_PATTERN.match(content)
    if not fm_match:
        return None

    front_matter = fm_match.group(1)

    m = DATE_SCALAR_PATTERN.search(front_matter)
    if m:
        return m.group(1)

    m = DATE_DICT_PATTERN.search(front_matter)
    if m:
        return m.group(1)

    return None


def validate_post(filepath: Path) -> list[str]:
    errors = []
    filename = filepath.name

    # Extract date from filename
    filename_match = DATE_PATTERN.match(filename)
    if not filename_match:
        return errors  # Skip files that don't match the date-slug pattern

    filename_date = filename_match.group(1)

    # Extract date from front matter
    content = filepath.read_text(encoding="utf-8")
    frontmatter_date = extract_front_matter_date(content)

    if not frontmatter_date:
        errors.append(f"{filename}: no 'date' found in front matter (expected {filename_date})")
        return errors

    if filename_date != frontmatter_date:
        errors.append(
            f"{filename}: filename date ({filename_date}) != front matter date ({frontmatter_date})"
        )

    return errors


def main():
    # If called by pre-commit, filenames are passed as args
    # If called manually with no args, check all posts
    if len(sys.argv) > 1:
        files = [Path(f) for f in sys.argv[1:]]
    else:
        files = list(Path("docs/posts").glob("*.md"))

    all_errors = []
    for filepath in files:
        all_errors.extend(validate_post(filepath))

    if all_errors:
        print("Date mismatch errors:", file=sys.stderr)
        for error in all_errors:
            print(f"  ❌ {error}", file=sys.stderr)
        sys.exit(1)
    else:
        print("✅ All post dates match.")


if __name__ == "__main__":
    main()
