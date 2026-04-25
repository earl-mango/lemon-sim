"""Quick integration smoke test.

Opens the game, starts a match, reads the board, performs exactly one
greedy move, reads the board again to confirm cells cleared, then exits.
Aborts within seconds so iteration is fast.
"""

from __future__ import annotations

import asyncio

from lemon_solver.browser import GameClient
from lemon_solver.solver import GreedySolver


async def main() -> None:
    async with GameClient(headless=False, slow_mo_ms=0) as client:
        await client.open_game()
        print(f"[open] title loaded")

        await client.ensure_drag_mode()
        await client.start_new_game()
        print(f"[start] game started; time={await client.read_time_remaining():.0f}s")

        # Let the board fully render.
        await asyncio.sleep(1.5)
        # Diagnostic: dump raw JS board data.
        raw = await client.page.evaluate("""
            () => {
              const b = document.querySelector('.board');
              if (!b) return 'no board';
              return {
                rows: b.children.length,
                firstRowCells: b.children[0] ? b.children[0].children.length : 0,
                firstCellOuter: b.querySelector('.cell') ? b.querySelector('.cell').outerHTML : null,
                sampleTexts: Array.from(b.querySelectorAll('.cell')).slice(0, 10).map(c => c.textContent)
              };
            }
        """)
        print(f"[raw] {raw}")
        await client.page.screenshot(path="/tmp/smoke_debug.png")
        print("[screenshot] /tmp/smoke_debug.png")
        before = await client.read_board()
        print(f"[board] {before.rows}x{before.cols}, lemons={sum(1 for r in range(before.rows) for c in range(before.cols) if before.cells[r][c].lemon)}")
        print("[board]", [[before.value(r, c) for c in range(min(before.cols, 17))] for r in range(min(before.rows, 3))])
        solver = GreedySolver()
        move = solver.next_move(before)
        if not move:
            # Extra diagnostic
            from lemon_solver.solver import enumerate_valid_moves
            print(f"[debug] valid moves count={len(enumerate_valid_moves(before))}")
            total = sum(before.value(r, c) for r in range(before.rows) for c in range(before.cols))
            print(f"[debug] total board sum={total}")
            raise SystemExit("solver returned None on initial board")
        print(f"[solve] chose move={move}, expected score={before.move_score(move)}")

        await client.perform_move(move)
        await asyncio.sleep(0.5)

        after = await client.read_board()
        score = await client.read_score()

        cleared = sum(
            1
            for r in range(after.rows)
            for c in range(after.cols)
            if not before.is_empty(r, c) and after.is_empty(r, c)
        )
        print(f"[verify] cleared={cleared} cells, score now={score}")
        if cleared == 0:
            raise SystemExit("no cells cleared — click mechanism likely wrong")

        print("[ok] primitives working")


if __name__ == "__main__":
    asyncio.run(main())
