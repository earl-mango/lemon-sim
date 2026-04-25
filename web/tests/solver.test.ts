import { describe, it, expect } from 'vitest';
import { makeBoard } from '$lib/core/board';
import { greedyEnumerate, greedyNextMove, greedyTrace } from '$lib/core/solver';

describe('greedyEnumerate', () => {
  it('returns empty list when no sum-10 rect exists', () => {
    const b = makeBoard([[1, 2]]);
    expect(greedyEnumerate(b)).toHaveLength(0);
  });

  it('finds the only sum-10 rect', () => {
    const b = makeBoard([[7, 3]]);
    const cs = greedyEnumerate(b);
    expect(cs).toHaveLength(1);
    expect(cs[0].move).toEqual({ r1: 0, c1: 0, r2: 0, c2: 1 });
    expect(cs[0].score).toBe(2);
  });

  it('sorts by (-score, area, r1, c1, r2, c2)', () => {
    const b = makeBoard([
      [7, 3],
      [6, 4],
    ]);
    const cs = greedyEnumerate(b);
    expect(cs[0].move).toEqual({ r1: 0, c1: 0, r2: 0, c2: 1 });
    expect(cs[1].move).toEqual({ r1: 1, c1: 0, r2: 1, c2: 1 });
  });

  it('prefers higher score over smaller area', () => {
    // 후보1: (0,0)-(0,1) = 3+7=10, 일반 셀 2개 → score=2
    // 후보2: (1,0)-(1,2) = 1+4+5=10, lemon at (1,1) → score=3+4=7
    const b = makeBoard(
      [
        [3, 7, 0],
        [1, 4, 5],
      ],
      [
        [false, false, false],
        [false, true, false],
      ],
    );
    const cs = greedyEnumerate(b);
    expect(cs[0].move).toEqual({ r1: 1, c1: 0, r2: 1, c2: 2 });
    expect(cs[0].score).toBe(7);
  });
});

describe('greedyNextMove', () => {
  it('returns null on empty candidates', () => {
    const b = makeBoard([[1, 2]]);
    expect(greedyNextMove(b)).toBeNull();
  });

  it('returns the top candidate from enumerate', () => {
    const b = makeBoard([[7, 3]]);
    expect(greedyNextMove(b)).toEqual({ r1: 0, c1: 0, r2: 0, c2: 1 });
  });
});

describe('greedyTrace', () => {
  it('emits a candidate event per valid rect', () => {
    const b = makeBoard([[7, 3]]);
    const events = greedyTrace(b);
    const candidates = events.filter((e) => e.type === 'candidate');
    expect(candidates).toHaveLength(1);
  });

  it('emits skip-break when sum > 10', () => {
    // (0,0) = 9, (0,0)-(0,1) = 9+5 = 14 > 10 → skip-break on c2=1
    const b = makeBoard([[9, 5]]);
    const events = greedyTrace(b);
    expect(events.some((e) => e.type === 'skip-break')).toBe(true);
  });

  it('does not emit skip-low events', () => {
    const b = makeBoard([[1, 2]]);
    const events = greedyTrace(b);
    for (const e of events) {
      expect(e.type).not.toBe('skip-low');
    }
  });

  it('candidates in trace match greedyEnumerate length', () => {
    const b = makeBoard([
      [7, 3],
      [6, 4],
    ]);
    const events = greedyTrace(b);
    const candidates = events.filter((e) => e.type === 'candidate');
    expect(candidates.length).toBe(greedyEnumerate(b).length);
  });
});
