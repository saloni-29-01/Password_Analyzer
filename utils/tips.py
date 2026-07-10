"""
tips.py
-------
Static list of general password-security best practices, shown to the
user when they click the "Show Tips" button in the GUI.

Kept as a plain list of strings so it's trivial to edit or extend.
"""

SECURITY_TIPS = [
    "Use a minimum of 12-16 characters - longer passwords are exponentially harder to crack.",
    "Combine uppercase, lowercase, numbers, and special characters.",
    "Never reuse the same password across multiple websites or apps.",
    "Avoid using personal information (name, birthday, pet's name) in your password.",
    "Avoid dictionary words, common phrases, and keyboard patterns like 'qwerty'.",
    "Use a passphrase of unrelated words (e.g. 'Correct-Horse-Battery-Staple-42!') for something memorable yet strong.",
    "Enable Two-Factor Authentication (2FA) wherever it's available.",
    "Use a reputable password manager to generate and store unique passwords.",
    "Change passwords immediately if a service you use reports a data breach.",
    "Never share your password over email, chat, or phone calls.",
    "Avoid writing passwords on sticky notes or unencrypted text files.",
    "Review and update your important passwords periodically.",
]
