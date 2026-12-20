# Author: Member 5 | Reviewed by: Member 4
# Experiment script for Test A, Test B, and AI vs Random games.
# Falls back to RandomAgent if Minimax/AlphaBeta are not ready yet.

import os
import csv
import time
import statistics
import random
from src.game import new_game, apply_move, is_terminal, legal_moves, X, O
from positions.positions import get_test_states

# Try to import agents. If they don't exist yet, use RandomAgent as a placeholder.
try:
    from src.minimax import MinimaxAgent
except ImportError:
    print("[WARNING] src/minimax.py not found. Using RandomAgent for Minimax.")
    from src.random_agent import RandomAgent
    class MinimaxAgent:
        def __init__(self, depth=None, ordering=False):
            self.agent = RandomAgent()
        def __call__(self, state):
            return self.agent(state)

try:
    from src.alphabeta import AlphaBetaAgent
except ImportError:
    print("[WARNING] src/alphabeta.py not found. Using RandomAgent for AlphaBeta.")
    from src.random_agent import RandomAgent
    class AlphaBetaAgent:
        def __init__(self, depth=None, ordering=False):
            self.agent = RandomAgent()
        def __call__(self, state):
            return self.agent(state)

from src.random_agent import RandomAgent, DEFAULT_SEED

# Settings
DEPTH = 4
TIMING_REPEATS = 5
NUM_GAMES = 20  # 10 games AI starts, 10 games Random starts

def get_agent(name, depth, ordering=False):
    if name == "random":
        return RandomAgent()
    elif name == "minimax":
        return MinimaxAgent(depth=depth)
    elif name == "alphabeta":
        return AlphaBetaAgent(depth=depth, ordering=ordering)   # <-- pass the flag
    raise ValueError(f"Unknown agent: {name}")

def run_search_test(positions, agent_name, depth, use_improvement=False):
    """Runs Test A or B: runs the agent on the 5 positions and logs median time.
    use_improvement=True turns move ordering ON for the Alpha-Beta agent."""
    results = []
    agent = get_agent(agent_name, depth, ordering=use_improvement)   # <-- FIXED

    for pos in positions:
        state = pos["state"]

        # Run 5 times to get median time
        times = []
        last_info = {}
        best_cell = None

        for _ in range(TIMING_REPEATS):
            cell, info = agent(state)
            times.append(info.get("time_ms", 0.0))
            last_info = info
            best_cell = cell

        median_time = statistics.median(times)

        results.append({
            "position_id": pos["id"],
            "player": state.to_move,
            "depth": depth,
            "algorithm": agent_name + ("_improved" if use_improvement else ""),
            "cell": best_cell,
            "score": last_info.get("score", 0),
            "nodes": last_info.get("nodes", 0),
            "cutoffs": last_info.get("cutoffs", 0),
            "median_time_ms": round(median_time, 2)
        })
    return results

def play_ai_vs_random(ai_agent, random_agent, ai_starts=True):
    """Plays one game. Returns 'AI', 'Random', or 'Draw'."""
    state = new_game(4, first=X if ai_starts else O)

    while not is_terminal(state):
        if state.to_move == X:
            agent = ai_agent if ai_starts else random_agent
        else:
            agent = random_agent if ai_starts else ai_agent

        cell, info = agent(state)
        state = apply_move(state, cell)

    if state.winner is None:
        return "Draw"
    elif (state.winner == X and ai_starts) or (state.winner == O and not ai_starts):
        return "AI"
    else:
        return "Random"

def run_game_tests():
    """Plays 20 games (10 AI starts, 10 Random starts)."""
    results = []
    # Use Alpha-Beta WITH ordering as the main AI for the games
    ai_agent = get_agent("alphabeta", DEPTH, ordering=True)

    for i in range(NUM_GAMES // 2):
        # AI plays X (starts)
        random.seed(DEFAULT_SEED + i)
        rnd_agent = RandomAgent(seed=DEFAULT_SEED + i)
        outcome = play_ai_vs_random(ai_agent, rnd_agent, ai_starts=True)
        results.append({"game_id": i + 1, "ai_starts": "Yes", "outcome": outcome})

        # AI plays O (Random starts)
        rnd_agent2 = RandomAgent(seed=DEFAULT_SEED + i + 100)
        outcome2 = play_ai_vs_random(ai_agent, rnd_agent2, ai_starts=False)
        results.append({"game_id": i + 11, "ai_starts": "No", "outcome": outcome2})

    return results

def save_to_csv(filename, data, fieldnames):
    """Saves data to the results/ folder."""
    os.makedirs("results", exist_ok=True)
    filepath = os.path.join("results", filename)
    with open(filepath, mode='w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"Saved {len(data)} rows to {filepath}")

def main():
    print("=== Starting Experiments ===")
    positions = get_test_states()

    print("Running Search Tests (Test A & B)...")
    search_results = []
    # Test A: Minimax vs Alpha-Beta (ordering OFF for both)
    search_results.extend(run_search_test(positions, "minimax", DEPTH, use_improvement=False))
    search_results.extend(run_search_test(positions, "alphabeta", DEPTH, use_improvement=False))
    # Test B: Alpha-Beta improvement (ordering ON) — compared against the OFF baseline above
    search_results.extend(run_search_test(positions, "alphabeta", DEPTH, use_improvement=True))

    save_to_csv("search_results.csv", search_results,
                ["position_id", "player", "depth", "algorithm", "cell", "score", "nodes", "cutoffs", "median_time_ms"])

    print("Running 20 AI vs Random Games...")
    game_results = run_game_tests()
    save_to_csv("game_results.csv", game_results, ["game_id", "ai_starts", "outcome"])

    print("=== Experiments Complete ===")

if __name__ == "__main__":
    main()