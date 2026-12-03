# Advent of Code 2026

Solved by hand in Python 3.15, with uv, ruff, mypy (strict) and pytest.

## Daily loop

```sh
uv run advent init 3            # stub, input.txt, puzzle.md and examples.toml for day 3
                                # (defaults to today; --wait counts down to the 06:00 CET unlock)
uv run pytest -k day03          # your solution against the examples
uv run advent run 3             # your solution against your input, with timings
uv run advent submit 3 -p 1     # runs the examples, asks y/N, submits, then pulls part 2
uv run ruff check --fix && uv run ruff format && uv run mypy
```

A pre-commit hook (`uv run pre-commit install`, already done in this clone) runs ruff check,
ruff format --check and mypy --strict on the whole project, solutions included.

Solutions live in `src/aoc2026/days/dayNN/solution.py` as `part1(data: str)` / `part2(data: str)`.

## Examples

`examples.toml` comes from aocd's example parser, which uses locations written by hand for each
puzzle. They ship in an `aocd-example-parser` release a few hours after unlock, so at unlock time
`init` can only guess: it lists every example block, leaves the expected answers blank (skipped)
unless there's a single obvious one, and prints a warning. Fill them in from `puzzle.md`, or later:

```sh
uv lock --upgrade-package aocd-example-parser && uv sync
uv run advent init 3 --refresh-examples    # rebuilds examples.toml (replaces hand edits)
```

If an example still looks wrong, fix it by hand. Add your own `[[part1]]` / `[[part2]]` cases there too.
When the example uses different settings than the real puzzle (a smaller grid, fewer steps), add
`params = { steps = 10 }` and give the real value as a default: `def part1(data: str, steps: int = 1000)`.

Accepted answers go to `answers.toml` and are tested against your input, so refactors stay safe.

## Login

`uv run advent login` reads the adventofcode.com `session` cookie (from logging in with GitHub)
out of Dia, Chrome, Arc, Brave, Edge, Firefox or Safari and saves it to `~/.config/aocd/token`.
Other commands do this automatically when the cookie is missing or expired.

`input.txt`, `puzzle.md` and `examples.toml` are gitignored: AoC asks that inputs and puzzle text
not be shared. On a fresh clone, `uv run advent init N` (and `-p 2` for solved days) fetches them
again; your solution.py is never overwritten.
