import type { Board, Move, Candidate, TraceEvent } from './types';
import { TARGET_SUM } from './types';
import { moveScore, rectSum } from './board';

export function greedyEnumerate(board: Board): Candidate[] {
  const out: Candidate[] = [];
  const { rows, cols } = board;
  for (let r1 = 0; r1 < rows; r1++) {
    for (let r2 = r1; r2 < rows; r2++) {
      for (let c1 = 0; c1 < cols; c1++) {
        for (let c2 = c1; c2 < cols; c2++) {
          const s = rectSum(board, r1, c1, r2, c2);
          if (s < TARGET_SUM) continue;
          if (s > TARGET_SUM) break; // c2 확장해도 합만 증가 → 가지치기
          const move: Move = { r1, c1, r2, c2 };
          const score = moveScore(board, move);
          if (score === 0) continue;
          const area = (r2 - r1 + 1) * (c2 - c1 + 1);
          out.push({
            move,
            score,
            area,
            sortKey: [-score, area, r1, c1, r2, c2],
          });
        }
      }
    }
  }
  out.sort((a, b) => cmpKey(a.sortKey, b.sortKey));
  return out;
}

export function greedyNextMove(board: Board): Move | null {
  const cs = greedyEnumerate(board);
  return cs.length > 0 ? cs[0].move : null;
}

export function greedyTrace(board: Board): TraceEvent[] {
  const events: TraceEvent[] = [];
  const { rows, cols } = board;
  for (let r1 = 0; r1 < rows; r1++) {
    for (let r2 = r1; r2 < rows; r2++) {
      for (let c1 = 0; c1 < cols; c1++) {
        for (let c2 = c1; c2 < cols; c2++) {
          const s = rectSum(board, r1, c1, r2, c2);
          if (s < TARGET_SUM) continue; // skip-low는 노이즈 — 기록하지 않음
          if (s > TARGET_SUM) {
            events.push({ type: 'skip-break', r1, r2, c1, c2, sum: s });
            break;
          }
          const move: Move = { r1, c1, r2, c2 };
          const score = moveScore(board, move);
          if (score === 0) {
            events.push({ type: 'skip-zero', move });
            continue;
          }
          events.push({ type: 'candidate', move, score });
        }
      }
    }
  }
  return events;
}

function cmpKey(
  a: [number, number, number, number, number, number],
  b: [number, number, number, number, number, number],
): number {
  for (let i = 0; i < a.length; i++) {
    if (a[i] !== b[i]) return a[i] - b[i];
  }
  return 0;
}
