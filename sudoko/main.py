import flet as ft
from controllers.sudoku_controller import SudokuController
from views.sudoku_view import SudokuView
import os
import sys


def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller"""
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


def main(page: ft.Page):
    # Set page configuration
    page.title = "Sudoku CONWI Version 2.0"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 20
    page.scroll = ft.ScrollMode.AUTO
    page.window_width = 700
    page.window_height = 800
    page.window_resizable = True

    # Set custom icon - simplified approach
    try:
        # First try assets folder
        icon_png = os.path.join("assets", "myicon.png")
        icon_ico = os.path.join("assets", "myicon.ico")

        if os.path.exists(icon_ico):
            page.window.icon = icon_ico
            print("✅ Icon loaded: myicon.ico")
        elif os.path.exists(icon_png):
            page.window.icon = icon_png
            print("✅ Icon loaded: myicon.png")
        else:
            print("⚠️ Icon files not found in assets folder")

    except Exception as e:
        print(f"Note: Icon couldn't be set - {e} (this is optional)")

    # Create view first (with temporary controller)
    view = SudokuView(page, None)

    # Create controller with view
    controller = SudokuController(view)

    # Set controller in view
    view.controller = controller

    # Build the UI
    view.build()


# Use run() instead of app() to avoid deprecation warning
if __name__ == "__main__":
    try:
        # Use run() which is the current method for Flet 0.80.0+
        ft.run(main, assets_dir="assets")
    except Exception as e:
        print(f"App running with error: {e}")