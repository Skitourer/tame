import importlib.util
from pathlib import Path
from types import ModuleType

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "changelog_release.py"


def load() -> ModuleType:
    spec = importlib.util.spec_from_file_location("changelog_release", SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CHANGELOG = """# Changelog

## [Unreleased]

### Added

- C

## [0.1.0] - 2026-12-01

- A
"""

RELEASED = """# Changelog

## [Unreleased]

## [0.2.0] - 2026-12-20

### Added

- C

## [0.1.0] - 2026-12-01

- A
"""


def test_unreleased_notes_move_to_the_version() -> None:
    assert load().release("0.2.0", "2026-12-20", CHANGELOG) == RELEASED


def test_second_run_refreshes_the_date_only() -> None:
    again = load().release("0.2.0", "2026-12-24", RELEASED)
    assert again == RELEASED.replace("2026-12-20", "2026-12-24")


def test_last_section_keeps_one_final_newline() -> None:
    text = "# Changelog\n\n## [Unreleased]\n\n- A\n"
    out = load().release("0.1.0", "2026-12-01", text)
    assert out == "# Changelog\n\n## [Unreleased]\n\n## [0.1.0] - 2026-12-01\n\n- A\n"


@pytest.mark.parametrize(
    "text", ["# Changelog\n\n## [0.1.0] - 2026-12-01\n\n- A\n", "## [Unreleased]\n\n"]
)
def test_missing_or_empty_unreleased_is_an_error(text: str) -> None:
    with pytest.raises(ValueError):
        load().release("0.2.0", "2026-12-20", text)


def test_main_rewrites_the_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = load()
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text(CHANGELOG, encoding="utf-8")
    monkeypatch.setattr(script, "CHANGELOG", changelog)
    monkeypatch.setattr("sys.argv", ["changelog_release.py", "v0.2.0", "2026-12-20"])
    script.main()
    assert changelog.read_text(encoding="utf-8") == RELEASED


def test_main_exits_on_error(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    script = load()
    changelog = tmp_path / "CHANGELOG.md"
    changelog.write_text("# Changelog\n", encoding="utf-8")
    monkeypatch.setattr(script, "CHANGELOG", changelog)
    monkeypatch.setattr("sys.argv", ["changelog_release.py", "0.2.0", "2026-12-20"])
    with pytest.raises(SystemExit):
        script.main()
