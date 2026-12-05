"""Turn the ``[Unreleased]`` CHANGELOG section into a release section, in place.

Usage: python scripts/changelog_release.py 0.5.0 2026-12-20

Run by the Release workflow on the release-please pull request: ``## [Unreleased]`` keeps
its heading (now empty) and its notes move under ``## [0.5.0] - 2026-12-20``. Running it
again for the same version only refreshes the date. Exits non-zero if ``[Unreleased]``
is missing or empty, so a release cannot go out without notes.
"""

import re
import sys
from pathlib import Path

CHANGELOG = Path(__file__).resolve().parent.parent / "CHANGELOG.md"

UNRELEASED = re.compile(r"^## \[Unreleased\][^\n]*\n(.*?)(?=^## \[|\Z)", re.M | re.S)


def release(version: str, date: str, changelog: str) -> str:
    """Return ``changelog`` with the ``[Unreleased]`` notes moved to a ``version`` section.

    Raises:
        ValueError: If there is no ``[Unreleased]`` section, or neither it nor an existing
            ``version`` section has notes.
    """
    existing = re.compile(rf"^## \[{re.escape(version)}\][^\n]*$", re.M)
    if existing.search(changelog):
        # Already done on an earlier run: refresh the date only.
        return existing.sub(f"## [{version}] - {date}", changelog, count=1)
    match = UNRELEASED.search(changelog)
    if match is None:
        raise ValueError("CHANGELOG.md has no [Unreleased] section")
    notes = match[1].strip()
    if not notes:
        raise ValueError("CHANGELOG.md [Unreleased] section is empty")
    rest = changelog[match.end() :]
    section = f"## [Unreleased]\n\n## [{version}] - {date}\n\n{notes}\n" + ("\n" if rest else "")
    return changelog[: match.start()] + section + rest


def main() -> None:
    """Rewrite CHANGELOG.md for the version and date given as arguments."""
    version, date = sys.argv[1].removeprefix("v"), sys.argv[2]
    try:
        text = release(version, date, CHANGELOG.read_text(encoding="utf-8"))
    except ValueError as exc:
        sys.exit(str(exc))
    CHANGELOG.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
