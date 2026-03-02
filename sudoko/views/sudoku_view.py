import flet as ft
from typing import Callable


class SudokuView:
    def __init__(self, page: ft.Page, controller):
        self.page = page
        self.controller = controller
        self.grid_controls = []
        self.selected_number = None  # Track the currently selected number based on typing
        self.cell_containers = []  # Store all cell containers for highlighting
        self.main_content = None  # Store main content for navigation
        self.validation_status = {}  # Store validation status for each cell

        # Initialize all UI components in __init__
        self.grid_container = ft.Container(
            content=ft.Column([], spacing=2, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            alignment=ft.Alignment.CENTER,
            bgcolor=ft.Colors.GREY_200,
            padding=20,
            border_radius=15,
            margin=ft.margin.only(top=20, bottom=20)
        )

        # Initialize text controls with better styling
        self.score_text = ft.Text("Score: 0", size=20, color=ft.Colors.GREEN_700, weight=ft.FontWeight.BOLD)
        self.moves_text = ft.Text("Moves: 0", size=20, color=ft.Colors.ORANGE_700, weight=ft.FontWeight.BOLD)
        self.hints_text = ft.Text("Hints: 0", size=20, color=ft.Colors.PURPLE_700, weight=ft.FontWeight.BOLD)
        self.size_selector = None  # Changed from size_dropdown

        self.setup_page()

    def setup_page(self):
        """Setup the main page layout"""
        self.page.title = "Sudoku CONWI Version 2.0"
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.padding = 20
        self.page.window_width = 800
        self.page.window_height = 900
        self.page.window_resizable = True
        self.page.bgcolor = ft.Colors.GREY_100

    def build(self):
        """Build the main UI"""
        # Store main content for navigation
        self.main_content = self.create_game_view()
        self.page.add(self.main_content)

    def create_game_view(self):
        """Create the main game view"""
        # App Bar with gradient background
        app_bar = ft.Container(
            content=ft.Row([
                ft.Row([  # Use Row instead of Column for horizontal layout
                    ft.Container(
                        content=ft.Image(
                            src="myicon.png",
                            width=80,
                            height=80,
                            fit="cover",
                        ),
                        width=80,
                        height=80,
                        border_radius=40,  # Half of 80 for perfect circle
                        clip_behavior=ft.ClipBehavior.HARD_EDGE,
                        margin=ft.margin.only(right=10),
                    ),  # Your icon
                    ft.Column([
                        ft.Text("SUDOKU", size=40, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        ft.Text("CONWI Version", size=16, color=ft.Colors.WHITE70,
                                weight=ft.FontWeight.W_300),
                    ], spacing=0),
                ]),
                ft.Container(
                    content=ft.IconButton(
                        icon=ft.Icons.INFO_OUTLINE,
                        icon_color=ft.Colors.WHITE,
                        icon_size=30,
                        tooltip="Learn how to play",
                        on_click=lambda _: self.show_info_page()
                    ),
                    margin=ft.margin.only(right=10)
                )
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            gradient=ft.LinearGradient(
                begin=ft.Alignment(-1, -1),
                end=ft.Alignment(1, 1),
                colors=[ft.Colors.BLUE_700, ft.Colors.PURPLE_700]
            ),
            padding=ft.padding.all(20),
            border_radius=ft.border_radius.only(top_left=15, top_right=15),
            margin=ft.margin.only(bottom=20)
        )

        # Create radio button size selector (replaces dropdown)
        size_selector = ft.Container(
            content=ft.Row([
                ft.Text("Grid Size:", size=16, weight=ft.FontWeight.W_500),
                ft.Container(
                    content=ft.Text("5", size=14, weight=ft.FontWeight.BOLD),
                    width=40,
                    height=40,
                    bgcolor=ft.Colors.BLUE_100,
                    border=ft.border.all(2, ft.Colors.BLUE_400),
                    border_radius=20,
                    alignment=ft.Alignment.CENTER,
                    on_click=lambda _: self.select_size(5),
                    ink=True,
                ),
                ft.Container(
                    content=ft.Text("6", size=14, weight=ft.FontWeight.BOLD),
                    width=40,
                    height=40,
                    bgcolor=ft.Colors.WHITE,
                    border=ft.border.all(2, ft.Colors.BLUE_400),
                    border_radius=20,
                    alignment=ft.Alignment.CENTER,
                    on_click=lambda _: self.select_size(6),
                    ink=True,
                ),
                ft.Container(
                    content=ft.Text("7", size=14, weight=ft.FontWeight.BOLD),
                    width=40,
                    height=40,
                    bgcolor=ft.Colors.WHITE,
                    border=ft.border.all(2, ft.Colors.BLUE_400),
                    border_radius=20,
                    alignment=ft.Alignment.CENTER,
                    on_click=lambda _: self.select_size(7),
                    ink=True,
                ),
                ft.Container(
                    content=ft.Text("8", size=14, weight=ft.FontWeight.BOLD),
                    width=40,
                    height=40,
                    bgcolor=ft.Colors.WHITE,
                    border=ft.border.all(2, ft.Colors.BLUE_400),
                    border_radius=20,
                    alignment=ft.Alignment.CENTER,
                    on_click=lambda _: self.select_size(8),
                    ink=True,
                ),
                ft.Container(
                    content=ft.Text("9", size=14, weight=ft.FontWeight.BOLD),
                    width=40,
                    height=40,
                    bgcolor=ft.Colors.WHITE,
                    border=ft.border.all(2, ft.Colors.BLUE_400),
                    border_radius=20,
                    alignment=ft.Alignment.CENTER,
                    on_click=lambda _: self.select_size(9),
                    ink=True,
                ),
                ft.Container(
                    content=ft.Text("10", size=14, weight=ft.FontWeight.BOLD),
                    width=40,
                    height=40,
                    bgcolor=ft.Colors.WHITE,
                    border=ft.border.all(2, ft.Colors.BLUE_400),
                    border_radius=20,
                    alignment=ft.Alignment.CENTER,
                    on_click=lambda _: self.select_size(10),
                    ink=True,
                ),
            ], spacing=5),
            padding=5,
        )

        # Store the size selector
        self.size_selector = size_selector

        # Set default selected to 9
        self.select_size(9)

        # Control buttons with improved styling - using size_selector instead of dropdown
        controls_row = ft.Container(
            content=ft.Row([
                self.size_selector,  # Replaced the dropdown section with size_selector
                ft.ElevatedButton(
                    "New Game",
                    icon=ft.Icons.REFRESH,
                    style=ft.ButtonStyle(
                        color=ft.Colors.WHITE,
                        bgcolor=ft.Colors.BLUE_600,
                        padding=ft.padding.all(15),
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=lambda _: self.controller.new_game()
                ),
                ft.ElevatedButton(
                    "Check",
                    icon=ft.Icons.CHECK_CIRCLE_OUTLINE,
                    style=ft.ButtonStyle(
                        color=ft.Colors.WHITE,
                        bgcolor=ft.Colors.GREEN_600,
                        padding=ft.padding.all(15),
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=lambda _: self.controller.check_solution()
                ),
                ft.ElevatedButton(
                    "Hint",
                    icon=ft.Icons.EMOJI_EMOTIONS_OUTLINED,
                    style=ft.ButtonStyle(
                        color=ft.Colors.WHITE,
                        bgcolor=ft.Colors.AMBER_600,
                        padding=ft.padding.all(15),
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=lambda _: self.controller.get_hint()
                ),
                ft.ElevatedButton(
                    "Stats",
                    icon=ft.Icons.BAR_CHART,
                    style=ft.ButtonStyle(
                        color=ft.Colors.WHITE,
                        bgcolor=ft.Colors.BLUE_600,
                        padding=ft.padding.all(15),
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=lambda _: self.controller.show_stats()
                ),
                ft.ElevatedButton(
                    "Scores",
                    icon=ft.Icons.EMOJI_EVENTS,
                    style=ft.ButtonStyle(
                        color=ft.Colors.WHITE,
                        bgcolor=ft.Colors.PURPLE_600,
                        padding=ft.padding.all(15),
                        shape=ft.RoundedRectangleBorder(radius=10),
                    ),
                    on_click=lambda _: self.controller.show_high_scores()
                ),
                ft.IconButton(
                    icon=ft.Icons.DARK_MODE_OUTLINED,
                    icon_color=ft.Colors.YELLOW_700,
                    icon_size=30,
                    tooltip="Toggle theme",
                    on_click=lambda _: self.toggle_theme()
                ),
            ], wrap=True, spacing=10),
            padding=ft.padding.all(10),
            bgcolor=ft.Colors.WHITE,
            border_radius=10,
            margin=ft.margin.only(bottom=20)
        )

        # Stats row with glassmorphism effect
        stats_row = ft.Container(
            content=ft.Row([
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.STARS, color=ft.Colors.GREEN_700, size=30),
                        self.score_text,
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
                    bgcolor=ft.Colors.GREEN_50,
                    padding=15,
                    border_radius=15,
                    expand=True
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.TOUCH_APP, color=ft.Colors.ORANGE_700, size=30),
                        self.moves_text,
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
                    bgcolor=ft.Colors.ORANGE_50,
                    padding=15,
                    border_radius=15,
                    expand=True
                ),
                ft.Container(
                    content=ft.Column([
                        ft.Icon(ft.Icons.EMOJI_OBJECTS, color=ft.Colors.PURPLE_700, size=30),
                        self.hints_text,
                    ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
                    bgcolor=ft.Colors.PURPLE_50,
                    padding=15,
                    border_radius=15,
                    expand=True
                ),
            ], spacing=15),
            margin=ft.margin.only(bottom=20)
        )

        # Footer with gamification elements
        footer = ft.Container(
            content=ft.Column([
                ft.Divider(height=2, color=ft.Colors.BLUE_200),
                ft.Text("🏆 Achievements", size=24, weight=ft.FontWeight.BOLD,
                        color=ft.Colors.BLUE_900, text_align=ft.TextAlign.CENTER),
                ft.Row([
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.Icons.STAR, color=ft.Colors.AMBER_600, size=40),
                            ft.Text("Beginner", size=14, weight=ft.FontWeight.BOLD,
                                    color=ft.Colors.GREY_800),
                            ft.Text("Complete 1 puzzle", size=12, color=ft.Colors.GREY_600)
                        ], alignment=ft.MainAxisAlignment.CENTER,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
                        padding=15,
                        bgcolor=ft.Colors.AMBER_50,
                        border=ft.border.all(2, ft.Colors.AMBER_300),
                        border_radius=15,
                        expand=True
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.Icons.EMOJI_EVENTS, color=ft.Colors.BLUE_600, size=40),
                            ft.Text("Player", size=14, weight=ft.FontWeight.BOLD,
                                    color=ft.Colors.GREY_800),
                            ft.Text("Score 100 points", size=12, color=ft.Colors.GREY_600)
                        ], alignment=ft.MainAxisAlignment.CENTER,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
                        padding=15,
                        bgcolor=ft.Colors.BLUE_50,
                        border=ft.border.all(2, ft.Colors.BLUE_300),
                        border_radius=15,
                        expand=True
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.Icons.SPEED, color=ft.Colors.GREEN_600, size=40),
                            ft.Text("Speedy", size=14, weight=ft.FontWeight.BOLD,
                                    color=ft.Colors.GREY_800),
                            ft.Text("No hints used", size=12, color=ft.Colors.GREY_600)
                        ], alignment=ft.MainAxisAlignment.CENTER,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
                        padding=15,
                        bgcolor=ft.Colors.GREEN_50,
                        border=ft.border.all(2, ft.Colors.GREEN_300),
                        border_radius=15,
                        expand=True
                    ),
                ], spacing=15),
            ]),
            margin=ft.margin.only(top=30),
            padding=ft.padding.all(20),
            bgcolor=ft.Colors.WHITE,
            border_radius=15
        )

        # Return the complete game view
        return ft.Column([
            app_bar,
            controls_row,
            stats_row,
            self.grid_container,
            footer
        ], spacing=0)

    def select_size(self, size):
        """Handle size selection from radio buttons"""
        print(f"🎯 Size selected: {size}")

        # Update button colors - get all the size containers (skip the first Text element)
        size_buttons = self.size_selector.content.controls[1:]  # Skip the "Grid Size:" text

        for i, container in enumerate(size_buttons):
            button_size = i + 5  # 5,6,7,8,9,10
            if button_size == size:
                container.bgcolor = ft.Colors.BLUE_100
            else:
                container.bgcolor = ft.Colors.WHITE

        # Update the page
        self.page.update()

        # Apply the size change
        if self.controller:
            self.controller.change_size(size)

    def show_info_page(self):
        """Navigate to the info page"""
        # Clear the current page content
        self.page.controls.clear()

        # Add the info page
        self.page.add(self.create_info_view())
        self.page.update()

    def create_info_view(self):
        """Create the info page with game guide"""
        # Header with back button
        header = ft.Container(
            content=ft.Row([
                ft.Row([
                    ft.IconButton(
                        icon=ft.Icons.ARROW_BACK,
                        icon_color=ft.Colors.WHITE,
                        icon_size=30,
                        tooltip="Back to Game",
                        on_click=lambda _: self.back_to_game()
                    ),
                    ft.Column([
                        ft.Text("HOW TO PLAY", size=32, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        ft.Text("CONWI Sudoku Guide", size=16, color=ft.Colors.WHITE70),
                    ]),
                ]),
                ft.Container(width=50),  # Spacer for balance
                ft.Container(
                    content=ft.Image(
                        src="myicon.png",
                        width=90,
                        height=90,
                        fit="cover",
                    ),
                    width=90,
                    height=90,
                    border_radius=45,
                    clip_behavior=ft.ClipBehavior.HARD_EDGE,
                    margin=ft.margin.only(right=10),
                ),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
            gradient=ft.LinearGradient(
                begin=ft.Alignment(-1, -1),
                end=ft.Alignment(1, 1),
                colors=[ft.Colors.BLUE_700, ft.Colors.PURPLE_700]
            ),
            padding=ft.padding.all(20),
            border_radius=ft.border_radius.only(top_left=15, top_right=15),
            margin=ft.margin.only(bottom=20),
        )

        # Welcome section
        welcome_section = ft.Container(
            content=ft.Column([
                ft.Text("🎮 NEW TO CONWI SUDOKU?",
                        size=24,
                        weight=ft.FontWeight.BOLD,
                        color=ft.Colors.BLUE_800),
                ft.Text("Welcome! Here's everything you need to know:",
                        size=16,
                        color=ft.Colors.GREY_700),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            margin=ft.margin.only(bottom=20),
            padding=15,
            bgcolor=ft.Colors.WHITE,
            border_radius=15,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=5,
                color=ft.Colors.GREY_300,
                offset=ft.Offset(2, 2)
            )
        )

        # What is Sudoku section
        what_is_sudoku = ft.Container(
            content=ft.Column([
                ft.Text("📌 WHAT IS SUDOKU?",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=ft.Colors.BLUE_700),
                ft.Text(
                    "Sudoku is a logic-based number puzzle. The goal is to fill the grid so that each column, each row, and each box contains all numbers from 1 to the grid size exactly once.",
                    size=15,
                    color=ft.Colors.GREY_800,
                ),
            ]),
            margin=ft.margin.only(bottom=15),
            padding=15,
            bgcolor=ft.Colors.WHITE,
            border_radius=15,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=5,
                color=ft.Colors.GREY_300,
                offset=ft.Offset(2, 2)
            )
        )

        # Basic Rules section with cards
        rules_section = ft.Container(
            content=ft.Column([
                ft.Text("📋 BASIC RULES:",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=ft.Colors.GREEN_700),
                ft.Row([
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.Icons.HORIZONTAL_RULE, color=ft.Colors.GREEN_600, size=40),
                            ft.Text("ROW", weight=ft.FontWeight.BOLD, size=16),
                            ft.Text("Each row must have numbers 1-9 without repetition",
                                    size=12, text_align=ft.TextAlign.CENTER),
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
                        padding=15,
                        bgcolor=ft.Colors.GREEN_50,
                        border_radius=15,
                        expand=True,
                        height=150,
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.Icons.VERTICAL_ALIGN_BOTTOM, color=ft.Colors.BLUE_600, size=40),
                            ft.Text("COLUMN", weight=ft.FontWeight.BOLD, size=16),
                            ft.Text("Each column must have numbers 1-9 without repetition",
                                    size=12, text_align=ft.TextAlign.CENTER),
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
                        padding=15,
                        bgcolor=ft.Colors.BLUE_50,
                        border_radius=15,
                        expand=True,
                        height=150,
                    ),
                    ft.Container(
                        content=ft.Column([
                            ft.Icon(ft.Icons.CROP_SQUARE, color=ft.Colors.PURPLE_600, size=40),
                            ft.Text("BOX", weight=ft.FontWeight.BOLD, size=16),
                            ft.Text("Each 3x3 box must have numbers 1-9 without repetition",
                                    size=12, text_align=ft.TextAlign.CENTER),
                        ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=5),
                        padding=15,
                        bgcolor=ft.Colors.PURPLE_50,
                        border_radius=15,
                        expand=True,
                        height=150,
                    ),
                ], spacing=10),
            ]),
            margin=ft.margin.only(bottom=15),
            padding=15,
            bgcolor=ft.Colors.WHITE,
            border_radius=15,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=5,
                color=ft.Colors.GREY_300,
                offset=ft.Offset(2, 2)
            )
        )

        # How to Play section
        how_to_play = ft.Container(
            content=ft.Column([
                ft.Text("🎯 HOW TO PLAY IN CONWI SUDOKU:",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=ft.Colors.AMBER_700),
                ft.Column([
                    ft.Row([
                        ft.Container(
                            content=ft.Icon(ft.Icons.EDIT, color=ft.Colors.AMBER_600, size=24),
                            width=40,
                        ),
                        ft.Text("Click on any empty cell and type a number (1-9)", size=15, expand=True),
                    ]),
                    ft.Row([
                        ft.Container(
                            content=ft.Icon(ft.Icons.COLORIZE, color=ft.Colors.GREEN_600, size=24),
                            width=40,
                        ),
                        ft.Text("✓ Correct numbers turn GREEN with full cell highlight", size=15, expand=True),
                    ]),
                    ft.Row([
                        ft.Container(
                            content=ft.Icon(ft.Icons.COLORIZE, color=ft.Colors.RED_600, size=24),
                            width=40,
                        ),
                        ft.Text("✗ Wrong numbers turn RED with full cell highlight", size=15, expand=True),
                    ]),
                    ft.Row([
                        ft.Container(
                            content=ft.Icon(ft.Icons.TOUCH_APP, color=ft.Colors.BLUE_600, size=24),
                            width=40,
                        ),
                        ft.Text("Click on any cell with a number to highlight all same numbers", size=15, expand=True),
                    ]),
                    ft.Row([
                        ft.Container(
                            content=ft.Icon(ft.Icons.STARS, color=ft.Colors.PURPLE_600, size=24),
                            width=40,
                        ),
                        ft.Text("Earn 5 points for each correct number you place", size=15, expand=True),
                    ]),
                    ft.Row([
                        ft.Container(
                            content=ft.Icon(ft.Icons.EMOJI_OBJECTS, color=ft.Colors.ORANGE_600, size=24),
                            width=40,
                        ),
                        ft.Text("Use up to 3 hints (costs 10 points each)", size=15, expand=True),
                    ]),
                    ft.Row([
                        ft.Container(
                            content=ft.Icon(ft.Icons.CHECK_CIRCLE, color=ft.Colors.GREEN_600, size=24),
                            width=40,
                        ),
                        ft.Text("Click 'Check' to verify if puzzle is complete", size=15, expand=True),
                    ]),
                ], spacing=10),
            ]),
            margin=ft.margin.only(bottom=15),
            padding=20,
            bgcolor=ft.Colors.AMBER_50,
            border_radius=15,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=5,
                color=ft.Colors.GREY_300,
                offset=ft.Offset(2, 2)
            )
        )

        # Tips section
        tips_section = ft.Container(
            content=ft.Column([
                ft.Text("💡 PRO TIPS:",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                        color=ft.Colors.BLUE_700),
                ft.Container(
                    content=ft.Column([
                        ft.Text("• Start with numbers that appear most frequently", size=14),
                        ft.Text("• Use the green/red highlighting to spot correct/wrong numbers", size=14),
                        ft.Text("• Look for rows/columns with only one empty cell", size=14),
                        ft.Text("• Take your time - Sudoku is about logic, not speed!", size=14),
                        ft.Text("• Practice with smaller grids (5x5) before trying 9x9", size=14),
                    ]),
                    margin=ft.margin.only(left=10),
                ),
            ]),
            margin=ft.margin.only(bottom=15),
            padding=20,
            bgcolor=ft.Colors.BLUE_50,
            border_radius=15,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=5,
                color=ft.Colors.GREY_300,
                offset=ft.Offset(2, 2)
            )
        )

        # Grid sizes note
        grid_sizes = ft.Container(
            content=ft.Column([
                ft.Text("📏 AVAILABLE GRID SIZES",
                        size=18,
                        weight=ft.FontWeight.BOLD,
                        color=ft.Colors.PURPLE_700),
                ft.Text(
                    "You can play different grid sizes: 5x5, 6x6, 7x7, 8x8, 9x9, and 10x10!",
                    size=15,
                    color=ft.Colors.PURPLE_900,
                    weight=ft.FontWeight.W_500,
                    text_align=ft.TextAlign.CENTER,
                ),
            ], horizontal_alignment=ft.CrossAxisAlignment.CENTER),
            padding=20,
            bgcolor=ft.Colors.PURPLE_50,
            border_radius=15,
            margin=ft.margin.only(bottom=15),
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=5,
                color=ft.Colors.GREY_300,
                offset=ft.Offset(2, 2)
            )
        )

        # Back to game button
        back_button = ft.Container(
            content=ft.ElevatedButton(
                "🔙 BACK TO GAME",
                icon=ft.Icons.PLAY_ARROW,
                style=ft.ButtonStyle(
                    color=ft.Colors.WHITE,
                    bgcolor=ft.Colors.GREEN_600,
                    padding=ft.padding.all(20),
                    shape=ft.RoundedRectangleBorder(radius=15),
                    text_style=ft.TextStyle(size=18, weight=ft.FontWeight.BOLD),
                ),
                on_click=lambda _: self.back_to_game()
            ),
            alignment=ft.Alignment.CENTER,
            margin=ft.margin.only(top=10, bottom=20)
        )

        # Create scrollable content
        content = ft.Container(
            content=ft.Column([
                welcome_section,
                what_is_sudoku,
                rules_section,
                how_to_play,
                tips_section,
                grid_sizes,
                back_button,
            ], spacing=10, scroll=ft.ScrollMode.AUTO),
            padding=20,
            expand=True,
        )

        # Return the complete info view
        return ft.Column([
            header,
            content,
        ], spacing=0, expand=True)

    def back_to_game(self):
        """Navigate back to the game"""
        # Clear the current page content
        self.page.controls.clear()

        # Recreate and add the game view
        self.main_content = self.create_game_view()
        self.page.add(self.main_content)

        # Update the grid with current board state
        if hasattr(self.controller, 'model') and self.controller.model:
            self.update_grid(self.controller.model.board, self.controller.model.initial_board)
            self.update_stats(self.controller.model.score, self.controller.model.moves,
                              self.controller.model.hints_used)

        self.page.update()

    def update_highlights(self):
        """Update cell highlights - green for correct, red for wrong, full cell coloring"""
        if not hasattr(self, 'cell_containers') or not self.cell_containers:
            return

        for row in self.cell_containers:
            for cell_data in row:
                container = cell_data['container']
                text_field = cell_data['text_field']
                value = text_field.value
                is_initial = cell_data['is_initial']

                # Get validation status from controller if available
                is_valid = True
                if hasattr(self.controller, 'model') and self.controller.model:
                    if value and value != "":
                        try:
                            num = int(value)
                            # Check if this move is valid
                            is_valid = self.controller.model.is_valid_move(
                                cell_data['row'], cell_data['col'], num
                            )
                        except:
                            is_valid = False

                # Determine base color based on cell type
                if is_initial:
                    base_color = ft.Colors.BLUE_50
                else:
                    base_color = ft.Colors.WHITE

                # Apply highlighting based on selection and validation
                if self.selected_number and value and value != "" and int(value) == self.selected_number:
                    # Selected number highlighting - use lighter colors
                    if is_valid:
                        container.bgcolor = ft.Colors.GREEN_100
                        text_field.color = ft.Colors.GREEN_900
                    else:
                        container.bgcolor = ft.Colors.RED_100
                        text_field.color = ft.Colors.RED_900
                elif value and value != "" and not is_initial:
                    # Regular number validation highlighting
                    if is_valid:
                        container.bgcolor = ft.Colors.GREEN_200
                        text_field.color = ft.Colors.GREEN_900
                    else:
                        container.bgcolor = ft.Colors.RED_200
                        text_field.color = ft.Colors.RED_900
                else:
                    # No highlighting
                    container.bgcolor = base_color
                    # Reset text color based on cell type
                    if is_initial:
                        text_field.color = ft.Colors.BLUE_900
                    else:
                        text_field.color = ft.Colors.BLACK

        self.page.update()

    def toggle_theme(self):
        """Toggle between light and dark theme"""
        if self.page.theme_mode == ft.ThemeMode.LIGHT:
            self.page.theme_mode = ft.ThemeMode.DARK
            self.page.bgcolor = ft.Colors.GREY_900
        else:
            self.page.theme_mode = ft.ThemeMode.LIGHT
            self.page.bgcolor = ft.Colors.GREY_100
        self.page.update()

    def update_grid(self, board, initial_board=None):
        """Update the game grid display with improved cell styling for all grid sizes"""
        grid_rows = []
        self.cell_containers = []  # Reset cell containers
        size = len(board)

        print(f"Updating grid with size: {size}x{size}")  # Debug print

        # Determine box size based on grid size for proper border highlighting
        if size == 4:
            box_size = 2
            box_rows = 2
            box_cols = 2
        elif size == 5:
            box_size = 5
            box_rows = 1
            box_cols = 5
        elif size == 6:
            box_size = 3
            box_rows = 2
            box_cols = 3
        elif size == 7:
            box_size = 7
            box_rows = 1
            box_cols = 7
        elif size == 8:
            box_size = 4
            box_rows = 2
            box_cols = 4
        elif size == 9:
            box_size = 3
            box_rows = 3
            box_cols = 3
        elif size == 10:
            box_size = 5
            box_rows = 2
            box_cols = 5
        else:
            box_size = size
            box_rows = int(size ** 0.5) if size ** 0.5 == int(size ** 0.5) else 1
            box_cols = size // box_rows if box_rows > 0 else size

        # Adjust cell size based on grid size for better fit
        if size <= 6:
            cell_size = 65
            text_size = 24
        elif size <= 8:
            cell_size = 55
            text_size = 22
        else:
            cell_size = 50
            text_size = 20

        for i in range(size):
            row_containers = []
            row_controls = []

            for j in range(size):
                # Determine cell color
                is_initial = initial_board and initial_board[i][j] != 0
                if is_initial:
                    cell_color = ft.Colors.BLUE_50
                    text_color = ft.Colors.BLUE_900
                else:
                    cell_color = ft.Colors.WHITE
                    text_color = ft.Colors.BLACK

                # Create border with box separation for appropriate grid sizes
                border = ft.border.all(1, ft.Colors.GREY_300)

                # Apply thicker borders for box boundaries based on grid size
                if size in [4, 6, 8, 9, 10]:  # Grids with proper box divisions
                    # Check for box boundaries
                    is_box_bottom = (i + 1) % box_rows == 0 and i != size - 1 and box_rows > 1
                    is_box_right = (j + 1) % box_cols == 0 and j != size - 1 and box_cols > 1

                    if is_box_bottom and is_box_right:
                        border = ft.border.only(
                            bottom=ft.border.BorderSide(3, ft.Colors.BLUE_500),
                            right=ft.border.BorderSide(3, ft.Colors.BLUE_500),
                            top=ft.border.BorderSide(1, ft.Colors.GREY_300),
                            left=ft.border.BorderSide(1, ft.Colors.GREY_300)
                        )
                    elif is_box_bottom:
                        border = ft.border.only(
                            bottom=ft.border.BorderSide(3, ft.Colors.BLUE_500),
                            top=ft.border.BorderSide(1, ft.Colors.GREY_300),
                            left=ft.border.BorderSide(1, ft.Colors.GREY_300),
                            right=ft.border.BorderSide(1, ft.Colors.GREY_300)
                        )
                    elif is_box_right:
                        border = ft.border.only(
                            right=ft.border.BorderSide(3, ft.Colors.BLUE_500),
                            top=ft.border.BorderSide(1, ft.Colors.GREY_300),
                            left=ft.border.BorderSide(1, ft.Colors.GREY_300),
                            bottom=ft.border.BorderSide(1, ft.Colors.GREY_300)
                        )

                # Create text field for each cell with dynamic sizing
                text_field = ft.TextField(
                    value=str(board[i][j]) if board[i][j] != 0 else "",
                    text_align=ft.TextAlign.CENTER,
                    color=text_color,
                    bgcolor=cell_color,
                    width=cell_size,
                    height=cell_size,
                    read_only=is_initial,
                    keyboard_type=ft.KeyboardType.NUMBER,
                    max_length=2,
                    border=ft.InputBorder.NONE,
                    text_size=text_size,
                    dense=True,
                )

                # Set event handlers separately
                text_field.on_change = lambda e, r=i, c=j: self.on_cell_change(r, c, e.control.value)
                text_field.on_focus = lambda e, r=i, c=j: self.on_cell_focus(r, c)

                cell_container = ft.Container(
                    content=text_field,
                    bgcolor=cell_color,
                    border=border,
                    border_radius=8 if size <= 6 else 4 if size <= 8 else 2,
                )

                # Store cell data for highlighting
                row_containers.append({
                    'container': cell_container,
                    'text_field': text_field,
                    'is_initial': is_initial,
                    'row': i,
                    'col': j
                })

                row_controls.append(cell_container)

            self.cell_containers.append(row_containers)

            # Add row with subtle spacing
            grid_rows.append(
                ft.Container(
                    content=ft.Row(row_controls, spacing=1, alignment=ft.MainAxisAlignment.CENTER),
                    margin=ft.margin.only(bottom=1)
                )
            )

        self.grid_container.content = ft.Column(grid_rows, spacing=0)

        # Apply any existing highlights
        self.update_highlights()

        self.page.update()
        print(f"Grid updated successfully for {size}x{size}")

    def on_cell_change(self, row, col, value):
        """Handle cell value change"""
        self.controller.handle_cell_change(row, col, value)

        # Update selected number based on the new value
        if value and value != "":
            try:
                self.selected_number = int(value)
            except ValueError:
                self.selected_number = None
        else:
            self.selected_number = None

        # Update highlights after value change
        self.update_highlights()

    def on_cell_focus(self, row, col):
        """Handle cell focus - highlight the number in the cell"""
        cell_data = self.cell_containers[row][col]
        value = cell_data['text_field'].value

        if value and value != "":
            try:
                self.selected_number = int(value)
            except ValueError:
                self.selected_number = None
        else:
            self.selected_number = None

        self.update_highlights()

    def update_stats(self, score, moves, hints):
        """Update the game statistics"""
        self.score_text.value = f"Score: {score}"
        self.moves_text.value = f"Moves: {moves}"
        self.hints_text.value = f"Hints: {hints}"

        # Update stat colors based on values
        if score >= 100:
            self.score_text.color = ft.Colors.GREEN_900
        elif score >= 50:
            self.score_text.color = ft.Colors.GREEN_700
        else:
            self.score_text.color = ft.Colors.GREEN_500

        self.page.update()

    def show_message(self, message, is_error=False):
        """Show a message to the user with improved styling"""
        color = ft.Colors.RED_600 if is_error else ft.Colors.GREEN_600

        snack_bar = ft.SnackBar(
            content=ft.Text(message, color=ft.Colors.WHITE, size=16, weight=ft.FontWeight.W_500),
            bgcolor=color,
            show_close_icon=True,
            duration=3000,
        )
        self.page.overlay.append(snack_bar)
        snack_bar.open = True
        self.page.update()