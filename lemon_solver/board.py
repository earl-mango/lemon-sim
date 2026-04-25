"""Board, Cell, and Move primitives. Pure data — no I/O."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable


TARGET_SUM = 10
LEMON_BONUS = 4


@dataclass(frozen=True)
class Cell:
    value: int
    lemon: bool = False

    @property
    def empty(self) -> bool:
        return self.value == 0


EMPTY_CELL = Cell(value=0, lemon=False)


@dataclass(frozen=True)
class Move:
    r1: int
    c1: int
    r2: int
    c2: int

    def __post_init__(self) -> None:
        if self.r1 > self.r2 or self.c1 > self.c2:
            raise ValueError(f"invalid rect: {self}")

    @property
    def area(self) -> int:
        return (self.r2 - self.r1 + 1) * (self.c2 - self.c1 + 1)


@dataclass
class Board:
    cells: list[list[Cell]]
    _prefix: list[list[int]] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self._rebuild_prefix()

    @property
    def rows(self) -> int:
        return len(self.cells)

    @property
    def cols(self) -> int:
        return len(self.cells[0]) if self.cells else 0

    def value(self, r: int, c: int) -> int:
        return self.cells[r][c].value

    def is_empty(self, r: int, c: int) -> bool:
        return self.cells[r][c].empty

    def rect_sum(self, r1: int, c1: int, r2: int, c2: int) -> int:
        """Sum of values in the inclusive rectangle via 2D prefix sum."""
        p = self._prefix
        return p[r2 + 1][c2 + 1] - p[r1][c2 + 1] - p[r2 + 1][c1] + p[r1][c1]

    def rect_cells(self, r1: int, c1: int, r2: int, c2: int) -> Iterable[tuple[int, int, Cell]]:
        for r in range(r1, r2 + 1):
            for c in range(c1, c2 + 1):
                yield r, c, self.cells[r][c]

    def move_score(self, move: Move) -> int:
        """Points awarded if `move` is applied: non-empty cells + lemon bonus."""
        score = 0
        for _, _, cell in self.rect_cells(move.r1, move.c1, move.r2, move.c2):
            if cell.empty:
                continue
            score += 1
            if cell.lemon:
                score += LEMON_BONUS
        return score

    def is_valid_move(self, move: Move) -> bool:
        """True iff the rectangle's non-empty cells sum to exactly TARGET_SUM."""
        if self.rect_sum(move.r1, move.c1, move.r2, move.c2) != TARGET_SUM:
            return False
        # At least one non-empty cell must exist.
        for _, _, cell in self.rect_cells(move.r1, move.c1, move.r2, move.c2):
            if not cell.empty:
                return True
        return False

    def apply(self, move: Move) -> Board:
        """Return a new board with the move's non-empty cells cleared."""
        if not self.is_valid_move(move):
            raise ValueError(f"invalid move on this board: {move}")
        new_cells = [list(row) for row in self.cells]
        for r, c, cell in self.rect_cells(move.r1, move.c1, move.r2, move.c2):
            if not cell.empty:
                new_cells[r][c] = EMPTY_CELL
        return Board(cells=new_cells)

    def _rebuild_prefix(self) -> None:
        r, c = self.rows, self.cols
        p = [[0] * (c + 1) for _ in range(r + 1)]
        for i in range(r):
            row_sum = 0
            for j in range(c):
                row_sum += self.cells[i][j].value
                p[i + 1][j + 1] = p[i][j + 1] + row_sum
        object.__setattr__(self, "_prefix", p)

    @classmethod
    def from_grid(cls, values: list[list[int]], lemons: list[list[bool]] | None = None) -> Board:
        """Convenience constructor from 2D lists of values (and optional lemon flags)."""
        if lemons is None:
            lemons = [[False] * len(row) for row in values]
        cells = [
            [Cell(value=v, lemon=l) for v, l in zip(vrow, lrow, strict=True)]
            for vrow, lrow in zip(values, lemons, strict=True)
        ]
        return cls(cells=cells)
