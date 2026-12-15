import time
from src.heuristic import evaluate

from src.game import (
    legal_moves,
    apply_move,
    is_terminal,
    utility
)


# ============================================================
# Author: Mohammad Aeman Bin Muzaldi | Member 2
# Student ID: 105045
# Reviewed by: Muhammad Haziq bin Lukman | Member 1
# ============================================================


class MinimaxAgent:

    # Author: Member 2 | Reviewed by: Member 1
    def __init__(self, depth=None, heuristic=None):
        self.depth = depth
        self.heuristic = heuristic if heuristic is not None else evaluate
        self.nodes = 0

    # Author: Member 2 | Reviewed by: Member 1
    def _minimax(self, state, ai_player, depth):

        # Count every state entered, including the root.
        self.nodes += 1

        # Check whether the game has finished
        if is_terminal(state):
            return utility(state, ai_player)

        # Evaluate nonterminal states at the depth limit
        if depth == 0:
            return self.heuristic(state, ai_player)

        moves = legal_moves(state)

        next_depth = None if depth is None else depth - 1

        # MAX: AI's turn
        if state.to_move == ai_player:
            best_score = float("-inf")

            for cell in moves:
                child = apply_move(state, cell)

                score = self._minimax(
                    child, ai_player, next_depth
                )

                best_score = max(best_score, score)

            return best_score

        # MIN: Opponent's turn
        else:
            best_score = float("inf")

            for cell in moves:
                child = apply_move(state, cell)

                score = self._minimax(
                    child, ai_player, next_depth
                )

                best_score = min(best_score, score)

            return best_score

    # Author: Member 2 | Reviewed by: Member 1
    def __call__(self, state):

        # Validate depth to prevent invalid searches
        if self.depth is not None and self.depth < 1:
            raise ValueError("depth must be >= 1")

        start = time.perf_counter()

        # Count the root state
        self.nodes = 1

        ai_player = state.to_move

        # Do not search finished games
        if is_terminal(state):
            return None, {
                "score": utility(state, ai_player),
                "nodes": self.nodes,
                "cutoffs": 0,
                "time_ms": (
                    time.perf_counter() - start
                ) * 1000
            }

        # 3x3 uses full search
        if state.size == 3:
            depth = None

        # 4x4 uses depth-limited search
        else:
            depth = self.depth if self.depth is not None else 3

        best_cell = None
        best_score = float("-inf")

        next_depth = None if depth is None else depth - 1

        # Legal moves are already sorted in ascending order
        for cell in legal_moves(state):
            child = apply_move(state, cell)

            score = self._minimax(
                child, ai_player, next_depth
            )

            # Strict comparison preserves the lowest-cell
            # tie-breaking rule
            if score > best_score:
                best_score = score
                best_cell = cell

        elapsed_ms = (time.perf_counter() - start) * 1000

        info = {
            "score": best_score,
            "nodes": self.nodes,
            "cutoffs": 0,
            "time_ms": elapsed_ms
        }

        return best_cell, info
