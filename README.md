# Tic-Tac-Toe Chatbot

A chatbot that plays Tic-Tac-Toe with you. Type your move in normal words
like "top left" or "7", and the bot replies with its move and explains why.

## How it works
- The AI uses the Minimax algorithm with Alpha-Beta Pruning
- Difficulty levels: easy, medium, hard (hard cannot be beaten)
- Chat screen built with Streamlit
- Written in Python

## Run it
pip install streamlit
streamlit run tictactoe_app.py

## Files
- tictactoe_engine.py: game rules and AI
- tictactoe_app.py: chat screen
