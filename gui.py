import tkinter as tk
from tkinter import messagebox
import numpy as np

ROWS = 6
COLS = 7
EMPTY = 0
PLAYER_PIECE = 1      # 🔵
AI_PIECE = -1         # 🔴

DISPLAY = {
    EMPTY: "   ",
    PLAYER_PIECE: "🔵",
    AI_PIECE: "🔴",
}

def create_board():
    return np.zeros((ROWS, COLS), dtype=int)

def is_valid_column(board, col):
    return board[0][col] == EMPTY

def get_next_row(board, col):
    for r in range(ROWS - 1, -1, -1):
        if board[r][col] == EMPTY:
            return r

def drop_piece(board, row, col, piece):
    board[row][col] = piece

def check_win(board, piece):
    # Horizontal
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c+i] == piece for i in range(4)):
                return True

    for c in range(COLS):
        for r in range(ROWS - 3):
            if all(board[r+i][c] == piece for i in range(4)):
                return True

    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r-i][c+i] == piece for i in range(4)):
                return True

    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r+i][c+i] == piece for i in range(4)):
                return True

    return False

def start_game(mode):
    game_window = tk.Toplevel(root)
    game_window.title("Connect 4 – Game")
    game_window.configure(bg="#e3f2fd")  # Light blue

    board = create_board()
    current_player = PLAYER_PIECE

    buttons = []

    def update_display():
        for r in range(ROWS):
            for c in range(COLS):
                labels[r][c].config(text=DISPLAY[board[r][c]])

    def ai_move():
        import random
        valid_columns = [c for c in range(COLS) if is_valid_column(board, c)]
        col = random.choice(valid_columns)
        row = get_next_row(board, col)
        drop_piece(board, row, col, AI_PIECE)
        update_display()

        if check_win(board, AI_PIECE):
            messagebox.showinfo("Result", "🔴 AI Wins!")
            game_window.destroy()

    def column_click(col):
        nonlocal current_player

        if not is_valid_column(board, col):
            return

        row = get_next_row(board, col)
        drop_piece(board, row, col, current_player)

        update_display()

        if check_win(board, current_player):
            winner = "🔵 Player 1" if current_player == PLAYER_PIECE else "🔴 Player 2"
            messagebox.showinfo("Result", f"{winner} Wins!")
            game_window.destroy()
            return

        if mode == "pvp":
            current_player = PLAYER_PIECE if current_player == AI_PIECE else AI_PIECE
        else:
            ai_move()

    labels = [[None]*COLS for _ in range(ROWS)]

    # Column Buttons (Bigger)
    for c in range(COLS):
        btn = tk.Button(
            game_window,
            text="↓",
            font=("Arial", 20, "bold"),
            bg="#1976d2",
            fg="white",
            width=4,
            height=1,
            command=lambda col=c: column_click(col)
        )
        btn.grid(row=0, column=c, padx=3, pady=5)
        buttons.append(btn)

    for r in range(1, ROWS+1):
        for c in range(COLS):
            lbl = tk.Label(
                game_window,
                text=" ",
                width=6,
                height=3,
                font=("Arial", 15),
                borderwidth=3,
                relief="ridge",
                bg="white"
            )
            lbl.grid(row=r, column=c, padx=3, pady=3)
            labels[r-1][c] = lbl

root = tk.Tk()
root.title("Connect 4 – Main Menu")
root.geometry("450x350")
root.configure(bg="#bbdefb")

title = tk.Label(
    root,
    text="CONNECT 4",
    font=("Arial", 20, "bold"),
    bg="#bbdefb",
    fg="#0d47a1"
)
title.pack(pady=20)

btn1 = tk.Button(
    root,
    text="Player vs Player",
    font=("Arial", 20, "bold"),
    bg="#1565c0",
    fg="white",
    width=18,
    height=1,
    command=lambda: start_game("pvp")
)
btn1.pack(pady=10)

btn2 = tk.Button(
    root,
    text="Player vs AI",
    font=("Arial", 20, "bold"),
    bg="#0d47a1",
    fg="white",
    width=18,
    height=1,
    command=lambda: start_game("ai")
)
btn2.pack(pady=10)
root.mainloop()