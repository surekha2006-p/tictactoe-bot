"""
tictactoe_app.py
----------------
The chat screen (Streamlit). All the AI lives in tictactoe_engine.py.
This file only does 3 things: keep the game state, show the chat, and
send the user's message to the engine.

Run:
    pip install streamlit
    streamlit run tictactoe_app.py
"""

import streamlit as st
from tictactoe_engine import new_board, board_to_text, handle_user_move

st.set_page_config(page_title="Minimax Tic-Tac-Toe Bot", page_icon="🎮")
st.title("🎮 Tic-Tac-Toe Chatbot")
st.caption("You are X, I am O. Chat your move: `center`, `top left`, or a number 1-9.")


# Streamlit re-runs this whole file on every message, so anything we want
# to remember (board, chat history) must be stored in st.session_state.
def start_new_game():
    st.session_state.board = new_board()
    st.session_state.game_over = False
    st.session_state.messages = [
        ("assistant", "New game started! You go first. What's your move?")
    ]


if "board" not in st.session_state:
    start_new_game()

# Sidebar: difficulty + new game button
with st.sidebar:
    level = st.selectbox("Difficulty", ["easy", "medium", "hard"], index=2)
    st.button("New game", on_click=start_new_game)
    st.markdown(
        "**How it thinks**\n\n"
        "- *Hard*: minimax with alpha-beta pruning (unbeatable)\n"
        "- *Medium*: half random, half minimax\n"
        "- *Easy*: random moves"
    )

# 1) Read the user's message (if any) and let the engine handle it.
user_text = st.chat_input("Your move...")
if user_text and not st.session_state.game_over:
    st.session_state.messages.append(("user", user_text))
    replies, over = handle_user_move(st.session_state.board, user_text, level)
    for r in replies:
        st.session_state.messages.append(("assistant", r))
    st.session_state.game_over = over
elif user_text and st.session_state.game_over:
    st.session_state.messages.append(
        ("assistant", "This game is over. Press **New game** in the sidebar.")
    )

# 2) Show the board and the chat history.
st.code(board_to_text(st.session_state.board), language=None)
for role, text in st.session_state.messages:
    with st.chat_message(role):
        st.markdown(text)
