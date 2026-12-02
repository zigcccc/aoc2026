"""Setting up a day: solution stub, input, puzzle text and examples."""

import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from aocd.examples import Example as AocdExample
from aocd.models import Puzzle, User
from bs4 import BeautifulSoup
from markdownify import markdownify

from aoc2026.examples import Example, append_examples
from aoc2026.paths import PACKAGE_DIR, day_dir

TEMPLATE = PACKAGE_DIR / "template_solution.py.txt"


class ScaffoldError(Exception):
    pass


@dataclass
class InitResult:
    directory: Path
    created_solution: bool
    added: list[Example]
    found_any: bool


def last_day(year: int) -> int:
    """2025 onwards has 12 days, earlier years 25."""
    return 12 if year >= 2025 else 25


def is_final_day(year: int, day: int) -> bool:
    """The last day has no real part 2: its second star is awarded for all the others."""
    return day == last_day(year)


def wait_for_unlock(puzzle: Puzzle, wait: bool) -> None:
    unlock = puzzle.unlock_time()
    while (remaining := unlock - datetime.now(tz=unlock.tzinfo)).total_seconds() > 0:
        left = str(remaining).split(".")[0]
        if not wait:
            raise ScaffoldError(
                f"Day {puzzle.day} unlocks at {unlock:%Y-%m-%d %H:%M} (in {left}). "
                "Pass --wait to wait for it."
            )
        print(f"\rDay {puzzle.day} unlocks in {left} ", end="", flush=True)
        time.sleep(min(1.0, remaining.total_seconds()))
    if wait:
        print()
        time.sleep(2)  # give the server a moment after unlock


def _prose_html(puzzle: Puzzle) -> str:
    # aocd's cached puzzle page; has part 2 once part 1 is solved.
    html: str = puzzle._get_prose()  # type: ignore[no-untyped-call]
    return html


def prose_to_markdown(puzzle: Puzzle, html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    sections = [
        markdownify(str(article), heading_style="ATX").strip()
        for article in soup.find_all("article", class_="day-desc")
    ]
    answers = [p.get_text() for p in soup.find_all("p") if "Your puzzle answer was" in p.get_text()]
    parts = [f"<!-- {puzzle.url} -->", *sections]
    if answers:
        parts.append("\n".join(f"> {a}" for a in answers))
    return "\n\n".join(parts) + "\n"


def _examples_for_part(found: list[AocdExample], part: int) -> list[Example]:
    def answer(ex: AocdExample) -> str | None:
        return ex.answer_a if part == 1 else ex.answer_b

    with_answers = [ex for ex in found if answer(ex)]
    chosen = with_answers or found[:1]  # keep an input to fill in by hand if no answer was found
    return [
        Example(input=ex.input_data, expected=answer(ex) or "", params=dict(ex.extra or {}))
        for ex in chosen
    ]


def init_day(user: User, year: int, day: int, part: int, wait: bool = False) -> InitResult:
    puzzle = Puzzle(year=year, day=day, user=user)
    wait_for_unlock(puzzle, wait)
    if part == 2 and not puzzle.answered_a:
        raise ScaffoldError(f"Part 1 of day {day} isn't solved yet, so part 2 isn't visible.")

    # First, so the page is fetched once (refetched if part 2 has just been unlocked) and
    # everything below reads aocd's cache.
    found = puzzle.examples

    directory = day_dir(day)
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "__init__.py").touch()

    solution = directory / "solution.py"
    created_solution = not solution.exists()
    if created_solution:
        template = TEMPLATE.read_text(encoding="utf-8")
        solution.write_text(
            template.format(year=year, day=day, title=puzzle.title, url=puzzle.url),
            encoding="utf-8",
        )

    input_file = directory / "input.txt"
    if not input_file.exists():
        input_file.write_text(puzzle.input_data, encoding="utf-8")

    (directory / "puzzle.md").write_text(
        prose_to_markdown(puzzle, _prose_html(puzzle)), encoding="utf-8"
    )

    new = _examples_for_part(found, part) or [Example(input="", expected="")]
    added = append_examples(day, part, new)
    return InitResult(directory, created_solution, added, found_any=bool(found))
