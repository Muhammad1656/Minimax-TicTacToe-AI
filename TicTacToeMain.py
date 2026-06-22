"""
TicTacToeMain.py
================
The View/Controller layer of the Tic-Tac-Toe application.

This module implements a clean, polished command-line interface: board
rendering, menu navigation, input parsing/validation, and orchestration
of Human-vs-Human and Human-vs-AI (Minimax) game modes.

This module contains no game rule logic itself — all rules and AI
decision-making are delegated to `TicTacToeEngine`, preserving strict
MVC separation.

"""

from __future__ import annotations
from typing import Optional, Tuple
import os
import sys

from TicTacToeEngine import GameState, MinimaxAI, InvalidMoveError


class Colors:
    """ANSI escape codes for terminal styling. Degrades gracefully if unsupported."""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    CYAN = "\033[96m"
    MAGENTA = "\033[95m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    RED = "\033[91m"
    BLUE = "\033[94m"
    WHITE = "\033[97m"


class TicTacToeCLI:
    """
    Drives the terminal-based Tic-Tac-Toe experience: rendering the
    board, collecting and validating player input, running AI turns,
    and reporting game outcomes.
    """

    MARK_COLOR = {"X": Colors.CYAN, "O": Colors.MAGENTA}

    def __init__(self) -> None:
        """Initializes the CLI controller with no active game yet."""
        self.game: Optional[GameState] = None
        self.mode: str = ""  # 'pvp' or 'pva'
        self.human_mark: str = "X"
        self.ai: Optional[MinimaxAI] = None

    # ------------------------------------------------------------------
    # Top-level flow
    # ------------------------------------------------------------------

    def run(self) -> None:
        """Runs the full application loop: menu, game, replay prompt."""
        self._print_welcome_banner()
        while True:
            self._configure_new_game()
            self._play_game()
            if not self._prompt_play_again():
                break
        print(f"\n{Colors.CYAN}Thanks for playing! Goodbye.{Colors.RESET}\n")

    def _configure_new_game(self) -> None:
        """Prompts for game mode and (if applicable) AI configuration, then resets state."""
        self.mode = self._prompt_mode_selection()
        self.game = GameState()

        if self.mode == "pva":
            self.human_mark = self._prompt_mark_selection()
            ai_mark = self.game.get_other_player(self.human_mark)
            self.ai = MinimaxAI(ai_player=ai_mark, game=self.game)
        else:
            self.ai = None

    def _play_game(self) -> None:
        """Runs the main turn loop until the game reaches a terminal state."""
        self._clear_screen()
        self._render_board()

        while not self.game.is_game_over():
            if self.mode == "pva" and self.game.current_player != self.human_mark:
                self._take_ai_turn()
            else:
                self._take_human_turn()

            self._clear_screen()
            self._render_board()

        self._render_result()

    # ------------------------------------------------------------------
    # Menus & prompts
    # ------------------------------------------------------------------

    def _prompt_mode_selection(self) -> str:
        """
        Prompts the user to choose between Player vs. Player and Player
        vs. AI modes.

        Returns:
            'pvp' or 'pva'.
        """
        print(f"\n{Colors.BOLD}Select a game mode:{Colors.RESET}")
        print(f"  {Colors.YELLOW}1{Colors.RESET}) Player vs Player")
        print(f"  {Colors.YELLOW}2{Colors.RESET}) Player vs Unbeatable AI (Minimax)")
        while True:
            choice = input(f"{Colors.BOLD}> {Colors.RESET}").strip()
            if choice == "1":
                return "pvp"
            if choice == "2":
                return "pva"
            print(f"{Colors.RED}Invalid choice. Please enter 1 or 2.{Colors.RESET}")

    def _prompt_mark_selection(self) -> str:
        """
        Prompts the human to choose 'X' (moves first) or 'O' (moves second)
        when playing against the AI.

        Returns:
            'X' or 'O'.
        """
        print(f"\n{Colors.BOLD}Choose your mark:{Colors.RESET}")
        print(f"  {Colors.YELLOW}1{Colors.RESET}) X (you move first)")
        print(f"  {Colors.YELLOW}2{Colors.RESET}) O (AI moves first)")
        while True:
            choice = input(f"{Colors.BOLD}> {Colors.RESET}").strip()
            if choice == "1":
                return "X"
            if choice == "2":
                return "O"
            print(f"{Colors.RED}Invalid choice. Please enter 1 or 2.{Colors.RESET}")

    def _prompt_play_again(self) -> bool:
        """
        Asks whether the user wants to start another game.

        Returns:
            True to play again, False to exit.
        """
        while True:
            choice = input(
                f"\n{Colors.BOLD}Play again? (y/n): {Colors.RESET}"
            ).strip().lower()
            if choice in ("y", "yes"):
                return True
            if choice in ("n", "no"):
                return False
            print(f"{Colors.RED}Please enter 'y' or 'n'.{Colors.RESET}")

    # ------------------------------------------------------------------
    # Turn handling
    # ------------------------------------------------------------------

    def _take_human_turn(self) -> None:
        """Prompts the current human player for a move and applies it once valid."""
        player = self.game.current_player
        color = self.MARK_COLOR[player]
        while True:
            raw = input(
                f"{color}{Colors.BOLD}Player {player}{Colors.RESET}, enter your move "
                f"(row col, e.g. '1 2') or 'q' to quit: "
            ).strip()

            if raw.lower() in ("q", "quit", "exit"):
                print(f"\n{Colors.CYAN}Thanks for playing! Goodbye.{Colors.RESET}\n")
                sys.exit(0)

            parsed = self._parse_coordinates(raw)
            if parsed is None:
                print(
                    f"{Colors.RED}Invalid input. Please enter two numbers 1-3 "
                    f"separated by a space (e.g. '2 3').{Colors.RESET}"
                )
                continue

            row, col = parsed
            try:
                self.game.make_move(row, col)
                return
            except InvalidMoveError:
                print(
                    f"{Colors.RED}That cell is already taken or out of range. "
                    f"Try again.{Colors.RESET}"
                )

    def _take_ai_turn(self) -> None:
        """Computes and applies the AI's move via Minimax, with a brief status message."""
        print(f"\n{Colors.DIM}AI is thinking...{Colors.RESET}")
        row, col = self.ai.get_best_move()
        self.game.make_move(row, col)

    @staticmethod
    def _parse_coordinates(raw: str) -> Optional[Tuple[int, int]]:
        """
        Parses user input of the form "row col" (1-indexed, as shown to
        the user) into 0-indexed (row, col) board coordinates.

        Args:
            raw: The raw input string from the user.

        Returns:
            A 0-indexed (row, col) tuple if parsing succeeds and both
            values fall in the displayed range 1-3, else None.
        """
        parts = raw.replace(",", " ").split()
        if len(parts) != 2:
            return None
        try:
            row_1_indexed, col_1_indexed = int(parts[0]), int(parts[1])
        except ValueError:
            return None
        if not (1 <= row_1_indexed <= 3 and 1 <= col_1_indexed <= 3):
            return None
        return row_1_indexed - 1, col_1_indexed - 1

    # ------------------------------------------------------------------
    # Rendering
    # ------------------------------------------------------------------

    def _print_welcome_banner(self) -> None:
        """Prints the application's startup banner."""
        self._clear_screen()
        print(f"{Colors.BOLD}{Colors.CYAN}")
        print("  ╔══════════════════════════════════════╗")
        print("  ║          TIC-TAC-TOE  ✕ ◯             ║")
        print("  ║     Powered by Minimax AI Engine      ║")
        print("  ╚══════════════════════════════════════╝")
        print(f"{Colors.RESET}")

    def _render_board(self) -> None:
        """
        Renders the current board state with row/column coordinate labels,
        colorized marks, and a status line indicating whose turn it is.
        """
        board = self.game.board
        print(f"{Colors.BOLD}{Colors.CYAN}")
        print("  ╔══════════════════════════════════════╗")
        print("  ║          TIC-TAC-TOE  ✕ ◯             ║")
        print("  ╚══════════════════════════════════════╝")
        print(f"{Colors.RESET}")

        col_header = "      1     2     3  "
        print(f"{Colors.DIM}{col_header}{Colors.RESET}")
        divider = "   " + "-" * 21

        for r in range(3):
            print(divider)
            row_cells = []
            for c in range(3):
                cell_value = board[r][c]
                row_cells.append(self._render_cell(cell_value))
            print(f" {r + 1} " + "|".join(row_cells) + " ")
        print(divider)
        print()

        if not self.game.is_game_over():
            player = self.game.current_player
            color = self.MARK_COLOR[player]
            label = "AI" if (self.mode == "pva" and player != self.human_mark) else f"Player {player}"
            print(f"{color}{Colors.BOLD}Turn: {label} ({player}){Colors.RESET}\n")

    def _render_cell(self, value: str) -> str:
        """
        Returns a fixed-width, colorized string representation of a
        single cell's contents for board rendering.

        Args:
            value: 'X', 'O', or '' for the cell's current contents.

        Returns:
            A 5-character-wide centered string for consistent column
            alignment, colorized by mark.
        """
        if value == "":
            return "     "
        color = self.MARK_COLOR.get(value, Colors.WHITE)
        symbol = "✕" if value == "X" else "◯"
        return f"  {color}{Colors.BOLD}{symbol}{Colors.RESET}  "

    def _render_result(self) -> None:
        """Prints the final game outcome (win/draw) with the winning line highlighted."""
        if self.game.winning_line:
            self._render_board_with_highlight()
        if self.game.is_draw:
            print(f"{Colors.YELLOW}{Colors.BOLD}It's a draw! 🤝{Colors.RESET}")
        elif self.game.winner:
            winner = self.game.winner
            color = self.MARK_COLOR[winner]
            if self.mode == "pva":
                if winner == self.human_mark:
                    print(f"{color}{Colors.BOLD}🎉 You win! Congratulations! 🎉{Colors.RESET}")
                else:
                    print(f"{color}{Colors.BOLD}🤖 The AI wins. It never loses!{Colors.RESET}")
            else:
                print(f"{color}{Colors.BOLD}🎉 Player {winner} wins! 🎉{Colors.RESET}")

    def _render_board_with_highlight(self) -> None:
        """Re-renders the board with the winning line marked using brackets."""
        board = self.game.board
        winning_set = set(self.game.winning_line) if self.game.winning_line else set()

        print(f"{Colors.GREEN}{Colors.BOLD}")
        print("  ╔══════════════════════════════════════╗")
        print("  ║             GAME OVER                 ║")
        print("  ╚══════════════════════════════════════╝")
        print(f"{Colors.RESET}")

        col_header = "      1     2     3  "
        print(f"{Colors.DIM}{col_header}{Colors.RESET}")
        divider = "   " + "-" * 21

        for r in range(3):
            print(divider)
            row_cells = []
            for c in range(3):
                value = board[r][c]
                is_winning = (r, c) in winning_set
                row_cells.append(self._render_cell_highlighted(value, is_winning))
            print(f" {r + 1} " + "|".join(row_cells) + " ")
        print(divider)
        print()

    def _render_cell_highlighted(self, value: str, is_winning: bool) -> str:
        """
        Renders a single cell for the final board display, wrapping
        winning-line cells in brackets for clear visual emphasis.

        Args:
            value: 'X', 'O', or '' for the cell's contents.
            is_winning: True if this cell is part of the winning line.

        Returns:
            A 5-character-wide centered string, bracketed if winning.
        """
        if value == "":
            return "     "
        color = self.MARK_COLOR.get(value, Colors.WHITE)
        symbol = "✕" if value == "X" else "◯"
        if is_winning:
            return f"{Colors.GREEN}{Colors.BOLD}[{color}{symbol}{Colors.GREEN}]{Colors.RESET}"
        return f"  {color}{Colors.BOLD}{symbol}{Colors.RESET}  "

    @staticmethod
    def _clear_screen() -> None:
        """Clears the terminal screen in a cross-platform manner."""
        os.system("cls" if os.name == "nt" else "clear")


def main() -> None:
    """Entry point: constructs and runs the Tic-Tac-Toe CLI application."""
    cli = TicTacToeCLI()
    try:
        cli.run()
    except (KeyboardInterrupt, EOFError):
        print(f"\n\n{Colors.CYAN}Game interrupted. Goodbye!{Colors.RESET}\n")
        sys.exit(0)


if __name__ == "__main__":
    main()
