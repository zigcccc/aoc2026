"""Advent of Code 2026, day 1: Dusty Shed

https://adventofcode.com/2026/day/1
"""

from collections import defaultdict
from typing import Literal


def parse(data: str) -> list[str]:
    return data.splitlines()


def get_ids(data: list[str], order: Literal["asc", "desc"] = "desc") -> tuple[int, int, int]:
    m: defaultdict[int, int] = defaultdict(int)

    for n in data:
        m[int(n)] += 1

    a, b, c, *_rest = sorted(m.items(), key=lambda kv: kv[1], reverse=order == "desc")
    return a[0], b[0], c[0]


def part1(data: str) -> int | str:
    parsed = parse(data)
    a, b, c = get_ids(parsed, order="desc")

    return a * b * c


def part2(data: str) -> int | str:
    parsed = parse(data)
    a, b, c = get_ids(parsed, order="asc")

    return a * b * c
