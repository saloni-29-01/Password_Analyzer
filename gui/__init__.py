"""
gui package
-----------
Contains all Tkinter/ttk presentation code:

    - theme.py       : Dark color palette + ttk.Style configuration.
    - main_window.py : The MainWindow class - builds and wires up every
                        widget in the application.

This package imports from `analyzer` and `utils`, but nothing in
`analyzer` or `utils` imports from `gui`. That one-way dependency is
what keeps GUI logic cleanly separated from password-analysis logic.
"""
