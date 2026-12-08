"""One test per example in every days/dayNN/examples.toml, plus accepted answers.

Ids look like `day01-part1-example0` and `day01-part1-answer`, so select with e.g.
`uv run pytest -k day01` or `uv run pytest -k "day01 and part2"`.
"""

import pytest

from aoc2026.examples import Example, load_answers, load_examples
from aoc2026.paths import day_dir, day_name, existing_days
from aoc2026.runner import accepted_params, get_solver, read_input, solve


def _example_cases() -> list[object]:
    return [
        pytest.param(day, part, example, id=f"{day_name(day)}-part{part}-example{i}")
        for day in existing_days()
        for part, examples in load_examples(day).items()
        for i, example in enumerate(examples)
    ]


def _answer_cases() -> list[object]:
    return [
        pytest.param(day, part, answer, id=f"{day_name(day)}-part{part}-answer")
        for day in existing_days()
        for part, answer in load_answers(day).items()
    ]


def _solve(day: int, part: int, data: str, params: dict[str, object] | None = None) -> str:
    try:
        return solve(day, part, data, params)
    except NotImplementedError:
        pytest.skip(f"part{part}() not implemented yet")


@pytest.mark.parametrize(("day", "part", "example"), _example_cases())
def test_example(day: int, part: int, example: Example) -> None:
    if not example.expected:
        pytest.skip(f"no expected answer in {day_name(day)}/examples.toml")
    unused = example.params.keys() - accepted_params(get_solver(day, part), example.params).keys()
    hint = f"part{part}() ignored example params {sorted(unused)}" if unused else ""
    assert _solve(day, part, example.input, example.params) == example.expected, hint


@pytest.mark.parametrize(("day", "part", "answer"), _answer_cases())
def test_answer(day: int, part: int, answer: str) -> None:
    if not (day_dir(day) / "input.txt").is_file():
        pytest.skip("input.txt missing")
    assert _solve(day, part, read_input(day)) == answer
