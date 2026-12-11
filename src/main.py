"""
main.py - command-line game.

Group 17 - TMN3233 Artificial Intelligence
Owner:    Member 1 - Muhammad Haziq bin Lukman (102743)
Reviewer: Member 5 - DANISH ADREEAN BIN AZREE (103778)

Run from the PROJECT folder (the one containing src/):
    python -m src.main

Flow:
    1. ask board size (3 or 4)
    2. ask mode: 1 Human vs AI, 2 AI vs Random, 3 AI vs AI
    3. ask which agent(s): random / minimax / alphabeta  (+ depth on 4x4)
    4. loop: show board -> get move (human input or agent) -> apply_move
       -> after every AI move print: cell, score, nodes, cutoffs, time
    5. print final result (X wins / O wins / draw)

AGENT CONTRACT for Member 2 (MOHAMMAD AEMAN BIN MUZALDI, 105045) and
Member 3 (Jayden Aaric Anak Pita, 104498) so main.py can load their agents:
    src/minimax.py    must define   class MinimaxAgent(depth=None)
    src/alphabeta.py  must define   class AlphaBetaAgent(depth=None)
    calling an agent:   cell, info = agent(state)
        - the agent plays for state.to_move (it reads this from the state)
        - depth=None means search to the end of the game (3x3)
        - info = {"score": int, "nodes": int, "cutoffs": int, "time_ms": float}
"""
from src.game import (X, O, DRAW, new_game, apply_move, is_valid_move,
                      is_terminal, render_board)
from src.random_agent import RandomAgent, DEFAULT_SEED

AGENT_NAMES = {"1": "random", "2": "minimax", "3": "alphabeta"}


class QuitGame(Exception):
    """Raised when the user types q to leave the game."""


# Author: Member 1 | Reviewed by: Member 5
def ask_choice(prompt, options):
    """Keep asking until the user types one of `options` (list of strings).
    Return the chosen string. Typing q quits."""
    while True:
        answer = input(prompt).strip().lower()
        if answer == "q":
            raise QuitGame
        if answer in options:
            return answer
        print(f"  Please type one of: {', '.join(options)} (or q to quit)")


# Author: Member 1 | Reviewed by: Member 5
def ask_depth(default=3):
    """Ask the search depth in plies (used on 4x4). Enter = default."""
    while True:
        answer = input(f"Search depth in plies, 1-8 [Enter = {default}]: ").strip().lower()
        if answer == "q":
            raise QuitGame
        if answer == "":
            return default
        if answer.isdigit() and 1 <= int(answer) <= 8:
            return int(answer)
        print("  Please type a whole number from 1 to 8")


# Author: Member 1 | Reviewed by: Member 5
def make_agent(name, depth=None, seed=DEFAULT_SEED):
    """Return an agent callable: agent(state) -> (cell, info).

    "random"    -> RandomAgent(seed)
    "minimax"   -> MinimaxAgent(depth)      from src/minimax.py   (Member 2)
    "alphabeta" -> AlphaBetaAgent(depth)    from src/alphabeta.py (Member 3)

    If a teammate's file is not ready yet, say so and fall back to random so
    the game still runs.
    """
    if name == "random":
        return RandomAgent(seed)
    try:
        if name == "minimax":
            from src.minimax import MinimaxAgent
            return MinimaxAgent(depth=depth)
        if name == "alphabeta":
            from src.alphabeta import AlphaBetaAgent
            return AlphaBetaAgent(depth=depth)
    except (ImportError, AttributeError):
        print(f"  [{name} is not ready yet - using the random agent instead]")
        return RandomAgent(seed)
    raise ValueError(f"unknown agent name: {name!r}")


# Author: Member 1 | Reviewed by: Member 5
def get_human_move(state):
    """Ask for a cell number until it is valid; return it as int.

    Rejects non-numbers, out-of-range numbers and taken cells, and says why.
    Nothing is applied until the move is valid, so board and turn never change
    on a bad input."""
    size_sq = state.size * state.size
    while True:
        text = input(f"Your move ({state.to_move}) - cell number 0-{size_sq - 1} (q to quit): ").strip()
        if text.lower() == "q":
            raise QuitGame
        try:
            cell = int(text)
        except ValueError:
            print("  That is not a number. Type the number shown in an empty cell.")
            continue
        if cell < 0 or cell >= size_sq:
            print(f"  Cell {cell} is off the board. Choose from 0 to {size_sq - 1}.")
        elif not is_valid_move(state, cell):
            print(f"  Cell {cell} is already taken. Choose an empty cell.")
        else:
            return cell


# Author: Member 1 | Reviewed by: Member 5
def print_ai_info(player, cell, info):
    """One line after each AI move, e.g.
    AI (O) -> cell 4 | score 0 | nodes 549946 | cutoffs 0 | time 812.35 ms
    (score is '-' for the random agent, which does not search)"""
    score = "-" if info.get("score") is None else info["score"]
    print(f"AI ({player}) -> cell {cell} | score {score} | nodes {info.get('nodes', 0)}"
          f" | cutoffs {info.get('cutoffs', 0)} | time {info.get('time_ms', 0.0):.2f} ms")


# Author: Member 1 | Reviewed by: Member 5
def result_text(state):
    """Final result as a sentence."""
    if state.status == DRAW:
        return "It's a draw!"
    return f"{state.winner} wins!"


# Author: Member 1 | Reviewed by: Member 5
def play_game(size, players, verbose=True):
    """Play one full game and return the final GameState.

    players: dict {X: controller, O: controller}
             controller is the string "human" or an agent callable.
    verbose=False prints nothing (used by Member 5's experiment script).
    """
    state = new_game(size)
    while not is_terminal(state):
        if verbose:
            print()
            print(render_board(state))
            print()
        controller = players[state.to_move]
        if controller == "human":
            cell = get_human_move(state)
        else:
            cell, info = controller(state)
            if verbose:
                print_ai_info(state.to_move, cell, info)
        state = apply_move(state, cell)

    if verbose:
        print()
        print(render_board(state))
        print()
        print("=== " + result_text(state) + " ===")
    return state


# Author: Member 1 | Reviewed by: Member 5
def setup_game():
    """Ask the settings and return (size, players, description)."""
    size = int(ask_choice("Board size (3 or 4): ", ["3", "4"]))
    print("Mode: 1) Human vs AI   2) AI vs Random   3) AI vs AI")
    mode = ask_choice("Choose mode (1/2/3): ", ["1", "2", "3"])

    # 3x3 is searched to the end of the game (depth None); 4x4 needs a limit.
    depth = None if size == 3 else ask_depth()

    agent_menu = "1) random   2) minimax   3) alphabeta"

    if mode == "1":
        print(f"AI agent: {agent_menu}")
        ai_name = AGENT_NAMES[ask_choice("Choose AI agent (1/2/3): ", ["1", "2", "3"])]
        human_mark = ask_choice("Do you want to play X (moves first) or O? ", ["x", "o"]).upper()
        ai = make_agent(ai_name, depth)
        players = {human_mark: "human", (O if human_mark == X else X): ai}
        description = f"Human ({human_mark}) vs {ai_name}"
    elif mode == "2":
        print(f"AI agent: {agent_menu}")
        ai_name = AGENT_NAMES[ask_choice("Choose AI agent (1/2/3): ", ["1", "2", "3"])]
        ai_mark = ask_choice("Should the AI play X (moves first) or O? ", ["x", "o"]).upper()
        ai = make_agent(ai_name, depth)
        rnd = make_agent("random")
        players = {ai_mark: ai, (O if ai_mark == X else X): rnd}
        description = f"{ai_name} ({ai_mark}) vs random"
    else:
        print(f"Agent for X: {agent_menu}")
        x_name = AGENT_NAMES[ask_choice("Choose agent for X (1/2/3): ", ["1", "2", "3"])]
        print(f"Agent for O: {agent_menu}")
        o_name = AGENT_NAMES[ask_choice("Choose agent for O (1/2/3): ", ["1", "2", "3"])]
        players = {X: make_agent(x_name, depth), O: make_agent(o_name, depth, seed=DEFAULT_SEED + 1)}
        description = f"{x_name} (X) vs {o_name} (O)"

    depth_text = "full search" if depth is None else f"depth {depth} plies"
    return size, players, f"{size}x{size}, {description}, {depth_text}"


# Author: Member 1 | Reviewed by: Member 5
def main():
    """Ask the settings, play, and offer to play again."""
    print("=== TMN3233 Group 17 - Tic-Tac-Toe (3 in a row) ===")
    print("Type q at any prompt to quit.\n")
    try:
        while True:
            size, players, description = setup_game()
            print(f"\nStarting: {description}")
            play_game(size, players)
            again = ask_choice("\nPlay again? (y/n): ", ["y", "n"])
            if again == "n":
                break
            print()
    except (QuitGame, EOFError, KeyboardInterrupt):
        print("\nGoodbye!")


if __name__ == "__main__":
    main()
