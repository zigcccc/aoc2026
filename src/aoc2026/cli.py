"""`advent` command: login, init, run, submit."""

import argparse
import sys
import time
from datetime import datetime, timedelta

import pytest
from aocd.exceptions import AocdError
from aocd.models import Puzzle
from aocd.post import submit as aocd_submit
from aocd.utils import AOC_TZ

from aoc2026.auth import AuthError, get_user, login
from aoc2026.examples import load_examples, save_answer
from aoc2026.paths import REPO_ROOT, TESTS_FILE, YEAR, day_dir, day_name
from aoc2026.runner import read_input, solve
from aoc2026.scaffold import ScaffoldError, init_day, is_final_day, last_day


def _day(value: str) -> int:
    day = int(value)
    if not 1 <= day <= 25:
        raise argparse.ArgumentTypeError(f"day must be 1-25, got {value}")
    return day


def _resolve_day(args: argparse.Namespace) -> int:
    day: int | None = args.day_opt or args.day
    if day is None:
        now = datetime.now(tz=AOC_TZ)
        if getattr(args, "wait", False):
            now += timedelta(hours=1)  # just before unlock, mean the day that's about to open
        if now.year != args.year or now.month != 12:
            sys.exit("Which day? e.g. `advent init 3`")
        day = now.day
    if day > last_day(args.year):
        sys.exit(f"{args.year} only has {last_day(args.year)} days.")
    return day


def _check_day_exists(day: int) -> None:
    if not (day_dir(day) / "solution.py").is_file():
        sys.exit(f"Day {day} isn't set up yet. Run `uv run advent init {day}` first.")


def _timed_solve(day: int, part: int) -> tuple[str, float] | None:
    data = read_input(day)
    start = time.perf_counter()
    try:
        answer = solve(day, part, data)
    except NotImplementedError:
        return None
    return answer, time.perf_counter() - start


def cmd_login(_: argparse.Namespace) -> None:
    login()


def cmd_init(args: argparse.Namespace) -> None:
    day = _resolve_day(args)
    _setup_day(args.year, day, args.part, wait=args.wait, refresh=args.refresh_examples)


def _setup_day(year: int, day: int, part: int, wait: bool, refresh: bool = False) -> None:
    result = init_day(get_user(), year, day, part, wait=wait, refresh_examples=refresh)
    rel = result.directory.relative_to(REPO_ROOT)
    print(f"Day {day} part {part} ready in {rel}/")
    if result.created_solution:
        print("  solution.py   stub created: write part1() / part2() there")
    print("  puzzle.md     the story")
    print("  input.txt     your input")
    for p, added in result.added.items():
        if not added:
            print(f"  examples.toml part{p}: unchanged (these examples are already there)")
        for ex in added:
            lines = len(ex.input.splitlines())
            expected = repr(ex.expected) if ex.expected else "?? (fill in by hand)"
            params = f", params {ex.params}" if ex.params else ""
            print(f"  examples.toml part{p}: {lines}-line input, expected {expected}{params}")
    if not result.curated:
        print(
            f"\nWARNING: aocd has no curated examples for day {day} yet, so these are GUESSED.\n"
            "Check every expected value in examples.toml against puzzle.md.\n"
            "Curated examples usually ship in an aocd-example-parser release a few hours after\n"
            "unlock. To switch to them later (this replaces examples.toml):\n"
            "  uv lock --upgrade-package aocd-example-parser && uv sync\n"
            f"  uv run advent init {day} --refresh-examples"
        )
    print(f"\nTest with:  uv run pytest -k {day_name(day)}")


def cmd_run(args: argparse.Namespace) -> None:
    day = _resolve_day(args)
    _check_day_exists(day)
    for part in [args.part] if args.part else [1, 2]:
        outcome = _timed_solve(day, part)
        if outcome is None:
            print(f"part {part}: not implemented")
        else:
            answer, seconds = outcome
            print(f"part {part}: {answer}   ({seconds * 1000:.1f} ms)")


def cmd_submit(args: argparse.Namespace) -> None:
    day, part = _resolve_day(args), args.part
    _check_day_exists(day)
    if part == 2 and is_final_day(args.year, day):
        sys.exit("The last day has no part 2 to submit: it's awarded for all the other stars.")

    if any(ex.expected for ex in load_examples(day).get(part, [])):
        print(f"Running the part {part} example tests...")
        keyword = f"{day_name(day)} and part{part} and example"
        code = pytest.main([str(TESTS_FILE), "-q", "--no-header", "-k", keyword])
        if code != pytest.ExitCode.OK:
            sys.exit("Example tests failed. Not submitting.")
    else:
        print(
            f"Warning: no part {part} example in {day_name(day)}/examples.toml has an expected "
            "answer, so nothing was checked."
        )

    outcome = _timed_solve(day, part)
    if outcome is None:
        sys.exit(f"part{part}() isn't implemented yet.")
    answer, seconds = outcome
    print(f"\nDay {day} part {part} answer: {answer}   ({seconds * 1000:.1f} ms)")
    if input("Submit it? [y/N] ").strip().lower() not in {"y", "yes"}:
        return

    user = get_user()
    aocd_submit(
        answer,
        part="a" if part == 1 else "b",
        day=day,
        year=args.year,
        session=user.token,
        reopen=False,
    )
    puzzle = Puzzle(year=args.year, day=day, user=user)
    if getattr(puzzle, "answer_a" if part == 1 else "answer_b", None) != answer:
        return
    save_answer(day, part, answer)
    print("Saved to answers.toml as a regression test.")
    if part == 1 and not is_final_day(args.year, day):
        print("\nFetching part 2...")
        _setup_day(args.year, day, 2, wait=False)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="advent", description=f"Advent of Code {YEAR} helper")
    sub = parser.add_subparsers(dest="command", required=True)

    def add(name: str, help: str, with_day: bool = True) -> argparse.ArgumentParser:
        p = sub.add_parser(name, help=help)
        if with_day:
            p.add_argument("day", nargs="?", type=_day, help="1-25 (default: today in December)")
            p.add_argument(
                "-d", "--day", dest="day_opt", type=_day, help="same as the positional day"
            )
            p.add_argument("--year", type=int, default=YEAR, help=argparse.SUPPRESS)
        return p

    add("login", "read the AoC session cookie from your browser", with_day=False).set_defaults(
        func=cmd_login
    )

    p = add("init", "set up a day: solution stub, input, puzzle.md, examples")
    p.add_argument("-p", "--part", type=int, choices=[1, 2], default=1)
    p.add_argument("--wait", action="store_true", help="wait for the puzzle to unlock")
    p.add_argument(
        "--refresh-examples",
        action="store_true",
        help="rebuild examples.toml for every unlocked part (replaces hand edits)",
    )
    p.set_defaults(func=cmd_init)

    p = add("run", "run your solution on your input")
    p.add_argument("-p", "--part", type=int, choices=[1, 2])
    p.set_defaults(func=cmd_run)

    p = add("submit", "test against the examples, then submit")
    p.add_argument("-p", "--part", type=int, choices=[1, 2], required=True)
    p.set_defaults(func=cmd_submit)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    try:
        args.func(args)
    except (AuthError, ScaffoldError, AocdError) as err:
        sys.exit(f"error: {err}")
    except KeyboardInterrupt:
        sys.exit(130)
