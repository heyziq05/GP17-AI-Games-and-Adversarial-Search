# Author: Member 5 | Reviewed by: Member 1
# 5 fixed 4x4 positions for experiments.
# Cells are numbered 0..15, row by row.

from src.game import new_game, apply_move, X, O, is_terminal

# Settings for the experiments (to be used by Member 5's experiment script)
EXPERIMENT_SETTINGS = {
    "board_size": 4,
    "depth": 4,  # Standard depth for 4x4 testing
    "random_seed": 42
}

POSITIONS = [
    {
        "id": 1,
        "description": "Early Game (4 moves)",
        "moves": [0, 5, 1, 10], 
        "to_move": X
    },
    {
        "id": 2,
        "description": "Early-Mid Game (6 moves)",
        "moves": [0, 1, 5, 10, 15, 4],
        "to_move": X
    },
    {
        "id": 3,
        "description": "Mid Game (8 moves) - No immediate threats",
        "moves": [0, 1, 3, 4, 5, 10, 14, 12],
        "to_move": X
    },
    {
        "id": 4,
        "description": "Mid-Late Game - Forced Win for X (10 moves)",
        "moves": [0, 2, 1, 4, 8, 5, 12, 9, 14, 15],
        "to_move": X # Correct AI move: 13
    },
    {
        "id": 5,
        "description": "Late Game - Forced Block for O (11 moves)",
        "moves": [0, 1, 8, 3, 2, 5, 6, 10, 11, 13, 14],
        "to_move": O # Correct AI move: 4 (blocks X from winning 0-4-8)
    }
]

def get_test_states():
    """Builds and returns the 5 game states using src.game functions."""
    states = []
    for p in POSITIONS:
        state = new_game(4, first=X)
        for move in p["moves"]:
            state = apply_move(state, move)
        
        # Verify the state is not terminal and it's the correct player's turn
        assert not is_terminal(state), f"Position {p['id']} is terminal!"
        assert state.to_move == p["to_move"], f"Position {p['id']} turn mismatch!"
        
        states.append({
            "id": p["id"],
            "description": p["description"],
            "state": state
        })
    return states

if __name__ == "__main__":
    # Quick self-test
    states = get_test_states()
    print(f"Successfully loaded {len(states)} positions.")
    for s in states:
        print(f"Pos {s['id']}: {s['description']}")
