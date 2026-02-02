import tkinter as tk
from tkinter import ttk
import random
import math
import sys

# --------------------------------------------------
# SOUND HANDLING
# --------------------------------------------------
# We keep sounds very lightweight and optional.
# On Windows, winsound works reliably.
# On other OS, we simply fall back to system beep.
# This way the game never crashes because of audio.

def play_sound(kind="move"):
    try:
        if sys.platform.startswith("win"):
            import winsound
            if kind == "move":
                winsound.Beep(750, 80)
            elif kind == "win":
                winsound.Beep(1200, 300)
            elif kind == "draw":
                winsound.Beep(500, 250)
        else:
            print("\a")
    except:
        # Sound should never break the game
        pass


# --------------------------------------------------
# MAIN GAME CLASS
# --------------------------------------------------
# Everything is wrapped inside a class so that:
# 1. State is cleanly managed
# 2. Resetting the game is easy
# 3. Code feels like a real application, not a script

class TicTacToe:
    def __init__(self, root):
        self.root = root
        self.root.title("Tic Tac Toe • Minimax AI")
        self.root.resizable(False, False)
        self.root.configure(bg="#0f172a")

        # Board is represented as a simple list
        # Index mapping:
        # 0 1 2
        # 3 4 5
        # 6 7 8
        self.board = [" "] * 9

        self.player = "X"
        self.ai = "O"

        # Score tracking (persistent until app is closed)
        self.player_wins = 0
        self.ai_wins = 0
        self.draws = 0

        # Difficulty can be changed mid-session
        self.difficulty = tk.StringVar(value="Hard")

        self._build_ui()

    # --------------------------------------------------
    # USER INTERFACE
    # --------------------------------------------------
    # UI is intentionally kept clean and minimal.
    # No clutter, no aggressive colors, no distractions.

    def _build_ui(self):
        style = ttk.Style()
        style.theme_use("default")

        # Top status bar (whose turn / result)
        self.status = tk.Label(
            self.root,
            text="Your Turn (X)",
            font=("Segoe UI", 15, "bold"),
            fg="#22d3ee",
            bg="#0f172a"
        )
        self.status.grid(row=0, column=0, columnspan=3, pady=(15, 10))

        # Game board buttons
        self.buttons = []
        for i in range(9):
            btn = tk.Button(
                self.root,
                text="",
                font=("Segoe UI", 26, "bold"),
                width=4,
                height=2,
                bg="#1e293b",
                fg="white",
                activebackground="#334155",
                relief="flat",
                command=lambda i=i: self.player_move(i)
            )
            btn.grid(row=(i // 3) + 1, column=i % 3, padx=6, pady=6)
            self.buttons.append(btn)

        # Control panel below the board
        control = tk.Frame(self.root, bg="#0f172a")
        control.grid(row=5, column=0, columnspan=3, pady=12)

        ttk.Label(
            control,
            text="Difficulty:",
            foreground="#cbd5f5",
            background="#0f172a"
        ).grid(row=0, column=0, padx=6)

        ttk.Combobox(
            control,
            textvariable=self.difficulty,
            values=["Easy", "Medium", "Hard"],
            width=9,
            state="readonly"
        ).grid(row=0, column=1)

        ttk.Button(
            control,
            text="Restart",
            command=self.reset_game
        ).grid(row=0, column=2, padx=8)

        ttk.Button(
            control,
            text="End Session",
            command=self.reset_session
        ).grid(row=0, column=3, padx=8)


        # Scoreboard
        self.score_label = tk.Label(
            self.root,
            text=self._score_text(),
            font=("Segoe UI", 11),
            fg="#94a3b8",
            bg="#0f172a"
        )
        self.score_label.grid(row=6, column=0, columnspan=3, pady=(5, 12))

    def _score_text(self):
        return f"AI: {self.ai_wins}   |   You: {self.player_wins}   |   Draws: {self.draws}"

    # --------------------------------------------------
    # GAME STATE CHECKS
    # --------------------------------------------------

    def check_winner(self, board, symbol):
        win_patterns = [
            (0,1,2),(3,4,5),(6,7,8),
            (0,3,6),(1,4,7),(2,5,8),
            (0,4,8),(2,4,6)
        ]
        return any(board[a] == board[b] == board[c] == symbol for a,b,c in win_patterns)

    def available_moves(self):
        return [i for i, cell in enumerate(self.board) if cell == " "]

    # --------------------------------------------------
    # MINIMAX (HARD MODE)
    # --------------------------------------------------
    # This is a classic recursive minimax.
    # It guarantees optimal play for the AI.
    # Since Tic Tac Toe is small, performance is fine.

    def minimax(self, board, is_ai_turn):
        if self.check_winner(board, self.ai):
            return 1
        if self.check_winner(board, self.player):
            return -1
        if " " not in board:
            return 0

        if is_ai_turn:
            best_score = -math.inf
            for move in self.available_moves():
                board[move] = self.ai
                score = self.minimax(board, False)
                board[move] = " "
                best_score = max(best_score, score)
            return best_score
        else:
            best_score = math.inf
            for move in self.available_moves():
                board[move] = self.player
                score = self.minimax(board, True)
                board[move] = " "
                best_score = min(best_score, score)
            return best_score

    # --------------------------------------------------
    # AI MOVE HANDLING
    # --------------------------------------------------

    def ai_move(self):
        play_sound("move")
        level = self.difficulty.get()

        # Easy: purely random (human-like mistakes)
        if level == "Easy":
            move = random.choice(self.available_moves())

        # Medium: sometimes smart, sometimes careless
        elif level == "Medium" and random.random() < 0.5:
            move = random.choice(self.available_moves())

        # Hard: full minimax, no mercy
        else:
            best_score = -math.inf
            move = None
            for i in self.available_moves():
                self.board[i] = self.ai
                score = self.minimax(self.board, False)
                self.board[i] = " "
                if score > best_score:
                    best_score = score
                    move = i

        self.make_move(move, self.ai)
        self.check_game_end()

    # --------------------------------------------------
    # PLAYER MOVE
    # --------------------------------------------------

    def player_move(self, index):
        if self.board[index] != " ":
            return

        play_sound("move")
        self.make_move(index, self.player)

        if self.check_game_end():
            return

        # Smart UX detail:
        # If only one cell is left, the outcome is fixed.
        # No need to waste one more click.
        if len(self.available_moves()) == 1:
            self.draws += 1
            play_sound("draw")
            self.end_game("🤝 Draw (Forced)")
            return

        self.root.after(300, self.ai_move)

    def make_move(self, index, symbol):
        self.board[index] = symbol
        self.buttons[index].config(text=symbol, state="disabled")

    # --------------------------------------------------
    # GAME END CHECKS
    # --------------------------------------------------

    def check_game_end(self):
        if self.check_winner(self.board, self.player):
            self.player_wins += 1
            play_sound("win")
            self.end_game("🎉 You Win!")
            return True

        if self.check_winner(self.board, self.ai):
            self.ai_wins += 1
            play_sound("win")
            self.end_game("🤖 AI Wins!")
            return True

        if " " not in self.board:
            self.draws += 1
            play_sound("draw")
            self.end_game("🤝 Draw")
            return True

        return False

    def end_game(self, message):
        self.status.config(text=message)
        self.score_label.config(text=self._score_text())
        for btn in self.buttons:
            btn.config(state="disabled")

    # --------------------------------------------------
    # RESET GAME
    # --------------------------------------------------

    def reset_game(self):
        self.board = [" "] * 9
        for btn in self.buttons:
            btn.config(text="", state="normal")
        self.status.config(text="Your Turn (X)")
        self.score_label.config(text=self._score_text())
    def reset_session(self):
        """
        Completely ends the current play session.

        This resets:
        - Game board
        - Player score
        - AI score
        - Draw count

        Think of this as starting the app fresh,
        without actually closing the window.
        """

        # Reset scores
        self.player_wins = 0
        self.ai_wins = 0
        self.draws = 0

        # Clear board state
        self.board = [" "] * 9
        for btn in self.buttons:
            btn.config(text="", state="normal")

        # Reset UI labels
        self.status.config(text="Your Turn (X)")
        self.score_label.config(text=self._score_text())



# --------------------------------------------------
# APPLICATION ENTRY POINT
# --------------------------------------------------

if __name__ == "__main__":
    root = tk.Tk()
    TicTacToe(root)
    root.mainloop()
