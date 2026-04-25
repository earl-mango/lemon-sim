"""Single-game orchestration: read → solve → click loop."""

from __future__ import annotations

import asyncio
import time
from dataclasses import dataclass, field

from lemon_solver.board import Move
from lemon_solver.browser import GameClient
from lemon_solver.solver import Solver


@dataclass
class GameResult:
    score: int
    moves_played: int
    elapsed_s: float
    solver: str
    moves: list[Move] = field(default_factory=list)


async def play_one_game(
    client: GameClient,
    solver: Solver,
    *,
    is_first: bool,
    idle_poll_s: float = 0.2,
) -> GameResult:
    """Play one full game to completion and return the result.

    Relies on the browser already being launched and navigated to the
    lemon-game page with drag mode active.
    """
    if is_first:
        await client.start_new_game()
    else:
        await client.restart()

    moves: list[Move] = []
    t0 = time.monotonic()
    consecutive_noops = 0

    while not await client.is_game_over():
        board = await client.read_board()
        move = solver.next_move(board)
        if move is None:
            # The site auto-resets when no sum-10 rectangle exists; wait a
            # moment for the next board and try again. Bail out if the loop
            # spins for too long so we don't miss an edge in game-over
            # detection.
            consecutive_noops += 1
            if consecutive_noops > 50:
                break
            await asyncio.sleep(idle_poll_s)
            continue

        consecutive_noops = 0
        await client.perform_move(move)
        moves.append(move)

    score = await client.read_score()
    return GameResult(
        score=score,
        moves_played=len(moves),
        elapsed_s=time.monotonic() - t0,
        solver=solver.name,
        moves=moves,
    )
