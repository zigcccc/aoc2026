"""Advent of Code 2026, day 2: Fulminating Farmland

https://adventofcode.com/2026/day/2
"""

from collections import Counter

SEQ = "roygbv"


def parse(data: str) -> list[str]:
    return data.splitlines()


def calculate_distance(program: str, starting_point: str = "r") -> int:
    current_point = starting_point
    distance = 0

    for waypoint in program:
        distance += (SEQ.find(waypoint) - SEQ.find(current_point)) % 6 or 6
        current_point = waypoint

    return distance


def part1(data: str) -> int | str:
    (parsed,) = parse(data)
    return calculate_distance(parsed)


def get_furthest_point(point: str, counts: Counter[str]) -> str:
    if counts.get(point):
        return point

    return get_furthest_point(SEQ[SEQ.find(point) - 1], counts)


def part2(data: str) -> int | str:
    (parsed,) = parse(data)
    rearranged_program: list[str] = []
    current_point = "r"

    counts = Counter(parsed)

    for _ in range(len(parsed)):
        next_point = get_furthest_point(current_point, counts)
        rearranged_program.append(next_point)
        counts[next_point] -= 1
        current_point = next_point

    return calculate_distance("".join(rearranged_program))
