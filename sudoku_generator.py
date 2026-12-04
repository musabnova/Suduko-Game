"""
sudoku_generator.py
-------------------
Creates a new random Sudoku puzzle with a UNIQUE solution.

Steps:
 1. Fill an empty board completely (random backtracking) -> full solution.
 2. Remove numbers one by one. After each removal, check that the puzzle
    still has exactly one solution. If not, put the number back.
 3. Stop when the number of clues matches the difficulty level.
"""

import copy
import random

from sudoku_solver import is_valid, count_solutions

# Number of given (clue) cells for each difficulty. Fewer clues = harder.
CLUES = {"Easy": 40, "Medium": 32, "Hard": 26}


def fill_board(board):
    """Fill the board completely using backtracking with RANDOM number order."""
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                numbers = list(range(1, 10))
                random.shuffle(numbers)         # random order -> different board each time
                for num in numbers:
                    if is_valid(board, row, col, num):
                        board[row][col] = num
                        if fill_board(board):
                            return True
                        board[row][col] = 0     # backtrack
                return False                    # no number fits -> go back
    return True                                 # all cells filled


def generate_puzzle(difficulty="Easy"):
    """Return (puzzle, solution) for the given difficulty."""
    # Step 1: create a complete valid board
    solution = [[0] * 9 for _ in range(9)]
    fill_board(solution)

    # Step 2: remove numbers while keeping the solution unique
    puzzle = copy.deepcopy(solution)
    positions = [(r, c) for r in range(9) for c in range(9)]
    random.shuffle(positions)

    clues_left = 81
    target = CLUES[difficulty]

    for row, col in positions:
        if clues_left <= target:
            break
        backup = puzzle[row][col]
        puzzle[row][col] = 0
        if count_solutions(puzzle, 2) == 1:     # still exactly one solution
            clues_left -= 1
        else:
            puzzle[row][col] = backup           # not unique -> restore

    return puzzle, solution
