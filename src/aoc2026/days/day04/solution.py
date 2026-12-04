"""Advent of Code 2026, day 4: Perilous Pier

https://adventofcode.com/2026/day/4
"""


def parse(data: str) -> list[str]:
    return data.splitlines()


def min_line_instructions(line: str) -> int:
    for window in range(1, len(line) + 1):
        columns = [line[c::window] for c in range(window)]
        if all(len(set(column) - {"?"}) <= 1 for column in columns):
            return window

    return len(line)


def part1(data: str) -> int | str:
    return sum(min_line_instructions(line) for line in parse(data))


def part2(data: str) -> int | str:
    return min_line_instructions("".join(parse(data)))
