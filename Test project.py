#!/usr/bin/env python3
"""
Tic-Tac-Toe with improvements:
- OOP structure (TicTacToe class)
- Score tracking
- Difficulty levels: Easy (random), Medium (heuristic), Hard (Minimax)
- Coordinate input (1-9 or A1/B2 style)
- Move logging to a file
- Replay option and graceful input handling
"""

import random
import math
import time
from typing import List, Optional, Tuple

LOGFILE = "tictactoe_log.txt"


def log(message: str):
    """Append a timestamped message to the game log file."""
    ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
    with open(LOGFILE, "a") as f:
        f.write(f"[{ts}] {message}\n")


class TicTacToe:
    WIN_LINES = [
        (0, 1, 2),
        (3, 4, 5),
        (6, 7, 8),
        (0, 3, 6),
        (1, 4, 7),
        (2, 5, 8),
        (0, 4, 8),
        (2, 4, 6),
    ]

    def __init__(self):
        self.board: List[str] = [" "] * 9
        self.current_winner: Optional[str] = None

    def reset(self):
        self.board = [" "] * 9
        self.current_winner = None

    def print_board(self):
        """Prints the board with coordinates for the user."""
        coords = [str(i + 1) for i in range(9)]
        rows = []
        for r in range(3):
            row_val = " | ".join(self.board[r * 3 : (r + 1) * 3])
            row_coords = " | ".join(coords[r * 3 : (r + 1) * 3])
            rows.append(f" {row_val}    \t {row_coords}")
        print("\n---+---+---\n".join(rows))

    def available_moves(self) -> List[int]:
        return [i for i, spot in enumerate(self.board) if spot == " "]

    def empty_squares(self) -> bool:
        return " " in self.board

    def num_empty_squares(self) -> int:
        return len(self.available_moves())

    def make_move(self, square: int, letter: str) -> bool:
        """If move valid, make the move and return True; else False."""
        if self.board[square] == " ":
            self.board[square] = letter
            if self.winner(square, letter):
                self.current_winner = letter
            return True
        return False

    def winner(self, square: int, letter: str) -> bool:
        """Check whether placing letter at square wins."""
        for a, b, c in self.WIN_LINES:
            if square in (a, b, c):
                if self.board[a] == letter and self.board[b] == letter and self.board[c] == letter:
                    return True
        return False

    def is_draw(self) -> bool:
        return self.current_winner is None and not self.empty_squares()


class Player:
    def __init__(self, letter: str):
        self.letter = letter

    def get_move(self, game: TicTacToe) -> int:
        raise NotImplementedError


class HumanPlayer(Player):
    def __init__(self, letter: str):
        super().__init__(letter)

    def parse_input(self, raw: str) -> Optional[int]:
        raw = raw.strip().upper()
        # Accept 1-9 coordinates
        if raw.isdigit():
            v = int(raw)
            if 1 <= v <= 9:
                return v - 1
            return None
        # Accept coordinates like A1, B2, C3 mapping to:
        # A1=1, A2=2, A3=3, B1=4 ...
        mapping = {
            "A1": 0, "A2": 1, "A3": 2,
            "B1": 3, "B2": 4, "B3": 5,
            "C1": 6, "C2": 7, "C3": 8
        }
        return mapping.get(raw, None)

    def get_move(self, game: TicTacToe) -> int:
        valid_square = None
        while valid_square is None:
            user_input = input(f"Your move ({self.letter}). Enter 1-9 or A1..C3: ")
            parsed = self.parse_input(user_input)
            if parsed is None:
                print("Invalid input. Use 1-9 or A1..C3. Try again.")
                continue
            if parsed not in game.available_moves():
                print("Square already taken. Choose another.")
                continue
            valid_square = parsed
        return valid_square


class RandomAIPlayer(Player):
    def __init__(self, letter: str):
        super().__init__(letter)

    def get_move(self, game: TicTacToe) -> int:
        move = random.choice(game.available_moves())
        return move


class HeuristicAIPlayer(Player):
    """Medium difficulty:
    - If it can win this turn, win.
    - Else if opponent can win next turn, block.
    - Else pick a center, corner preferentially, else random.
    """

    def __init__(self, letter: str):
        super().__init__(letter)

    def get_move(self, game: TicTacToe) -> int:
        opponent = "O" if self.letter == "X" else "X"

        # 1) Win if possible
        for move in game.available_moves():
            game.board[move] = self.letter
            if game.winner(move, self.letter):
                game.board[move] = " "
                return move
            game.board[move] = " "

        # 2) Block if opponent can win
        for move in game.available_moves():
            game.board[move] = opponent
            if game.winner(move, opponent):
                game.board[move] = " "
                return move
            game.board[move] = " "

        # 3) Center
        if 4 in game.available_moves():
            return 4

        # 4) Corners
        corners = [i for i in [0, 2, 6, 8] if i in game.available_moves()]
        if corners:
            return random.choice(corners)

        # 5) Random fallback
        return random.choice(game.available_moves())


class MinimaxAIPlayer(Player):
    """Hard difficulty: implements Minimax algorithm to play optimally."""

    def __init__(self, letter: str):
        super().__init__(letter)

    def get_move(self, game: TicTacToe) -> int:
        if len(game.available_moves()) == 9:
            # pick a random corner to start for variety
            return random.choice([0, 2, 6, 8])
        _, move = self.minimax(game, self.letter)
        return move

    def minimax(self, state: TicTacToe, player: str) -> Tuple[int, Optional[int]]:
        max_player = self.letter
        other_player = "O" if player == "X" else "X"

        # Base cases
        if state.current_winner == other_player:
            # previous move by other_player won
            score = 1 * (state.num_empty_squares() + 1) if other_player == max_player else -1 * (state.num_empty_squares() + 1)
            return score, None
        elif not state.empty_squares():
            return 0, None

        if player == max_player:
            best = (-math.inf, None)
        else:
            best = (math.inf, None)

        for possible_move in state.available_moves():
            # make move
            state.board[possible_move] = player
            prev_winner = state.current_winner
            if state.winner(possible_move, player):
                state.current_winner = player
            # recurse
            score, _ = self.minimax(state, other_player)
            # undo move
            state.board[possible_move] = " "
            state.current_winner = prev_winner
            # update best
            if player == max_player:
                if score > best[0]:
                    best = (score, possible_move)
            else:
                if score < best[0]:
                    best = (score, possible_move)
        return best


def choose_difficulty() -> str:
    print("Choose difficulty:")
    print("1 - Easy (Random AI)")
    print("2 - Medium (Heuristic AI)")
    print("3 - Hard (Unbeatable Minimax AI)")
    choice = input("Enter 1/2/3: ").strip()
    mapping = {"1": "easy", "2": "medium", "3": "hard"}
    return mapping.get(choice, "hard")


def play_game():
    game = TicTacToe()
    print("Welcome to Tic-Tac-Toe!")
    difficulty = choose_difficulty()
    print(f"Selected difficulty: {difficulty.capitalize()}")

    # Who is X / O
    human_letter = ""
    while human_letter not in ("X", "O"):
        human_letter = input("Do you want to be X or O? (X goes first): ").strip().upper()
    ai_letter = "O" if human_letter == "X" else "X"

    # Instantiate players based on difficulty
    if difficulty == "easy":
        ai_player = RandomAIPlayer(ai_letter)
    elif difficulty == "medium":
        ai_player = HeuristicAIPlayer(ai_letter)
    else:
        ai_player = MinimaxAIPlayer(ai_letter)

    human_player = HumanPlayer(human_letter)

    scores = {"X": 0, "O": 0, "Draws": 0}

    game_number = 0
    while True:
        game_number += 1
        game.reset()
        log(f"New game #{game_number} - Difficulty: {difficulty} - Human: {human_letter} - AI: {ai_letter}")
        print("\nStarting a new round!\n")
        game.print_board()
        letter = "X"  # X always starts

        # per-game move list for logging
        moves = []

        while game.empty_squares() and game.current_winner is None:
            if letter == human_letter:
                move = human_player.get_move(game)
                game.make_move(move, human_letter)
                moves.append((human_letter, move + 1))
                print(f"Human ({human_letter}) moved to {move + 1}")
            else:
                move = ai_player.get_move(game)
                game.make_move(move, ai_letter)
                moves.append((ai_letter, move + 1))
                print(f"AI ({ai_letter}) moved to {move + 1}")

            game.print_board()

            if game.current_winner:
                print(f"\n{letter} wins!")
                scores[letter] += 1
                log(f"Game #{game_number} result: {letter} wins. Moves: {moves}")
                break
            elif not game.empty_squares():
                print("\nIt's a draw!")
                scores["Draws"] += 1
                log(f"Game #{game_number} result: Draw. Moves: {moves}")
                break
            # switch player
            letter = "O" if letter == "X" else "X"

        # Show scores
        print("\nScoreboard:")
        print(f"X: {scores['X']}  O: {scores['O']}  Draws: {scores['Draws']}")
        print("-" * 30)

        # Ask replay or change settings
        reply = input("Play again? (y) to continue, (c) change settings, anything else to quit: ").strip().lower()
        if reply == "y":
            continue
        elif reply == "c":
            # change difficulty / who is X
            difficulty = choose_difficulty()
            print(f"Selected difficulty: {difficulty.capitalize()}")
            human_letter = ""
            while human_letter not in ("X", "O"):
                human_letter = input("Do you want to be X or O? (X goes first): ").strip().upper()
            ai_letter = "O" if human_letter == "X" else "X"
            if difficulty == "easy":
                ai_player = RandomAIPlayer(ai_letter)
            elif difficulty == "medium":
                ai_player = HeuristicAIPlayer(ai_letter)
            else:
                ai_player = MinimaxAIPlayer(ai_letter)
            human_player = HumanPlayer(human_letter)
            continue
        else:
            print("Thanks for playing! Goodbye.")
            break


if __name__ == "__main__":
    # Initialize log
    log("Tic-Tac-Toe session started.")
    try:
        play_game()
    except KeyboardInterrupt:
        print("\nGame interrupted by user. Exiting...")
    finally:
        log("Tic-Tac-Toe session ended.")
