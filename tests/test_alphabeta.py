
"""
test_alphabeta.py - tests for the Alpha-Beta agent.

Group 17 - TMN3233 Artificial Intelligence
Author: Jayden Aaric Anak Pita | Member 3
Student ID: 104498
Reviewer: Member 1 - Muhammad Haziq Bin Lukman (102743)
"""

import unittest
from functools import reduce

from src.game import X, EMPTY, new_game, apply_move
from src.alphabeta import AlphaBetaAgent


class TestAlphaBetaAgent(unittest.TestCase):

    # Author: Member 3 | Reviewed by: Member 1
    def test_empty_3x3_returns_legal_move(self):

        state = new_game(3)

        move, info = AlphaBetaAgent()(state)

        self.assertIn(move, range(9))
        self.assertEqual(info["score"], 0)
        self.assertGreater(info["nodes"], 1)

    # Author: Member 3 | Reviewed by: Member 1
    def test_forced_win(self):

        state = reduce(
            apply_move,
            [0, 3, 1, 4],
            new_game(3)
        )

        move, info = AlphaBetaAgent()(state)

        self.assertEqual(move, 2)
        self.assertGreaterEqual(info["score"], 100)

    # Author: Member 3 | Reviewed by: Member 1
    def test_finished_game_returns_none_and_info(self):

        state = reduce(
            apply_move,
            [0, 3, 1, 4, 2],
            new_game(3)
        )

        move, info = AlphaBetaAgent()(state)

        self.assertIsNone(move)
        self.assertGreaterEqual(info["score"], 100)
        self.assertEqual(info["nodes"], 1)
        self.assertEqual(info["cutoffs"], 0)

    # Author: Member 3 | Reviewed by: Member 1
    def test_invalid_depth(self):

        agent = AlphaBetaAgent(depth=0)

        with self.assertRaisesRegex(
            ValueError,
            "depth must be >= 1"
        ):
            agent(new_game(4))

    # Author: Member 3 | Reviewed by: Member 1
    def test_depth_limit_uses_supplied_heuristic(self):

        state = new_game(4)

        agent = AlphaBetaAgent(
            depth=1,
            heuristic=lambda current_state, player: 7,
            ordering=False,
        )

        move, info = agent(state)

        self.assertEqual(move, 0)
        self.assertEqual(info["score"], 7)
        self.assertEqual(info["nodes"], 17)

    # Author: Member 3 | Reviewed by: Member 1
    def test_4x4_real_heuristic_position_4(self):

        state = reduce(
            apply_move,
            [0, 2, 1, 4, 8, 5, 12, 9, 14, 15],
            new_game(4)
        )

        agent = AlphaBetaAgent(depth=3)

        move, info = agent(state)

        self.assertEqual(move, 13)
        self.assertGreaterEqual(info["score"], 100)

    # Author: Member 3 | Reviewed by: Member 1
    def test_cutoff_count_matches_log(self):

        agent = AlphaBetaAgent(ordering=True)

        _, info = agent(new_game(3))

        self.assertGreater(info["cutoffs"], 0)
        self.assertEqual(
            info["cutoffs"],
            len(agent.cutoff_log)
        )

    # Author: Member 3 | Reviewed by: Member 1
    def test_node_count_matches_visited_states(self):

        agent = AlphaBetaAgent(ordering=True)

        _, info = agent(new_game(3))

        self.assertEqual(
            info["nodes"],
            len(agent.visited_states)
        )

        self.assertEqual(
            agent.visited_states[0]["depth"],
            0
        )

    # Author: Member 3 | Reviewed by: Member 1
    def test_ordering_changes_search_order_not_result(self):

        state = new_game(4)

        ordered_move, ordered_info = AlphaBetaAgent(
            depth=3,
            ordering=True
        )(state)

        plain_move, plain_info = AlphaBetaAgent(
            depth=3,
            ordering=False
        )(state)

        self.assertEqual(ordered_move, plain_move)
        self.assertEqual(
            ordered_info["score"],
            plain_info["score"]
        )

    # Author: Member 3 | Reviewed by: Member 1
    def test_original_state_is_unchanged(self):

        state = new_game(4)

        before_board = list(state.board)
        before_turn = state.to_move

        agent = AlphaBetaAgent(depth=2)
        agent(state)

        self.assertEqual(state.board, before_board)
        self.assertEqual(state.to_move, before_turn)


if __name__ == "__main__":
    unittest.main()
