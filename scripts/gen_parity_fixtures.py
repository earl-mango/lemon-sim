"""Generate tests/fixtures/boards.json for Python ↔ TS parity tests.

The fixture content is the source of truth: both implementations must
reproduce the `expected` fields given the same `values` / `lemons`.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from lemon_solver.board import Board
from lemon_solver.solver import GreedySolver, enumerate_valid_moves


ROWS = 10
COLS = 17
LEMONS_PER_BOARD = 10


def generate_board(seed: int, rows: int = ROWS, cols: int = COLS, lemon_count: int = LEMONS_PER_BOARD):
    rng = random.Random(seed)
    values = [[rng.randint(1, 9) for _ in range(cols)] for _ in range(rows)]
    lemons = [[False] * cols for _ in range(rows)]
    positions = rng.sample(range(rows * cols), lemon_count)
    for p in positions:
        lemons[p // cols][p % cols] = True
    return values, lemons


def make_fixture_entry(name: str, values: list[list[int]], lemons: list[list[bool]]) -> dict:
    board = Board.from_grid(values, lemons)
    solver = GreedySolver()
    move = solver.next_move(board)
    rows = len(values)
    cols = len(values[0]) if rows else 0
    return {
        "name": name,
        "rows": rows,
        "cols": cols,
        "values": values,
        "lemons": lemons,
        "expected": {
            "prefix_sum_last": board._prefix[rows][cols],
            "rect_sum_query": {
                "args": [0, 0, min(2, rows - 1), min(2, cols - 1)],
                "result": board.rect_sum(0, 0, min(2, rows - 1), min(2, cols - 1)),
            },
            "greedy_next_move": None if move is None else [move.r1, move.c1, move.r2, move.c2],
            "greedy_candidate_count": len(enumerate_valid_moves(board)),
        },
    }


def main() -> None:
    fixtures = []

    # 표준 시드 보드 (일반 초기 상태 3종)
    for seed in (42, 100, 2024):
        values, lemons = generate_board(seed)
        fixtures.append(make_fixture_entry(f"seed-{seed}-initial", values, lemons))

    # 엣지: 유효 수 정확히 1개
    fixtures.append(make_fixture_entry(
        "edge-single-move",
        [[7, 3, 1]],
        [[False, False, False]],
    ))

    # 엣지: 유효 수 0개
    fixtures.append(make_fixture_entry(
        "edge-no-valid-move",
        [[1, 2, 3]],
        [[False, False, False]],
    ))

    # 엣지: 동점 경쟁 — 좌상단 우선 규칙 검증
    fixtures.append(make_fixture_entry(
        "edge-tie-break",
        [[7, 3],
         [6, 4]],
        [[False, False],
         [False, False]],
    ))

    # 엣지: 중반 보드 (seed=42에서 10수 이후 상태)
    values, lemons = generate_board(42)
    board = Board.from_grid(values, lemons)
    solver = GreedySolver()
    for _ in range(10):
        m = solver.next_move(board)
        if m is None:
            break
        board = board.apply(m)
    mid_values = [[cell.value for cell in row] for row in board.cells]
    mid_lemons = [[cell.lemon for cell in row] for row in board.cells]
    fixtures.append(make_fixture_entry("seed-42-after-10-moves", mid_values, mid_lemons))

    out_path = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "boards.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(fixtures, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(fixtures)} fixtures to {out_path}")


if __name__ == "__main__":
    main()
