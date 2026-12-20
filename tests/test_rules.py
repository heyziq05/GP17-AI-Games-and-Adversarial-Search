"""
test_rules.py - rule tests for src/game.py and src/random_agent.py

Group 17 - TMN3233 Artificial Intelligence
Owner:    Member 1 - Muhammad Haziq bin Lukman (102743)
Reviewer: Member 5 - DANISH ADREEAN BIN AZREE (103778)
Run from the PROJECT folder:
    python -m unittest discover tests -v

Board strings below are read row by row: "X", "O" or "." (empty).
"""
import unittest

from src.game import (X, O, EMPTY, PLAYING, WON, DRAW, GameState, new_game,
                      winning_lines, legal_moves, is_valid_move, apply_move,
                      check_winner, is_terminal, utility, opponent)
from src.random_agent import RandomAgent


def state_from(rows, to_move):
    """Build a PLAYING state from a list of row strings, e.g. ["X.O", ...]."""
    board = list("".join(rows))
    size = len(rows)
    return GameState(size, board=board, to_move=to_move)


class TestSetup(unittest.TestCase):
    def test_new_game_3x3(self):
        s = new_game(3)
        self.assertEqual(s.size, 3)
        self.assertEqual(s.board, [EMPTY] * 9)
        self.assertEqual(s.to_move, X)
        self.assertEqual(s.status, PLAYING)
        self.assertIsNone(s.winner)

    def test_new_game_4x4(self):
        s = new_game(4)
        self.assertEqual(len(s.board), 16)

    def test_bad_size_rejected(self):
        with self.assertRaises(ValueError):
            new_game(5)

    def test_opponent(self):
        self.assertEqual(opponent(X), O)
        self.assertEqual(opponent(O), X)

    def test_line_counts(self):
        self.assertEqual(len(winning_lines(3)), 8)
        self.assertEqual(len(winning_lines(4)), 24)

    def test_legal_moves_ascending(self):
        s = state_from(["X..", ".O.", "..."], X)
        self.assertEqual(legal_moves(s), [1, 2, 3, 5, 6, 7, 8])


class TestWins3x3(unittest.TestCase):
    # each: (rows before the last move, player to move, last move cell)
    def _play_and_expect_win(self, rows, player, cell):
        s = state_from(rows, player)
        s2 = apply_move(s, cell)
        self.assertEqual(s2.status, WON)
        self.assertEqual(s2.winner, player)
        self.assertTrue(is_terminal(s2))

    def test_horizontal(self):
        self._play_and_expect_win(["XX.", "OO.", "..."], X, 2)

    def test_vertical(self):
        self._play_and_expect_win(["XO.", "XO.", "..."], X, 6)

    def test_diagonal(self):
        self._play_and_expect_win(["XO.", ".X.", "O.."], X, 8)

    def test_anti_diagonal(self):
        self._play_and_expect_win(["XXO", ".O.", "..X"], O, 6)


class TestWins4x4(unittest.TestCase):
    def _expect_winner(self, rows, winner):
        board = list("".join(rows))
        self.assertEqual(check_winner(board, 4), winner)

    def test_horizontal_from_edge(self):
        self._expect_winner(["XXX.", "OO..", "....", "...."], X)

    def test_horizontal_not_from_edge(self):
        # cells 5,6,7 - line starts in column 1, away from the left edge
        self._expect_winner(["O...", ".XXX", "O...", "...."], X)

    def test_vertical_not_from_edge(self):
        # cells 6,10,14 - starts on row 1
        self._expect_winner(["XX..", "..O.", "..O.", "..O."], O)

    def test_diagonal_not_from_edge(self):
        # cells 5,10,15 - starts at (1,1)
        self._expect_winner(["O...", ".X..", "O.X.", "...X"], X)

    def test_anti_diagonal(self):
        # cells 3,6,9
        self._expect_winner(["X..O", "X.O.", ".O..", "X..."], O)

    def test_two_in_a_row_is_not_a_win(self):
        self._expect_winner(["XX.X", "....", "....", "...."], None)

    def test_win_via_apply_move_4x4(self):
        s = state_from(["O...", ".XX.", "O...", "...."], X)
        s2 = apply_move(s, 7)          # makes 5,6,7
        self.assertEqual(s2.status, WON)
        self.assertEqual(s2.winner, X)


class TestDraws(unittest.TestCase):
    def test_full_board_draw_3x3(self):
        # X O X / X O O / O X .  -> X plays 8, no line made
        s = state_from(["XOX", "XOO", "OX."], X)
        s2 = apply_move(s, 8)
        self.assertEqual(s2.status, DRAW)
        self.assertIsNone(s2.winner)
        self.assertEqual(utility(s2, X), 0)

    def test_last_move_win_is_win_not_draw(self):
        # X O X / O X O / O X .  -> X plays 8 = fills board AND wins diagonal
        s = state_from(["XOX", "OXO", "OX."], X)
        s2 = apply_move(s, 8)
        self.assertEqual(s2.status, WON)
        self.assertEqual(s2.winner, X)

    def test_full_board_draw_4x4(self):
        # no three in a row anywhere; last cell 15 filled by X
        s = state_from(["XXOO", "OOXX", "XXOO", "OOX."], X)
        s2 = apply_move(s, 15)
        self.assertEqual(s2.status, DRAW)


class TestIllegalMoves(unittest.TestCase):
    def setUp(self):
        self.s = state_from(["X..", ".O.", "..."], X)
        self.board_before = list(self.s.board)

    def _assert_rejected(self, cell):
        self.assertFalse(is_valid_move(self.s, cell))
        with self.assertRaises(ValueError):
            apply_move(self.s, cell)
        self.assertEqual(self.s.board, self.board_before)   # board unchanged
        self.assertEqual(self.s.to_move, X)                  # turn unchanged

    def test_occupied_cell(self):
        self._assert_rejected(4)

    def test_negative_cell(self):
        self._assert_rejected(-1)

    def test_too_large_cell(self):
        self._assert_rejected(9)

    def test_move_after_game_over(self):
        s = state_from(["XX.", "OO.", "..."], X)
        done = apply_move(s, 2)
        self.assertEqual(legal_moves(done), [])
        with self.assertRaises(ValueError):
            apply_move(done, 5)


class TestNoSideEffects(unittest.TestCase):
    def test_apply_move_does_not_change_original(self):
        s = new_game(3)
        s2 = apply_move(s, 4)
        self.assertEqual(s.board, [EMPTY] * 9)
        self.assertEqual(s.to_move, X)
        self.assertEqual(s2.board[4], X)
        self.assertEqual(s2.to_move, O)

    def test_copy_is_independent(self):
        s = new_game(3)
        c = s.copy()
        c.board[0] = X
        self.assertEqual(s.board[0], EMPTY)


class TestUtility(unittest.TestCase):
    def test_scores(self):
        won = apply_move(state_from(["XX.", "OO.", "..."], X), 2)
        # win = 100 + empty cells left (4 here); loss is the negative
        self.assertGreaterEqual(utility(won, X), 100)
        self.assertLessEqual(utility(won, O), -100)
        self.assertEqual(utility(won, X), 104)
        self.assertEqual(utility(won, O), -104)

    def test_faster_win_scores_higher(self):
        fast = apply_move(state_from(["XX.", "OO.", "..."], X), 2)    # 4 empty left
        slow = apply_move(state_from(["XX.", "OOX", "O.."], X), 2)   # 2 empty left
        self.assertGreater(utility(fast, X), utility(slow, X))
        self.assertLess(utility(fast, O), utility(slow, O))

    def test_not_finished_raises(self):
        with self.assertRaises(ValueError):
            utility(new_game(3), X)


class TestRandomAgent(unittest.TestCase):
    def test_always_legal(self):
        agent = RandomAgent(seed=1)
        s = state_from(["X..", ".O.", "..."], X)
        for _ in range(50):
            cell, info = agent(s)
            self.assertIn(cell, legal_moves(s))
            self.assertEqual(set(info), {"score", "nodes", "cutoffs", "time_ms"})

    def test_same_seed_same_moves(self):
        a, b = RandomAgent(seed=17), RandomAgent(seed=17)
        s = new_game(4)
        self.assertEqual([a(s)[0] for _ in range(10)],
                         [b(s)[0] for _ in range(10)])

    def test_finished_game_raises(self):
        done = apply_move(state_from(["XX.", "OO.", "..."], X), 2)
        with self.assertRaises(ValueError):
            RandomAgent()(done)


if __name__ == "__main__":
    unittest.main()
