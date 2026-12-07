"""Advent of Code 2026, day 5: Rhythmic Factory

https://adventofcode.com/2026/day/5
"""

from enum import StrEnum
from itertools import product


class Operation(StrEnum):
    APPEND = "append"
    MULT = "multiply"
    DIV = "divide"
    REPLACE = "replace"
    OCTAL = "octal"
    BKSP = "backspace"


type OperationValue = int | tuple[int, int] | None

type Button = tuple[Operation, OperationValue]


def get_operation(button: str) -> Button:
    inner = button.strip("[]")

    if inner.startswith("*"):
        return (Operation.MULT, int(inner[1:]))
    if inner.startswith("/"):
        return (Operation.DIV, int(inner[1:]))
    if "->" in inner:
        a, b = (int(v) for v in inner.split("->"))
        return (Operation.REPLACE, (a, b))
    if inner == "oct":
        return (Operation.OCTAL, None)
    if inner == "bksp":
        return (Operation.BKSP, None)

    return (Operation.APPEND, int(inner))


def apply_operation(result: int, operation: Button) -> int:
    match operation:
        case (Operation.APPEND, int(value)):
            return int(str(result) + str(value))
        case (Operation.MULT, int(value)):
            return result * value
        case (Operation.DIV, int(value)):
            return result // value
        case (Operation.REPLACE, (int(a), int(b))):
            return int(str(result).replace(str(a), str(b)))
        case (Operation.OCTAL, None):
            return int(oct(result).replace("0o", ""))
        case (Operation.BKSP, None):
            return int(str(result)[:-1] or "0")
        case _:
            raise ValueError(f"Unknown button: {operation}")


def parse(data: str) -> list[Button]:
    return [get_operation(button) for button in data.split()]


def part1(data: str) -> int | str:
    operations = parse(data)
    results: set[int] = set()

    for presses in range(1, 4):
        for combo in product(operations, repeat=presses):
            combo_result = 0

            for operation in combo:
                combo_result = apply_operation(combo_result, operation)

            results.add(combo_result)

    return sum(results)


def part2(data: str) -> int | str:
    operations = parse(data)
    seen: set[int] = {0}
    new_numbers: set[int] = {0}

    while new_numbers:
        next_numbers: set[int] = set()
        for number in new_numbers:
            for operation in operations:
                result = apply_operation(number, operation)
                if result not in seen and result < 10000:
                    next_numbers.add(result)

        seen |= next_numbers
        new_numbers = next_numbers

    return sum(seen)
