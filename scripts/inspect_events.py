"""Diagnose event flow via document-level listeners + locator click."""

from __future__ import annotations

import asyncio

from lemon_solver.browser import GameClient


ATTACH_LOGGER_JS = r"""
() => {
  const log = [];
  const names = ['mousedown','mouseup','mousemove','click','pointerdown','pointerup','pointermove','dragstart','dragend','selectstart'];
  names.forEach(n => {
    document.addEventListener(n, e => {
      const t = e.target;
      const path = t.className ? t.className.split(' ').slice(0,2).join('.') : (t.tagName || 'unknown');
      log.push(`${n}@${path}`);
    }, {capture: true});
  });
  window._evtLog = log;
  return 'attached';
}
"""

READ_LOG_JS = "() => (window._evtLog || []).slice(-60)"


async def main() -> None:
    async with GameClient(headless=False, slow_mo_ms=0) as client:
        await client.open_game()
        await client.start_new_game()
        await asyncio.sleep(1)

        print(await client.page.evaluate(ATTACH_LOGGER_JS))

        r1 = await client._cell_rect(0, 7)
        r2 = await client._cell_rect(0, 10)
        ax, ay = r1.center
        bx, by = r2.center

        # --- Test 1: drag via mouse API ---
        print(f"drag from ({ax:.0f},{ay:.0f}) to ({bx:.0f},{by:.0f})")
        await client.page.mouse.move(ax, ay)
        await client.page.mouse.down()
        await client.page.mouse.move(bx, by, steps=10)
        await client.page.mouse.up()
        await asyncio.sleep(0.3)
        log1 = await client.page.evaluate(READ_LOG_JS)
        print(f"after drag ({len(log1)} events):", log1[:30])

        # Reset log
        await client.page.evaluate("() => { window._evtLog = []; }")

        # --- Test 2: Playwright locator click on a cell ---
        cell_locator = client.page.locator(".board .row").nth(0).locator(".cell").nth(7)
        print("locator click on row 0 cell 7...")
        try:
            await cell_locator.click(timeout=2000)
        except Exception as e:
            print(f"click error: {e}")
        await asyncio.sleep(0.3)
        log2 = await client.page.evaluate(READ_LOG_JS)
        print(f"after click ({len(log2)} events):", log2[:30])


if __name__ == "__main__":
    asyncio.run(main())
