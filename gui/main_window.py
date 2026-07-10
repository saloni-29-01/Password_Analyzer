"""
main_window.py
---------------
Defines MainWindow: the class responsible for building and managing
every widget in the Password Analyzer GUI.

Design principle: this file only deals with PRESENTATION (building
widgets, reading/writing widget values, handling button clicks). All
actual password analysis / generation logic lives in the `analyzer`
package and is simply called from here - the GUI never contains
security logic itself.
"""

import tkinter as tk
from tkinter import ttk, messagebox

from analyzer.password_analyzer import PasswordAnalyzer, AnalysisResult
from analyzer.password_generator import PasswordGenerator, GeneratorOptions
from gui.theme import Colors, apply_dark_theme, strength_color
from utils.clipboard import copy_to_clipboard
from utils.tips import SECURITY_TIPS


class MainWindow:
    """Builds and controls the main application window.

    Attributes:
        root: The Tk root window.
        analyzer: PasswordAnalyzer instance (business logic).
        generator: PasswordGenerator instance (business logic).
    """

    WINDOW_TITLE = "Password Analyzer | Pinnacle Labs Cybersecurity Internship"
    WINDOW_SIZE = "1150x760"
    MIN_SIZE = (1000, 680)

    def __init__(self, root: tk.Tk) -> None:
        """Sets up the window, applies the theme, and builds all widgets.

        Args:
            root: The Tk root window created in app.py.
        """
        self.root = root
        self.root.title(self.WINDOW_TITLE)
        self.root.geometry(self.WINDOW_SIZE)
        self.root.minsize(*self.MIN_SIZE)
        self.root.configure(bg=Colors.BACKGROUND)

        apply_dark_theme(self.root)

        # --- Business-logic objects (pure Python, no GUI dependency) ---
        self.analyzer = PasswordAnalyzer()
        self.generator = PasswordGenerator()

        # --- Tkinter state variables ---
        self.password_var = tk.StringVar()
        self.show_password_var = tk.BooleanVar(value=False)

        self.generated_password_var = tk.StringVar()
        self.length_var = tk.IntVar(value=16)
        self.use_upper_var = tk.BooleanVar(value=True)
        self.use_lower_var = tk.BooleanVar(value=True)
        self.use_digits_var = tk.BooleanVar(value=True)
        self.use_symbols_var = tk.BooleanVar(value=True)

        self.score_var = tk.StringVar(value="Score: -- / 100")
        self.strength_var = tk.StringVar(value="Strength: --")
        self.crack_time_var = tk.StringVar(value="Estimated crack time: --")

        self._build_ui()

    # ------------------------------------------------------------------
    # UI CONSTRUCTION
    # ------------------------------------------------------------------

    def _build_ui(self) -> None:
        """Builds the full widget tree: header, two-column body, footer."""
        self._build_header()

        body = ttk.Frame(self.root, padding=(20, 10))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=3)
        body.columnconfigure(1, weight=2)
        body.rowconfigure(0, weight=1)

        self._build_analyzer_panel(body)
        self._build_generator_panel(body)

        self._build_footer()

    def _build_header(self) -> None:
        """Builds the top title/subtitle header area."""
        header = ttk.Frame(self.root, padding=(20, 15, 20, 5))
        header.pack(fill="x")

        title = ttk.Label(header, text="🔐 Password Analyzer", style="Title.TLabel")
        title.pack(anchor="w")

        subtitle = ttk.Label(
            header,
            text="Analyze password strength & generate strong passwords - Pinnacle Labs Cybersecurity Internship",
            style="Subtitle.TLabel",
        )
        subtitle.pack(anchor="w", pady=(2, 0))

    def _build_analyzer_panel(self, parent: ttk.Frame) -> None:
        """Builds the left panel: password input + analysis results."""
        panel = ttk.Frame(parent, style="Surface.TFrame", padding=18)
        panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        ttk.Label(panel, text="🔍 Analyze Password", style="SectionHeader.TLabel").pack(anchor="w")
        ttk.Label(
            panel,
            text="Enter a password below to check its strength and get recommendations.",
            style="Muted.TLabel",
            wraplength=480,
        ).pack(anchor="w", pady=(2, 12))

        # --- Password input row ---
        input_row = ttk.Frame(panel, style="Surface.TFrame")
        input_row.pack(fill="x", pady=(0, 10))

        self.password_entry = ttk.Entry(
            input_row, textvariable=self.password_var, show="*", font=("Segoe UI", 12)
        )
        self.password_entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.password_entry.bind("<Return>", lambda _event: self.on_analyze())

        self.toggle_btn = ttk.Button(
            input_row, text="Show", style="Secondary.TButton",
            width=6, command=self.toggle_password_visibility,
        )
        self.toggle_btn.pack(side="left", padx=(8, 0))

        # --- Action buttons row ---
        actions_row = ttk.Frame(panel, style="Surface.TFrame")
        actions_row.pack(fill="x", pady=(0, 14))

        ttk.Button(
            actions_row, text="Analyze Password", style="Accent.TButton",
            command=self.on_analyze,
        ).pack(side="left")

        # --- Strength meter ---
        meter_frame = ttk.Frame(panel, style="Surface.TFrame")
        meter_frame.pack(fill="x", pady=(4, 4))

        self.strength_bar = ttk.Progressbar(
            meter_frame, orient="horizontal", mode="determinate",
            maximum=100, value=0, style="VeryWeak.Horizontal.TProgressbar",
        )
        self.strength_bar.pack(fill="x")

        labels_row = ttk.Frame(panel, style="Surface.TFrame")
        labels_row.pack(fill="x", pady=(6, 10))

        self.score_label = ttk.Label(labels_row, textvariable=self.score_var, style="Surface.TLabel")
        self.score_label.pack(side="left")

        self.strength_label = ttk.Label(
            labels_row, textvariable=self.strength_var, style="Surface.TLabel",
            font=("Segoe UI", 10, "bold"),
        )
        self.strength_label.pack(side="right")

        self.crack_time_label = ttk.Label(panel, textvariable=self.crack_time_var, style="Surface.TLabel")
        self.crack_time_label.pack(anchor="w", pady=(0, 10))

        # --- Detailed results (scrollable text area) ---
        ttk.Label(panel, text="Detailed Analysis & Recommendations", style="SectionHeader.TLabel").pack(
            anchor="w", pady=(4, 6)
        )

        text_frame = ttk.Frame(panel, style="Surface.TFrame")
        text_frame.pack(fill="both", expand=True)

        scrollbar = ttk.Scrollbar(text_frame, orient="vertical")
        self.details_text = tk.Text(
            text_frame,
            wrap="word",
            bg=Colors.SURFACE_LIGHT,
            fg=Colors.TEXT_PRIMARY,
            insertbackground=Colors.TEXT_PRIMARY,
            relief="flat",
            padx=10,
            pady=10,
            font=("Consolas", 10),
            yscrollcommand=scrollbar.set,
            state="disabled",
        )
        scrollbar.config(command=self.details_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.details_text.pack(side="left", fill="both", expand=True)

        # Text tags for colored pass/fail lines and headings.
        self.details_text.tag_configure("pass", foreground=Colors.SUCCESS)
        self.details_text.tag_configure("fail", foreground=Colors.DANGER)
        self.details_text.tag_configure("heading", foreground=Colors.ACCENT, font=("Segoe UI", 10, "bold"))
        self.details_text.tag_configure("tip", foreground=Colors.WARNING)

        self._set_details_placeholder()

    def _build_generator_panel(self, parent: ttk.Frame) -> None:
        """Builds the right panel: password generator controls."""
        panel = ttk.Frame(parent, style="Surface.TFrame", padding=18)
        panel.grid(row=0, column=1, sticky="nsew")

        ttk.Label(panel, text="🔐 Generate Strong Password", style="SectionHeader.TLabel").pack(anchor="w")
        ttk.Label(
            panel,
            text="Choose your options and generate a cryptographically random password.",
            style="Muted.TLabel",
            wraplength=320,
        ).pack(anchor="w", pady=(2, 14))

        # --- Length slider ---
        length_header = ttk.Frame(panel, style="Surface.TFrame")
        length_header.pack(fill="x")
        ttk.Label(length_header, text="Password Length:", style="Surface.TLabel").pack(side="left")
        self.length_value_label = ttk.Label(
            length_header, text=str(self.length_var.get()), style="Surface.TLabel",
            font=("Segoe UI", 10, "bold"),
        )
        self.length_value_label.pack(side="right")

        self.length_scale = ttk.Scale(
            panel, from_=8, to=32, orient="horizontal",
            variable=self.length_var, command=self._on_length_change,
        )
        self.length_scale.pack(fill="x", pady=(4, 14))

        # --- Character category checkboxes ---
        ttk.Checkbutton(
            panel, text="Include Uppercase Letters (A-Z)", variable=self.use_upper_var,
            style="Surface.TCheckbutton",
        ).pack(anchor="w", pady=2)
        ttk.Checkbutton(
            panel, text="Include Lowercase Letters (a-z)", variable=self.use_lower_var,
            style="Surface.TCheckbutton",
        ).pack(anchor="w", pady=2)
        ttk.Checkbutton(
            panel, text="Include Numbers (0-9)", variable=self.use_digits_var,
            style="Surface.TCheckbutton",
        ).pack(anchor="w", pady=2)
        ttk.Checkbutton(
            panel, text="Include Symbols (!@#$...)", variable=self.use_symbols_var,
            style="Surface.TCheckbutton",
        ).pack(anchor="w", pady=2)

        ttk.Button(
            panel, text="Generate Password", style="Accent.TButton",
            command=self.on_generate,
        ).pack(fill="x", pady=(16, 10))

        # --- Generated password display ---
        ttk.Label(panel, text="Generated Password:", style="Surface.TLabel").pack(anchor="w")

        gen_row = ttk.Frame(panel, style="Surface.TFrame")
        gen_row.pack(fill="x", pady=(4, 10))

        self.generated_entry = ttk.Entry(
            gen_row, textvariable=self.generated_password_var,
            font=("Consolas", 12), state="readonly",
        )
        self.generated_entry.pack(side="left", fill="x", expand=True, ipady=4)

        ttk.Button(
            panel, text="Copy Password", style="Secondary.TButton",
            command=self.on_copy,
        ).pack(fill="x")

        # --- Spacer + Show Tips button inside this panel too, for convenience ---
        ttk.Separator(panel, orient="horizontal").pack(fill="x", pady=18)

        ttk.Button(
            panel, text="Show Security Tips", style="Secondary.TButton",
            command=self.on_show_tips,
        ).pack(fill="x")

    def _build_footer(self) -> None:
        """Builds the bottom footer bar with global action buttons."""
        footer = ttk.Frame(self.root, padding=(20, 8, 20, 16))
        footer.pack(fill="x")

        ttk.Button(
            footer, text="Clear", style="Secondary.TButton",
            command=self.on_clear, width=14,
        ).pack(side="left")

        ttk.Button(
            footer, text="Exit", style="Danger.TButton",
            command=self.on_exit, width=14,
        ).pack(side="right")

        ttk.Label(
            footer, text="Built with Python & Tkinter - No external APIs used.",
            style="Subtitle.TLabel",
        ).pack(side="left", padx=(20, 0))

    # ------------------------------------------------------------------
    # EVENT HANDLERS
    # ------------------------------------------------------------------

    def toggle_password_visibility(self) -> None:
        """Toggles the password entry between hidden (*) and plain text."""
        self.show_password_var.set(not self.show_password_var.get())
        if self.show_password_var.get():
            self.password_entry.config(show="")
            self.toggle_btn.config(text="Hide")
        else:
            self.password_entry.config(show="*")
            self.toggle_btn.config(text="Show")

    def on_analyze(self) -> None:
        """Handles the 'Analyze Password' button click."""
        password = self.password_var.get()

        if not password:
            messagebox.showwarning("Password Analyzer", "Please enter a password to analyze.")
            return

        try:
            result = self.analyzer.analyze(password)
        except ValueError as error:
            messagebox.showerror("Password Analyzer", f"Could not analyze password:\n{error}")
            return
        except Exception as error:  # noqa: BLE001 - defensive catch-all for GUI stability
            messagebox.showerror("Password Analyzer", f"An unexpected error occurred:\n{error}")
            return

        self._display_analysis(result)

    def on_generate(self) -> None:
        """Handles the 'Generate Password' button click."""
        options = GeneratorOptions(
            length=int(self.length_var.get()),
            use_uppercase=self.use_upper_var.get(),
            use_lowercase=self.use_lower_var.get(),
            use_digits=self.use_digits_var.get(),
            use_symbols=self.use_symbols_var.get(),
        )

        try:
            password = self.generator.generate(options)
        except ValueError as error:
            messagebox.showerror("Password Generator", str(error))
            return
        except Exception as error:  # noqa: BLE001
            messagebox.showerror("Password Generator", f"An unexpected error occurred:\n{error}")
            return

        self.generated_password_var.set(password)

    def on_copy(self) -> None:
        """Handles the 'Copy Password' button click."""
        password = self.generated_password_var.get()
        if not password:
            messagebox.showinfo("Copy Password", "Generate a password first.")
            return

        success = copy_to_clipboard(self.root, password)
        if success:
            messagebox.showinfo("Copy Password", "Password copied to clipboard!")
        else:
            messagebox.showerror("Copy Password", "Could not access the clipboard.")

    def on_show_tips(self) -> None:
        """Opens a dialog window listing general password security tips."""
        dialog = tk.Toplevel(self.root)
        dialog.title("Password Security Tips")
        dialog.geometry("520x480")
        dialog.configure(bg=Colors.BACKGROUND)
        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(dialog, text="🛡️ Password Security Tips", style="Title.TLabel").pack(
            anchor="w", padx=20, pady=(18, 10)
        )

        text_frame = ttk.Frame(dialog, style="Surface.TFrame", padding=12)
        text_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        scrollbar = ttk.Scrollbar(text_frame, orient="vertical")
        tips_text = tk.Text(
            text_frame, wrap="word", bg=Colors.SURFACE_LIGHT, fg=Colors.TEXT_PRIMARY,
            relief="flat", padx=10, pady=10, font=("Segoe UI", 10),
            yscrollcommand=scrollbar.set,
        )
        scrollbar.config(command=tips_text.yview)
        scrollbar.pack(side="right", fill="y")
        tips_text.pack(side="left", fill="both", expand=True)

        for i, tip in enumerate(SECURITY_TIPS, start=1):
            tips_text.insert("end", f"{i}. {tip}\n\n")
        tips_text.config(state="disabled")

        ttk.Button(
            dialog, text="Close", style="Accent.TButton", command=dialog.destroy,
        ).pack(pady=(0, 18))

    def on_clear(self) -> None:
        """Resets all input fields and results back to their default state."""
        self.password_var.set("")
        self.generated_password_var.set("")
        self.show_password_var.set(False)
        self.password_entry.config(show="*")
        self.toggle_btn.config(text="Show")

        self.score_var.set("Score: -- / 100")
        self.strength_var.set("Strength: --")
        self.crack_time_var.set("Estimated crack time: --")
        self.strength_bar.config(value=0, style="VeryWeak.Horizontal.TProgressbar")

        self._set_details_placeholder()

    def on_exit(self) -> None:
        """Confirms and exits the application."""
        if messagebox.askokcancel("Exit", "Are you sure you want to exit Password Analyzer?"):
            self.root.destroy()

    # ------------------------------------------------------------------
    # HELPERS
    # ------------------------------------------------------------------

    def _on_length_change(self, _value: str) -> None:
        """Keeps the length label in sync with the slider (int values only)."""
        self.length_value_label.config(text=str(int(float(_value))))

    def _display_analysis(self, result: AnalysisResult) -> None:
        """Updates the score, strength meter, and detail panel with `result`."""
        self.score_var.set(f"Score: {result.score} / 100")
        self.strength_var.set(f"Strength: {result.strength}")
        self.crack_time_var.set(f"Estimated crack time: {result.crack_time}")

        style_map = {
            "Very Weak": "VeryWeak.Horizontal.TProgressbar",
            "Weak": "Weak.Horizontal.TProgressbar",
            "Medium": "Medium.Horizontal.TProgressbar",
            "Strong": "Strong.Horizontal.TProgressbar",
            "Very Strong": "VeryStrong.Horizontal.TProgressbar",
        }
        self.strength_bar.config(
            value=result.score,
            style=style_map.get(result.strength, "VeryWeak.Horizontal.TProgressbar"),
        )
        self.strength_label.config(foreground=strength_color(result.strength))

        self.details_text.config(state="normal")
        self.details_text.delete("1.0", "end")

        self.details_text.insert("end", "SECURITY CHECKS\n", "heading")
        self.details_text.insert("end", "-" * 40 + "\n")
        for check in result.checks:
            icon = "✔" if check.passed else "✘"
            tag = "pass" if check.passed else "fail"
            self.details_text.insert("end", f"{icon} {check.name}: ", tag)
            self.details_text.insert("end", f"{check.message}\n")

        self.details_text.insert("end", f"\nEntropy: {result.entropy_bits} bits\n")

        self.details_text.insert("end", "\nRECOMMENDATIONS\n", "heading")
        self.details_text.insert("end", "-" * 40 + "\n")
        for tip in result.recommendations:
            self.details_text.insert("end", f"• {tip}\n", "tip")

        self.details_text.config(state="disabled")

    def _set_details_placeholder(self) -> None:
        """Shows placeholder text in the details panel before any analysis runs."""
        self.details_text.config(state="normal")
        self.details_text.delete("1.0", "end")
        self.details_text.insert(
            "end",
            "No analysis yet.\n\nEnter a password above and click "
            "'Analyze Password' to see a detailed security breakdown here.",
        )
        self.details_text.config(state="disabled")
