import type { Board, Move, Candidate } from '$lib/core/types';
import { applyMove, moveScore } from '$lib/core/board';
import { greedyEnumerate } from '$lib/core/solver';
import { generateBoard } from '$lib/rng';

export type Mode = 'idle' | 'playing';

export class SimulatorState {
  seed = $state(42);
  board = $state<Board>(generateBoard(42));
  history = $state<Move[]>([]);
  score = $state(0);
  mode = $state<Mode>('idle');
  speedMs = $state(500);
  scanMode = $state(false);
  showPrefix = $state(false);
  showTopN = $state(true);

  candidates = $derived<Candidate[]>(greedyEnumerate(this.board));
  nextMove = $derived<Move | null>(this.candidates.length > 0 ? this.candidates[0].move : null);
  hasValidMove = $derived<boolean>(this.candidates.length > 0);

  constructor(seed = 42) {
    this.seed = seed;
    this.board = generateBoard(seed);
  }

  step(): void {
    const move = this.nextMove;
    if (move === null) return;
    const gained = moveScore(this.board, move);
    this.board = applyMove(this.board, move);
    this.history = [...this.history, move];
    this.score += gained;
  }

  play(): void {
    this.mode = 'playing';
  }

  pause(): void {
    this.mode = 'idle';
  }

  reset(): void {
    this.board = generateBoard(this.seed);
    this.history = [];
    this.score = 0;
    this.mode = 'idle';
  }

  newSeed(seed?: number): void {
    this.seed = seed ?? Date.now() & 0xffffffff;
    this.reset();
  }
}
