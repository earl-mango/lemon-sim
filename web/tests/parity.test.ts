import { describe, it, expect } from 'vitest';
import fixtures from '../../tests/fixtures/boards.json';
import { makeBoard, rectSum } from '$lib/core/board';
import { greedyNextMove, greedyEnumerate } from '$lib/core/solver';

interface Fixture {
	name: string;
	rows: number;
	cols: number;
	values: number[][];
	lemons: boolean[][];
	expected: {
		prefix_sum_last: number;
		rect_sum_query: { args: [number, number, number, number]; result: number };
		greedy_next_move: [number, number, number, number] | null;
		greedy_candidate_count: number;
	};
}

describe.each(fixtures as Fixture[])('parity: $name', (fx) => {
	const board = makeBoard(fx.values, fx.lemons);

	it('prefix_sum_last', () => {
		expect(board.prefix[fx.rows][fx.cols]).toBe(fx.expected.prefix_sum_last);
	});

	it('rect_sum_query', () => {
		const [r1, c1, r2, c2] = fx.expected.rect_sum_query.args;
		expect(rectSum(board, r1, c1, r2, c2)).toBe(fx.expected.rect_sum_query.result);
	});

	it('greedy_next_move', () => {
		const move = greedyNextMove(board);
		const exp = fx.expected.greedy_next_move;
		if (exp === null) {
			expect(move).toBeNull();
		} else {
			expect(move).not.toBeNull();
			expect([move!.r1, move!.c1, move!.r2, move!.c2]).toEqual(exp);
		}
	});

	it('greedy_candidate_count', () => {
		expect(greedyEnumerate(board).length).toBe(fx.expected.greedy_candidate_count);
	});
});
