"""Playwright-based game client. Reads board state, performs moves."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass

from playwright.async_api import Browser, BrowserContext, Page, async_playwright

from lemon_solver.board import Board, Cell, Move


GAME_URL = "https://wwme.kr/lemon/play?mode=normal"

# JS snippet that extracts the current board. Returns None if no board mounted.
READ_BOARD_JS = """
() => {
  const board = document.querySelector('.board');
  if (!board) return null;
  const rows = Array.from(board.children);
  if (!rows.length) return null;
  return rows.map(r => Array.from(r.children).map(c => ({
    v: parseInt(c.textContent, 10) || 0,
    l: c.getAttribute('data-lemon') === 'true'
  })));
}
"""

READ_CELL_RECT_JS = """
({r, c}) => {
  const board = document.querySelector('.board');
  if (!board) return null;
  const row = board.children[r];
  if (!row) return null;
  const cell = row.children[c];
  if (!cell) return null;
  const rect = cell.getBoundingClientRect();
  return { x: rect.left, y: rect.top, w: rect.width, h: rect.height };
}
"""

READ_STATUS_JS = """
() => {
  const gc = document.querySelector('.game-container');
  if (!gc) return null;
  const texts = [];
  gc.querySelectorAll('*').forEach(el => {
    if (el.children.length === 0) {
      const t = el.textContent.trim();
      if (t) texts.push(t);
    }
  });
  const restart = Array.from(document.querySelectorAll('button'))
    .some(b => b.offsetParent !== null && /다시하기/.test(b.textContent));
  const startBtn = Array.from(document.querySelectorAll('button'))
    .some(b => b.offsetParent !== null && /게임 시작/.test(b.textContent));
  const finalScore = texts.includes('최종 점수');
  return { texts, restart, startBtn, finalScore };
}
"""


@dataclass
class _CellRect:
    x: float
    y: float
    w: float
    h: float

    @property
    def center(self) -> tuple[float, float]:
        return self.x + self.w / 2, self.y + self.h / 2


class GameClient:
    """Thin wrapper around a Playwright page for the 레몬 게임 site.

    No game logic lives here — only DOM reads, clicks, and drags.
    """

    def __init__(self, *, headless: bool = False, slow_mo_ms: int = 0) -> None:
        self.headless = headless
        self.slow_mo_ms = slow_mo_ms
        self._pw = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self.page: Page | None = None

    async def launch(self) -> None:
        self._pw = await async_playwright().start()
        self._browser = await self._pw.chromium.launch(
            headless=self.headless,
            slow_mo=self.slow_mo_ms,
        )
        self._context = await self._browser.new_context(viewport={"width": 1280, "height": 1000})
        self.page = await self._context.new_page()

    async def close(self) -> None:
        if self._context:
            try:
                await self._context.close()
            except Exception:
                pass  # user may have already closed the window
        if self._browser and self._browser.is_connected():
            await self._browser.close()
        if self._pw:
            await self._pw.stop()

    async def wait_for_close(self) -> None:
        """Block until the user closes the browser window.

        Returns immediately if the browser is already disconnected or was
        launched headless.
        """
        if not self._browser or not self._browser.is_connected():
            return
        if self.headless:
            return
        loop = asyncio.get_event_loop()
        done = loop.create_future()

        def _on_disconnected() -> None:
            if not done.done():
                done.set_result(None)

        self._browser.on("disconnected", _on_disconnected)
        try:
            await done
        finally:
            self._browser.remove_listener("disconnected", _on_disconnected)

    async def __aenter__(self) -> "GameClient":
        await self.launch()
        return self

    async def __aexit__(self, *_exc) -> None:
        await self.close()

    # ----- Navigation / game control -----

    async def open_game(self, url: str = GAME_URL) -> None:
        assert self.page
        await self.page.goto(url, wait_until="domcontentloaded")

    async def start_new_game(self) -> None:
        """Click the '🍋 게임 시작' button on the rules dialog."""
        assert self.page
        btn = self.page.get_by_role("button", name="🍋 게임 시작")
        await btn.click()
        await self._wait_for_board()

    async def restart(self) -> None:
        """Click the '🍋 다시하기' button shown after game over."""
        assert self.page
        btn = self.page.get_by_role("button", name="🍋 다시하기")
        await btn.click()
        await self._wait_for_board()

    async def ensure_drag_mode(self) -> None:
        """Force drag input mode if the UI currently shows click mode.

        The toggle button's label describes the mode you SWITCH INTO on
        click — not the current mode. So '🖱️ 클릭' means we're currently
        in drag mode (clicking would switch to click); leave it. '🖱️
        드래그' means click mode is active and we click to switch to drag.
        """
        assert self.page
        click_btn = self.page.get_by_role("button", name="🖱️ 클릭")
        drag_btn = self.page.get_by_role("button", name="🖱️ 드래그")
        # Already in drag mode: the "switch to click" button is visible.
        if await click_btn.count() and await click_btn.first.is_visible():
            return
        # Currently in click mode: press the "switch to drag" button.
        if await drag_btn.count() and await drag_btn.first.is_visible():
            await drag_btn.first.click()

    # ----- State reads -----

    async def read_board(self) -> Board:
        """Single page.evaluate to pull the whole board."""
        assert self.page
        data = await self.page.evaluate(READ_BOARD_JS)
        if not data:
            raise RuntimeError("board not mounted")
        cells = [[Cell(value=c["v"], lemon=c["l"]) for c in row] for row in data]
        return Board(cells=cells)

    async def read_status(self) -> dict:
        assert self.page
        return await self.page.evaluate(READ_STATUS_JS) or {}

    async def read_score(self) -> int:
        status = await self.read_status()
        texts = status.get("texts", [])
        # The score appears as a "점수"/"최종 점수" label followed by its value.
        for key in ("최종 점수", "점수"):
            if key in texts:
                idx = texts.index(key)
                if idx + 1 < len(texts):
                    try:
                        return int(texts[idx + 1])
                    except ValueError:
                        pass
        return 0

    async def read_time_remaining(self) -> float:
        status = await self.read_status()
        texts = status.get("texts", [])
        if "남은 시간" in texts:
            idx = texts.index("남은 시간")
            if idx + 1 < len(texts):
                ts = texts[idx + 1]
                try:
                    mm, ss = ts.split(":")
                    return int(mm) * 60 + int(ss)
                except ValueError:
                    pass
        return 0.0

    async def is_game_over(self) -> bool:
        status = await self.read_status()
        return bool(status.get("finalScore") or status.get("restart"))

    # ----- Input -----

    async def perform_move(self, move: Move) -> None:
        """Drag from the centre of the top-left cell to the bottom-right cell."""
        assert self.page
        a = await self._cell_rect(move.r1, move.c1)
        b = await self._cell_rect(move.r2, move.c2)
        if a is None or b is None:
            return
        ax, ay = a.center
        bx, by = b.center
        await self.page.mouse.move(ax, ay)
        await self.page.mouse.down()
        await self.page.mouse.move(bx, by, steps=10)
        await self.page.mouse.up()

    # ----- Internals -----

    async def _cell_rect(self, r: int, c: int) -> _CellRect | None:
        assert self.page
        data = await self.page.evaluate(READ_CELL_RECT_JS, {"r": r, "c": c})
        if not data:
            return None
        return _CellRect(x=data["x"], y=data["y"], w=data["w"], h=data["h"])

    async def _wait_for_board(self, timeout_s: float = 10.0) -> None:
        """Wait until the board is mounted AND cells are populated with values.

        After clicking '게임 시작' the site shows a 3-2-1 countdown during
        which the cell DOM exists but text is empty. We poll until enough
        cells have numeric values to be confident the game has actually
        begun.
        """
        assert self.page
        deadline = asyncio.get_event_loop().time() + timeout_s
        while asyncio.get_event_loop().time() < deadline:
            data = await self.page.evaluate(READ_BOARD_JS)
            if data and data[0]:
                populated = sum(1 for row in data for c in row if c["v"] > 0)
                if populated >= 50:  # out of 170 — well past any countdown
                    return
            await asyncio.sleep(0.2)
        raise RuntimeError("board did not mount within timeout")
