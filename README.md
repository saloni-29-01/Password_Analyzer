# 🔐 Password Analyzer

A beginner-friendly, fully offline **Password Strength Analyzer & Generator** built with **Python 3.11** and **Tkinter**, featuring a modern dark-themed GUI.

> Built as part of the **Pinnacle Labs Cybersecurity Internship**.

![Python](https://img.shields.io/badge/Python-3.11-blue) ![Tkinter](https://img.shields.io/badge/GUI-Tkinter-8A2BE2) ![No External APIs](https://img.shields.io/badge/Dependencies-None-brightgreen) ![License](https://img.shields.io/badge/License-MIT-lightgrey)

---

## 📖 Overview

Password Analyzer lets you:

1. **Analyze** any password's strength with a detailed, transparent breakdown.
2. **Generate** strong, cryptographically random passwords tailored to your needs.

All logic runs **100% locally** — no internet connection, accounts, or paid APIs are used at any point.

---

## ✨ Features

### 🔍 Password Analysis
- Show / Hide password toggle
- Real-time strength **score (0–100)** with a colorful strength meter
- Strength labels: **Very Weak, Weak, Medium, Strong, Very Strong**
- Checks performed:
  - ✅ Minimum length (12+ characters recommended)
  - ✅ Uppercase letters
  - ✅ Lowercase letters
  - ✅ Numbers
  - ✅ Special characters
  - ✅ No whitespace
  - ✅ No repeated characters (e.g. `aaa`)
  - ✅ No sequential patterns (e.g. `abc`, `123`, `qwerty`)
  - ✅ Not a commonly breached password
  - ✅ Not a plain dictionary word
- **Entropy calculation** (in bits)
- **Estimated crack time** (assuming a 10 billion guesses/sec offline attack)
- Actionable **security recommendations**

### 🔐 Password Generation
- Adjustable length: **8 to 32 characters**
- Toggle: Uppercase / Lowercase / Numbers / Symbols
- Uses Python's `secrets` module (cryptographically secure, not `random`)
- Guarantees at least one character from every selected category
- One-click **Copy to Clipboard**

### 🎨 UI / UX
- Modern **dark theme** built entirely with `ttk` widgets and custom styling
- Clean two-panel layout: Analyzer (left) + Generator (right)
- Buttons: `Analyze Password`, `Generate Password`, `Copy Password`, `Show Tips`, `Clear`, `Exit`
- Scrollable, color-coded detailed results panel (green = pass, red = fail)
- "Show Security Tips" dialog with general best practices

---

## 🗂️ Project Structure

```
Password_Analyzer/
├── app.py                      # Application entry point
├── requirements.txt            # Dependency notes (stdlib only)
├── README.md                   # This file
├── .gitignore
│
├── gui/                        # All Tkinter/ttk presentation code
│   ├── __init__.py
│   ├── main_window.py          # MainWindow class - builds & wires up the UI
│   └── theme.py                # Dark color palette + ttk.Style configuration
│
├── analyzer/                   # Core password logic (NO Tkinter dependency)
│   ├── __init__.py
│   ├── password_analyzer.py    # PasswordAnalyzer: scoring, entropy, crack time
│   ├── password_generator.py   # PasswordGenerator: secure random generation
│   └── wordlists.py            # Common passwords & dictionary word lists
│
├── utils/                      # Small reusable helpers
│   ├── __init__.py
│   ├── clipboard.py            # Clipboard copy helper (uses Tkinter, no pyperclip)
│   └── tips.py                 # Static list of security tips
│
└── assets/                     # Reserved for icons/images (currently empty)
```
---

# 📸 Application Screenshots

## 🏠 Main Dashboard

![Dashboard](assets/gui.png)

The main interface of the Password Analyzer desktop application.

---

## 🔐 Strong Password Analysis

![Strong Password](assets/strong_password_analyze.png)

Displays a detailed security analysis of a strong password including entropy, crack-time estimation, security checks, and recommendations.

---

## ❌ Weak Password Analysis

![Weak Password](assets/weak_password_analyze.png)

Detects weak passwords by identifying missing security requirements and provides recommendations to improve password strength.

---

## 🎲 Secure Password Generator

![Password Generator](assets/generate_and_copy_password.png)

Generate cryptographically secure passwords with customizable length and character types. Generated passwords can be copied directly to the clipboard.

---

## 🛡 Password Security Tips

![Security Tips](assets/security_tips.png)

Displays cybersecurity best practices for creating and maintaining secure passwords.

---

**Design principle:** `gui/` depends on `analyzer/` and `utils/`, but `analyzer/` and `utils/` never import anything from `gui/`. This one-way dependency keeps the password-analysis logic completely independent of the interface — it could be reused in a CLI tool, web app, or test suite without any changes.

---

## 🧠 How Scoring Works (Summary)

| Component                  | Max Points |
|-----------------------------|-----------:|
| Length (scales to 16 chars) | 25 |
| Character variety (4 types) | 40 |
| Entropy bonus                | 25 |
| Good hygiene (no whitespace / no repeats / no sequences) | 10 |

Hard penalties are then applied on top:
- Matches a **common breached password** → score capped at **10**
- Matches a **plain dictionary word** → score capped at **35**

**Entropy** is estimated as `length × log2(character pool size)`.
**Crack time** assumes an offline attacker performing 10,000,000,000 (10 billion) guesses per second — a realistic modern benchmark for educational purposes.

---

## 🛠️ Installation

### Prerequisites
- Python **3.11** (or any Python 3.8+ should work)
- Tkinter (usually bundled with Python)

**Check if Tkinter is installed:**
```bash
python3 -c "import tkinter; print('Tkinter OK')"
```

**If missing (Linux only — Windows/macOS installers include it by default):**
```bash
# Ubuntu / Debian
sudo apt-get install python3-tk

# Fedora
sudo dnf install python3-tkinter
```

### Steps

1. **Clone or download** this repository:
   ```bash
   git clone https://github.com/<your-username>/Password_Analyzer.git
   cd Password_Analyzer
   ```

2. **(Optional) Create a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate      # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   > Note: `requirements.txt` intentionally lists no packages — the project uses only Python's standard library.

4. **Run the application:**
   ```bash
   python app.py
   ```

---

## ▶️ Usage

1. Launch the app with `python app.py`.
2. **To analyze a password:**
   - Type or paste it into the password field.
   - Click **Show/Hide** to reveal or mask it.
   - Click **Analyze Password**.
   - Review the score, strength meter, crack-time estimate, and detailed checklist.
3. **To generate a password:**
   - Adjust the length slider (8–32 characters).
   - Select which character types to include.
   - Click **Generate Password**.
   - Click **Copy Password** to copy it to your clipboard.
4. Click **Show Security Tips** for general best practices.
5. Click **Clear** to reset all fields, or **Exit** to close the app.

---

## 🧪 Sample Input / Output

### Example 1 — Weak password
**Input:** `123456`
```
Score: 10 / 100
Strength: Very Weak
Estimated crack time: Less than a second

✘ Length: Length is 6 characters (below the 12-character recommendation).
✘ Uppercase Letters: No uppercase letters found.
✘ Lowercase Letters: No lowercase letters found.
✔ Numbers: Contains numbers.
✘ Special Characters: No special characters (!@#$...) found.
✔ No Whitespace: No whitespace characters.
✔ No Repeated Characters: No excessive character repetition.
✘ No Sequential Characters: Contains a sequential pattern near '123'.
✘ Not a Common Password: This is one of the most commonly breached passwords!
✔ Not a Dictionary Word: Not a plain dictionary word.

Entropy: 19.93 bits

Recommendations:
• Use at least 12 characters (16+ is ideal).
• Add uppercase letters (A-Z).
• Add lowercase letters (a-z).
• Add special characters (e.g. ! @ # $ % ^ & *).
• Avoid sequential patterns like 'abc', '123', or 'qwerty'.
• This password is publicly known - change it immediately!
```

### Example 2 — Strong password
**Input:** `K9#mZ2$vQp7!wL4x`
```
Score: 100 / 100
Strength: Very Strong
Estimated crack time: Centuries (essentially uncrackable by brute force)

✔ Length: Length is 16 characters (meets the 12-character recommendation).
✔ Uppercase Letters: Contains uppercase letters.
✔ Lowercase Letters: Contains lowercase letters.
✔ Numbers: Contains numbers.
✔ Special Characters: Contains special characters.
✔ No Whitespace: No whitespace characters.
✔ No Repeated Characters: No excessive character repetition.
✔ No Sequential Characters: No sequential or keyboard patterns detected.
✔ Not a Common Password: Not found in common password list.
✔ Not a Dictionary Word: Not a plain dictionary word.

Entropy: 104.87 bits

Recommendations:
• Excellent! Your password follows all current best practices.
```

### Example 3 — Password generation
**Input options:** Length = 20, Uppercase ✔, Lowercase ✔, Numbers ✔, Symbols ✔
**Sample output:** `9Kx#2vQpL!8mZr$4Ftbe`
*(Every click produces a different, randomly generated password.)*

---

## ❗ Error Handling

- Empty password on **Analyze** → warning dialog, no crash.
- Invalid generator options (length out of range, or zero categories selected) → clear error dialog explaining the issue.
- Clipboard access failure → error dialog instead of a silent failure.
- Any unexpected exception during startup or button actions is caught and shown in a message box rather than crashing the app.

---

## 🧩 Tech Stack

| Purpose            | Technology                     |
|---------------------|---------------------------------|
| Language             | Python 3.11                    |
| GUI                  | Tkinter + ttk                  |
| Secure randomness    | `secrets` module (stdlib)      |
| Pattern matching     | `re` module (stdlib)           |
| Math / entropy       | `math` module (stdlib)         |
| Data modeling        | `dataclasses` (stdlib)         |

**No paid APIs, no external services, no internet connection required.**

---

## 📌 Notes for Reviewers / Portfolio

- Code follows **PEP 8** style conventions (naming, spacing, docstrings).
- **OOP design**: `PasswordAnalyzer`, `PasswordGenerator`, and `MainWindow` are all self-contained classes with single responsibilities.
- **GUI and logic are fully decoupled** — `analyzer/` and `utils/` have zero Tkinter imports.
- Every function and class includes a docstring explaining its purpose, arguments, and return values.
- Every file begins with a module-level docstring explaining its role in the project.

---

## 📜 License

This project is released under the MIT License — free to use, modify, and distribute for educational and portfolio purposes.

---

## 🙋 Author

Submitted as part of the **Pinnacle Labs Cybersecurity Internship** by a B.Tech CSE student.
