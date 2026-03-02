import random
import copy
import math


class BacktrackingSolver:
    """Separate backtracking algorithm for Sudoku"""

    @staticmethod
    def solve(board):
        """
        Solve a Sudoku puzzle using backtracking
        Returns True if solved, False if unsolvable
        """
        board_copy = copy.deepcopy(board)
        return BacktrackingSolver._solve_recursive(board_copy)

    @staticmethod
    def _solve_recursive(board):
        """Recursive backtracking implementation"""
        empty = BacktrackingSolver._find_empty(board)
        if not empty:
            return True

        row, col = empty
        size = len(board)
        numbers = list(range(1, size + 1))
        random.shuffle(numbers)  # For generating different solutions

        for num in numbers:
            if BacktrackingSolver._is_valid(board, row, col, num):
                board[row][col] = num

                if BacktrackingSolver._solve_recursive(board):
                    return True

                board[row][col] = 0

        return False

    @staticmethod
    def generate_puzzle(size, difficulty=0.5):
        """
        Generate a new puzzle using backtracking
        Returns a tuple (initial_board, solution)
        """
        print(f"🔨 Generating {size}x{size} puzzle...")

        # Create empty board
        board = [[0 for _ in range(size)] for _ in range(size)]

        # Generate solved board
        solved = BacktrackingSolver._generate_solved_board(board)

        if not solved:
            print("❌ Failed to generate solved board")
            # Create a simple fallback puzzle
            return BacktrackingSolver._create_fallback_puzzle(size)

        # Remove cells based on difficulty
        cells_to_remove = int((size * size) * difficulty)
        puzzle = copy.deepcopy(solved)

        for _ in range(cells_to_remove):
            row, col = random.randint(0, size - 1), random.randint(0, size - 1)
            while puzzle[row][col] == 0:
                row, col = random.randint(0, size - 1), random.randint(0, size - 1)
            puzzle[row][col] = 0

        print(f"✅ Generated {size}x{size} puzzle with {cells_to_remove} empty cells")
        return puzzle, solved

    @staticmethod
    def _create_fallback_puzzle(size):
        """Create a simple fallback puzzle when generation fails"""
        board = [[0 for _ in range(size)] for _ in range(size)]

        # Fill diagonal with numbers 1-size
        for i in range(size):
            board[i][i] = (i % size) + 1

        return board, copy.deepcopy(board)

    @staticmethod
    def _generate_solved_board(board):
        """Generate a fully solved board"""
        size = len(board)
        print(f"  Generating solved board for size: {size}")

        # For small grids, just fill with a pattern
        if size <= 4:
            for i in range(size):
                for j in range(size):
                    board[i][j] = ((i + j) % size) + 1
            return board

        # Fill diagonal boxes first (they are independent)
        box_size = BacktrackingSolver._get_box_size(size)
        print(f"  Box size: {box_size}")

        # Fill main diagonal boxes
        for i in range(0, size, box_size):
            BacktrackingSolver._fill_box(board, i, i)

        # Solve the rest
        success = BacktrackingSolver._solve_recursive(board)
        print(f"  Solved: {success}")

        return board

    @staticmethod
    def _fill_box(board, start_row, start_col):
        """Fill a box with random numbers"""
        size = len(board)
        box_size = BacktrackingSolver._get_box_size(size)
        nums = list(range(1, size + 1))
        random.shuffle(nums)

        idx = 0
        for i in range(box_size):
            for j in range(box_size):
                if start_row + i < size and start_col + j < size:
                    if idx < len(nums):
                        board[start_row + i][start_col + j] = nums[idx]
                        idx += 1

    @staticmethod
    def _get_box_size(size):
        """Get appropriate box size for grid"""
        if size == 4:
            return 2
        elif size == 5:
            return 5  # No boxes
        elif size == 6:
            return 2  # 2x3 boxes (using 2 for row grouping)
        elif size == 7:
            return 7  # No boxes
        elif size == 8:
            return 2  # 2x4 boxes
        elif size == 9:
            return 3
        elif size == 10:
            return 2  # 2x5 boxes
        else:
            return int(math.sqrt(size)) if math.sqrt(size).is_integer() else 3

    @staticmethod
    def get_hint(board, solution):
        """Get a hint by finding an empty cell and providing the solution value"""
        empty_cells = []
        size = len(board)

        for i in range(size):
            for j in range(size):
                if board[i][j] == 0:
                    empty_cells.append((i, j))

        if empty_cells:
            row, col = random.choice(empty_cells)
            return (row, col, solution[row][col])
        return None

    @staticmethod
    def _find_empty(board):
        """Find an empty cell (with 0)"""
        size = len(board)
        for i in range(size):
            for j in range(size):
                if board[i][j] == 0:
                    return (i, j)
        return None

    @staticmethod
    def _is_valid(board, row, col, num):
        """Check if a move is valid"""
        size = len(board)

        # Check row
        for j in range(size):
            if board[row][j] == num and j != col:
                return False

        # Check column
        for i in range(size):
            if board[i][col] == num and i != row:
                return False

        # Check box based on grid size
        if size == 4:
            box_row, box_col = row // 2, col // 2
            for i in range(box_row * 2, box_row * 2 + 2):
                for j in range(box_col * 2, box_col * 2 + 2):
                    if i < size and j < size and board[i][j] == num and (i != row or j != col):
                        return False
        elif size == 5 or size == 7:
            # No boxes for prime numbers
            pass
        elif size == 6:
            box_row, box_col = row // 2, col // 3
            for i in range(box_row * 2, box_row * 2 + 2):
                for j in range(box_col * 3, box_col * 3 + 3):
                    if i < size and j < size and board[i][j] == num and (i != row or j != col):
                        return False
        elif size == 8:
            box_row, box_col = row // 2, col // 4
            for i in range(box_row * 2, box_row * 2 + 2):
                for j in range(box_col * 4, box_col * 4 + 4):
                    if i < size and j < size and board[i][j] == num and (i != row or j != col):
                        return False
        elif size == 9:
            box_row, box_col = row // 3, col // 3
            for i in range(box_row * 3, box_row * 3 + 3):
                for j in range(box_col * 3, box_col * 3 + 3):
                    if board[i][j] == num and (i != row or j != col):
                        return False
        elif size == 10:
            box_row, box_col = row // 2, col // 5
            for i in range(box_row * 2, box_row * 2 + 2):
                for j in range(box_col * 5, box_col * 5 + 5):
                    if i < size and j < size and board[i][j] == num and (i != row or j != col):
                        return False

        return True

    @staticmethod
    def is_complete(board):
        """Check if the board is completely and correctly filled"""
        size = len(board)

        # Check for empty cells
        for i in range(size):
            for j in range(size):
                if board[i][j] == 0:
                    return False

        # Check if all rows and columns are valid
        for i in range(size):
            for j in range(size):
                num = board[i][j]

                # Check row
                for k in range(size):
                    if k != j and board[i][k] == num:
                        return False

                # Check column
                for k in range(size):
                    if k != i and board[k][j] == num:
                        return False

        return True