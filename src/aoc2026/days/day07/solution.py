"""Advent of Code 2026, day 7: Lava Flows

https://adventofcode.com/2026/day/7
"""

from typing import Literal, cast

from sympy import Expr, Symbol, linsolve


def parse(data: str) -> list[str]:
    return data.splitlines()


def get_parsed_location(location: str) -> tuple[str, tuple[int, int]]:
    marker, coords = location.split(" is at ")
    x, y = [int(coord) for coord in coords.split(",")]

    return (marker, (x, y))


def build_locations(instructions: list[str]) -> tuple[dict[str, tuple[int, int]], dict[str, str]]:
    locations: dict[str, tuple[int, int]] = {}
    deferred: dict[str, str] = {}

    for location in instructions:
        if "from" in location or "between" in location:
            marker, instruction = location.split(" is ")
            deferred[marker] = instruction
            continue

        marker, coords = get_parsed_location(location)
        locations[marker] = coords

    return (locations, deferred)


def unknown(name: str, axis: Literal["x", "y"]) -> Symbol:
    return Symbol(f"{name}_{axis}")


def get_equations(instructions: list[str], axis: Literal["x", "y"]) -> list[Symbol]:
    i = 0 if axis == "x" else 1
    equations = []

    for instruction in instructions:
        name, rest = instruction.split(" is ")
        me = unknown(name, axis)

        if rest.startswith("at "):
            coords = [int(c) for c in rest.removeprefix("at ").split(",")]
            equations.append(me - coords[i])
        elif rest.startswith("between "):
            a, b = rest.removeprefix("between ").split(" and ")
            equations.append(2 * me - unknown(a, axis) - unknown(b, axis))
        else:
            distances, ref = rest.split(" from ")
            diff = [int(c) for c in distances.split(",")][i]
            equations.append(me - unknown(ref, axis) - diff)

    return equations


def solve_axis(instructions: list[str], name: str, axis: Literal["x", "y"]) -> int:
    equations = get_equations(instructions, axis)
    unknowns = list(set().union(*(eq.free_symbols for eq in equations)))
    (solution,) = linsolve(equations, unknowns)
    values = cast(tuple[Expr, ...], solution)
    return int(values[unknowns.index(unknown(name, axis))])


def resolve_marker(
    marker: str, known_locations: dict[str, tuple[int, int]], deferred: dict[str, str]
) -> tuple[int, int]:
    if marker in known_locations:
        return known_locations[marker]

    instruction = deferred[marker]
    if "between" in instruction:
        _, references = instruction.split("between ")
        ref_a, ref_b = references.split(" and ")
        ax, ay = resolve_marker(ref_a, known_locations, deferred)
        bx, by = resolve_marker(ref_b, known_locations, deferred)

        coord_x = (ax + bx) // 2
        coord_y = (ay + by) // 2

        known_locations[marker] = (coord_x, coord_y)
        return (coord_x, coord_y)

    distances, reference_location = instruction.split(" from ")
    ref_x, ref_y = resolve_marker(reference_location, known_locations, deferred)
    diff_x, diff_y = [int(c) for c in distances.split(",")]

    coord_x = ref_x + diff_x
    coord_y = ref_y + diff_y

    known_locations[marker] = (coord_x, coord_y)

    return (coord_x, coord_y)


def part1(data: str) -> int | str:
    x, y = resolve_marker("SHOVEL", *build_locations(parse(data)))
    return f"{x},{y}"


def part2(data: str) -> int | str:
    instructions = parse(data)
    x = solve_axis(instructions, "X", "x")
    y = solve_axis(instructions, "X", "y")
    return f"{x},{y}"
