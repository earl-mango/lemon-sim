"""Solver strategies. Pure Python — no browser dependency."""

from __future__ import annotations

from typing import Protocol

from lemon_solver.board import TARGET_SUM, Board, Move


class Solver(Protocol):
    """Strategy that picks the next move given the current board."""

    name: str

    def next_move(self, board: Board) -> Move | None:  # pragma: no cover - protocol
        ...


class GreedySolver:
    """Pick the sum-10 rectangle with the highest immediate score.

    Score = (non-empty cells cleared) + 4 * (lemons cleared).
    Ties broken by smaller area (faster to click), then by top-left position.
    """

    name = "greedy"

    def next_move(self, board: Board) -> Move | None:
        best_key: tuple[int, int, int, int, int, int] | None = None
        best_move: Move | None = None
        rows, cols = board.rows, board.cols
        for r1 in range(rows):
            for r2 in range(r1, rows):
                for c1 in range(cols):
                    for c2 in range(c1, cols):
                        s = board.rect_sum(r1, c1, r2, c2)
                        if s < TARGET_SUM:
                            continue
                        if s > TARGET_SUM:
                            # Within a fixed (r1, r2, c1), extending c2 only
                            # grows the sum. Safe to break out of the c2 loop.
                            break
                        move = Move(r1, c1, r2, c2)
                        score = board.move_score(move)
                        if score == 0:
                            continue
                        # Key: higher score first, smaller area next, then
                        # (r1, c1, r2, c2) for full determinism.
                        key = (-score, move.area, r1, c1, r2, c2)
                        if best_key is None or key < best_key:
                            best_key = key
                            best_move = move
        return best_move


def enumerate_valid_moves(board: Board) -> list[Move]:
    """Return all sum-10 rectangles with at least one non-empty cell.

    Helper for tests and future search-based solvers.
    """
    moves: list[Move] = []
    rows, cols = board.rows, board.cols
    for r1 in range(rows):
        for r2 in range(r1, rows):
            for c1 in range(cols):
                for c2 in range(c1, cols):
                    s = board.rect_sum(r1, c1, r2, c2)
                    if s != TARGET_SUM:
                        continue
                    move = Move(r1, c1, r2, c2)
                    if board.move_score(move) > 0:
                        moves.append(move)
    return moves
