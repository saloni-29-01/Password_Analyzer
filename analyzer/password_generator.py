"""
password_generator.py
----------------------
Generates strong, random passwords.

Uses Python's built-in `secrets` module (NOT `random`) because `secrets`
is specifically designed for generating cryptographically strong random
values suitable for passwords, tokens, and security-sensitive purposes.
This keeps the project fully offline and free of any external or paid
dependencies.
"""

import secrets
import string
from dataclasses import dataclass


@dataclass
class GeneratorOptions:
    """Holds the user's chosen options for password generation.

    Attributes:
        length: Desired password length (8-32).
        use_uppercase: Include A-Z characters.
        use_lowercase: Include a-z characters.
        use_digits: Include 0-9 characters.
        use_symbols: Include special/symbol characters.
    """
    length: int = 16
    use_uppercase: bool = True
    use_lowercase: bool = True
    use_digits: bool = True
    use_symbols: bool = True


class PasswordGenerator:
    """Generates a random password based on GeneratorOptions.

    Usage:
        generator = PasswordGenerator()
        password = generator.generate(GeneratorOptions(length=20))
    """

    # Curated symbol set - avoids characters that are visually confusing
    # (like backticks or backslashes) but still offers strong variety.
    SYMBOLS = "!@#$%^&*()-_=+[]{};:,.<>?"

    MIN_LENGTH = 8
    MAX_LENGTH = 32

    def generate(self, options: GeneratorOptions) -> str:
        """Generates a random password satisfying `options`.

        Args:
            options: A GeneratorOptions instance describing length and
                      which character categories to include.

        Returns:
            A randomly generated password string.

        Raises:
            ValueError: If length is out of range, or if no character
                        category was selected.
        """
        if not (self.MIN_LENGTH <= options.length <= self.MAX_LENGTH):
            raise ValueError(
                f"Length must be between {self.MIN_LENGTH} and {self.MAX_LENGTH}."
            )

        # Build the pool of allowed characters and track one "required"
        # character from each selected category so the result is
        # guaranteed to contain at least one of each (avoids the case
        # where pure randomness happens to skip a whole category).
        pools = []
        required_chars = []

        if options.use_uppercase:
            pools.append(string.ascii_uppercase)
            required_chars.append(secrets.choice(string.ascii_uppercase))
        if options.use_lowercase:
            pools.append(string.ascii_lowercase)
            required_chars.append(secrets.choice(string.ascii_lowercase))
        if options.use_digits:
            pools.append(string.digits)
            required_chars.append(secrets.choice(string.digits))
        if options.use_symbols:
            pools.append(self.SYMBOLS)
            required_chars.append(secrets.choice(self.SYMBOLS))

        if not pools:
            raise ValueError("Select at least one character category.")

        full_pool = "".join(pools)

        # Fill the remaining length with random choices from the
        # combined pool, then prepend our "guaranteed" characters.
        remaining_length = options.length - len(required_chars)
        random_chars = [secrets.choice(full_pool) for _ in range(remaining_length)]

        password_chars = required_chars + random_chars

        # Shuffle so the guaranteed characters aren't predictably placed
        # at the start of the password. secrets has no shuffle, so we
        # implement a Fisher-Yates shuffle using secrets.randbelow().
        for i in range(len(password_chars) - 1, 0, -1):
            j = secrets.randbelow(i + 1)
            password_chars[i], password_chars[j] = password_chars[j], password_chars[i]

        return "".join(password_chars)
