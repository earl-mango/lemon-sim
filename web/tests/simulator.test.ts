import { describe, it, expect } from 'vitest';
import { SimulatorState } from '$lib/stores/simulator.svelte';

describe('SimulatorState', () => {
  it('initializes with a board for the default seed', () => {
    const sim = new SimulatorState(42);
    expect(sim.board.rows).toBe(10);
    expect(sim.board.cols).toBe(17);
    expect(sim.score).toBe(0);
    expect(sim.history).toHaveLength(0);
  });

  it('step() applies next move and updates score/history', () => {
    const sim = new SimulatorState(42);
    const scoreBefore = sim.score;
    const movesBefore = sim.history.length;
    const next = sim.nextMove;
    if (next === null) return; // seed 42 should have moves
    sim.step();
    expect(sim.history).toHaveLength(movesBefore + 1);
    expect(sim.score).toBeGreaterThan(scoreBefore);
  });

  it('reset() restores initial board for current seed', () => {
    const sim = new SimulatorState(42);
    sim.step();
    sim.reset();
    expect(sim.history).toHaveLength(0);
    expect(sim.score).toBe(0);
  });

  it('newSeed() changes the board', () => {
    const sim = new SimulatorState(42);
    const cellsBefore = JSON.stringify(sim.board.cells);
    sim.newSeed(43);
    expect(JSON.stringify(sim.board.cells)).not.toBe(cellsBefore);
    expect(sim.seed).toBe(43);
  });
});
