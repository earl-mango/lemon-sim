"""Tests for the Board / Move primitives."""

import pytest

from lemon_solver.board import Board, Cell, Move


def make_board(grid: list[list[int]], lemons: list[list[bool]] | None = None) -> Board:
    return Board.from_grid(grid, lemons)


class TestPrefixSum:
    def test_rect_sum_full_board(self):
        board = make_board([[1, 2, 3], [4, 5, 6]])
        assert board.rect_sum(0, 0, 1, 2) == 21

    def test_rect_sum_single_cell(self):
        board = make_board([[1, 2, 3], [4, 5, 6]])
        assert board.rect_sum(1, 1, 1, 1) == 5

    def test_rect_sum_row_slice(self):
        board = make_board([[1, 2, 3, 4]])
        assert board.rect_sum(0, 1, 0, 2) == 5

    def test_rect_sum_ignores_empty_cells(self):
        # value=0 cells contribute zero to prefix sum.
        board = Board(cells=[[Cell(0), Cell(5), Cell(5)]])
        assert board.rect_sum(0, 0, 0, 2) == 10


class TestMoveValidation:
    def test_sum_10_row_is_valid(self):
        board = make_board([[7, 3]])
        assert board.is_valid_move(Move(0, 0, 0, 1))

    def test_sum_not_10_is_invalid(self):
        board = make_board([[7, 2]])
        assert not board.is_valid_move(Move(0, 0, 0, 1))

    def test_all_empty_rect_is_invalid(self):
        # Sum is 10 only via overlap; rectangle itself is empty.
        board = Board(cells=[[Cell(0), Cell(0)]])
        assert not board.is_valid_move(Move(0, 0, 0, 1))

    def test_rectangular_move(self):
        board = make_board([[3, 2], [4, 1]])  # sum = 10
        assert board.is_valid_move(Move(0, 0, 1, 1))

    def test_invalid_rect_raises(self):
        with pytest.raises(ValueError):
            Move(1, 0, 0, 1)


class TestMoveScoring:
    def test_score_counts_non_empty_cells(self):
        board = make_board([[4, 6]])
        assert board.move_score(Move(0, 0, 0, 1)) == 2

    def test_lemon_adds_bonus(self):
        board = make_board([[4, 6]], lemons=[[True, False]])
        # 2 non-empty cells + 1 lemon * 4 = 6
        assert board.move_score(Move(0, 0, 0, 1)) == 6

    def test_empty_cells_not_counted(self):
        board = Board(cells=[[Cell(0), Cell(4), Cell(6)]])
        assert board.move_score(Move(0, 0, 0, 2)) == 2


class TestApply:
    def test_apply_clears_non_empty_cells(self):
        board = make_board([[7, 3]])
        new_board = board.apply(Move(0, 0, 0, 1))
        assert new_board.is_empty(0, 0)
        assert new_board.is_empty(0, 1)

    def test_apply_returns_new_board(self):
        board = make_board([[7, 3]])
        new_board = board.apply(Move(0, 0, 0, 1))
        assert board is not new_board
        assert board.value(0, 0) == 7  # original untouched

    def test_apply_invalid_move_raises(self):
        board = make_board([[7, 2]])
        with pytest.raises(ValueError):
            board.apply(Move(0, 0, 0, 1))

    def test_prefix_sum_updated_after_apply(self):
        board = make_board([[7, 3, 5]])
        new_board = board.apply(Move(0, 0, 0, 1))
        assert new_board.rect_sum(0, 0, 0, 2) == 5
