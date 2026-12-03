"""Advent of Code 2026, day 3: Foggy Forest

https://adventofcode.com/2026/day/3
"""

from itertools import combinations

TREE = "#"


def parse(data: str) -> list[str]:
    return data.splitlines()


def part1(data: str) -> int | str:
    grid = parse(data)
    count = 0

    for row_idx, row in enumerate(grid):
        for col_idx, cell in enumerate(row):
            if cell != TREE:
                continue

            for distance, next_spot in enumerate(row[col_idx + 1 :], start=1):
                if row_idx + distance >= len(grid):
                    break

                if next_spot != TREE:
                    continue

                if (
                    grid[row_idx + distance][col_idx] == TREE
                    and grid[row_idx + distance][col_idx + distance] == TREE
                ):
                    count += 1

    return count


def part2(data: str) -> int | str:
    count = 0
    grid = parse(data)

    trees = {
        (row_idx, cell_idx)
        for row_idx, row in enumerate(grid)
        for cell_idx, cell in enumerate(row)
        if cell == TREE
    }

    for (first_row, first_col), (second_row, second_col) in combinations(sorted(trees), 2):
        edge_rows, edge_cols = second_row - first_row, second_col - first_col

        if edge_cols <= 0:
            continue

        side_rows, side_cols = edge_cols, -edge_rows

        third_corner = (first_row + side_rows, first_col + side_cols)
        fourth_corner = (second_row + side_rows, second_col + side_cols)

        if third_corner in trees and fourth_corner in trees:
            count += 1

    return count
