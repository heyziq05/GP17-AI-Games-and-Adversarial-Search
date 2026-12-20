import unittest
from functools import reduce

from src.game import X, O, EMPTY, DRAW, new_game, apply_move
from src.main import play_game
from src.minimax import MinimaxAgent


# ============================================================
# Author: Mohammad Aeman Bin Muzaldi | Member 2
# Student ID: 105045
# Reviewed by: Muhammad Haziq bin Lukman | Member 1
# ============================================================


class TestMinimax(unittest.TestCase):

    # Author: Member 2 | Reviewed by: Member 1
    def test_forced_win(self):
        state = reduce(
            apply_move, [0, 3, 1, 4], new_game(3)
        )

        cell, info = MinimaxAgent()(state)

        self.assertEqual(cell, 2)
        # Win = 100 + empty cells left: X wins at 2 with 4 cells empty
        self.assertEqual(info["score"], 104)

    # Author: Member 2 | Reviewed by: Member 1
    def test_forced_block(self):
        state = reduce(
            apply_move, [0, 4, 1], new_game(3)
        )

        cell, info = MinimaxAgent()(state)

        self.assertEqual(cell, 2)
        self.assertEqual(info["score"], 0)

    # Author: Member 2 | Reviewed by: Member 1
    def test_finished_game(self):
        state = reduce(
            apply_move, [0, 3, 1, 4, 2], new_game(3)
        )

        cell, info = MinimaxAgent()(state)

        self.assertIsNone(cell)
        self.assertEqual(info["nodes"], 1)

    # Author: Member 2 | Reviewed by: Member 1
    def test_perfect_vs_perfect_draw(self):
        players = {
            X: MinimaxAgent(),
            O: MinimaxAgent()
        }

        final_state = play_game(3, players, verbose=False)

        self.assertEqual(final_state.status, DRAW)
        self.assertIsNone(final_state.winner)

    # Author: Member 2 | Reviewed by: Member 1
    def test_depth_limit(self):
        state = new_game(4)
        heuristic = lambda state, player: 7

        agent1 = MinimaxAgent(depth=1, heuristic=heuristic)
        agent2 = MinimaxAgent(depth=2, heuristic=heuristic)

        cell1, info1 = agent1(state)
        cell2, info2 = agent2(state)

        self.assertEqual(cell1, 0)
        self.assertEqual(cell2, 0)
        self.assertEqual(info1["nodes"], 17)
        self.assertEqual(info2["nodes"], 257)
        self.assertEqual(info1["score"], 7)
        self.assertEqual(info2["score"], 7)

    # Author: Member 2 | Reviewed by: Member 1
    def test_invalid_depth(self):
        state = new_game(4)
        agent = MinimaxAgent(depth=0)

        with self.assertRaisesRegex(
            ValueError, "depth must be >= 1"
        ):
            agent(state)

    # Author: Member 2 | Reviewed by: Member 1
    def test_4x4_real_heuristic_position_4(self):
        state = reduce(
            apply_move,
            [0, 2, 1, 4, 8, 5, 12, 9, 14, 15],
            new_game(4)
        )

        # Uses the actual default heuristic from heuristic.py
        agent = MinimaxAgent(depth=3)

        cell, info = agent(state)

        self.assertEqual(cell, 13)
        # Win = 100 + empty cells left: X wins at 13 with 5 cells empty
        self.assertEqual(info["score"], 105)

    # Author: Member 2 | Reviewed by: Member 1
    def test_no_side_effects(self):
        state = new_game(4)

        agent = MinimaxAgent(
            depth=1, heuristic=lambda state, player: 7
        )

        agent(state)

        self.assertEqual(state.board, [EMPTY] * 16)
        self.assertEqual(state.to_move, X)
        self.assertIsNone(state.winner)


if __name__ == "__main__":
    unittest.main()
