
"""
alphabeta.py - Alpha-Beta search for the Group 17 Tic-Tac-Toe project.

Group 17 - TMN3233 Artificial Intelligence
Author: Jayden Aaric Anak Pita | Member 3
Student ID: 104498
Reviewer: Member 1 (review pending)
"""

import time

from src.game import (
    X,
    legal_moves,
    apply_move,
    is_terminal,
    utility,
)

from src.heuristic import evaluate, order_moves


class AlphaBetaAgent:

    # Author: Member 3 | Reviewed by: Member 1
    def __init__(self, depth=None, heuristic=None, ordering=True):
        """Set up the Alpha-Beta agent and its search options."""

        self.depth = depth

        # Use Member 4's heuristic unless another one is supplied.
        self.heuristic = heuristic if heuristic is not None else evaluate

        # Move ordering can be switched off for experiments.
        self.ordering = ordering

        self.nodes = 0
        self.cutoffs = 0
        self.cutoff_log = []
        self.trace = []
        self.visited_states = []

    # Author: Member 3 | Reviewed by: Member 1
    def reset_stats(self):
        """Clear the statistics before starting another search."""

        self.nodes = 0
        self.cutoffs = 0
        self.cutoff_log = []
        self.trace = []
        self.visited_states = []

    # Author: Member 3 | Reviewed by: Member 1
    def _record_node(self, state, depth):
        """Record every state entered during the search.

        The root, terminal states and depth-limit states are included.
        """

        self.nodes += 1

        self.visited_states.append({
            "depth": depth,
            "to_move": state.to_move,
            "status": state.status,
        })

    # Author: Member 3 | Reviewed by: Member 1
    def _get_moves(self, state):
        """Get legal moves using the selected move-ordering option."""

        if self.ordering:
            return order_moves(state)

        return legal_moves(state)

    # Author: Member 3 | Reviewed by: Member 1
    def _alphabeta(self, state, depth, alpha, beta, ai_player):
        """Search the current state and return its best achievable score."""

        self._record_node(state, depth)

        # Finished games use the actual game result.
        if is_terminal(state):
            score = utility(state, ai_player)

            self.trace.append({
                "depth": depth,
                "to_move": state.to_move,
                "status": state.status,
                "score": score,
            })

            return score

        # Estimate unfinished positions when the depth limit is reached.
        if (
            self.search_depth is not None
            and depth >= self.search_depth
        ):
            score = self.heuristic(state, ai_player)

            self.trace.append({
                "depth": depth,
                "to_move": state.to_move,
                "status": state.status,
                "score": score,
                "cutoff": "depth",
            })

            return score

        moves = self._get_moves(state)

        # MAX: AI tries to get the highest possible score.
        if state.to_move == ai_player:

            best_score = float("-inf")

            for index, cell in enumerate(moves):

                child = apply_move(state, cell)

                score = self._alphabeta(
                    child,
                    depth + 1,
                    alpha,
                    beta,
                    ai_player,
                )

                best_score = max(best_score, score)
                alpha = max(alpha, best_score)

                # Prune the remaining branches when beta <= alpha.
                if beta <= alpha:

                    self.cutoffs += 1

                    self.cutoff_log.append({
                        "depth": depth,
                        "player": state.to_move,
                        "move": cell,
                        "alpha": alpha,
                        "beta": beta,
                        "remaining_moves": len(moves) - index - 1,
                    })

                    break

        # MIN: Opponent tries to get the lowest possible score.
        else:

            best_score = float("inf")

            for index, cell in enumerate(moves):

                child = apply_move(state, cell)

                score = self._alphabeta(
                    child,
                    depth + 1,
                    alpha,
                    beta,
                    ai_player,
                )

                best_score = min(best_score, score)
                beta = min(beta, best_score)

                # Prune the remaining branches when beta <= alpha.
                if beta <= alpha:

                    self.cutoffs += 1

                    self.cutoff_log.append({
                        "depth": depth,
                        "player": state.to_move,
                        "move": cell,
                        "alpha": alpha,
                        "beta": beta,
                        "remaining_moves": len(moves) - index - 1,
                    })

                    break

        self.trace.append({
            "depth": depth,
            "to_move": state.to_move,
            "status": state.status,
            "score": best_score,
        })

        return best_score

    # Author: Member 3 | Reviewed by: Member 1
    def __call__(self, state):
        """Choose the best move and return the search information."""

        # Prevent invalid depth values.
        if self.depth is not None and self.depth < 1:
            raise ValueError("depth must be >= 1")

        start = time.perf_counter()

        self.reset_stats()

        ai_player = state.to_move

        # 3x3 uses full search.
        # 4x4 uses the supplied depth, or depth 3 by default.
        if state.size == 3:
            self.search_depth = None
        else:
            self.search_depth = (
                self.depth if self.depth is not None else 3
            )

        # Every entered state is counted, including the root.
        self._record_node(state, 0)

        # Return information without searching an already finished game.
        if is_terminal(state):

            info = {
                "score": utility(state, ai_player),
                "nodes": self.nodes,
                "cutoffs": self.cutoffs,
                "time_ms": (
                    time.perf_counter() - start
                ) * 1000,
            }

            return None, info

        best_cell = None
        best_score = float("-inf")

        # Each root move is searched with a full window.
        # This gives an exact score for each move, so the lowest-cell
        # tie-breaking rule stays consistent when ordering is enabled.
        for cell in self._get_moves(state):

            child = apply_move(state, cell)

            score = self._alphabeta(
                child,
                1,
                float("-inf"),
                float("inf"),
                ai_player,
            )

            # Choose the higher score.
            # If scores are equal, choose the lower cell number.
            if (
                score > best_score
                or (
                    score == best_score
                    and (
                        best_cell is None
                        or cell < best_cell
                    )
                )
            ):
                best_score = score
                best_cell = cell

        elapsed_ms = (time.perf_counter() - start) * 1000

        info = {
            "score": best_score,
            "nodes": self.nodes,
            "cutoffs": self.cutoffs,
            "time_ms": elapsed_ms,
        }

        return best_cell, info
