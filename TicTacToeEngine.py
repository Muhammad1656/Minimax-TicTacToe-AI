"""
TicTacToeEngine.py
===================
The Model layer of the Tic-Tac-Toe application.

This module implements the complete game logic from scratch:
board representation, strict move validation, turn management,
win/draw detection, and an unbeatable AI opponent powered by the
Minimax algorithm.

No third-party game logic library is used. Every rule and the AI's
decision-making are implemented directly in pure Python.

"""

from __future__ import annotations
from typing import List, Optional, Tuple
import math


class InvalidMoveError(Exception):
    """Raised when a move is attempted on an occupied square or out-of-bounds cell."""


class GameState:
    """
    Encapsulates the complete state of a Tic-Tac-Toe game and all logic
    required to apply moves, validate them, and detect terminal states
    (win, draw, or ongoing).

    The board is represented as a 3x3 list of lists. Each cell holds
    'X', 'O', or '' (empty). Row 0 is the top row, column 0 is the
    leftmost column.

    Attributes:
        board (List[List[str]]): The 3x3 game grid.
        current_player (str): 'X' or 'O' — whose turn it is.
        move_count (int): Total number of moves made so far (0-9).
        winner (Optional[str]): 'X', 'O' if there is a winner, else None.
        winning_line (Optional[Tuple[Tuple[int, int], ...]]): The three
            (row, col) coordinates that form the winning line, if any.
        is_draw (bool): True if the game ended in a draw.
    """

    BOARD_SIZE: int = 3
    PLAYER_X: str = "X"
    PLAYER_O: str = "O"
    EMPTY: str = ""

    # All 8 possible winning lines, expressed as (row, col) coordinate triples.
    WINNING_LINES: Tuple[Tuple[Tuple[int, int], ...], ...] = (
        ((0, 0), (0, 1), (0, 2)),  # Row 0
        ((1, 0), (1, 1), (1, 2)),  # Row 1
        ((2, 0), (2, 1), (2, 2)),  # Row 2
        ((0, 0), (1, 0), (2, 0)),  # Column 0
        ((0, 1), (1, 1), (2, 1)),  # Column 1
        ((0, 2), (1, 2), (2, 2)),  # Column 2
        ((0, 0), (1, 1), (2, 2)),  # Main diagonal
        ((0, 2), (1, 1), (2, 0)),  # Anti-diagonal
    )

    def __init__(self) -> None:
        """Initializes a new game with an empty board and 'X' to move first."""
        self.board: List[List[str]] = [
            [self.EMPTY for _ in range(self.BOARD_SIZE)] for _ in range(self.BOARD_SIZE)
        ]
        self.current_player: str = self.PLAYER_X
        self.move_count: int = 0
        self.winner: Optional[str] = None
        self.winning_line: Optional[Tuple[Tuple[int, int], ...]] = None
        self.is_draw: bool = False

    # ------------------------------------------------------------------
    # Move application & validation
    # ------------------------------------------------------------------

    def is_valid_move(self, row: int, col: int) -> bool:
        """
        Checks whether placing a mark at (row, col) is a legal move.

        Args:
            row: Row index (0-2) of the target cell.
            col: Column index (0-2) of the target cell.

        Returns:
            True if the coordinates are in bounds, the cell is empty,
            and the game has not already ended.
        """
        if not (0 <= row < self.BOARD_SIZE and 0 <= col < self.BOARD_SIZE):
            return False
        if self.is_game_over():
            return False
        return self.board[row][col] == self.EMPTY

    def make_move(self, row: int, col: int) -> None:
        """
        Places the current player's mark at (row, col), then switches
        turns and updates win/draw state.

        Args:
            row: Row index (0-2) of the target cell.
            col: Column index (0-2) of the target cell.

        Raises:
            InvalidMoveError: If the move is out of bounds, the cell is
                already occupied, or the game has already ended.
        """
        if not self.is_valid_move(row, col):
            raise InvalidMoveError(
                f"Cannot place at ({row}, {col}): cell is occupied, out of "
                f"bounds, or the game has already ended."
            )

        self.board[row][col] = self.current_player
        self.move_count += 1

        self.winner, self.winning_line = self._check_winner()
        if self.winner is None:
            self.is_draw = self.move_count == self.BOARD_SIZE * self.BOARD_SIZE

        if not self.is_game_over():
            self._switch_turn()

    def undo_move(self, row: int, col: int) -> None:
        """
        Reverts a move at (row, col), clearing the cell, restoring the
        previous player's turn, and resetting terminal-state flags.

        This is primarily used internally by the Minimax search to
        explore and backtrack through hypothetical future board states
        without mutating a separate copy of the board on every recursive
        call (a significant performance optimization).

        Args:
            row: Row index (0-2) of the cell to clear.
            col: Column index (0-2) of the cell to clear.
        """
        mark = self.board[row][col]
        if mark == self.EMPTY:
            return
        self.board[row][col] = self.EMPTY
        self.move_count -= 1
        self.current_player = mark
        self.winner = None
        self.winning_line = None
        self.is_draw = False

    def _switch_turn(self) -> None:
        """Toggles `current_player` between 'X' and 'O'."""
        self.current_player = self.PLAYER_O if self.current_player == self.PLAYER_X else self.PLAYER_X

    # ------------------------------------------------------------------
    # Win / draw detection
    # ------------------------------------------------------------------

    def _check_winner(self) -> Tuple[Optional[str], Optional[Tuple[Tuple[int, int], ...]]]:
        """
        Scans all 8 winning lines to determine if the player who just
        moved has won.

        Returns:
            A tuple (winner, winning_line):
              - winner: 'X' or 'O' if a line is complete, else None.
              - winning_line: the three (row, col) coordinates of the
                winning line, else None.
        """
        for line in self.WINNING_LINES:
            marks = [self.board[r][c] for r, c in line]
            if marks[0] != self.EMPTY and marks[0] == marks[1] == marks[2]:
                return marks[0], line
        return None, None

    def get_empty_cells(self) -> List[Tuple[int, int]]:
        """
        Returns all currently empty (row, col) coordinates on the board.

        Returns:
            A list of (row, col) tuples for every empty cell, in
            row-major order.
        """
        return [
            (r, c)
            for r in range(self.BOARD_SIZE)
            for c in range(self.BOARD_SIZE)
            if self.board[r][c] == self.EMPTY
        ]

    def is_game_over(self) -> bool:
        """
        Returns:
            True if the game has ended (a player has won, or the board
            is full with no winner), False if play is ongoing.
        """
        return self.winner is not None or self.is_draw

    def get_other_player(self, player: str) -> str:
        """
        Returns the opposing mark for the given player.

        Args:
            player: 'X' or 'O'.

        Returns:
            'O' if player is 'X', else 'X'.
        """
        return self.PLAYER_O if player == self.PLAYER_X else self.PLAYER_X

    def reset(self) -> None:
        """Resets the game to a fresh, empty board with 'X' to move first."""
        self.board = [
            [self.EMPTY for _ in range(self.BOARD_SIZE)] for _ in range(self.BOARD_SIZE)
        ]
        self.current_player = self.PLAYER_X
        self.move_count = 0
        self.winner = None
        self.winning_line = None
        self.is_draw = False


class MinimaxAI:
    """
    An unbeatable Tic-Tac-Toe AI opponent powered by the Minimax algorithm
    with alpha-beta pruning.

    The AI exhaustively explores the game tree from the current position,
    assuming the opponent always plays optimally to minimize the AI's
    outcome, while the AI always plays optimally to maximize its own
    outcome. Because Tic-Tac-Toe's entire game tree is small enough to
    fully enumerate (at most 9! = 362,880 leaf paths, pruned far smaller
    in practice), this guarantees mathematically optimal play: the AI
    will always win or force a draw, and will never lose.

    Attributes:
        ai_player (str): The mark ('X' or 'O') this AI is playing as.
        human_player (str): The mark of the opposing (human) player.
    """

    WIN_SCORE: int = 10
    LOSE_SCORE: int = -10
    DRAW_SCORE: int = 0

    def __init__(self, ai_player: str, game: GameState) -> None:
        """
        Args:
            ai_player: The mark ('X' or 'O') the AI will play as.
            game: The GameState instance the AI will analyze and move on.
        """
        self.ai_player: str = ai_player
        self.human_player: str = game.get_other_player(ai_player)
        self.game: GameState = game

    def get_best_move(self) -> Tuple[int, int]:
        """
        Computes the optimal move for the AI in the current board state
        using Minimax with alpha-beta pruning, preferring faster wins
        and slower losses among equally-scored options via a depth-aware
        scoring adjustment.

        Returns:
            The (row, col) coordinates of the best available move.

        Raises:
            ValueError: If called when no empty cells remain.
        """
        empty_cells = self.game.get_empty_cells()
        if not empty_cells:
            raise ValueError("No legal moves available: the board is full.")

        best_score = -math.inf
        best_move: Optional[Tuple[int, int]] = None
        alpha, beta = -math.inf, math.inf

        for row, col in empty_cells:
            self.game.board[row][col] = self.ai_player
            self.game.move_count += 1
            self.game.winner, self.game.winning_line = self.game._check_winner()
            self.game.is_draw = (
                self.game.winner is None
                and self.game.move_count == self.game.BOARD_SIZE * self.game.BOARD_SIZE
            )

            score = self._minimax(
                depth=0,
                is_maximizing=False,
                alpha=alpha,
                beta=beta,
            )

            self.game.board[row][col] = self.game.EMPTY
            self.game.move_count -= 1
            self.game.winner = None
            self.game.winning_line = None
            self.game.is_draw = False

            if score > best_score:
                best_score = score
                best_move = (row, col)
            alpha = max(alpha, best_score)

        assert best_move is not None
        return best_move

    def _minimax(self, depth: int, is_maximizing: bool, alpha: float, beta: float) -> float:
        """
        The recursive Minimax routine with alpha-beta pruning.

        At each terminal node (win, loss, or draw), returns a score
        adjusted by search depth so the AI prefers the *fastest* win and
        the *slowest* loss among equally-terminal outcomes, producing
        more natural and decisive play rather than arbitrary optimal
        moves.

        Args:
            depth: Current recursion depth (number of moves made since
                `get_best_move` was called), used to weight terminal scores.
            is_maximizing: True if this layer represents the AI's turn
                (maximizing score), False if it represents the human's
                turn (minimizing score).
            alpha: The best score the maximizing player can guarantee
                so far (for pruning).
            beta: The best score the minimizing player can guarantee so
                far (for pruning).

        Returns:
            The Minimax-evaluated score of the current board state from
            the AI's perspective.
        """
        if self.game.winner == self.ai_player:
            return self.WIN_SCORE - depth
        if self.game.winner == self.human_player:
            return self.LOSE_SCORE + depth
        if self.game.is_draw:
            return self.DRAW_SCORE

        empty_cells = self.game.get_empty_cells()
        player_to_move = self.ai_player if is_maximizing else self.human_player

        if is_maximizing:
            best_score = -math.inf
            for row, col in empty_cells:
                self._apply_hypothetical(row, col, player_to_move)
                score = self._minimax(depth + 1, False, alpha, beta)
                self._undo_hypothetical(row, col)

                best_score = max(best_score, score)
                alpha = max(alpha, best_score)
                if beta <= alpha:
                    break  # Beta cutoff: minimizer will never let this branch happen.
            return best_score
        else:
            best_score = math.inf
            for row, col in empty_cells:
                self._apply_hypothetical(row, col, player_to_move)
                score = self._minimax(depth + 1, True, alpha, beta)
                self._undo_hypothetical(row, col)

                best_score = min(best_score, score)
                beta = min(beta, best_score)
                if beta <= alpha:
                    break  # Alpha cutoff: maximizer will never let this branch happen.
            return best_score

    def _apply_hypothetical(self, row: int, col: int, player: str) -> None:
        """
        Places a hypothetical mark directly on the live game board and
        refreshes terminal-state flags, used during Minimax tree search.

        Args:
            row: Row index (0-2) of the cell to fill.
            col: Column index (0-2) of the cell to fill.
            player: The mark ('X' or 'O') to place.
        """
        self.game.board[row][col] = player
        self.game.move_count += 1
        self.game.winner, self.game.winning_line = self.game._check_winner()
        self.game.is_draw = (
            self.game.winner is None
            and self.game.move_count == self.game.BOARD_SIZE * self.game.BOARD_SIZE
        )

    def _undo_hypothetical(self, row: int, col: int) -> None:
        """
        Reverts a hypothetical mark placed by `_apply_hypothetical`,
        restoring the board and terminal-state flags for backtracking.

        Args:
            row: Row index (0-2) of the cell to clear.
            col: Column index (0-2) of the cell to clear.
        """
        self.game.board[row][col] = self.game.EMPTY
        self.game.move_count -= 1
        self.game.winner = None
        self.game.winning_line = None
        self.game.is_draw = False
