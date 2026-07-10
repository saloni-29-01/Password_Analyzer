"""
analyzer package
-----------------
Contains all the "business logic" of the Password Analyzer project:

    - password_analyzer.py : Analyzes password strength, entropy, and
                              generates security recommendations.
    - password_generator.py: Generates strong random passwords.
    - wordlists.py          : Static data (common passwords & dictionary
                              words) used during analysis.

This package has ZERO dependency on Tkinter or any GUI code. It can be
imported and tested completely independently (e.g. from a command line
script or unit tests), which is good software design (separation of
concerns between "logic" and "presentation").
"""
