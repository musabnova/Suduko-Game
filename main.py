"""
main.py
-------
Sudoku AI Game - GUI built with Tkinter.
Run this file to start the game:   python main.py
"""

import copy
import random
import time
import tkinter as tk
from tkinter import messagebox

from sudoku_generator import generate_puzzle
from sudoku_solver import solve

# ---------- Size settings ----------
CELL = 56                  # size of one cell in pixels
MARGIN = 4                 # small space around the grid
BOARD_SIZE = CELL * 9 + 2 * MARGIN

# ---------- Colour theme (dark window, light cards) ----------
BG = "#131A2B"             # dark navy window background
CARD_BG = "#F8FAFC"        # board card
PANEL_BG = "#EEF1F6"       # right control panel
CELL_BG = "#FAFBFD"        # normal cell
SELECTED_BG = "#FBBF24"    # selected cell (amber)
RELATED_BG = "#DCEBFA"     # same row / column / box (light blue)
SAME_NUM_BG = "#BFDBFE"    # cells containing the same number
WRONG_BG = "#FECACA"       # wrong cells after Check Answer (light red)
FIXED_COLOR = "#1B2540"    # given numbers (dark navy)
USER_COLOR = "#4A90D9"     # numbers typed by the user (light blue)
AUTO_COLOR = "#15803D"     # numbers from Hint / AI Solve (green)
THIN_LINE = "#9AA5B8"
THICK_LINE = "#1B2540"
TEXT_DARK = "#334155"
STATUS_BG = "#E2E5EC"

FONT = "Segoe UI"


class SudokuApp:
    def __init__(self, root):
        self.root = root
        root.title("Sudoku AI Game")
        root.configure(bg=BG)
        root.resizable(False, False)

        # ----- game data -----
        self.puzzle = []          # original puzzle (given numbers)
        self.solution = []        # complete correct solution
        self.board = []           # current board (given + user numbers)
        self.selected = None      # (row, col) of the selected cell
        self.auto_cells = set()   # cells filled by Hint or AI Solve
        self.wrong_cells = set()  # cells marked wrong by Check Answer
        self.hints_used = 0
        self.game_over = False
        self.difficulty = "Easy"
        self.start_time = time.time()   # when the current puzzle was started
        self.level_buttons = {}         # Easy / Medium / Hard buttons

        self.build_interface()
        root.bind("<Key>", self.on_key_press)
        self.new_game()
        self.update_timer()          # start the live timer

    # =====================================================
    #                 BUILDING THE INTERFACE
    # =====================================================
    def build_interface(self):
        # Left side: white card that holds the Sudoku board (a Canvas)
        card = tk.Frame(self.root, bg=CARD_BG, padx=14, pady=14)
        card.grid(row=0, column=0, padx=(24, 12), pady=24)
        self.canvas = tk.Canvas(card, width=BOARD_SIZE, height=BOARD_SIZE,
                                bg=CARD_BG, highlightthickness=0)
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        # Right side: control panel
        panel = tk.Frame(self.root, bg=PANEL_BG, padx=22, pady=14)
        panel.grid(row=0, column=1, padx=(12, 24), pady=24, sticky="ns")

        tk.Label(panel, text="SUDOKU", font=(FONT, 24, "bold"),
                 bg=PANEL_BG, fg="#2B3A5C").pack()
        tk.Label(panel, text="Backtracking + CSP", font=(FONT, 10),
                 bg=PANEL_BG, fg="#8A96A8").pack(pady=(0, 8))

        # Level / hints / timer information
        self.level_label = tk.Label(panel, text="", font=(FONT, 13, "bold"),
                                    bg=PANEL_BG, fg=TEXT_DARK)
        self.level_label.pack(anchor="w")
        self.hint_label = tk.Label(panel, text="", font=(FONT, 10),
                                   bg=PANEL_BG, fg="#4B5563")
        self.hint_label.pack(anchor="w")
        self.timer_label = tk.Label(panel, text="Time: 0 sec", font=(FONT, 10),
                                    bg=PANEL_BG, fg="#4B5563")
        self.timer_label.pack(anchor="w")

        # Status message box
        self.status_label = tk.Label(panel, text="", font=(FONT, 10, "bold"),
                                     bg=STATUS_BG, fg=TEXT_DARK, width=30,
                                     height=3, wraplength=250, justify="center")
        self.status_label.pack(pady=(8, 8), fill="x")

        # Difficulty buttons (clicking one starts a new game at that level)
        level_row = tk.Frame(panel, bg=PANEL_BG)
        level_row.pack(fill="x", pady=(0, 8))
        for name in ("Easy", "Medium", "Hard"):
            btn = tk.Button(level_row, text=name, font=(FONT, 10, "bold"),
                            relief="flat", cursor="hand2", pady=2,
                            command=lambda n=name: self.set_level(n))
            btn.pack(side="left", expand=True, fill="x", padx=2)
            self.level_buttons[name] = btn

        # Action buttons: (text, normal colour, hover colour, function)
        self.make_button(panel, "New Game", "#2563EB", "#1D4ED8", self.new_game)
        self.make_button(panel, "Check Answer", "#16A34A", "#15803D", self.check_answer)
        self.make_button(panel, "Hint", "#4B5563", "#374151", self.give_hint)
        self.make_button(panel, "Reset", "#4B5563", "#374151", self.reset_board)
        self.make_button(panel, "AI Solve", "#2563EB", "#1D4ED8", self.ai_solve)

        # Number pad (useful for mouse users)
        pad = tk.Frame(panel, bg=PANEL_BG)
        pad.pack(pady=(10, 0))
        for i in range(9):
            btn = self.make_pad_button(pad, str(i + 1), lambda n=i + 1: self.enter_number(n))
            btn.grid(row=i // 3, column=i % 3, padx=3, pady=3)
        erase = self.make_pad_button(pad, "Erase", lambda: self.enter_number(0))
        erase.config(width=15)
        erase.grid(row=3, column=0, columnspan=3, padx=3, pady=3)

    def make_button(self, parent, text, color, hover, command):
        """Create a flat coloured button that changes colour on hover."""
        btn = tk.Button(parent, text=text, command=command,
                        font=(FONT, 11, "bold"), bg=color, fg="white",
                        activebackground=hover, activeforeground="white",
                        relief="flat", cursor="hand2", pady=5)
        btn.pack(fill="x", pady=3)
        btn.bind("<Enter>", lambda e: btn.config(bg=hover))
        btn.bind("<Leave>", lambda e: btn.config(bg=color))
        return btn

    def make_pad_button(self, parent, text, command):
        """Dark number-pad button."""
        btn = tk.Button(parent, text=text, command=command, width=4,
                        font=(FONT, 11, "bold"), bg="#334155", fg="white",
                        activebackground="#475569", activeforeground="white",
                        relief="flat", cursor="hand2", pady=2)
        btn.bind("<Enter>", lambda e: btn.config(bg="#475569"))
        btn.bind("<Leave>", lambda e: btn.config(bg="#334155"))
        return btn

    # =====================================================
    #                    GAME CONTROL
    # =====================================================
    def set_level(self, level):
        """Change the difficulty and start a new game."""
        self.difficulty = level
        self.new_game()

    def new_game(self):
        """Generate a brand new puzzle for the chosen difficulty."""
        self.set_status("Generating puzzle...", TEXT_DARK)
        self.root.update()                       # show the message right now

        self.puzzle, self.solution = generate_puzzle(self.difficulty)
        self.reset_state()
        self.set_status("Game started. Good luck!", TEXT_DARK)

    def reset_board(self):
        """Remove all user numbers and go back to the original puzzle."""
        self.reset_state()
        self.set_status("Board reset.", TEXT_DARK)

    def reset_state(self):
        """Common code used by New Game and Reset."""
        self.board = copy.deepcopy(self.puzzle)
        self.selected = None
        self.auto_cells = set()
        self.wrong_cells = set()
        self.hints_used = 0
        self.game_over = False
        self.start_time = time.time()           # restart the timer
        self.update_labels()
        self.draw_board()

    def set_status(self, text, color):
        self.status_label.config(text=text, fg=color)

    def format_time(self, seconds):
        """Convert seconds into text like '2 min 35 sec'."""
        seconds = int(seconds)
        minutes = seconds // 60
        secs = seconds % 60
        if minutes == 0:
            return str(secs) + " sec"
        return str(minutes) + " min " + str(secs) + " sec"

    def update_timer(self):
        """Refresh the timer label every second until the game is over."""
        if not self.game_over:
            elapsed = time.time() - self.start_time
            self.timer_label.config(text="Time: " + self.format_time(elapsed))
        self.root.after(1000, self.update_timer)

    def update_labels(self):
        self.level_label.config(text="Level: " + self.difficulty)
        self.hint_label.config(text="Hints used: " + str(self.hints_used))
        # Highlight the active difficulty button
        for name, btn in self.level_buttons.items():
            if name == self.difficulty:
                btn.config(bg="#2563EB", fg="white")
            else:
                btn.config(bg="#CBD5E1", fg=TEXT_DARK)

    # =====================================================
    #                 USER INPUT HANDLING
    # =====================================================
    def on_canvas_click(self, event):
        """Select the cell that the user clicked."""
        col = (event.x - MARGIN) // CELL
        row = (event.y - MARGIN) // CELL
        if 0 <= row < 9 and 0 <= col < 9:
            self.selected = (row, col)
            self.draw_board()

    def on_key_press(self, event):
        """Handle keyboard: numbers 1-9, delete keys and arrow keys."""
        if event.char in list("123456789"):
            self.enter_number(int(event.char))
        elif event.keysym in ("BackSpace", "Delete") or event.char == "0":
            self.enter_number(0)
        elif event.keysym in ("Up", "Down", "Left", "Right") and self.selected:
            row, col = self.selected
            if event.keysym == "Up":
                row = max(0, row - 1)
            elif event.keysym == "Down":
                row = min(8, row + 1)
            elif event.keysym == "Left":
                col = max(0, col - 1)
            else:
                col = min(8, col + 1)
            self.selected = (row, col)
            self.draw_board()

    def enter_number(self, num):
        """Put a number (1-9) or erase (0) in the selected cell."""
        if self.game_over:
            return
        if self.selected is None:
            self.set_status("Select a cell first.", "#E65100")
            return

        row, col = self.selected
        # Original numbers can NEVER be changed
        if self.puzzle[row][col] != 0:
            self.set_status("This is a given number.\nIt cannot be changed.", "#C62828")
            return

        self.board[row][col] = num
        self.auto_cells.discard((row, col))
        self.wrong_cells.clear()                 # old red marks disappear
        self.set_status("Keep going!", TEXT_DARK)
        self.draw_board()
        self.check_if_completed()

    # =====================================================
    #                 BUTTON FUNCTIONS
    # =====================================================
    def check_answer(self):
        """Mark wrong cells in red, or tell the user how they are doing."""
        if self.game_over:
            return
        self.wrong_cells = set()
        empty_count = 0
        for r in range(9):
            for c in range(9):
                if self.board[r][c] == 0:
                    empty_count += 1
                elif self.board[r][c] != self.solution[r][c]:
                    self.wrong_cells.add((r, c))
        self.draw_board()

        if self.wrong_cells:
            self.set_status(str(len(self.wrong_cells)) + " wrong cell(s) marked in red.", "#C62828")
        elif empty_count > 0:
            self.set_status("No mistakes so far!\n" + str(empty_count) + " cell(s) still empty.", "#15803D")
        else:
            self.check_if_completed()

    def give_hint(self):
        """Reveal one correct number."""
        if self.game_over:
            return

        # Use the selected cell if it is empty or wrong, otherwise pick a random one
        target = None
        if self.selected:
            r, c = self.selected
            if self.puzzle[r][c] == 0 and self.board[r][c] != self.solution[r][c]:
                target = (r, c)
        if target is None:
            options = [(r, c) for r in range(9) for c in range(9)
                       if self.board[r][c] != self.solution[r][c]]
            if not options:
                return
            target = random.choice(options)

        r, c = target
        self.board[r][c] = self.solution[r][c]
        self.auto_cells.add((r, c))
        self.wrong_cells.clear()
        self.selected = (r, c)
        self.hints_used += 1
        self.update_labels()
        self.set_status("Hint added at row " + str(r + 1) + ", column " + str(c + 1) + ".", "#C2410C")
        self.draw_board()
        self.check_if_completed()

    def ai_solve(self):
        """Solve the ORIGINAL puzzle with the backtracking algorithm."""
        if self.game_over:
            return
        solved = copy.deepcopy(self.puzzle)
        stats = {"steps": 0, "backtracks": 0}

        start = time.time()
        found = solve(solved, stats)             # <-- the AI algorithm
        elapsed = (time.time() - start) * 1000

        if not found:
            self.set_status("No solution found!", "#C62828")
            return

        # Show the solution; mark the cells the AI filled in green
        for r in range(9):
            for c in range(9):
                if self.board[r][c] != solved[r][c]:
                    self.auto_cells.add((r, c))
                self.board[r][c] = solved[r][c]
        self.wrong_cells.clear()
        self.game_over = True
        self.draw_board()
        self.set_status("AI solved the puzzle!\nSteps: " + str(stats["steps"]) +
                        "  Backtracks: " + str(stats["backtracks"]) +
                        "\nTime: " + format(elapsed, ".1f") + " ms", "#15803D")

    def check_if_completed(self):
        """If the board is full and correct, show the success message."""
        if self.board == self.solution and not self.game_over:
            self.game_over = True                # this also stops the timer
            time_taken = self.format_time(time.time() - self.start_time)
            self.timer_label.config(text="Time: " + time_taken)
            self.set_status("Puzzle solved correctly!", "#15803D")
            self.draw_board()
            messagebox.showinfo("Congratulations!",
                                "You solved the Sudoku puzzle correctly!\n\n"
                                "Level: " + self.difficulty + "\n"
                                "Hints used: " + str(self.hints_used) + "\n"
                                "Time taken: " + time_taken)

    # =====================================================
    #                     DRAWING
    # =====================================================
    def draw_board(self):
        """Redraw the whole board: colours, numbers and grid lines."""
        self.canvas.delete("all")

        sel_value = 0
        if self.selected:
            sel_value = self.board[self.selected[0]][self.selected[1]]

        # 1) Draw cell backgrounds and numbers
        for r in range(9):
            for c in range(9):
                x1 = MARGIN + c * CELL
                y1 = MARGIN + r * CELL

                color = CELL_BG
                if self.selected:
                    sr, sc = self.selected
                    same_box = (r // 3 == sr // 3 and c // 3 == sc // 3)
                    if r == sr or c == sc or same_box:
                        color = RELATED_BG
                    if sel_value != 0 and self.board[r][c] == sel_value:
                        color = SAME_NUM_BG
                    if (r, c) == self.selected:
                        color = SELECTED_BG
                if (r, c) in self.wrong_cells:
                    color = WRONG_BG
                self.canvas.create_rectangle(x1, y1, x1 + CELL, y1 + CELL,
                                             fill=color, outline="")

                value = self.board[r][c]
                if value != 0:
                    if self.puzzle[r][c] != 0:
                        text_color = FIXED_COLOR          # given number
                    elif (r, c) in self.auto_cells:
                        text_color = AUTO_COLOR           # hint / AI number
                    else:
                        text_color = USER_COLOR           # user number
                    self.canvas.create_text(x1 + CELL // 2, y1 + CELL // 2,
                                            text=str(value), fill=text_color,
                                            font=(FONT, 20, "bold"))

        # 2) Draw grid lines (thick every 3 cells)
        for i in range(10):
            if i % 3 == 0:
                width, line_color = 3, THICK_LINE
            else:
                width, line_color = 1, THIN_LINE
            pos = MARGIN + i * CELL
            self.canvas.create_line(MARGIN, pos, MARGIN + 9 * CELL, pos,
                                    width=width, fill=line_color)
            self.canvas.create_line(pos, MARGIN, pos, MARGIN + 9 * CELL,
                                    width=width, fill=line_color)


if __name__ == "__main__":
    window = tk.Tk()
    SudokuApp(window)
    window.mainloop()