"""Launch the page and wait for the user to close the browser."""

from __future__ import annotations

import asyncio

from lemon_solver.browser import GameClient


async def main() -> None:
    async with GameClient(headless=False) as client:
        await client.open_game()
        print("[ready] 창을 닫으면 종료됩니다...")
        await client.wait_for_close()
        print("[done] closed")


if __name__ == "__main__":
    asyncio.run(main())
