"""Advent of Code 2026, day 8: Word Pass

https://adventofcode.com/2026/day/8
"""

from math import isqrt


def parse(data: str) -> tuple[str, int, int]:
    seed_line, start_line, length_line = data.splitlines()
    seed = seed_line.removeprefix("Seed: ")
    start = int(start_line.removeprefix("Password start: "))
    length = int(length_line.removeprefix("Password length: "))
    return (seed, start, length)


def find_step(position: int, seed_len: int) -> tuple[int, int]:
    past_seed = position - seed_len
    step = isqrt(2 * past_seed)

    while step * (step + 1) // 2 < past_seed:
        step += 1

    return (step, seed_len + step * (step - 1) // 2)


def source_position(position: int, seed_len: int) -> int:
    step, length = find_step(position, seed_len)
    offset = position - (length + 1)
    return (2 * step - 1) - offset


def letter_at(position: int, seed: str) -> str:
    while position > len(seed):
        position = source_position(position, len(seed))

    return seed[position - 1]


def part1(data: str) -> int | str:
    seed, start, length = parse(data)
    candidate = seed
    step = 1

    while len(candidate) < start + length:
        starting_index = step - 1
        ending_index = step + starting_index
        to_add = candidate[starting_index:ending_index]
        candidate += "".join(reversed(to_add))
        step += 1

    return candidate[start - 1 : start - 1 + length]


def part2(data: str) -> int | str:
    seed, start, length = parse(data)
    start += 100000000000000

    return "".join([letter_at(p, seed) for p in range(start, start + length)])
