from src.game import new_game
from src.alphabeta import AlphaBetaAgent

state = new_game(3)
agent = AlphaBetaAgent(ordering=True)

move, info = agent(state)

print("=" * 55)
print("ALPHA-BETA PRUNING - SEARCH TRACE")
print("=" * 55)

print("\nSelected move:", move)
print("Score:", info["score"])
print("Nodes visited:", info["nodes"])
print("Cutoffs:", info["cutoffs"])
print("Execution time (ms):", round(info["time_ms"], 3))

print("\nFirst 5 cutoff records:")
for cutoff in agent.cutoff_log[:5]:
    print(cutoff)

print("\nFirst 10 trace records:")
for entry in agent.trace[:10]:
    print(entry)