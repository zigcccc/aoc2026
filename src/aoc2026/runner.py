"""Importing and running a day's solution."""

import importlib
import inspect
from collections.abc import Callable
from types import ModuleType
from typing import Any

from aoc2026.paths import day_dir, day_name


def load_solution(day: int) -> ModuleType:
    return importlib.import_module(f"aoc2026.days.{day_name(day)}.solution")


def read_input(day: int) -> str:
    return (day_dir(day) / "input.txt").read_text(encoding="utf-8")


def accepted_params(solver: Callable[..., object], params: dict[str, Any]) -> dict[str, Any]:
    """The params `solver` takes as keyword arguments; the rest are dropped.

    aocd's curated `extra` is one dict per example, shared by both parts (2022 day 15 has `y` for
    part 1 and `maxd` for part 2 in the same dict), so each partN() picks out what it declares.
    """
    _data, *rest = inspect.signature(solver).parameters.values()
    if any(p.kind is inspect.Parameter.VAR_KEYWORD for p in rest):
        return params
    names = {p.name for p in rest if p.kind is not inspect.Parameter.POSITIONAL_ONLY}
    return {k: v for k, v in params.items() if k in names}


def get_solver(day: int, part: int) -> Callable[..., object]:
    solver: Callable[..., object] = getattr(load_solution(day), f"part{part}")
    return solver


def solve(day: int, part: int, data: str, params: dict[str, Any] | None = None) -> str:
    solver = get_solver(day, part)
    return str(solver(data, **accepted_params(solver, params or {})))
