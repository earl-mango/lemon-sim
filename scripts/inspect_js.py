"""Dig into the game's own JS bundle to see drag/scoring logic."""

from __future__ import annotations

import asyncio
import re

from lemon_solver.browser import GameClient


async def main() -> None:
    async with GameClient(headless=False) as client:
        await client.open_game()
        # Find the main JS bundles served from wwme.kr.
        scripts = await client.page.evaluate("""
            () => Array.from(document.querySelectorAll('script[src]'))
              .map(s => s.src).filter(s => s.startsWith(location.origin) || s.includes('wwme.kr'))
        """)
        print("scripts:", scripts)

        # Search window for any Svelte/game instance.
        state = await client.page.evaluate("""
            () => {
              const keys = Object.keys(window).filter(k => /lemon|game|board|svelte|_app/i.test(k));
              return keys;
            }
        """)
        print("window keys:", state)


if __name__ == "__main__":
    asyncio.run(main())
