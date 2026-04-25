import type { Board, Cell, Move } from './types';
import { TARGET_SUM, LEMON_BONUS, EMPTY_CELL } from './types';

export function makeBoard(values: number[][], lemons?: boolean[][]): Board {
  const rows = values.length;
  const cols = rows > 0 ? values[0].length : 0;
  const cells: Cell[][] = values.map((row, r) =>
    row.map((v, c) => ({ value: v, lemon: lemons?.[r]?.[c] ?? false })),
  );
  const prefix = buildPrefix(cells, rows, cols);
  return { rows, cols, cells, prefix };
}

export function rectSum(board: Board, r1: number, c1: number, r2: number, c2: number): number {
  const p = board.prefix;
  return p[r2 + 1][c2 + 1] - p[r1][c2 + 1] - p[r2 + 1][c1] + p[r1][c1];
}

function buildPrefix(cells: Cell[][], rows: number, cols: number): number[][] {
  const p: number[][] = Array.from({ length: rows + 1 }, () => new Array(cols + 1).fill(0));
  for (let i = 0; i < rows; i++) {
    let rowSum = 0;
    for (let j = 0; j < cols; j++) {
      rowSum += cells[i][j].value;
      p[i + 1][j + 1] = p[i][j + 1] + rowSum;
    }
  }
  return p;
}

export function moveScore(board: Board, move: Move): number {
  let score = 0;
  for (let r = move.r1; r <= move.r2; r++) {
    for (let c = move.c1; c <= move.c2; c++) {
      const cell = board.cells[r][c];
      if (cell.value === 0) continue;
      score += 1;
      if (cell.lemon) score += LEMON_BONUS;
    }
  }
  return score;
}

export function isValidMove(board: Board, move: Move): boolean {
  if (rectSum(board, move.r1, move.c1, move.r2, move.c2) !== TARGET_SUM) return false;
  for (let r = move.r1; r <= move.r2; r++) {
    for (let c = move.c1; c <= move.c2; c++) {
      if (board.cells[r][c].value !== 0) return true;
    }
  }
  return false;
}

export function applyMove(board: Board, move: Move): Board {
  if (!isValidMove(board, move)) {
    throw new Error(`invalid move: ${JSON.stringify(move)}`);
  }
  const newCells: Cell[][] = board.cells.map((row) => row.slice());
  for (let r = move.r1; r <= move.r2; r++) {
    for (let c = move.c1; c <= move.c2; c++) {
      if (newCells[r][c].value !== 0) newCells[r][c] = EMPTY_CELL;
    }
  }
  const values = newCells.map((row) => row.map((c) => c.value));
  const lemons = newCells.map((row) => row.map((c) => c.lemon));
  return makeBoard(values, lemons);
}
