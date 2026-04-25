export interface Cell {
  value: number;
  lemon: boolean;
}

export interface Move {
  r1: number;
  c1: number;
  r2: number;
  c2: number;
}

export interface Board {
  rows: number;
  cols: number;
  cells: Cell[][];
  prefix: number[][]; // (rows+1) × (cols+1)
}

export interface Candidate {
  move: Move;
  score: number;
  area: number;
  sortKey: [number, number, number, number, number, number];
}

export type TraceEvent =
  | { type: 'candidate'; move: Move; score: number }
  | { type: 'skip-break'; r1: number; r2: number; c1: number; c2: number; sum: number }
  | { type: 'skip-zero'; move: Move };

export const TARGET_SUM = 10;
export const LEMON_BONUS = 4;

export const EMPTY_CELL: Cell = { value: 0, lemon: false };
