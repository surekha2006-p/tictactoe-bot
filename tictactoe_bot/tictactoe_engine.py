"""
tictactoe_engine.py
-------------------
The "brain" of the chatbot. Pure Python, no extra libraries needed.

Parts (this is also your viva explanation order):
  1. Board + rules            -> winner(), is_full(), available_moves()
  2. Minimax + alpha-beta     -> minimax(), best_move_minimax()
  3. Difficulty levels        -> choose_bot_move()
  4. Understanding the chat   -> parse_move()
  5. Explaining the bot move  -> explain()
  6. One full chat turn       -> handle_user_move()

Run this file directly to play in the terminal:   python tictactoe_engine.py
"""

import random

# ---------------------------------------------------------------
# 1. BOARD + RULES
# ---------------------------------------------------------------
# The board is a list of 9 cells (index 0 to 8):
#     0 | 1 | 2
#     3 | 4 | 5
#     6 | 7 | 8
# Each cell holds "X" (human), "O" (bot) or " " (empty).

HUMAN = "X"
BOT = "O"
EMPTY = " "

# All 8 ways to win: 3 rows, 3 columns, 2 diagonals.
WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),   # rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),   # columns
    (0, 4, 8), (2, 4, 6),              # diagonals
]

CELL_NAMES = {
    0: "top left",     1: "top middle",    2: "top right",
    3: "middle left",  4: "center",        5: "middle right",
    6: "bottom left",  7: "bottom middle", 8: "bottom right",
}


def new_board():
    return [EMPTY] * 9


def winner(board):
    """Return 'X' or 'O' if someone has 3 in a line, else None."""
    for a, b, c in WIN_LINES:
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return board[a]
    return None


def is_full(board):
    return EMPTY not in board


def available_moves(board):
    """Indexes of all empty cells."""
    return [i for i in range(9) if board[i] == EMPTY]


def board_to_text(board):
    """Draw the board as text. Empty cells show their number 1-9."""
    cells = [board[i] if board[i] != EMPTY else str(i + 1) for i in range(9)]
    return (
        f" {cells[0]} | {cells[1]} | {cells[2]}\n"
        f"---+---+---\n"
        f" {cells[3]} | {cells[4]} | {cells[5]}\n"
        f"---+---+---\n"
        f" {cells[6]} | {cells[7]} | {cells[8]}"
    )


# ---------------------------------------------------------------
# 2. MINIMAX + ALPHA-BETA PRUNING  (the core AI idea)
# ---------------------------------------------------------------
# Idea: the bot imagines every possible future of the game.
#   - On the BOT's turn it picks the move with the HIGHEST score (max).
#   - On the HUMAN's turn it assumes the human plays their BEST move,
#     which means the LOWEST score for the bot (min).
# Scores at the end of a game:
#   bot wins   -> 10 - depth   (faster wins score higher)
#   human wins -> depth - 10   (slower losses are less bad)
#   draw       -> 0
#
# Alpha-beta pruning = a shortcut. If we already know a branch can't
# beat something we found earlier, we stop exploring it.
#   alpha = best score the bot is already guaranteed
#   beta  = best score the human is already guaranteed
#   if alpha >= beta -> stop, this branch will never be chosen.

def minimax(board, bot_turn, alpha, beta, depth, stats, prune=True):
    stats["nodes"] += 1          # count positions looked at (for the demo)

    # Base cases: the game is over, return its score.
    w = winner(board)
    if w == BOT:
        return 10 - depth
    if w == HUMAN:
        return depth - 10
    if is_full(board):
        return 0

    if bot_turn:                                   # MAX player
        best = -100
        for m in available_moves(board):
            board[m] = BOT                         # try the move
            score = minimax(board, False, alpha, beta, depth + 1, stats, prune)
            board[m] = EMPTY                       # undo the move
            best = max(best, score)
            alpha = max(alpha, best)
            if prune and alpha >= beta:            # PRUNE: skip the rest
                break
        return best
    else:                                          # MIN player (human)
        best = 100
        for m in available_moves(board):
            board[m] = HUMAN
            score = minimax(board, True, alpha, beta, depth + 1, stats, prune)
            board[m] = EMPTY
            best = min(best, score)
            beta = min(beta, best)
            if prune and alpha >= beta:
                break
        return best


def best_move_minimax(board, prune=True):
    """Try every bot move, score each with minimax, return the best one.
    Returns (move_index, score, positions_searched)."""
    stats = {"nodes": 0}
    best_score, best_m = -100, None
    alpha, beta = -100, 100
    for m in available_moves(board):
        board[m] = BOT
        score = minimax(board, False, alpha, beta, 1, stats, prune)
        board[m] = EMPTY
        if score > best_score:
            best_score, best_m = score, m
        alpha = max(alpha, best_score)
    return best_m, best_score, stats["nodes"]


def compare_pruning(board=None):
    """Demo for the viva: same decision, but how many positions searched?"""
    board = board or new_board()
    board = board[:]
    board[4] = HUMAN   # human opened with the center
    m1, _, n_without = best_move_minimax(board, prune=False)
    m2, _, n_with = best_move_minimax(board, prune=True)
    return {"without_pruning": n_without, "with_pruning": n_with,
            "same_move": m1 == m2}


# ---------------------------------------------------------------
# 3. DIFFICULTY LEVELS
# ---------------------------------------------------------------
# easy   -> random moves
# medium -> 50% random, 50% minimax
# hard   -> always minimax (cannot be beaten, best you can do is draw)

def choose_bot_move(board, level="hard"):
    """Pick the bot's move. Returns (move, explanation_text)."""
    before = board[:]
    moves = available_moves(board)

    use_minimax = (level == "hard") or (level == "medium" and random.random() < 0.5)

    if use_minimax:
        move, score, nodes = best_move_minimax(board)
        return move, explain(before, move, score, nodes)
    move = random.choice(moves)
    return move, explain(before, move, None, 0)


# ---------------------------------------------------------------
# 4. UNDERSTANDING THE CHAT  (simple keyword-based NLP)
# ---------------------------------------------------------------
KEYWORDS = {"top", "upper", "bottom", "lower", "left", "right",
            "center", "centre", "middle", "mid"}


def parse_move(text):
    """Turn a sentence like 'I play top left' or '7' into a cell index.
    Returns None if we can't understand it."""
    t = text.lower().replace("-", " ")

    # Case 1: the user typed a number 1-9.
    for ch in t:
        if ch in "123456789":
            return int(ch) - 1

    # Case 2: the user typed words. Find row and column keywords.
    words = set(t.split())
    if not (words & KEYWORDS):
        return None                       # nothing we recognise

    row = col = None
    if words & {"top", "upper"}:
        row = 0
    if words & {"bottom", "lower"}:
        row = 2
    if "left" in words:
        col = 0
    if "right" in words:
        col = 2
    # Anything not mentioned defaults to the middle:
    #   'center' -> (1,1), 'top' -> top middle, 'left' -> middle left
    if row is None:
        row = 1
    if col is None:
        col = 1
    return row * 3 + col


# ---------------------------------------------------------------
# 5. EXPLAINING THE BOT'S MOVE  (what makes it feel like a chatbot)
# ---------------------------------------------------------------
def explain(board_before, move, score, nodes):
    # Did this move win the game right now?
    test = board_before[:]
    test[move] = BOT
    if winner(test) == BOT:
        return "That completes three in a row, so I win!"

    # Did this move stop the human from winning next turn?
    test = board_before[:]
    test[move] = HUMAN
    if winner(test) == HUMAN:
        return "I blocked you, you were about to win there."

    if score is None:
        return "I picked a random cell (easy mode)."

    if score > 0:
        outcome = "I can force a win from here."
    elif score == 0:
        outcome = "The best you can get from here is a draw."
    else:
        outcome = "I'm in trouble if you play perfectly."
    return (f"I searched {nodes:,} possible futures using minimax. "
            f"{outcome}")


# ---------------------------------------------------------------
# 6. ONE FULL CHAT TURN
# ---------------------------------------------------------------
def handle_user_move(board, text, level="hard"):
    """Process one user message.
    Changes `board` in place. Returns (list_of_bot_replies, game_over)."""
    move = parse_move(text)
    if move is None:
        return ["I didn't get that. Say a cell like `center`, "
                "`top left`, or a number from 1 to 9."], False
    if board[move] != EMPTY:
        return [f"The {CELL_NAMES[move]} cell is already taken. "
                f"Pick another one."], False

    board[move] = HUMAN
    if winner(board) == HUMAN:
        return ["You win! 🎉 (Try hard mode if you want a real challenge.)"], True
    if is_full(board):
        return ["It's a draw! 🤝"], True

    bot_move, why = choose_bot_move(board, level)
    board[bot_move] = BOT
    replies = [f"I play **{CELL_NAMES[bot_move]}** (cell {bot_move + 1}). {why}"]

    if winner(board) == BOT:
        replies.append("I win this round! 😎")
        return replies, True
    if is_full(board):
        replies.append("It's a draw! 🤝")
        return replies, True
    return replies, False


# ---------------------------------------------------------------
# Play in the terminal (no Streamlit needed)
# ---------------------------------------------------------------
if __name__ == "__main__":
    print("Tic-Tac-Toe Chatbot. You are X, I am O.")
    lvl = input("Level (easy / medium / hard): ").strip().lower() or "hard"
    b = new_board()
    over = False
    print(board_to_text(b))
    while not over:
        msg = input("\nYour move: ")
        replies, over = handle_user_move(b, msg, lvl)
        for r in replies:
            print("Bot:", r.replace("**", ""))
        print(board_to_text(b))
