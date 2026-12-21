# TMN3233 Group 17 - Tic-Tac-Toe with Minimax and Alpha-Beta

Two-player Tic-Tac-Toe (3x3 and 4x4, three in a row wins) with AI opponents.
Course project for TMN3233 Artificial Intelligence (Games and Adversarial Search).


## Team (Group 17)
| Member | Name | Student ID | Part |
|---|---|---|---|
| 1 | MUHAMMAD HAZIQ BIN LUKMAN | 102743 | Game rules, state, random agent, command-line game |
| 2 | MOHAMMAD AEMAN BIN MUZALDI | 105045 | Minimax |
| 3 | JAYDEN AARIC ANAK PITA | 104498 | Alpha-beta and traces |
| 4 | DARRYL ANAK STABAN LANJANG | 103794 | Heuristic and improvement (Move ordering) |
| 5 | DANISH ADREEAN BIN AZREE | 103778 | Experiments and results |

## Requirements
- Python 3.10 or newer
- Standard library only, no extra packages

## Run the game (one command)
From this folder:

    python -m src.main

Type `q` at any prompt to quit.

## Settings
| Setting | Options |
|---|---|
| Board size | 3 (3x3, full search) or 4 (4x4, depth-limited) |
| Mode | 1) Human vs AI, 2) AI vs Random, 3) AI vs AI |
| Agent | random, minimax, alphabeta |
| Depth (4x4 only) | 1-8 plies, default 3 |

Cells are numbered from 0, row by row. Empty cells show their number, so type that
number to play there.

     0 |  1 |  2
    ---+----+---
     3 |  4 |  5
    ---+----+---
     6 |  7 |  8

After each AI move the program prints the chosen cell, score, nodes visited,
alpha-beta cutoffs and search time in ms.

## Run the tests

    python -m unittest discover tests -v

## Project layout
| Path | Content | Owner |
|---|---|---|
| `src/game.py` | State, rules, win/draw checks, utility | Member 1 |
| `src/random_agent.py` | Random baseline (default seed 17) | Member 1 |
| `src/main.py` | Command-line game | Member 1 |
| `src/minimax.py` | Minimax agent | Member 2 |
| `src/alphabeta.py` | Alpha-beta agent | Member 3  |
| `src/heuristic.py` | 4x4 heuristic and move ordering | Member 4 |
| `tests/` | Test scripts | all |
| `positions/` | Five fixed 4x4 test positions | Member 5  |
| `results/` | CSV results of experiments | Member 5  |

If `src/minimax.py` or `src/alphabeta.py` is missing, the game falls back to the
random agent and says so.

## Defaults
- Scores: AI win = 100 + empty cells left, AI loss = -(100 + empty cells left), draw = 0
  (a faster win scores higher, so the AI takes the quickest win and delays a loss;
  every win is at least 100, above any 4x4 heuristic score, which stays within -99..+99)
- Random seed: 17
- Tie-breaking: lowest cell number first (TODO: confirm with Members 2 and 3)
- Node counting rule: TODO (agreed by Members 2, 3 and 5)

## Rerun experiments
From the project folder:

    python -m src.experiments

This runs Test A and Test B on the five positions in positions/positions.py at depth 4,
with each search repeated 5 times and the median time recorded. It also plays 20 alpha-beta
vs random games on 4x4 (seeds 17-26 and 117-126, half with the AI starting) and writes
results/search_results.csv and results/game_results.csv.

## Video
TODO: link here if the video is too large for eLEAP.
