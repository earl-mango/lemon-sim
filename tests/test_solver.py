"""Tests for the GreedySolver and move enumeration."""

from lemon_solver.board import Board, Cell, Move
from lemon_solver.solver import GreedySolver, enumerate_valid_moves


def make_board(grid, lemons=None):
    return Board.from_grid(grid, lemons)


class TestEnumerateMoves:
    def test_single_pair(self):
        board = make_board([[7, 3]])
        moves = enumerate_valid_moves(board)
        assert Move(0, 0, 0, 1) in moves

    def test_no_valid_moves(self):
        board = make_board([[1, 1], [1, 1]])  # max sum = 4
        assert enumerate_valid_moves(board) == []

    def test_overlapping_rectangles(self):
        board = make_board([[5, 5]])
        moves = enumerate_valid_moves(board)
        # Only (0,0)-(0,1) sums to 10; single 5 alone doesn't.
        assert moves == [Move(0, 0, 0, 1)]

    def test_2d_rectangle(self):
        board = make_board([[2, 3], [4, 1]])  # sum = 10
        moves = enumerate_valid_moves(board)
        assert Move(0, 0, 1, 1) in moves


class TestGreedySolver:
    def test_returns_none_when_no_moves(self):
        board = make_board([[1, 1], [1, 1]])
        assert GreedySolver().next_move(board) is None

    def test_picks_highest_score_move(self):
        # Row 0: (5,5) → 2 cells. Row 1: (1,2,3,4) → 4 cells in one rect.
        board = make_board([
            [5, 5, 0, 0],
            [1, 2, 3, 4],
        ])
        move = GreedySolver().next_move(board)
        assert move == Move(1, 0, 1, 3)  # 4 cells vs 2

    def test_prefers_lemon_bonus(self):
        # Two identical 2-cell moves — one contains a lemon.
        board = make_board(
            [[7, 3, 6, 4]],
            lemons=[[False, False, True, False]],
        )
        move = GreedySolver().next_move(board)
        assert move == Move(0, 2, 0, 3)  # the lemon-containing rect

    def test_plays_out_trivial_board(self):
        board = make_board([[7, 3], [4, 6]])
        solver = GreedySolver()
        moves_played = []
        while (m := solver.next_move(board)) is not None:
            moves_played.append(m)
            board = board.apply(m)
        assert len(moves_played) == 2
        # Every cell should now be empty.
        assert all(board.is_empty(r, c) for r in range(2) for c in range(2))

    def test_prune_sum_over_target(self):
        # Ensure the pruning doesn't miss valid moves.
        # Row: [9, 1, 9, 1]: valid moves at (0,0)-(0,1) and (0,2)-(0,3).
        board = make_board([[9, 1, 9, 1]])
        moves = enumerate_valid_moves(board)
        assert Move(0, 0, 0, 1) in moves
        assert Move(0, 2, 0, 3) in moves
