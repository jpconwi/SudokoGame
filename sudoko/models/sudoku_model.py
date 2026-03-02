import copy
import random
from algorithms.backtracking import BacktrackingSolver
from models.database_model import DatabaseModel


class SudokuModel:
    def __init__(self, size=9):
        print(f"🏗️ Creating SudokuModel with size: {size}")
        self.size = size
        self.board = [[0 for _ in range(size)] for _ in range(size)]
        self.solution = None
        self.initial_board = None
        self.score = 0
        self.moves = 0
        self.hints_used = 0
        self.session_id = None
        self.db = DatabaseModel()

        # Auto-create a default player
        self.db.create_player("Player1")

    def generate_puzzle(self, difficulty=0.5):
        """Generate a new puzzle using backtracking algorithm"""
        try:
            print(f"🎲 Generating puzzle for size: {self.size}")
            self.initial_board, self.solution = BacktrackingSolver.generate_puzzle(self.size, difficulty)

            # Verify the board was created correctly
            if not self.initial_board or len(self.initial_board) != self.size:
                raise ValueError(f"Invalid board generated for size {self.size}")

            self.board = copy.deepcopy(self.initial_board)
            self.score = 0
            self.moves = 0
            self.hints_used = 0

            # Save session to database
            self.session_id = self.db.save_game_session(
                self.size, self.initial_board, self.board, self.solution
            )

            print(f"✅ Puzzle generated successfully for {self.size}x{self.size}")
            return self.board

        except Exception as e:
            print(f"❌ Error generating puzzle: {e}")
            self._create_simple_puzzle()
            return self.board

    def _create_simple_puzzle(self):
        """Create a simple puzzle for testing"""
        print(f"🔄 Creating simple puzzle for {self.size}x{self.size}")
        self.board = [[0 for _ in range(self.size)] for _ in range(self.size)]

        # Create a simple pattern
        for i in range(self.size):
            # Put numbers on the diagonal
            self.board[i][i] = (i % self.size) + 1

            # Put some numbers on the first row
            if i < self.size and i > 0:
                self.board[0][i] = i + 1

        self.initial_board = copy.deepcopy(self.board)
        self.solution = copy.deepcopy(self.board)

        # Save session to database
        self.session_id = self.db.save_game_session(
            self.size, self.initial_board, self.board, self.solution
        )
        print(f"✅ Simple puzzle created")

    def is_valid_move(self, row, col, num):
        """Check if a move is valid using the solver"""
        if num == 0:
            return True

        # Check if it's the same as initial board (can't change initial)
        if self.initial_board and self.initial_board[row][col] != 0:
            return False

        # Temporarily set the cell to check validity
        current_value = self.board[row][col]
        self.board[row][col] = num

        # Use the solver's validation
        is_valid = BacktrackingSolver._is_valid(self.board, row, col, num)

        # Restore the cell
        self.board[row][col] = current_value

        return is_valid

    def check_complete(self):
        """Check if the puzzle is complete and correct"""
        return BacktrackingSolver.is_complete(self.board)

    def get_hint(self):
        """Get a hint using the backtracking algorithm"""
        if self.hints_used >= 3:
            return None

        hint = BacktrackingSolver.get_hint(self.board, self.solution)
        if hint:
            row, col, value = hint
            # Only provide hint if cell is empty
            if self.board[row][col] == 0:
                self.board[row][col] = value
                self.hints_used += 1
                self.score = max(0, self.score - 10)  # Penalty for using hint

                # Update database
                if self.session_id:
                    self.db.update_game_session(
                        self.session_id, self.board, self.score,
                        self.moves, self.hints_used
                    )

                return hint
        return None

    def reset_to_initial(self):
        """Reset the board to initial state"""
        self.board = copy.deepcopy(self.initial_board)
        self.moves = 0
        self.hints_used = 0
        self.score = 0

        # Update database
        if self.session_id:
            self.db.update_game_session(
                self.session_id, self.board, self.score,
                self.moves, self.hints_used
            )

    def save_progress(self):
        """Save current game progress"""
        if self.session_id:
            self.db.update_game_session(
                self.session_id, self.board, self.score,
                self.moves, self.hints_used
            )

    def complete_game(self):
        """Mark game as completed and save to high scores"""
        if self.session_id and self.check_complete():
            self.db.update_game_session(
                self.session_id, self.board, self.score,
                self.moves, self.hints_used, completed=True
            )

            # Save to high scores
            self.db.save_high_score(self.size, self.score, self.moves, self.hints_used)

            # Update player stats
            self.db.update_player_stats(self.score, self.moves, self.hints_used, completed=True)

            # Check for achievements
            new_achievements = self.db.check_achievements()
            return new_achievements

        return []

    def load_last_session(self):
        """Load the last active game session"""
        session = self.db.get_active_session()
        if session:
            self.size = session['grid_size']
            self.initial_board = session['initial_board']
            self.board = session['current_board']
            self.solution = session['solution_board']
            self.score = session['score']
            self.moves = session['moves']
            self.hints_used = session['hints_used']
            self.session_id = session['id']
            return True
        return False

    def get_player_stats(self):
        """Get player statistics"""
        return self.db.get_player_stats()

    def get_achievements(self):
        """Get player achievements"""
        return self.db.get_player_achievements()

    def get_high_scores(self, grid_size=None):
        """Get high scores"""
        return self.db.get_high_scores(grid_size)