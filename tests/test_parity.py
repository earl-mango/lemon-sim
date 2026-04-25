"""Verify that Python implementation agrees with the shared parity fixtures."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from lemon_solver.board import Board
from lemon_solver.solver import GreedySolver, enumerate_valid_moves


FIXTURE_PATH = Path(__file__).resolve().parent / "fixtures" / "boards.json"


def load_fixtures() -> list[dict]:
    return json.loads(FIXTURE_PATH.read_text(encoding="utf-8"))


@pytest.mark.parametrize("fixture", load_fixtures(), ids=lambda f: f["name"])
def test_parity(fixture: dict) -> None:
    board = Board.from_grid(fixture["values"], fixture["lemons"])
    expected = fixture["expected"]
    rows, cols = fixture["rows"], fixture["cols"]

    # prefix sum last cell
    assert board._prefix[rows][cols] == expected["prefix_sum_last"]

    # rect_sum_query
    args = expected["rect_sum_query"]["args"]
    assert board.rect_sum(*args) == expected["rect_sum_query"]["result"]

    # greedy_next_move
    move = GreedySolver().next_move(board)
    exp_move = expected["greedy_next_move"]
    if exp_move is None:
        assert move is None
    else:
        assert move is not None
        assert [move.r1, move.c1, move.r2, move.c2] == exp_move

    # candidate count
    assert len(enumerate_valid_moves(board)) == expected["greedy_candidate_count"]
