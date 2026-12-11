"""
random_agent.py - baseline agent that plays a uniformly random legal move.

Group 17 - TMN3233 Artificial Intelligence
Owner:    Member 1 - Muhammad Haziq bin Lukman (102743)
Reviewer: Member 5 - DANISH ADREEAN BIN AZREE (103778)

AGENT INTERFACE (shared with minimax / alpha-beta so main.py can swap them):
    agent(state) -> (cell, info)
    info is a dict with keys: "score", "nodes", "cutoffs", "time_ms"
    (the random agent does not search: score=None, nodes=0, cutoffs=0)
"""
import random
import time

from src.game import legal_moves

DEFAULT_SEED = 17       # group number; record this seed in experiments


class RandomAgent:
    # Author: Member 1 | Reviewed by: Member 5
    def __init__(self, seed=DEFAULT_SEED):
        self.seed = seed
        # Private generator: the same seed always gives the same sequence of
        # moves, and nothing else in the program can disturb it.
        self.rng = random.Random(seed)

    # Author: Member 1 | Reviewed by: Member 5
    def __call__(self, state):
        """Pick a legal move uniformly at random and return (cell, info)."""
        moves = legal_moves(state)
        if not moves:
            raise ValueError("no legal moves: the game is already over")
        start = time.perf_counter()
        cell = self.rng.choice(moves)
        elapsed_ms = (time.perf_counter() - start) * 1000
        return cell, {"score": None, "nodes": 0, "cutoffs": 0, "time_ms": elapsed_ms}
