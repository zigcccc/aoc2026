"""Reading and writing a day's examples.toml and answers.toml."""

import tomllib
from dataclasses import dataclass, field
from typing import Any

import tomli_w

from aoc2026.paths import day_dir, day_name

EXAMPLES_FILE = "examples.toml"
ANSWERS_FILE = "answers.toml"
PARTS = (1, 2)

EXAMPLES_HEADER = """\
# Example cases for {day}. `advent init` appends to this file; edit it freely.
#
# [[part1]]                   one table per example, for part1 or part2
# input = \"\"\"...\"\"\"           the example input
# expected = "42"             the expected answer; leave "" to skip the case
# params = {{ steps = 10 }}     optional keyword arguments passed to partN()
"""


@dataclass
class Example:
    input: str
    expected: str
    params: dict[str, Any] = field(default_factory=dict)


def load_examples(day: int) -> dict[int, list[Example]]:
    path = day_dir(day) / EXAMPLES_FILE
    if not path.is_file():
        return {}
    doc = tomllib.loads(path.read_text(encoding="utf-8"))
    return {
        part: [
            Example(
                input=entry.get("input", ""),
                expected=str(entry.get("expected", "")),
                params=dict(entry.get("params", {})),
            )
            for entry in doc.get(f"part{part}", [])
        ]
        for part in PARTS
    }


def append_examples(
    day: int, part: int, new: list[Example], note: str | None = None
) -> list[Example]:
    """Append examples whose input isn't already listed for this part.

    Appends raw TOML text instead of rewriting the file, so hand edits and comments survive.
    Returns the examples actually added.
    """
    path = day_dir(day) / EXAMPLES_FILE
    known = {ex.input for ex in load_examples(day).get(part, [])}
    added = [ex for ex in new if ex.input not in known]
    if not added:
        return []
    text = "\n".join(_example_toml(part, ex) for ex in added)
    if note:
        text = f"# {note}\n\n{text}"
    if path.is_file():
        existing = path.read_text(encoding="utf-8")
        separator = "" if existing.endswith("\n\n") else "\n"
        path.write_text(existing + separator + text, encoding="utf-8")
    else:
        header = EXAMPLES_HEADER.format(day=day_name(day))
        path.write_text(header + "\n" + text, encoding="utf-8")
    return added


def _example_toml(part: int, example: Example) -> str:
    """One `[[partN]]` table. Written by hand: tomli_w would emit an inline `partN = [...]` for
    short examples, which can't be mixed with `[[partN]]` tables added later."""
    fields = {"input": example.input, "expected": example.expected}
    text = f"[[part{part}]]\n" + tomli_w.dumps(fields, multiline_strings=True)
    if example.params:  # flat kwargs only: a nested dict would emit its own header
        text += f"[part{part}.params]\n" + tomli_w.dumps(example.params)
    return text


def load_answers(day: int) -> dict[int, str]:
    path = day_dir(day) / ANSWERS_FILE
    if not path.is_file():
        return {}
    doc = tomllib.loads(path.read_text(encoding="utf-8"))
    return {part: str(doc[f"part{part}"]) for part in PARTS if f"part{part}" in doc}


def save_answer(day: int, part: int, answer: str) -> None:
    answers = load_answers(day) | {part: answer}
    doc = {f"part{p}": answers[p] for p in sorted(answers)}
    path = day_dir(day) / ANSWERS_FILE
    path.write_text(
        "# Accepted answers, written by `advent submit`. Tested against input.txt.\n"
        + tomli_w.dumps(doc),
        encoding="utf-8",
    )
