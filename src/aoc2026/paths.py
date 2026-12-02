"""Where things live in the repo."""

from pathlib import Path

YEAR = 2026

PACKAGE_DIR = Path(__file__).resolve().parent
DAYS_DIR = PACKAGE_DIR / "days"
REPO_ROOT = PACKAGE_DIR.parents[1]
TESTS_FILE = REPO_ROOT / "tests" / "test_days.py"


def day_name(day: int) -> str:
    return f"day{day:02d}"


def day_dir(day: int) -> Path:
    return DAYS_DIR / day_name(day)


def existing_days() -> list[int]:
    """Days that have been scaffolded (have a solution.py)."""
    return sorted(
        int(path.name.removeprefix("day"))
        for path in DAYS_DIR.glob("day[0-9][0-9]")
        if (path / "solution.py").is_file()
    )
