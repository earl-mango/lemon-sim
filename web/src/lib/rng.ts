import type { Board } from './core/types';
import { makeBoard } from './core/board';

export function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export interface GenerateOptions {
  rows?: number;
  cols?: number;
  lemonCount?: number;
}

export function generateBoard(seed: number, options: GenerateOptions = {}): Board {
  const { rows = 10, cols = 17, lemonCount = 10 } = options;
  const rng = mulberry32(seed);
  const values: number[][] = Array.from({ length: rows }, () =>
    Array.from({ length: cols }, () => 1 + Math.floor(rng() * 9)),
  );
  const lemonPositions = pickDistinct(rng, rows * cols, lemonCount);
  const lemons: boolean[][] = Array.from({ length: rows }, () => new Array(cols).fill(false));
  for (const pos of lemonPositions) {
    const r = Math.floor(pos / cols);
    const c = pos % cols;
    lemons[r][c] = true;
  }
  return makeBoard(values, lemons);
}

function pickDistinct(rng: () => number, universe: number, count: number): Set<number> {
  const picked = new Set<number>();
  while (picked.size < count) {
    picked.add(Math.floor(rng() * universe));
  }
  return picked;
}
