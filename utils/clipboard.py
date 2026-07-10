"""
clipboard.py
------------
Tiny helper for copying text to the system clipboard.

We deliberately use Tkinter's own clipboard methods (`clipboard_clear`
and `clipboard_append`) instead of a third-party library like
`pyperclip`. This keeps the project 100% dependency-free - anyone with
a standard Python install can run it immediately.
"""

import tkinter as tk


def copy_to_clipboard(root: tk.Tk, text: str) -> bool:
    """Copies `text` to the system clipboard.

    Args:
        root: The Tkinter root window (clipboard access requires an
              active Tk instance).
        text: The string to copy.

    Returns:
        True if the copy succeeded, False otherwise.
    """
    if not text:
        return False

    try:
        root.clipboard_clear()
        root.clipboard_append(text)
        # `update()` forces Tkinter to flush the clipboard change
        # immediately, so the text is available to other apps right away.
        root.update()
        return True
    except tk.TclError:
        # Can happen in rare cases where the display/clipboard is
        # unavailable (e.g. some headless/remote environments).
        return False
