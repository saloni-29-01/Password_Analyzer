"""
theme.py
--------
Defines the dark color palette used throughout the GUI, and a single
function `apply_dark_theme()` that configures ttk.Style with those
colors. Keeping all colors/styling in one file makes it easy to
re-theme the whole app by editing values in one place.
"""

import tkinter as tk
from tkinter import ttk


class Colors:
    """Central color palette for the dark theme.

    Grouped as a class (rather than loose module variables) purely for
    a tidy `Colors.BACKGROUND` style of access elsewhere in the code.
    """
    BACKGROUND = "#1e1e2e"       # Main window background
    SURFACE = "#2a2a3d"          # Frames / cards
    SURFACE_LIGHT = "#33334a"    # Input fields
    BORDER = "#44445c"

    TEXT_PRIMARY = "#e8e8f0"
    TEXT_SECONDARY = "#a0a0b8"
    TEXT_MUTED = "#71718f"

    ACCENT = "#7c5cff"           # Primary accent (buttons, highlights)
    ACCENT_HOVER = "#6a4de0"

    # Strength meter colors (Very Weak -> Very Strong)
    VERY_WEAK = "#e63946"
    WEAK = "#f3722c"
    MEDIUM = "#f9c74f"
    STRONG = "#90be6d"
    VERY_STRONG = "#43aa8b"

    SUCCESS = "#43aa8b"
    DANGER = "#e63946"
    WARNING = "#f9c74f"


def strength_color(strength: str) -> str:
    """Returns the hex color associated with a strength label."""
    mapping = {
        "Very Weak": Colors.VERY_WEAK,
        "Weak": Colors.WEAK,
        "Medium": Colors.MEDIUM,
        "Strong": Colors.STRONG,
        "Very Strong": Colors.VERY_STRONG,
    }
    return mapping.get(strength, Colors.TEXT_MUTED)


def apply_dark_theme(root: tk.Tk) -> ttk.Style:
    """Configures ttk.Style with a cohesive dark theme.

    Args:
        root: The Tk root window.

    Returns:
        The configured ttk.Style instance (useful if the caller wants
        to tweak styles further).
    """
    root.configure(bg=Colors.BACKGROUND)

    style = ttk.Style(root)
    # "clam" is the most "themeable" built-in ttk theme - it respects
    # custom colors far better than the platform-native default themes.
    style.theme_use("clam")

    # --- Generic frame / label styles ---
    style.configure("TFrame", background=Colors.BACKGROUND)
    style.configure("Surface.TFrame", background=Colors.SURFACE)

    style.configure(
        "TLabel",
        background=Colors.BACKGROUND,
        foreground=Colors.TEXT_PRIMARY,
        font=("Segoe UI", 10),
    )
    style.configure(
        "Surface.TLabel",
        background=Colors.SURFACE,
        foreground=Colors.TEXT_PRIMARY,
        font=("Segoe UI", 10),
    )
    style.configure(
        "Title.TLabel",
        background=Colors.BACKGROUND,
        foreground=Colors.TEXT_PRIMARY,
        font=("Segoe UI", 20, "bold"),
    )
    style.configure(
        "Subtitle.TLabel",
        background=Colors.BACKGROUND,
        foreground=Colors.TEXT_SECONDARY,
        font=("Segoe UI", 10),
    )
    style.configure(
        "SectionHeader.TLabel",
        background=Colors.SURFACE,
        foreground=Colors.ACCENT,
        font=("Segoe UI", 12, "bold"),
    )
    style.configure(
        "Muted.TLabel",
        background=Colors.SURFACE,
        foreground=Colors.TEXT_MUTED,
        font=("Segoe UI", 9),
    )

    # --- Buttons ---
    style.configure(
        "Accent.TButton",
        background=Colors.ACCENT,
        foreground="#ffffff",
        font=("Segoe UI", 10, "bold"),
        padding=8,
        borderwidth=0,
    )
    style.map(
        "Accent.TButton",
        background=[("active", Colors.ACCENT_HOVER), ("disabled", Colors.BORDER)],
    )

    style.configure(
        "Secondary.TButton",
        background=Colors.SURFACE_LIGHT,
        foreground=Colors.TEXT_PRIMARY,
        font=("Segoe UI", 10),
        padding=8,
        borderwidth=0,
    )
    style.map(
        "Secondary.TButton",
        background=[("active", Colors.BORDER)],
    )

    style.configure(
        "Danger.TButton",
        background=Colors.DANGER,
        foreground="#ffffff",
        font=("Segoe UI", 10, "bold"),
        padding=8,
        borderwidth=0,
    )
    style.map(
        "Danger.TButton",
        background=[("active", "#c8303c")],
    )

    # --- Entry fields ---
    style.configure(
        "TEntry",
        fieldbackground=Colors.SURFACE_LIGHT,
        foreground=Colors.TEXT_PRIMARY,
        background=Colors.SURFACE_LIGHT,
        bordercolor=Colors.BORDER,
        lightcolor=Colors.SURFACE_LIGHT,
        darkcolor=Colors.SURFACE_LIGHT,
        insertcolor=Colors.TEXT_PRIMARY,
        padding=6,
    )

    # --- Checkbuttons ---
    style.configure(
        "Surface.TCheckbutton",
        background=Colors.SURFACE,
        foreground=Colors.TEXT_PRIMARY,
        font=("Segoe UI", 9),
    )
    style.map(
        "Surface.TCheckbutton",
        background=[("active", Colors.SURFACE)],
        foreground=[("disabled", Colors.TEXT_MUTED)],
    )

    # --- Scale (slider) for password length ---
    style.configure(
        "TScale",
        background=Colors.SURFACE,
        troughcolor=Colors.SURFACE_LIGHT,
    )

    # --- Progressbar (strength meter) ---
    # A named style per strength level so we can swap colors dynamically.
    for label, color in (
        ("VeryWeak", Colors.VERY_WEAK),
        ("Weak", Colors.WEAK),
        ("Medium", Colors.MEDIUM),
        ("Strong", Colors.STRONG),
        ("VeryStrong", Colors.VERY_STRONG),
    ):
        style.configure(
            f"{label}.Horizontal.TProgressbar",
            troughcolor=Colors.SURFACE_LIGHT,
            background=color,
            bordercolor=Colors.SURFACE_LIGHT,
            lightcolor=color,
            darkcolor=color,
            thickness=22,
        )

    return style
