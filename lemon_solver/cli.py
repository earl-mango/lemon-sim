"""CLI entry point for lemon-solver."""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from pathlib import Path

from lemon_solver.browser import GameClient
from lemon_solver.runner import GameResult, play_one_game
from lemon_solver.solver import GreedySolver, Solver


SOLVERS: dict[str, type[Solver]] = {
    "greedy": GreedySolver,
}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="lemon-solver", description="Play wwme.kr 레몬 게임 automatically.")
    p.add_argument("--runs", type=int, default=1, help="Number of games to play.")
    p.add_argument("--headless", action="store_true", help="Run Chromium headless.")
    p.add_argument("--slow-mo", type=int, default=0, help="Slow down Playwright ops by N ms.")
    p.add_argument("--solver", choices=sorted(SOLVERS), default="greedy")
    p.add_argument("--out", type=Path, help="Append one JSON line per game to this file.")
    p.add_argument(
        "--no-wait",
        action="store_true",
        help="Close the browser as soon as all runs finish (default: wait for user).",
    )
    return p


def _print_result(i: int, total: int, r: GameResult) -> None:
    print(f"run {i}/{total}: score={r.score} moves={r.moves_played} elapsed={r.elapsed_s:.1f}s")


def _dump_results(path: Path, results: list[GameResult]) -> None:
    with path.open("a", encoding="utf-8") as f:
        for r in results:
            f.write(
                json.dumps(
                    {
                        "score": r.score,
                        "moves_played": r.moves_played,
                        "elapsed_s": r.elapsed_s,
                        "solver": r.solver,
                        "moves": [[m.r1, m.c1, m.r2, m.c2] for m in r.moves],
                    }
                )
                + "\n"
            )


async def _async_main(args: argparse.Namespace) -> int:
    solver = SOLVERS[args.solver]()
    async with GameClient(headless=args.headless, slow_mo_ms=args.slow_mo) as client:
        await client.open_game()
        await client.ensure_drag_mode()

        results: list[GameResult] = []
        for i in range(args.runs):
            result = await play_one_game(client, solver, is_first=(i == 0))
            results.append(result)
            _print_result(i + 1, args.runs, result)

        if results:
            avg = sum(r.score for r in results) / len(results)
            best = max(r.score for r in results)
            print(f"summary: avg={avg:.1f} best={best}")

        if args.out:
            _dump_results(args.out, results)

        if not args.headless and not args.no_wait:
            print("[ready] 브라우저를 닫으면 종료됩니다.")
            await client.wait_for_close()

    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return asyncio.run(_async_main(args))


if __name__ == "__main__":
    sys.exit(main())
