from models.sudoku_model import SudokuModel


class SudokuController:
    def __init__(self, view):
        self.view = view
        self.model = SudokuModel()
        self.current_size = 9
        self.new_game()

    def new_game(self):
        """Start a new game"""
        try:
            self.model = SudokuModel(self.current_size)
            self.model.generate_puzzle()
            self.view.update_grid(self.model.board, self.model.initial_board)
            self.view.update_stats(self.model.score, self.model.moves, self.model.hints_used)

            # Show player stats
            stats = self.model.get_player_stats()
            if stats:
                self.view.show_message(f"Welcome back, {stats['username']}! Total score: {stats['total_score']}")
            else:
                self.view.show_message("New game started! Good luck!")
        except Exception as e:
            self.view.show_message(f"Error starting game: {str(e)}", is_error=True)

    def change_size(self, new_size):
        """Change the grid size"""
        try:
            print("=" * 60)
            print(f"🔄🔴 CONTROLLER.change_size CALLED with: {new_size}")
            print(f"   Current size before change: {self.current_size}")

            if 4 <= new_size <= 10:
                print(f"   ✅ Valid size, changing from {self.current_size} to {new_size}")
                self.current_size = new_size
                print(f"   ✅ Current size after change: {self.current_size}")

                # Create new model with new size
                print(f"   🎲 Creating new model with size {self.current_size}")
                self.model = SudokuModel(self.current_size)

                # Generate puzzle
                print(f"   🧩 Generating puzzle...")
                self.model.generate_puzzle()

                # Update view
                print(f"   👁️ Updating view...")
                self.view.update_grid(self.model.board, self.model.initial_board)
                self.view.update_stats(self.model.score, self.model.moves, self.model.hints_used)

                print(f"   ✅ Size change completed successfully!")
            else:
                print(f"   ❌ Invalid size: {new_size}")
                self.view.show_message("Size must be between 4 and 10", is_error=True)
            print("=" * 60)
        except Exception as e:
            print(f"❌ Error in change_size: {e}")
            import traceback
            traceback.print_exc()
            self.view.show_message(f"Error changing size: {str(e)}", is_error=True)

    def handle_cell_change(self, row, col, value):
        """Handle cell value changes"""
        try:
            if value == "":
                new_value = 0
            else:
                new_value = int(value)
                if new_value < 1 or new_value > self.current_size:
                    raise ValueError(f"Value must be between 1 and {self.current_size}")

            # Check if cell was initial (uneditable)
            if self.model.initial_board and self.model.initial_board[row][col] != 0:
                if new_value != self.model.initial_board[row][col]:
                    self.view.show_message("This cell is pre-filled and cannot be changed!", is_error=True)
                    self.view.update_grid(self.model.board, self.model.initial_board)
                return

            # Update model
            old_value = self.model.board[row][col]

            # Check if it's a valid move before updating
            if new_value != 0 and not self.model.is_valid_move(row, col, new_value):
                self.view.show_message("Invalid move! This number conflicts with existing numbers.", is_error=True)
                self.view.update_grid(self.model.board, self.model.initial_board)
                return

            # Update the board
            self.model.board[row][col] = new_value

            # Update stats
            if old_value != new_value:
                self.model.moves += 1
                if new_value != 0:
                    if old_value == 0:  # New number placed
                        self.model.score += 5
                        self.view.show_message("✓ Good move! +5 points")
                elif old_value != 0:  # Cell cleared
                    self.model.score = max(0, self.model.score - 1)
                    self.view.show_message("Cell cleared", is_error=False)

                # Auto-save progress
                self.model.save_progress()

            self.view.update_grid(self.model.board, self.model.initial_board)
            self.view.update_stats(self.model.score, self.model.moves, self.model.hints_used)

            # Auto-check if board is complete
            if self.model.check_complete():
                self.check_solution()

        except ValueError as e:
            self.view.show_message(str(e), is_error=True)
            self.view.update_grid(self.model.board, self.model.initial_board)

    def check_solution(self):
        """Check if the current solution is correct"""
        if self.model.check_complete():
            # Calculate bonus based on performance
            moves_bonus = max(50 - self.model.moves, 10)
            hint_penalty = self.model.hints_used * 10
            bonus = max(moves_bonus - hint_penalty, 20)

            self.model.score += bonus

            # Complete game and check achievements
            new_achievements = self.model.complete_game()

            # Show completion message
            message = f"🎉 Congratulations! Puzzle solved!\nBonus: +{bonus} points (Moves: {self.model.moves}, Hints: {self.model.hints_used})"

            # Show new achievements if any
            if new_achievements:
                message += "\n\n🏆 New Achievements Unlocked!"
                for ach in new_achievements:
                    message += f"\n{ach['icon']} {ach['name']}: {ach['description']}"

            self.view.show_message(message)
            self.view.update_stats(self.model.score, self.model.moves, self.model.hints_used)
        else:
            self.view.show_message("❌ Not yet complete or contains errors!", is_error=True)

    def get_hint(self):
        """Get a hint for the current puzzle"""
        if self.model.hints_used >= 3:
            self.view.show_message("You've used maximum hints (3) for this puzzle!", is_error=True)
            return

        hint = self.model.get_hint()
        if hint:
            row, col, value = hint
            self.view.update_grid(self.model.board, self.model.initial_board)
            self.view.update_stats(self.model.score, self.model.moves, self.model.hints_used)
            self.view.show_message(f"💡 Hint: Try {value} at position ({row + 1}, {col + 1})")
        else:
            self.view.show_message("No empty cells available for hint!", is_error=True)

    def show_stats(self):
        """Show player statistics"""
        stats = self.model.get_player_stats()
        if stats:
            message = f"""
📊 Player Statistics
━━━━━━━━━━━━━━━━━━
👤 Player: {stats['username']}
📅 Member since: {stats['created_at'][:10]}

🎮 Games Played: {stats['games_played']}
✅ Games Completed: {stats['games_completed']}
💰 Total Score: {stats['total_score']}
🔄 Total Moves: {stats['total_moves']}
💡 Total Hints: {stats['hints_used']}

🏆 Best Score: {stats['best_score']}
⭐ Achievements: {stats['achievements_count']}
            """
            if stats['favorite_size']:
                message += f"\n📏 Favorite Grid: {stats['favorite_size']}x{stats['favorite_size']}"

            self.view.show_message(message)

    def show_achievements(self):
        """Show player achievements"""
        achievements = self.model.get_achievements()
        if achievements:
            message = "🏆 Your Achievements\n━━━━━━━━━━━━━━━━━━"
            for ach in achievements:
                message += f"\n{ach['icon']} {ach['name']}: {ach['description']}"
                message += f"\n   Unlocked: {ach['unlocked_at'][:16]}"
        else:
            message = "No achievements yet. Keep playing to unlock some!"

        self.view.show_message(message)

    def show_high_scores(self, grid_size=None):
        """Show high scores"""
        scores = self.model.get_high_scores(grid_size)
        if scores:
            size_text = f" {grid_size}x{grid_size}" if grid_size else ""
            message = f"🏆 High Scores{size_text}\n━━━━━━━━━━━━━━━━━━"
            for i, score in enumerate(scores[:10], 1):
                message += f"\n{i}. {score['username']}: {score['score']} points"
                message += f"\n   {score['moves']} moves, {score['hints_used']} hints"
        else:
            message = "No high scores yet. Be the first!"

        self.view.show_message(message)

    def load_last_session(self):
        """Load the last game session"""
        if self.model.load_last_session():
            self.current_size = self.model.size
            self.view.update_grid(self.model.board, self.model.initial_board)
            self.view.update_stats(self.model.score, self.model.moves, self.model.hints_used)
            self.view.show_message("Loaded your last game session!")
        else:
            self.view.show_message("No saved session found. Starting new game!")
            self.new_game()