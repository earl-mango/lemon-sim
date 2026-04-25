import { describe, it, expect } from 'vitest';
import { mulberry32, generateBoard } from '$lib/rng';

describe('mulberry32', () => {
  it('is deterministic for a given seed', () => {
    const a = mulberry32(42);
    const b = mulberry32(42);
    const seqA = [a(), a(), a(), a()];
    const seqB = [b(), b(), b(), b()];
    expect(seqA).toEqual(seqB);
  });

  it('returns values in [0, 1)', () => {
    const rng = mulberry32(1);
    for (let i = 0; i < 100; i++) {
      const v = rng();
      expect(v).toBeGreaterThanOrEqual(0);
      expect(v).toBeLessThan(1);
    }
  });
});

describe('generateBoard', () => {
  it('creates a 10×17 board by default', () => {
    const b = generateBoard(42);
    expect(b.rows).toBe(10);
    expect(b.cols).toBe(17);
  });

  it('places exactly 10 lemons', () => {
    const b = generateBoard(42);
    let lemons = 0;
    for (const row of b.cells) for (const cell of row) if (cell.lemon) lemons++;
    expect(lemons).toBe(10);
  });

  it('uses values in [1, 9]', () => {
    const b = generateBoard(42);
    for (const row of b.cells) {
      for (const cell of row) {
        expect(cell.value).toBeGreaterThanOrEqual(1);
        expect(cell.value).toBeLessThanOrEqual(9);
      }
    }
  });

  it('is deterministic for a given seed', () => {
    const b1 = generateBoard(42);
    const b2 = generateBoard(42);
    expect(b1.cells).toEqual(b2.cells);
  });

  it('different seeds produce different boards', () => {
    const b1 = generateBoard(42);
    const b2 = generateBoard(43);
    expect(b1.cells).not.toEqual(b2.cells);
  });
});
