"""
heuristic.py - 4x4 heuristic and improvement

Group 17 - TMN3233 Artificial Intelligence
Writer:   Member 4 - Darryl anak Staban Lanjang (103794)
Reviewer: Member 3 - Jayden Aaric anak Pita (104498)

USED BY:
    evaluate(state, ai_player)      -> int, always between -99 and +99
        Called by minimax / alpha-beta ONLY at the depth limit on a game
        that is not finished.

        Completed games never reach the heuristic. They use the terminal
        utility from game.utility():
            +100  AI wins
            -100  AI loses
               0  draw
        The heuristic is clipped to -99..+99, so a real win or loss
        always counts more than any heuristic guess.

    order_moves(state)              -> list of legal cells, best-first
        The "meaningful modification" (move ordering). Instead of
        searching cells in increasing order, alpha-beta can search them
        in this order. It returns exactly the SAME cells as
        legal_moves(), only in a different order. Hence the minimax
        result is unaffected - only the number of nodes visited changes
        (more pruning when good moves come first).

HEURISTIC FORMULA (open-lines count):
    For every 3-cell winning line on the board:
        - if line has BOTH players' marks -> dead, worth 0 to both
        - if line has only AI marks       -> AI gets WEIGHTS[number of marks]
        - if line has only opponent marks -> opponent gets WEIGHTS[...]
    score = AI total - opponent total, then clipped to [-99, +99]

    WEIGHTS: 1 mark = 1 point, 2 marks = 10 points.
    Two marks in an open line is just one move away from victory, hence
    it is valued more highly than just one mark.

    Example (4x4, AI = X): X on 0 and 1, O on 5
        X lines: (0,1,2)=10, (0,4,8)=1, (1,2,3)=1, (1,6,11)=1     -> 13
        dead:    (0,5,10), (1,5,9)  (contain X and O)             -> 0
        O lines: (4,5,6), (5,6,7), (5,9,13), (5,10,15), (2,5,8)   -> 5
        score = 13 - 5 = +8

KNOWN WEAKNESS:
    Whilst calculating scores, the player's turn is not taken into
    account. An open two-in-a-row for the NEXT player to move is in fact
    a winning position, but it only scores +10. This can be recognised
    by searching one ply deeper, something the heuristic alone does not do.
"""

from src.game import winning_lines, opponent, legal_moves

# Points for a line that only one player has marks in.
# Index = how many of that player's marks are in the line.
# (3 marks never happens here: that game is already won.)
WEIGHTS = {0: 0, 1: 1, 2: 10}

# Heuristic scores must stay strictly between -100 and +100.
LIMIT = 99


# Writer: Member 4 | Reviewed by: Member 3
def evaluate(state, ai_player):
    """Score an unfinished position from ai_player's point of view.

    Positive = good for ai_player, negative = good for the opponent.
    Always returns an int between -99 and +99.
    """
    opp = opponent(ai_player)
    ai_total = 0
    opp_total = 0

    for line in winning_lines(state.size):
        marks = [state.board[cell] for cell in line]
        ai_count = marks.count(ai_player)
        opp_count = marks.count(opp)

        # A line with both players' marks can never be completed.
        if ai_count > 0 and opp_count > 0:
            continue

        # At most one of these is non-zero, because the line is not dead.
        # An empty line adds WEIGHTS[0] = 0 to both.
        ai_total += WEIGHTS[ai_count]
        opp_total += WEIGHTS[opp_count]

    score = ai_total - opp_total
    # Clip so a heuristic guess can never equal a real win (+100) or loss (-100).
    return max(-LIMIT, min(LIMIT, score))


# Writer: Member 4 | Reviewed by: Member 3
def _completes_line(board, size, cell, player):
    """True if `player` placing a mark on `cell` makes three in a row."""
    for line in winning_lines(size):
        if cell in line:
            others = [c for c in line if c != cell]
            if all(board[c] == player for c in others):
                return True
    return False


# Lines each cell belongs to, worked out once per board size.
_LINE_COUNT_CACHE = {}


# Writer: Member 4 | Reviewed by: Member 3
def _lines_through(size):
    """List: for each cell, how many winning lines pass through it.
    Centre cells are in more lines than corners (4x4: 7 vs 3)."""
    if size not in _LINE_COUNT_CACHE:
        counts = [0] * (size * size)
        for line in winning_lines(size):
            for cell in line:
                counts[cell] += 1
        _LINE_COUNT_CACHE[size] = counts
    return _LINE_COUNT_CACHE[size]


# Writer: Member 4 | Reviewed by: Member 3
def order_moves(state):
    """Return the legal cells, best-looking first.

    Groups, in this order:
        0. cells that win immediately for the player to move
        1. cells that block the opponent's immediate win
        2. all other cells
    Inside each group: cells on more winning lines first (centre before
    corners), then the lower cell number first. Every step is fixed, so
    the same state always gives the same order (deterministic).
    """
    me = state.to_move
    opp = opponent(me)
    line_count = _lines_through(state.size)

    def sort_key(cell):
        if _completes_line(state.board, state.size, cell, me):
            group = 0
        elif _completes_line(state.board, state.size, cell, opp):
            group = 1
        else:
            group = 2
        return (group, -line_count[cell], cell)

    return sorted(legal_moves(state), key=sort_key)