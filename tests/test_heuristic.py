"""
test_heuristic.py - checks for the heuristic and improvement.

Group 17 - TMN3233 Artificial Intelligence
Writer:   Member 4 - Darryl anak Staban Lanjang (103794)
Reviewer: Member 3 - Jayden Aaric anak Pita (104498)

Run from the project folder:
    python -m unittest tests.test_heuristic -v
"""
import random
import unittest

from src.game import X, O, EMPTY, GameState, new_game, apply_move, legal_moves, is_terminal
from src.heuristic import evaluate, order_moves, LIMIT


# Writer: Member 4 | Reviewed by: Member 3
def make_board(x_cells, o_cells, to_move=X, size=4):
    """Build a playing state with X and O on the given cells."""
    board = [EMPTY] * (size * size)
    for cell in x_cells:
        board[cell] = X
    for cell in o_cells:
        board[cell] = O
    return GameState(size, board, to_move=to_move)


class TestEvaluate(unittest.TestCase):

    # Writer: Member 4 | Reviewed by: Member 3
    def test_empty_board_is_zero(self):
        self.assertEqual(evaluate(new_game(4), X), 0)

    # Writer: Member 4 | Reviewed by: Member 3
    def test_centre_worth_more_than_corner(self):
        # cell 5 is on 7 lines, cell 0 on 3 lines
        self.assertEqual(evaluate(make_board([5], []), X), 7)
        self.assertEqual(evaluate(make_board([0], []), X), 3)

    # Writer: Member 4 | Reviewed by: Member 3
    def test_worked_example(self):
        # The report example: X on 0 and 1, O on 5 -> 13 - 5 = +8
        state = make_board([0, 1], [5], to_move=O)
        self.assertEqual(evaluate(state, X), 8)

    # Writer: Member 4 | Reviewed by: Member 3
    def test_swapping_sides_flips_sign(self):
        state = make_board([0, 1], [5], to_move=O)
        self.assertEqual(evaluate(state, O), -evaluate(state, X))

    # Writer: Member 4 | Reviewed by: Member 3
    def test_dead_line_scores_nothing(self):
        # Line (0,1,2) holds X and O -> dead. Only the other lines count.
        with_o = make_board([0, 1], [2], to_move=X)
        # X lines left: (0,4,8)=1, (0,5,10)=1, (1,5,9)=1, (1,6,11)=1 -> 4
        # O lines left: (2,6,10)=1, (2,5,8)=1; (1,2,3) is dead too  -> 2
        self.assertEqual(evaluate(with_o, X), 4 - 2)

    # Writer: Member 4 | Reviewed by: Member 3
    def test_always_inside_limits(self):
        # Many random unfinished boards: score must stay in [-99, +99].
        rng = random.Random(17)
        for _ in range(300):
            state = new_game(4)
            for _ in range(rng.randint(0, 12)):
                if is_terminal(state):
                    break
                state = apply_move(state, rng.choice(legal_moves(state)))
            if not is_terminal(state):
                for player in (X, O):
                    score = evaluate(state, player)
                    self.assertLessEqual(abs(score), LIMIT)

    # Writer: Member 4 | Reviewed by: Member 3
    def test_does_not_change_state(self):
        state = make_board([0, 1], [5], to_move=O)
        before = list(state.board)
        evaluate(state, X)
        self.assertEqual(state.board, before)


class TestOrderMoves(unittest.TestCase):

    # Writer: Member 4 | Reviewed by: Member 3
    def test_same_cells_as_legal_moves(self):
        state = make_board([0, 1], [5, 10], to_move=X)
        self.assertEqual(sorted(order_moves(state)), legal_moves(state))

    # Writer: Member 4 | Reviewed by: Member 3
    def test_winning_move_first(self):
        # X to move with X on 0 and 1 -> cell 2 wins
        state = make_board([0, 1], [5, 10], to_move=X)
        self.assertEqual(order_moves(state)[0], 2)

    # Writer: Member 4 | Reviewed by: Member 3
    def test_block_before_others(self):
        # O threatens 5-10-15; X has no win -> blocking 15 comes first
        state = make_board([0, 3], [5, 10], to_move=X)
        self.assertEqual(order_moves(state)[0], 15)

    # Writer: Member 4 | Reviewed by: Member 3
    def test_win_before_block(self):
        # X can win at 2 and must also block 15: winning comes first
        state = make_board([0, 1, 12], [5, 10, 13], to_move=X)
        order = order_moves(state)
        self.assertEqual(order[0], 2)
        self.assertLess(order.index(2), order.index(15))

    # Writer: Member 4 | Reviewed by: Member 3
    def test_empty_board_centre_first(self):
        order = order_moves(new_game(4))
        self.assertIn(order[0], (5, 6, 9, 10))     # the four centre cells
        self.assertIn(order[-1], (0, 3, 12, 15))   # corners last

    # Writer: Member 4 | Reviewed by: Member 3
    def test_same_order_every_time(self):
        state = make_board([0, 1], [5, 10], to_move=X)
        self.assertEqual(order_moves(state), order_moves(state))

    # Writer: Member 4 | Reviewed by: Member 3
    def test_several_wins_all_before_block(self):
        # X can win at 2, 9 and 10; O threatens 12.
        # All three wins come first, then the block at 12.
        state = make_board([0, 1, 5, 13], [4, 7, 8, 14], to_move=X)
        order = order_moves(state)
        self.assertEqual(set(order[:3]), {2, 9, 10})
        self.assertEqual(order[3], 12)

    # Writer: Member 4 | Reviewed by: Member 3
    def test_several_blocks_all_first(self):
        # X has no win; O threatens 2, 4, 7 and 14.
        # All four blocks come before any other cell.
        state = make_board([0, 3, 15], [5, 6, 10], to_move=X)
        order = order_moves(state)
        self.assertEqual(set(order[:4]), {2, 4, 7, 14})


if __name__ == "__main__":
    unittest.main()
