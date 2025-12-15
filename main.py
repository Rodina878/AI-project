import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import math
from copy import deepcopy
ROWS = 6
COLS = 7
EMPTY = 0
PLAYER_PIECE = 1  # Blue (human)
AI_PIECE = -1     # Red (AI)

CELL_SIZE = 90
PADDING = 8

DISPLAY = {
    EMPTY: " ",
    PLAYER_PIECE: "🔵",
    AI_PIECE: "🔴"
}

class Board:
    def __init__(self):
        self.grid = [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]

    def reset(self):
        self.grid = [[EMPTY for _ in range(COLS)] for _ in range(ROWS)]

    def copy(self):
        b = Board()
        b.grid = deepcopy(self.grid)
        return b

    def print(self):
        letters = "    " + "   ".join(str(i) for i in range(COLS)) + "   \n    " + "   ".join(chr(ord('A')+i) for i in range(COLS))
        print("\n" + letters)
        print("  +" + "---+"*COLS)
        for r in range(ROWS):
            row_display = "|".join(f" {DISPLAY[self.grid[r][c]]} " for c in range(COLS))
            print(f"{r} |{row_display}|")
            print("  +" + "---+"*COLS)

    def is_valid_location(self, col):
        return 0 <= col < COLS and self.grid[0][col] == EMPTY

    def get_next_open_row(self, col):
        for r in range(ROWS-1, -1, -1):
            if self.grid[r][col] == EMPTY:
                return r
        return None

    def drop_piece(self, col, piece):
        row = self.get_next_open_row(col)
        if row is None:
            raise ValueError("Column is full")
        self.grid[row][col] = piece
        return (row, col)

    def undo_move(self, col):
        for r in range(ROWS):
            if self.grid[r][col] != EMPTY:
                self.grid[r][col] = EMPTY
                return

    def get_valid_locations(self):
        return [c for c in range(COLS) if self.is_valid_location(c)]

    def is_full(self):
        return all(self.grid[0][c] != EMPTY for c in range(COLS))

    def winning_move(self, piece):
        b = self.grid
        # horizontal
        for r in range(ROWS):
            for c in range(COLS-3):
                if all(b[r][c+i] == piece for i in range(4)):
                    return True
        # vertical
        for c in range(COLS):
            for r in range(ROWS-3):
                if all(b[r+i][c] == piece for i in range(4)):
                    return True
        # positive diagonal (down-right)
        for r in range(ROWS-3):
            for c in range(COLS-3):
                if all(b[r+i][c+i] == piece for i in range(4)):
                    return True
        # negative diagonal (down-left)
        for r in range(ROWS-3):
            for c in range(3, COLS):
                if all(b[r+i][c-i] == piece for i in range(4)):
                    return True
        return False

    # Heuristic helpers
    def _evaluate_window(self, window, piece):
        score = 0
        opp_piece = PLAYER_PIECE if piece == AI_PIECE else AI_PIECE
        count_piece = window.count(piece)
        count_empty = window.count(EMPTY)
        count_opp = window.count(opp_piece)

        if count_piece == 4:
            score += 1000
        elif count_piece == 3 and count_empty == 1:
            score += 50
        elif count_piece == 2 and count_empty == 2:
            score += 10

        if count_opp == 3 and count_empty == 1:
            score -= 80

        return score

    def score_position(self, piece):
        score = 0
        b = self.grid

        center_col = COLS // 2
        center_count = [b[r][center_col] for r in range(ROWS)].count(piece)
        score += center_count * 6

        # horizontal
        for r in range(ROWS):
            row_array = [b[r][c] for c in range(COLS)]
            for c in range(COLS-3):
                window = row_array[c:c+4]
                score += self._evaluate_window(window, piece)

        for c in range(COLS):
            col_array = [b[r][c] for r in range(ROWS)]
            for r in range(ROWS-3):
                window = col_array[r:r+4]
                score += self._evaluate_window(window, piece)

        for r in range(ROWS-3):
            for c in range(COLS-3):
                window = [b[r+i][c+i] for i in range(4)]
                score += self._evaluate_window(window, piece)

        for r in range(ROWS-3):
            for c in range(COLS-3):
                window = [b[r+3-i][c+i] for i in range(4)]
                score += self._evaluate_window(window, piece)

        return score

class AI:
    def  __init__(self, depth=4):
        self.depth = max(1, min(depth, 6))

    def minimax(self, board: Board, depth, alpha, beta, maximizingPlayer):
        valid_locations = board.get_valid_locations()
        is_terminal = board.winning_move(PLAYER_PIECE) or board.winning_move(AI_PIECE) or board.is_full()

        if depth == 0 or is_terminal:
            if is_terminal:
                if board.winning_move(AI_PIECE):
                    return (None, 10**6)
                elif board.winning_move(PLAYER_PIECE):
                    return (None, -10**6)
                else:  # draw
                    return (None, 0)
            else:
                return (None, board.score_position(AI_PIECE))

        if maximizingPlayer:
            value = -math.inf
            best_col = random.choice(valid_locations) if valid_locations else None
            for col in valid_locations:
                board.drop_piece(col, AI_PIECE)
                new_score = self.minimax(board, depth-1, alpha, beta, False)[1]
                board.undo_move(col)
                if new_score > value:
                    value = new_score
                    best_col = col
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return best_col, value
        else:
            value = math.inf
            best_col = random.choice(valid_locations) if valid_locations else None
            for col in valid_locations:
                board.drop_piece(col, PLAYER_PIECE)
                new_score = self.minimax(board, depth-1, alpha, beta, True)[1]
                board.undo_move(col)
                if new_score < value:
                    value = new_score
                    best_col = col
                beta = min(beta, value)
                if alpha >= beta:
                    break
            return best_col, value

    def pick_best_move(self, board: Board):
        col, score = self.minimax(board, self.depth, -math.inf, math.inf, True)
        return col

class GameWindow:
    def  __init__(self, master, mode="HUMAN_AI", ai_depth=4, ai_starts=False):
        self.master = master
        self.mode = mode
        self.ai_depth = ai_depth
        self.ai = AI(depth=ai_depth) if mode == "HUMAN_AI" else None
        self.board = Board()
        self.current_piece = PLAYER_PIECE  # whose turn piece value
        self.game_over = False

        self.master.title("Connect 4")
        self.canvas_width = COLS * CELL_SIZE
        self.canvas_height = ROWS * CELL_SIZE
        self.canvas = tk.Canvas(master, width=self.canvas_width, height=self.canvas_height, bg="#0b5266")
        self.canvas.pack(padx=10, pady=10)


        self.canvas.bind("<Button-1>", self.on_click)

        self.draw_board()

        if mode == "HUMAN_AI" and ai_starts:
            self.master.after(350, self.ai_move)

    def draw_board(self):
        self.canvas.delete("all")

        self.canvas.create_rectangle(0, 0, self.canvas_width, self.canvas_height, fill="#0b5266", outline="")

        for r in range(ROWS):
            for c in range(COLS):
                x0 = c * CELL_SIZE + PADDING
                y0 = r * CELL_SIZE + PADDING
                x1 = (c+1) * CELL_SIZE - PADDING
                y1 = (r+1) * CELL_SIZE - PADDING
                piece = self.board.grid[r][c]
                if piece == PLAYER_PIECE:
                    color = "#1565c0"  # blue
                elif piece == AI_PIECE:
                    color = "#d32f2f"  # red
                else:
                    color = "white"
                self.canvas.create_oval(x0, y0, x1, y1, fill=color, outline="black")

    def on_click(self, event):
        if self.game_over:
            return
        col = event.x // CELL_SIZE
        if col < 0 or col >= COLS:
            return

        if self.mode == "HUMAN_AI":
            if not self.board.is_valid_location(col):
                return
            # place human piece
            self.board.drop_piece(col, PLAYER_PIECE)
            self.draw_board()
            if self.board.winning_move(PLAYER_PIECE):
                self.game_over = True
                messagebox.showinfo("Result", "🔵 You (Blue) win!")
                return
            if self.board.is_full():
                self.game_over = True
                messagebox.showinfo("Result", "Draw!")
                return

            self.master.after(200, self.ai_move)
        else:  # PvP

            if not self.board.is_valid_location(col):
                return
            self.board.drop_piece(col, self.current_piece)
            self.draw_board()
            if self.board.winning_move(self.current_piece):
                self.game_over = True
                winner = "Blue (Player 1)" if self.current_piece == PLAYER_PIECE else "Red (Player 2)"
                messagebox.showinfo("Result", f"{winner} wins!")
                return
            if self.board.is_full():
                self.game_over = True
                messagebox.showinfo("Result", "Draw!")
                return
            self.current_piece = PLAYER_PIECE if self.current_piece == AI_PIECE else AI_PIECE

    def ai_move(self):
        if self.game_over:
            return
        col = self.ai.pick_best_move(self.board)
        if col is None or not self.board.is_valid_location(col):
            valid = self.board.get_valid_locations()
            if not valid:
                self.game_over = True
                messagebox.showinfo("Result", "Draw!")
                return
            col = random.choice(valid)
        self.board.drop_piece(col, AI_PIECE)
        self.draw_board()
        if self.board.winning_move(AI_PIECE):
            self.game_over = True
            messagebox.showinfo("Result", "🔴 AI (Red) wins!")
            return
        if self.board.is_full():
            self.game_over = True
            messagebox.showinfo("Result", "Draw!")
            return

class MainMenu:
    def __init__(self, root):
        self.root = root
        root.title("Connect 4 - Menu")
        root.geometry("420x320")
        root.configure(bg="#bbdefb")

        title = tk.Label(root, text="CONNECT 4", font=("Arial", 28, "bold"), bg="#bbdefb", fg="#0d47a1")
        title.pack(pady=20)

        btn_frame = tk.Frame(root, bg="#bbdefb")
        btn_frame.pack(pady=10)

        btn_pvp = tk.Button(btn_frame, text="Player vs Player", font=("Arial", 14, "bold"),
                            bg="#1565c0", fg="white", width=18, command=self.start_pvp)
        btn_pvp.pack(pady=8)

        btn_pvai = tk.Button(btn_frame, text="Player vs AI", font=("Arial", 14, "bold"),
                             bg="#0d47a1", fg="white", width=18, command=self.start_pvai_options)
        btn_pvai.pack(pady=8)

        quit_btn = tk.Button(btn_frame, text="Quit", font=("Arial", 12), width=18, command=root.quit)
        quit_btn.pack(pady=8)

    def start_pvp(self):
        win = tk.Toplevel(self.root)
        GameWindowHolder(win, mode="HUMAN_HUMAN")

    def start_pvai_options(self):
        depth = simpledialog.askinteger("AI Depth", "Choose AI depth (1-6, higher = stronger/slower):", minvalue=1, maxvalue=6, initialvalue=4)
        if depth is None:
            return
        who = simpledialog.askstring("Who starts?", "Type 'human' or 'ai' to choose who starts (default human):")
        ai_starts = False
        if who and who.strip().lower() in ("ai", "computer"):
            ai_starts = True

        win = tk.Toplevel(self.root)
        GameWindowHolder(win, mode="HUMAN_AI", ai_depth=depth, ai_starts=ai_starts)


class GameWindowHolder(GameWindow):
    def __init__(self, master, mode="HUMAN_AI", ai_depth=4, ai_starts=False):
        super().__init__(master, mode=("HUMAN_AI" if mode=="HUMAN_AI" else "HUMAN_HUMAN"), ai_depth=ai_depth, ai_starts=ai_starts)

if __name__ == "__main__":
    root = tk.Tk()
    app = MainMenu(root)
    root.mainloop()