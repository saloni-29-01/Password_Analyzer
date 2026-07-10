"""
password_analyzer.py
---------------------
Core "brain" of the Password Analyzer project.

Defines:
    - CheckItem       : a small dataclass representing one individual
                         security check (e.g. "Has uppercase letters")
                         and whether the password passed it.
    - AnalysisResult   : a dataclass bundling together everything the
                          GUI needs to display after analyzing a password.
    - PasswordAnalyzer : the class that performs all the actual analysis.

Design notes:
    * This module does NOT import tkinter. It is pure Python logic that
      could be reused in a web app, CLI tool, or automated test suite.
    * All "magic numbers" (score weights, thresholds) are defined as
      class-level constants at the top of PasswordAnalyzer, making the
      scoring system easy to tune without hunting through the code.
"""

import math
import re
from dataclasses import dataclass, field
from typing import List

from analyzer.wordlists import COMMON_PASSWORDS, DICTIONARY_WORDS

# Common keyboard-row sequences attackers try first (e.g. "qwerty" pattern).
_KEYBOARD_SEQUENCES = (
    "qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890",
)


@dataclass
class CheckItem:
    """Represents the result of a single security check.

    Attributes:
        name: Short human-readable label, e.g. "Length".
        passed: True if the password satisfies this check.
        message: A short explanation shown to the user in the results.
    """
    name: str
    passed: bool
    message: str


@dataclass
class AnalysisResult:
    """Bundles every piece of information produced by an analysis run.

    Attributes:
        score: Overall strength score from 0 to 100.
        strength: Human-readable strength label
                   ("Very Weak" ... "Very Strong").
        entropy_bits: Estimated password entropy, in bits.
        crack_time: Human-readable estimated time to crack the password.
        checks: List of individual CheckItem results (for the detail view).
        recommendations: List of actionable tips to improve the password.
    """
    score: int
    strength: str
    entropy_bits: float
    crack_time: str
    checks: List[CheckItem] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)


class PasswordAnalyzer:
    """Analyzes a password and produces a detailed AnalysisResult.

    Usage:
        analyzer = PasswordAnalyzer()
        result = analyzer.analyze("MyP@ssw0rd123")
        print(result.score, result.strength)
    """

    # --- Tunable constants -------------------------------------------------
    MIN_RECOMMENDED_LENGTH = 12
    IDEAL_LENGTH = 16

    # Offline attack speed assumption used for crack-time estimation.
    # 10 billion guesses/second is a realistic figure for a modern GPU
    # rig attacking a fast, unsalted hash. This is a well-known
    # educational benchmark, not a real attacker's actual capability.
    GUESSES_PER_SECOND = 10_000_000_000

    def analyze(self, password: str) -> AnalysisResult:
        """Runs the full suite of checks on `password` and returns results.

        Args:
            password: The plain-text password string to analyze.

        Returns:
            An AnalysisResult containing the score, strength label,
            entropy, crack-time estimate, individual checks, and
            recommendations.

        Raises:
            ValueError: If the password is empty (callers should
                        validate this before calling analyze()).
        """
        if not password:
            raise ValueError("Password cannot be empty.")

        checks: List[CheckItem] = [
            self._check_length(password),
            self._check_uppercase(password),
            self._check_lowercase(password),
            self._check_digits(password),
            self._check_special_chars(password),
            self._check_no_whitespace(password),
            self._check_no_repeated_chars(password),
            self._check_no_sequential_chars(password),
            self._check_not_common_password(password),
            self._check_not_dictionary_word(password),
        ]

        entropy_bits = self._calculate_entropy(password)
        score = self._calculate_score(password, checks, entropy_bits)
        strength = self._determine_strength(score)
        crack_time = self._estimate_crack_time(entropy_bits)
        recommendations = self._build_recommendations(password, checks)

        return AnalysisResult(
            score=score,
            strength=strength,
            entropy_bits=entropy_bits,
            crack_time=crack_time,
            checks=checks,
            recommendations=recommendations,
        )

    # --- Individual checks ---------------------------------------------

    def _check_length(self, password: str) -> CheckItem:
        """Checks whether the password meets the minimum recommended length."""
        length = len(password)
        passed = length >= self.MIN_RECOMMENDED_LENGTH
        message = (
            f"Length is {length} characters "
            f"({'meets' if passed else 'below'} the "
            f"{self.MIN_RECOMMENDED_LENGTH}-character recommendation)."
        )
        return CheckItem("Length", passed, message)

    def _check_uppercase(self, password: str) -> CheckItem:
        """Checks for at least one uppercase letter (A-Z)."""
        passed = bool(re.search(r"[A-Z]", password))
        message = "Contains uppercase letters." if passed else "No uppercase letters found."
        return CheckItem("Uppercase Letters", passed, message)

    def _check_lowercase(self, password: str) -> CheckItem:
        """Checks for at least one lowercase letter (a-z)."""
        passed = bool(re.search(r"[a-z]", password))
        message = "Contains lowercase letters." if passed else "No lowercase letters found."
        return CheckItem("Lowercase Letters", passed, message)

    def _check_digits(self, password: str) -> CheckItem:
        """Checks for at least one numeric digit (0-9)."""
        passed = bool(re.search(r"[0-9]", password))
        message = "Contains numbers." if passed else "No numbers found."
        return CheckItem("Numbers", passed, message)

    def _check_special_chars(self, password: str) -> CheckItem:
        """Checks for at least one special/symbol character."""
        passed = bool(re.search(r"[^A-Za-z0-9\s]", password))
        message = "Contains special characters." if passed else "No special characters (!@#$...) found."
        return CheckItem("Special Characters", passed, message)

    def _check_no_whitespace(self, password: str) -> CheckItem:
        """Checks that the password does NOT contain spaces/tabs.

        Leading/trailing/internal whitespace often indicates accidental
        typos and can cause issues with some login systems.
        """
        passed = not bool(re.search(r"\s", password))
        message = "No whitespace characters." if passed else "Contains whitespace - this can cause login issues."
        return CheckItem("No Whitespace", passed, message)

    def _check_no_repeated_chars(self, password: str) -> CheckItem:
        """Checks for 3 or more identical characters in a row (e.g. 'aaa')."""
        passed = not bool(re.search(r"(.)\1{2,}", password))
        message = (
            "No excessive character repetition."
            if passed
            else "Contains repeated characters (e.g. 'aaa', '111')."
        )
        return CheckItem("No Repeated Characters", passed, message)

    def _check_no_sequential_chars(self, password: str) -> CheckItem:
        """Checks for sequential runs (e.g. 'abc', '123', 'cba') or
        common keyboard-row patterns (e.g. 'qwerty', 'asdf')."""
        lowered = password.lower()

        # Check ascending/descending 3-character runs, e.g. "abc" or "321".
        for i in range(len(lowered) - 2):
            a, b, c = lowered[i], lowered[i + 1], lowered[i + 2]
            if a.isalnum() and b.isalnum() and c.isalnum():
                if ord(b) - ord(a) == 1 and ord(c) - ord(b) == 1:
                    return CheckItem(
                        "No Sequential Characters", False,
                        f"Contains a sequential pattern near '{a}{b}{c}'."
                    )
                if ord(a) - ord(b) == 1 and ord(b) - ord(c) == 1:
                    return CheckItem(
                        "No Sequential Characters", False,
                        f"Contains a sequential pattern near '{a}{b}{c}'."
                    )

        # Check for common keyboard-row substrings, e.g. "qwerty", "asdf".
        for sequence in _KEYBOARD_SEQUENCES:
            for i in range(len(sequence) - 2):
                chunk = sequence[i:i + 3]
                if chunk in lowered:
                    return CheckItem(
                        "No Sequential Characters", False,
                        f"Contains a keyboard pattern ('{chunk}')."
                    )

        return CheckItem("No Sequential Characters", True, "No sequential or keyboard patterns detected.")

    def _check_not_common_password(self, password: str) -> CheckItem:
        """Checks the password against a list of widely-breached passwords."""
        passed = password.lower() not in COMMON_PASSWORDS
        message = (
            "Not found in common password list."
            if passed
            else "This is one of the most commonly breached passwords!"
        )
        return CheckItem("Not a Common Password", passed, message)

    def _check_not_dictionary_word(self, password: str) -> CheckItem:
        """Checks whether the password IS simply a plain dictionary word."""
        passed = password.lower() not in DICTIONARY_WORDS
        message = (
            "Not a plain dictionary word."
            if passed
            else "This is a common dictionary word - easy to guess."
        )
        return CheckItem("Not a Dictionary Word", passed, message)

    # --- Entropy & crack time -------------------------------------------

    def _calculate_entropy(self, password: str) -> float:
        """Estimates password entropy in bits.

        Entropy formula: E = length * log2(pool_size)
        where `pool_size` is the size of the character set the password
        draws from (e.g. lowercase=26, +uppercase=26, +digits=10,
        +symbols=32). A larger pool and longer password both increase
        entropy, which roughly measures "how many guesses" an attacker
        would statistically need.
        """
        pool_size = 0
        if re.search(r"[a-z]", password):
            pool_size += 26
        if re.search(r"[A-Z]", password):
            pool_size += 26
        if re.search(r"[0-9]", password):
            pool_size += 10
        if re.search(r"[^A-Za-z0-9\s]", password):
            pool_size += 32
        if re.search(r"\s", password):
            pool_size += 1

        if pool_size == 0:
            return 0.0

        entropy = len(password) * math.log2(pool_size)
        return round(entropy, 2)

    def _estimate_crack_time(self, entropy_bits: float) -> str:
        """Converts entropy bits into a human-readable crack-time estimate.

        Assumes an offline brute-force attack at GUESSES_PER_SECOND guesses
        per second, and that on average an attacker needs to try half of
        the total keyspace (2^entropy) before finding the password.
        """
        if entropy_bits <= 0:
            return "Instantly"

        total_guesses = 2 ** entropy_bits
        average_guesses = total_guesses / 2
        seconds = average_guesses / self.GUESSES_PER_SECOND

        return self._format_duration(seconds)

    @staticmethod
    def _format_duration(seconds: float) -> str:
        """Converts a number of seconds into a friendly duration string."""
        if seconds < 1:
            return "Less than a second"
        minute, hour, day, year = 60, 3600, 86400, 31_536_000
        centuries = 100 * year

        if seconds < minute:
            return f"{seconds:.0f} seconds"
        if seconds < hour:
            return f"{seconds / minute:.1f} minutes"
        if seconds < day:
            return f"{seconds / hour:.1f} hours"
        if seconds < year:
            return f"{seconds / day:.1f} days"
        if seconds < centuries:
            return f"{seconds / year:.1f} years"
        return "Centuries (essentially uncrackable by brute force)"

    # --- Scoring & strength ----------------------------------------------

    def _calculate_score(self, password: str, checks: List[CheckItem], entropy_bits: float) -> int:
        """Combines length, character variety, entropy, and penalties
        into a single 0-100 score.

        Point breakdown (max 100):
            - Length             : up to 25 points
            - Character variety  : up to 40 points (10 each for
                                    upper/lower/digit/special)
            - Entropy bonus       : up to 25 points
            - No whitespace       : 5 points
            - No repeats/sequences: 5 points
            Then hard penalties are applied for common passwords /
            dictionary words, since those are dangerous regardless of
            how "strong" they otherwise look.
        """
        score = 0.0

        # Length score (scales up to IDEAL_LENGTH, capped at 25 points).
        length_ratio = min(len(password) / self.IDEAL_LENGTH, 1.0)
        score += length_ratio * 25

        # Character variety score (10 points per category present).
        checks_by_name = {c.name: c.passed for c in checks}
        for name in ("Uppercase Letters", "Lowercase Letters", "Numbers", "Special Characters"):
            if checks_by_name.get(name):
                score += 10

        # Entropy bonus - a 70+ bit password gets the full 25 points.
        entropy_ratio = min(entropy_bits / 70, 1.0)
        score += entropy_ratio * 25

        # Small bonuses for good hygiene.
        if checks_by_name.get("No Whitespace"):
            score += 5
        if checks_by_name.get("No Repeated Characters") and checks_by_name.get("No Sequential Characters"):
            score += 5

        # Hard penalties - these override everything else because a
        # breached/dictionary password is dangerous no matter what.
        if not checks_by_name.get("Not a Common Password", True):
            score = min(score, 10)
        if not checks_by_name.get("Not a Dictionary Word", True):
            score = min(score, 35)

        return int(round(max(0, min(score, 100))))

    def _determine_strength(self, score: int) -> str:
        """Maps a numeric score onto a human-readable strength label."""
        if score <= 20:
            return "Very Weak"
        if score <= 40:
            return "Weak"
        if score <= 60:
            return "Medium"
        if score <= 80:
            return "Strong"
        return "Very Strong"

    # --- Recommendations ---------------------------------------------------

    def _build_recommendations(self, password: str, checks: List[CheckItem]) -> List[str]:
        """Builds a list of actionable tips based on which checks failed."""
        tips: List[str] = []
        checks_by_name = {c.name: c.passed for c in checks}

        if len(password) < self.MIN_RECOMMENDED_LENGTH:
            tips.append(f"Use at least {self.MIN_RECOMMENDED_LENGTH} characters (16+ is ideal).")
        if not checks_by_name.get("Uppercase Letters"):
            tips.append("Add uppercase letters (A-Z).")
        if not checks_by_name.get("Lowercase Letters"):
            tips.append("Add lowercase letters (a-z).")
        if not checks_by_name.get("Numbers"):
            tips.append("Add numeric digits (0-9).")
        if not checks_by_name.get("Special Characters"):
            tips.append("Add special characters (e.g. ! @ # $ % ^ & *).")
        if not checks_by_name.get("No Whitespace"):
            tips.append("Remove spaces or tabs from your password.")
        if not checks_by_name.get("No Repeated Characters"):
            tips.append("Avoid repeating the same character multiple times in a row.")
        if not checks_by_name.get("No Sequential Characters"):
            tips.append("Avoid sequential patterns like 'abc', '123', or 'qwerty'.")
        if not checks_by_name.get("Not a Common Password"):
            tips.append("This password is publicly known - change it immediately!")
        if not checks_by_name.get("Not a Dictionary Word"):
            tips.append("Avoid using a single plain dictionary word - combine multiple unrelated words instead.")

        if not tips:
            tips.append("Excellent! Your password follows all current best practices.")

        return tips
