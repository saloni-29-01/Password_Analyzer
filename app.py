"""
app.py
------
Entry point for the Password Analyzer application.

This script is intentionally kept minimal. Its only job is to:
    1. Create the root Tkinter window.
    2. Instantiate the MainWindow (all GUI logic lives there).
    3. Start the Tkinter event loop.
    4. Catch and report any startup errors gracefully.

Run this file to launch the application:
    python app.py
"""

import sys
import tkinter as tk
from tkinter import messagebox

from gui.main_window import MainWindow


def main() -> None:
    """Bootstraps and launches the Password Analyzer application.

    Creates the Tk root window, wraps it in our MainWindow class,
    and starts the main event loop. Any unexpected startup error
    is caught and shown to the user instead of crashing silently.
    """
    try:
        root = tk.Tk()
        MainWindow(root)
        root.mainloop()
    except Exception as error:  # noqa: BLE001 - top-level safety net
        # This is the last line of defense. If something goes wrong
        # before the GUI even shows up, at least tell the user why.
        print(f"[FATAL ERROR] Password Analyzer failed to start: {error}")
        try:
            messagebox.showerror(
                "Password Analyzer - Fatal Error",
                f"The application could not start.\n\nDetails:\n{error}",
            )
        except Exception:
            # If even the messagebox fails, there is nothing more we can do.
            pass
        sys.exit(1)


if __name__ == "__main__":
    main()
