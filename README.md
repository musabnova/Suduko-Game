# Sudoku AI Game

A Sudoku game built with **Python + Tkinter** that uses **Backtracking** and
**Constraint Satisfaction Problem (CSP)** concepts to generate and solve puzzles.

## Features
- 9x9 board with Easy / Medium / Hard levels (40 / 32 / 26 given numbers)
- Every puzzle has exactly ONE solution (verified by the generator)
- Given numbers cannot be changed
- Check Answer, Hint, Reset, New Game
- AI Solve using backtracking (shows steps, backtracks and time)
- Success message when the puzzle is solved correctly

## Files
| File | Purpose |
|------|---------|
| main.py | Tkinter GUI and game logic |
| sudoku_solver.py | Backtracking solver and CSP helper functions |
| sudoku_generator.py | Random puzzle generator with unique solutions |
| requirements.txt | No external libraries needed |

## How to run (Windows)
1. Install Python 3.8+ from python.org (tick "Add Python to PATH").
2. Open PowerShell in the project folder.
3. Run: `python main.py`

## How to play
- Click a cell, then press 1-9 (or use the on-screen number pad).
- Backspace / Delete / 0 erases a number. Arrow keys move the selection.
- Blue = your numbers, dark navy = given numbers, green = Hint / AI numbers.

## AI concepts
- **CSP:** Variables = 81 cells, Domain = {1..9}, Constraints = row, column, 3x3 box all different.
- **Backtracking:** pick an empty cell, try valid numbers, recurse, undo on failure.
- **MRV heuristic:** always fill the cell with the fewest possible numbers first.
