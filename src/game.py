"""
game.py - Tic-Tac-Toe rules and game state (3x3 and 4x4, three in a row wins).

Group 17 - TMN3233 Artificial Intelligence
Owner:    Member 1 - Muhammad Haziq bin Lukman (102743)
Reviewer: Member 5 - DANISH ADREEAN BIN AZREE (103778)

SHARED INTERFACE (Members 2-5 code against these names - do not rename):
    X, O, EMPTY                     player / empty-cell markers
    PLAYING, WON, DRAW              status values
    GameState                       board, size, to_move, status, winner
    new_game(size, first=X)         -> GameState
    opponent(player)                -> the other player
    winning_lines(size)             -> tuple of 3-cell tuples
    legal_moves(state)              -> list[int], ascending order
    is_valid_move(state, cell)      -> bool
    apply_move(state, cell)         -> NEW GameState (original never changed)
    check_winner(board, size)       -> X, O or None
    is_terminal(state)              -> bool
    utility(state, ai_player)       -> +(100+empty) / -(100+empty) / 0
    render_board(state)             -> str

Cell numbering: 0-based, row by row.
    3x3:  0 1 2        4x4:   0  1  2  3
          3 4 5               4  5  6  7
          6 7 8               8  9 10 11
                             12 13 14 15
    cell -> (row, col):  row = cell // size, col = cell % size
"""

X = "X"
O = "O"
EMPTY = "."

PLAYING = "playing"
WON = "won"
DRAW = "draw"

WIN_LENGTH = 3          # three in a row wins on BOTH board sizes
WIN_SCORE = 100         # base utility for an AI win; utility() adds empty cells left

SUPPORTED_SIZES = (3, 4)


class GameState:
    """Everything needed to describe one position.

    Attributes:
        size    : 3 or 4
        board   : list of length size*size, each entry X, O or EMPTY
        to_move : X or O (whose turn it is)
        status  : PLAYING, WON or DRAW
        winner  : X, O or None
    """

    # Author: Member 1 | Reviewed by: Member 5
    def __init__(self, size, board=None, to_move=X, status=PLAYING, winner=None):
        if size not in SUPPORTED_SIZES:
            raise ValueError(f"board size must be one of {SUPPORTED_SIZES}, got {size!r}")
        if board is None:
            board = [EMPTY] * (size * size)
        if len(board) != size * size:
            raise ValueError(f"a {size}x{size} board needs {size * size} cells, got {len(board)}")
        self.size = size
        self.board = list(board)        # always store our OWN copy of the list
        self.to_move = to_move
        self.status = status
        self.winner = winner

    # Author: Member 1 | Reviewed by: Member 5
    def copy(self):
        """Return an independent copy (changing the copy must not change self)."""
        return GameState(self.size, self.board, self.to_move, self.status, self.winner)

    def __repr__(self):
        return (f"GameState(size={self.size}, to_move={self.to_move}, "
                f"status={self.status}, winner={self.winner}, board={''.join(self.board)})")


# Author: Member 1 | Reviewed by: Member 5
def new_game(size, first=X):
    """Return an empty board of the given size with `first` to move."""
    return GameState(size, to_move=first)


# Author: Member 1 | Reviewed by: Member 5
def opponent(player):
    """X -> O, O -> X."""
    return O if player == X else X


# Lines never change for a given board size, so work them out once and reuse
# (the search calls check_winner a huge number of times).
_LINES_CACHE = {}


# Author: Member 1 | Reviewed by: Member 5
def winning_lines(size):
    """Return every line of 3 consecutive cells, as tuples of cell numbers.

    Includes horizontal, vertical, diagonal (down-right) and anti-diagonal
    (down-left) lines. On 4x4 lines overlap, e.g. (0,1,2) and (1,2,3).
    Counts: 3x3 -> 8 lines, 4x4 -> 24 lines.
    The result is a tuple, so callers cannot change the shared cache.
    """
    if size not in _LINES_CACHE:
        lines = []
        # (row step, column step): right, down, down-right, down-left
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for row in range(size):
            for col in range(size):
                for d_row, d_col in directions:
                    cells = [(row + i * d_row, col + i * d_col) for i in range(WIN_LENGTH)]
                    # keep the line only if all three cells are on the board
                    if all(0 <= r < size and 0 <= c < size for r, c in cells):
                        lines.append(tuple(r * size + c for r, c in cells))
        _LINES_CACHE[size] = tuple(lines)
    return _LINES_CACHE[size]


# Author: Member 1 | Reviewed by: Member 5
def legal_moves(state):
    """Empty cells in ascending order. Empty list if the game is over.

    Ascending order matters: it is the default move order / tie-break
    rule used by minimax and alpha-beta.
    """
    if state.status != PLAYING:
        return []
    return [cell for cell, mark in enumerate(state.board) if mark == EMPTY]


# Author: Member 1 | Reviewed by: Member 5
def is_valid_move(state, cell):
    """True only if the game is still PLAYING, `cell` is an int on the board
    (0 <= cell < size*size) and that cell is EMPTY."""
    if state.status != PLAYING:
        return False
    if not isinstance(cell, int) or isinstance(cell, bool):
        return False
    if cell < 0 or cell >= len(state.board):
        return False
    return state.board[cell] == EMPTY


# Author: Member 1 | Reviewed by: Member 5
def check_winner(board, size):
    """Return X or O if that player has 3 in a row on `board`, else None."""
    for a, b, c in winning_lines(size):
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return board[a]
    return None


# Author: Member 1 | Reviewed by: Member 5
def apply_move(state, cell):
    """Return a NEW state with the current player's mark placed on `cell`.

    - Illegal move -> ValueError; the original state is untouched, so the
      board and turn stay the same.
    - Works on a copy, never on `state` itself.
    - Win is checked BEFORE draw, so a last move that fills the board and
      completes a line is a win, not a draw.
    """
    if not is_valid_move(state, cell):
        raise ValueError(f"illegal move: {cell!r}")

    new_state = state.copy()
    new_state.board[cell] = state.to_move

    winner = check_winner(new_state.board, new_state.size)
    if winner is not None:
        new_state.status = WON
        new_state.winner = winner
    elif EMPTY not in new_state.board:
        new_state.status = DRAW
    else:
        new_state.to_move = opponent(state.to_move)
    return new_state


# Author: Member 1 | Reviewed by: Member 5
def is_terminal(state):
    """True if the game is won or drawn."""
    return state.status != PLAYING


# Author: Member 1 | Reviewed by: Member 5
def utility(state, ai_player):
    """Score a FINISHED game from ai_player's point of view:
        win  = +(100 + empty cells left)
        loss = -(100 + empty cells left)
        draw = 0
    The empty-cell bonus makes a faster win score higher (and a faster loss
    score lower), so the search takes the quickest win and delays a loss.
    Every win is still >= 100, above any heuristic score (max 99).
    Raises ValueError if the game is not finished (heuristic scores for
    unfinished positions are Member 4's job).
    """
    if not is_terminal(state):
        raise ValueError("utility() is only defined for finished games")
    if state.winner is None:
        return 0
    bonus = state.board.count(EMPTY)   # faster win = more empty cells left
    return (WIN_SCORE + bonus) if state.winner == ai_player else -(WIN_SCORE + bonus)


# Author: Member 1 | Reviewed by: Member 5
def render_board(state):
    """Return the board as text: empty cells show their NUMBER (so the human
    knows what to type), taken cells show X or O.

         X |  1 |  2
        ---+----+---
         3 |  O |  5
        ---+----+---
         6 |  7 |  X
    """
    size = state.size
    width = len(str(size * size - 1))       # widest cell number (1 or 2 digits)
    rows = []
    for r in range(size):
        cells = []
        for c in range(size):
            cell = r * size + c
            mark = state.board[cell]
            text = str(cell) if mark == EMPTY else mark
            cells.append(text.rjust(width))
        rows.append(" " + " | ".join(cells))
    separator = "\n" + "+".join("-" * (width + 2) for _ in range(size)) + "\n"
    return separator.join(rows)
