# Tic-Tac-Toe Chatbot: What I Built and How to Explain It

## One-line summary
A chatbot that plays Tic-Tac-Toe with you in a chat window. It understands moves typed in normal words, picks its reply using the **minimax algorithm with alpha-beta pruning**, and explains why it played each move.

## The 3 files
| File | What it does |
|---|---|
| `tictactoe_engine.py` | The AI brain: rules, minimax, pruning, difficulty, understanding messages |
| `tictactoe_app.py` | The chat screen (Streamlit) |
| `viva_notes.md` | This file |

## How to run
```
pip install streamlit
streamlit run tictactoe_app.py
```
No Streamlit? Run `python tictactoe_engine.py` to play in the terminal.

## What happens when you send a message (the flow)
1. You type "top left".
2. `parse_move()` converts the text to a cell number (keyword matching).
3. The engine checks the move is legal and updates the board.
4. It checks win or draw.
5. `choose_bot_move()` picks the bot move (random on easy, minimax on hard).
6. `explain()` writes why the bot played it.
7. The screen shows the reply and the new board.

## The core idea: Minimax (learn this properly)
- The bot imagines every possible future of the game, like a tree of moves.
- At the end of each path the game is a win, draw or loss, so we give it a score:
  bot wins = positive, draw = 0, human wins = negative.
- On the **bot's turn** it picks the highest score (**max**).
- On the **human's turn** it assumes you play your best, so it takes the lowest score (**min**).
- The bot picks the move whose worst case is the best. That's why it can't be beaten.
- Faster wins score higher (`10 - depth`), so it wins quickly and loses slowly.

## Alpha-beta pruning (the speed-up)
- If we already found a move that guarantees a good score, we stop exploring branches that can't be better.
- Same answer, far fewer positions searched.
- **Proof from my own test:** on the first reply after the center opening, the bot searched **55,504** positions without pruning and **2,458** with pruning, and chose the same move.

## Difficulty levels
- **Easy:** random move.
- **Medium:** 50% random, 50% minimax.
- **Hard:** always minimax. In my test, hard mode played 2,000 games against a random player: 1,630 wins, 370 draws, **0 losses**.

## Likely viva questions and answers

**Q: What is a chatbot here?**
A program that takes the user's text, understands it, and replies in text. Mine understands moves like "top left" and answers with its move plus a reason.

**Q: Where is the AI?**
In minimax. The bot searches possible futures and chooses the move with the best guaranteed outcome. It's classic AI (adversarial search), not an API call.

**Q: What is minimax?**
A decision algorithm for two-player games. I maximize my score, and I assume the opponent minimizes it.

**Q: What is alpha-beta pruning and why use it?**
An optimization that skips branches that can't change the final decision. In my bot it cut the search from 55,504 to 2,458 positions.

**Q: How does it understand "top left"?**
Simple keyword-based NLP. I look for words like top, bottom, left, right, center, or a digit 1-9, and convert them to a row and column.

**Q: Why can't I win on hard mode?**
Tic-Tac-Toe is small, so the bot searches the whole game tree. With perfect play, the game is always a draw.

**Q: Why not use ChatGPT or a neural network?**
For a small, fully known game, search is exact and always correct. A neural network would be unnecessary here.

**Q: What are the limitations?**
It works only for small games. Chess has far too many positions, so it would need a depth limit and an evaluation function. My language understanding is keyword-based, so unusual sentences may fail.

**Q: How would you improve it?**
Add Connect-4 with a depth limit, let the user choose X or O, use buttons for the board, or add a small win/draw/loss statistics chart.

## Terms to remember
Game tree, minimax, alpha, beta, pruning, evaluation/score, depth, adversarial search, session state (Streamlit memory), keyword-based parsing.
