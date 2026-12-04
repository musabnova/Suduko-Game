"""
sudoku_solver.py
----------------
AI part of the project: Backtracking solver + CSP helper functions.

The board is a list of 9 lists, each holding 9 numbers.
0 means the cell is empty.

CSP view of Sudoku:
    Variables   -> the 81 cells
    Domains     -> numbers 1 to 9 (reduced by constraints)
    Constraints -> no repeated number in a row, column or 3x3 box
"""


def is_valid(board, row, col, num):
    """Check the 3 Sudoku constraints for placing 'num' at (row, col)."""
    # Constraint 1: row must not already contain num
    for c in range(9):
        if board[row][c] == num:
            return False

    # Constraint 2: column must not already contain num
    for r in range(9):
        if board[r][col] == num:
            return False

    # Constraint 3: the 3x3 box must not already contain num
    box_row = 3 * (row // 3)
    box_col = 3 * (col // 3)
    for r in range(box_row, box_row + 3):
        for c in range(box_col, box_col + 3):
            if board[r][c] == num:
                return False

    return True


def get_candidates(board, row, col):
    """
    Return the DOMAIN of a cell: all numbers 1-9 that are still allowed
    there after applying the row, column and box constraints.
    """
    used = set(board[row])                      # numbers in the row
    for r in range(9):
        used.add(board[r][col])                 # numbers in the column
    box_row = 3 * (row // 3)
    box_col = 3 * (col // 3)
    for r in range(box_row, box_row + 3):
        for c in range(box_col, box_col + 3):
            used.add(board[r][c])               # numbers in the box
    return [n for n in range(1, 10) if n not in used]


def find_best_empty_cell(board):
    """
    Find an empty cell to fill next.
    We pick the cell with the FEWEST possible numbers (this is the CSP
    heuristic called MRV - Minimum Remaining Values). It makes the
    solver much faster than simply taking the first empty cell.
    Returns (row, col, candidates) or None if the board has no empty cell.
    """
    best = None
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                candidates = get_candidates(board, row, col)
                if best is None or len(candidates) < len(best[2]):
                    best = (row, col, candidates)
                    if len(candidates) <= 1:    # cannot do better than this
                        return best
    return best


def solve(board, stats=None):
    """
    Solve the board IN PLACE using the Backtracking algorithm.
    Returns True if solved, False if there is no solution.
    'stats' is an optional dictionary used to count steps and backtracks.
    """
    # Step 1: find an empty cell
    cell = find_best_empty_cell(board)
    if cell is None:
        return True                             # no empty cell -> solved!

    row, col, candidates = cell

    # Step 2: try every allowed number (constraints already checked)
    for num in candidates:
        board[row][col] = num                   # place the number
        if stats is not None:
            stats["steps"] += 1

        # Step 3: continue with the next empty cell (recursion)
        if solve(board, stats):
            return True

        # Step 4: it led to a dead end -> BACKTRACK (undo the move)
        board[row][col] = 0
        if stats is not None:
            stats["backtracks"] += 1

    return False                                # no number worked here


def count_solutions(board, limit=2):
    """
    Count how many solutions the puzzle has (stops once 'limit' is reached).
    Used by the generator to make sure every puzzle has a UNIQUE solution.
    The board is restored to its original state after counting.
    """
    cell = find_best_empty_cell(board)
    if cell is None:
        return 1                                # one complete solution found

    row, col, candidates = cell
    total = 0
    for num in candidates:
        board[row][col] = num
        total += count_solutions(board, limit)
        board[row][col] = 0                     # undo
        if total >= limit:
            break
    return total
