import { describe, it, expect } from 'vitest';
import { makeBoard, rectSum } from '$lib/core/board';

describe('makeBoard', () => {
  it('builds a board from values without lemons', () => {
    const b = makeBoard([[1, 2, 3], [4, 5, 6]]);
    expect(b.rows).toBe(2);
    expect(b.cols).toBe(3);
    expect(b.cells[0][0]).toEqual({ value: 1, lemon: false });
    expect(b.cells[1][2]).toEqual({ value: 6, lemon: false });
  });

  it('applies lemon flags when provided', () => {
    const b = makeBoard([[1, 2]], [[true, false]]);
    expect(b.cells[0][0].lemon).toBe(true);
    expect(b.cells[0][1].lemon).toBe(false);
  });
});

describe('rectSum', () => {
  it('returns sum of full board', () => {
    const b = makeBoard([[1, 2, 3], [4, 5, 6]]);
    expect(rectSum(b, 0, 0, 1, 2)).toBe(21);
  });

  it('returns sum of single cell', () => {
    const b = makeBoard([[1, 2, 3], [4, 5, 6]]);
    expect(rectSum(b, 1, 1, 1, 1)).toBe(5);
  });

  it('returns sum of a row slice', () => {
    const b = makeBoard([[1, 2, 3, 4]]);
    expect(rectSum(b, 0, 1, 0, 2)).toBe(5);
  });

  it('treats empty cells (value=0) as zero', () => {
    const b = makeBoard([[0, 5, 5]]);
    expect(rectSum(b, 0, 0, 0, 2)).toBe(10);
  });
});

import { moveScore, isValidMove, applyMove } from '$lib/core/board';

describe('moveScore', () => {
  it('counts non-empty cells', () => {
    const b = makeBoard([[4, 6]]);
    expect(moveScore(b, { r1: 0, c1: 0, r2: 0, c2: 1 })).toBe(2);
  });

  it('adds 4 per lemon', () => {
    const b = makeBoard([[4, 6]], [[true, false]]);
    expect(moveScore(b, { r1: 0, c1: 0, r2: 0, c2: 1 })).toBe(6);
  });

  it('ignores empty (value=0) cells', () => {
    const b = makeBoard([[0, 4, 6]]);
    expect(moveScore(b, { r1: 0, c1: 0, r2: 0, c2: 2 })).toBe(2);
  });
});

describe('isValidMove', () => {
  it('accepts sum-10 with non-empty cells', () => {
    const b = makeBoard([[7, 3]]);
    expect(isValidMove(b, { r1: 0, c1: 0, r2: 0, c2: 1 })).toBe(true);
  });

  it('rejects non-10 sums', () => {
    const b = makeBoard([[7, 2]]);
    expect(isValidMove(b, { r1: 0, c1: 0, r2: 0, c2: 1 })).toBe(false);
  });

  it('rejects all-empty rects even when sum=0 != 10', () => {
    const b = makeBoard([[0, 0]]);
    expect(isValidMove(b, { r1: 0, c1: 0, r2: 0, c2: 1 })).toBe(false);
  });

  it('accepts rectangular sum-10', () => {
    const b = makeBoard([[3, 2], [4, 1]]);
    expect(isValidMove(b, { r1: 0, c1: 0, r2: 1, c2: 1 })).toBe(true);
  });
});

describe('applyMove', () => {
  it('clears non-empty cells in rect', () => {
    const b = makeBoard([[7, 3]]);
    const nb = applyMove(b, { r1: 0, c1: 0, r2: 0, c2: 1 });
    expect(nb.cells[0][0].value).toBe(0);
    expect(nb.cells[0][1].value).toBe(0);
  });

  it('returns a new board, does not mutate', () => {
    const b = makeBoard([[7, 3]]);
    const nb = applyMove(b, { r1: 0, c1: 0, r2: 0, c2: 1 });
    expect(b.cells[0][0].value).toBe(7);
    expect(b).not.toBe(nb);
  });

  it('throws on invalid move', () => {
    const b = makeBoard([[7, 2]]);
    expect(() => applyMove(b, { r1: 0, c1: 0, r2: 0, c2: 1 })).toThrow();
  });

  it('updates prefix sum after apply', () => {
    const b = makeBoard([[7, 3, 5]]);
    const nb = applyMove(b, { r1: 0, c1: 0, r2: 0, c2: 1 });
    expect(rectSum(nb, 0, 0, 0, 2)).toBe(5);
  });
});
