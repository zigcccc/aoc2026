"""Advent of Code 2026, day 6: Obscured Airfield

https://adventofcode.com/2026/day/6
"""

# NOTES:
# 1. "large square grid" (of lights)
#    a. grid is **not** connected in diagonal lines
# 2. instructions -> which lights are connected to which other lights

# GOALS:
# Part1: Which light ID is in the center of the grid?

from collections import defaultdict
from collections.abc import Callable

type Point = tuple[int, int]

ORIENTATIONS: list[Callable[[int, int], Point]] = [
    lambda rows, cols: (rows, cols),
    lambda rows, cols: (rows, -cols),
    lambda rows, cols: (-rows, cols),
    lambda rows, cols: (-rows, -cols),
    lambda rows, cols: (cols, rows),
    lambda rows, cols: (cols, -rows),
    lambda rows, cols: (-cols, rows),
    lambda rows, cols: (-cols, -rows),
]


def parse(data: str) -> list[str]:
    return data.splitlines()


def get_wires(instructions: list[str]) -> defaultdict[str, set[str]]:
    wires: defaultdict[str, set[str]] = defaultdict(set)

    for instruction in instructions:
        light_id, other_lights = instruction.split("-")

        for other in other_lights.split(","):
            wires[light_id].add(other)
            wires[other].add(light_id)

    return wires


def part1(data: str) -> int | str:
    instructions = parse(data)
    wires = get_wires(instructions)
    alive = set(wires)

    while len(alive) > 1:
        ring = {light for light in alive if len(wires[light] & alive) < 4}
        alive -= ring

    return alive.pop()


def bfs(wires: dict[str, set[str]], start: str) -> dict[str, int]:
    steps = {start: 0}
    frontier = {start}

    while frontier:
        next_frontier: set[str] = set()
        for light in frontier:
            for other in wires[light]:
                if other not in steps:
                    steps[other] = steps[light] + 1
                    next_frontier.add(other)
        frontier = next_frontier

    return steps


def part2(
    data: str,
    pk: int = 2026,
    x1: int = 47,
    y1: int = 30,
    x2: int = 29,
    y2: int = 59,
    x3: int = 56,
    y3: int = 35,
) -> int | str:
    instructions = parse(data)
    wires = get_wires(instructions)

    n = round(len(wires) ** 0.5)
    corners = [c[0] for c in wires.items() if len(c[1]) == 2]

    corner_a = corners[0]
    dist_a = bfs(wires, corner_a)

    corner_b = next(c for c in corners if dist_a[c] == n - 1)
    dist_b = bfs(wires, corner_b)

    positions: dict[str, Point] = {}

    for light in wires:
        col = (dist_a[light] - dist_b[light] + n - 1) // 2
        row = dist_a[light] - col
        positions[light] = (row, col)

    row1, col1 = positions["1"]
    offsets = {light: (row - row1, col - col1) for light, (row, col) in positions.items()}

    for orient in ORIENTATIONS:
        if orient(*offsets["2"]) == (x2 - x1, y2 - y1) and orient(*offsets["3"]) == (
            x3 - x1,
            y3 - y1,
        ):
            dx, dy = orient(*offsets[str(pk)])
            return f"{x1 + dx},{y1 + dy}"

    raise ValueError("No correct orientation was found...")
