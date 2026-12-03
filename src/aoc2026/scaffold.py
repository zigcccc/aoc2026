"""Setting up a day: solution stub, input, puzzle text and examples."""

import importlib.resources
import json
import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from aocd.examples import Example as AocdExample
from aocd.examples import Page
from aocd.models import Puzzle, User
from bs4 import BeautifulSoup
from markdownify import markdownify

from aoc2026.examples import EXAMPLES_FILE, Example, append_examples
from aoc2026.paths import PACKAGE_DIR, day_dir

TEMPLATE = PACKAGE_DIR / "template_solution.py.txt"


class ScaffoldError(Exception):
    pass


@dataclass
class InitResult:
    directory: Path
    created_solution: bool
    curated: bool  # examples come from aocd's hand-curated locators, not a guess
    added: dict[int, list[Example]] = field(default_factory=dict)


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


def is_curated(year: int, day: int) -> bool:
    """Does the installed aocd-example-parser know where this puzzle's examples are?

    Its "reference" parser relies on locators written by hand for each puzzle and shipped in a
    release a few hours after unlock. Before that it guesses: first <pre> is the input, last
    <code> is the answer, which is often wrong (2026 day 3 got "#####").
    """
    resource = importlib.resources.files("aocd_example_parser") / "examples.json"
    return f"{year}/{day:02d}" in json.loads(resource.read_text(encoding="utf-8"))


def _curated_examples(found: list[AocdExample], part: int) -> list[Example]:
    def answer(ex: AocdExample) -> str | None:
        return ex.answer_a if part == 1 else ex.answer_b

    return [
        Example(input=ex.input_data, expected=answer(ex) or "", params=dict(ex.extra or {}))
        for ex in found
        if answer(ex)
    ]


def _plausible_answer(answer: str | None, blocks: list[str]) -> bool:
    """AoC answers are a single token, never a line of an example grid."""
    if not answer or any(ch.isspace() for ch in answer):
        return False
    return not any(answer in block.splitlines() for block in blocks)


def _guessed_examples(page: Page, found: list[AocdExample], part: int) -> list[Example]:
    """Every <pre> block of the part as an example, with blank (skipped) answers.

    aocd's fallback pairs the first <pre> with the last <code>. That's only trusted when the part
    has a single example block and the answer looks like one: with several blocks the last <code>
    usually belongs to another example (2026 day 2), and answers written as words ("one square",
    2026 day 3) can't be found at all. A blank answer is safer than a wrong one.
    """
    a_pre = [block.rstrip("\r\n") for block in page.a_pre]
    b_pre = [block.rstrip("\r\n") for block in page.b_pre] if page.article_b else []
    blocks = (b_pre or a_pre) if part == 2 else a_pre  # part 2 often reuses part 1's examples
    guess = None
    if len(blocks) == 1 and found and found[0].input_data == blocks[0]:
        guess = found[0].answer_a if part == 1 else found[0].answer_b
    if not _plausible_answer(guess, a_pre + b_pre):
        guess = None
    return [Example(input=block, expected=guess or "") for block in blocks]


def init_day(
    user: User,
    year: int,
    day: int,
    part: int,
    wait: bool = False,
    refresh_examples: bool = False,
) -> InitResult:
    puzzle = Puzzle(year=year, day=day, user=user)
    wait_for_unlock(puzzle, wait)
    if part == 2 and not puzzle.answered_a:
        raise ScaffoldError(f"Part 1 of day {day} isn't solved yet, so part 2 isn't visible.")

    # First, so the page is fetched once (refetched if part 2 has just been unlocked) and
    # everything below reads aocd's cache.
    found = puzzle.examples
    html = _prose_html(puzzle)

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

    (directory / "puzzle.md").write_text(prose_to_markdown(puzzle, html), encoding="utf-8")

    curated = is_curated(year, day)
    page = Page.from_raw(html=html)
    if refresh_examples:
        (directory / EXAMPLES_FILE).unlink(missing_ok=True)
        parts = [1, 2] if page.article_b else [1]
    else:
        parts = [part]

    result = InitResult(directory, created_solution, curated)
    for p in parts:
        if curated:
            new, note = _curated_examples(found, p), None
        else:
            new = _guessed_examples(page, found, p)
            note = (
                f"part{p}: GUESSED, aocd has no curated examples for this day yet. Check every "
                "expected value against puzzle.md; blank ones are skipped."
            )
        result.added[p] = append_examples(day, p, new or [Example("", "")], note=note)
    return result
