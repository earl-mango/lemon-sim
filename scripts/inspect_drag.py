"""Try several drag variants against a guaranteed sum-10 rect."""

from __future__ import annotations

import asyncio

from lemon_solver.browser import GameClient
from lemon_solver.solver import GreedySolver


async def find_sum10_move(client: GameClient):
    board = await client.read_board()
    solver = GreedySolver()
    move = solver.next_move(board)
    return board, move


async def variant(name, do_drag, client: GameClient):
    board, move = await find_sum10_move(client)
    if not move:
        print(f"[{name}] no valid move")
        return 0
    expected = board.move_score(move)
    before_score = await client.read_score()
    r1 = await client._cell_rect(move.r1, move.c1)
    r2 = await client._cell_rect(move.r2, move.c2)
    ax, ay = r1.center
    bx, by = r2.center
    print(f"[{name}] drag {move} (expect+{expected})  ({ax:.0f},{ay:.0f})→({bx:.0f},{by:.0f})")
    await do_drag(client, ax, ay, bx, by)
    await asyncio.sleep(0.5)
    after_score = await client.read_score()
    gained = after_score - before_score
    print(f"[{name}] gained={gained} (expected={expected})  score={after_score}")
    return gained


async def drag_basic(client, ax, ay, bx, by):
    await client.page.mouse.move(ax, ay)
    await client.page.mouse.down()
    await client.page.mouse.move(bx, by, steps=10)
    await client.page.mouse.up()


async def drag_with_pauses(client, ax, ay, bx, by):
    await client.page.mouse.move(ax, ay, steps=3)
    await asyncio.sleep(0.05)
    await client.page.mouse.down()
    await asyncio.sleep(0.05)
    await client.page.mouse.move(bx, by, steps=10)
    await asyncio.sleep(0.1)
    await client.page.mouse.up()


async def drag_via_dispatch(client, ax, ay, bx, by):
    js = """
    async ({ax, ay, bx, by}) => {
      const elAt = (x, y) => document.elementFromPoint(x, y);
      const fire = (type, x, y) => {
        const t = elAt(x, y);
        if (!t) return;
        const event = new PointerEvent(type, {
          bubbles: true, cancelable: true, composed: true,
          clientX: x, clientY: y, pointerType: 'mouse', buttons: type === 'pointerup' ? 0 : 1, button: 0, pointerId: 1,
        });
        t.dispatchEvent(event);
        // Also fire mouse equivalent
        const mtype = type.replace('pointer', 'mouse');
        const mevent = new MouseEvent(mtype, {
          bubbles: true, cancelable: true,
          clientX: x, clientY: y, buttons: type === 'pointerup' ? 0 : 1, button: 0,
        });
        t.dispatchEvent(mevent);
      };
      fire('pointerdown', ax, ay);
      for (let i = 1; i <= 10; i++) {
        const x = ax + (bx - ax) * i / 10;
        const y = ay + (by - ay) * i / 10;
        fire('pointermove', x, y);
        await new Promise(r => setTimeout(r, 20));
      }
      fire('pointerup', bx, by);
    }
    """
    await client.page.evaluate(js, {"ax": ax, "ay": ay, "bx": bx, "by": by})


async def main() -> None:
    async with GameClient(headless=False) as client:
        await client.open_game()
        await client.start_new_game()
        await asyncio.sleep(1.5)
        await variant("basic", drag_basic, client)
        await variant("pauses", drag_with_pauses, client)
        await variant("dispatch", drag_via_dispatch, client)


if __name__ == "__main__":
    asyncio.run(main())
