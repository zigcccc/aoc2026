"""Importing and running a day's solution."""

import importlib
from types import ModuleType
from typing import Any

from aoc2026.paths import day_dir, day_name


def load_solution(day: int) -> ModuleType:
    return importlib.import_module(f"aoc2026.days.{day_name(day)}.solution")


def read_input(day: int) -> str:
    return (day_dir(day) / "input.txt").read_text(encoding="utf-8")


def solve(day: int, part: int, data: str, params: dict[str, Any] | None = None) -> str:
    solver = getattr(load_solution(day), f"part{part}")
    return str(solver(data, **(params or {})))
