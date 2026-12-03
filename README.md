# Tiny Checkers Engine

A checkers engine in one Python file (main.py, under 4 KB): alpha-beta
search with iterative deepening, a fixed node budget (never a wall clock,
so every trial replays move for move), a transposition table, capture
quiescence, and a material + piece-square evaluation. It plays the house
ladder through the make.fun env.

Run: `python3 main.py` with `MAKEFUN_ENV_URL` set.
License: MIT (see LICENSE).
