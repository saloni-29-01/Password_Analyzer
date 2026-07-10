"""
wordlists.py
------------
Static reference data used by PasswordAnalyzer to detect weak passwords.

Two lists are provided:

1. COMMON_PASSWORDS
   A curated list of passwords that appear extremely frequently in
   real-world password breach dumps (e.g. "123456", "password",
   "qwerty"). If a user's password matches one of these (case-insensitive),
   it is considered critically weak regardless of length or symbols used.

2. DICTIONARY_WORDS
   A small sample of common English dictionary words. Passwords built
   from a single plain dictionary word (e.g. "sunshine", "elephant")
   are much easier to crack than random strings, because attackers run
   "dictionary attacks" using huge word lists.

NOTE: These lists are intentionally kept small and self-contained so
that the project has NO external dependencies and works fully offline
with no internet access or paid API calls required. In a production
tool you would typically load much larger lists from a text file.
"""

# A representative sample of the most commonly breached / reused passwords.
# Stored in lowercase since we always compare using .lower().
COMMON_PASSWORDS = {
    "123456", "123456789", "12345678", "12345", "1234567", "password",
    "password1", "password123", "qwerty", "qwerty123", "letmein",
    "welcome", "welcome1", "admin", "admin123", "iloveyou", "monkey",
    "dragon", "football", "baseball", "master", "shadow", "superman",
    "trustno1", "sunshine", "princess", "abc123", "abcd1234", "111111",
    "000000", "123123", "1q2w3e4r", "1qaz2wsx", "zaq12wsx", "asdfgh",
    "asdf1234", "qazwsx", "starwars", "whatever", "hello", "hello123",
    "freedom", "666666", "7777777", "letmein123", "passw0rd", "p@ssw0rd",
    "changeme", "root", "toor", "guest", "test", "test123", "user",
    "login", "access", "flower", "summer", "winter2023", "winter2024",
    "spring2023", "autumn", "michael", "jennifer", "jordan23", "harley",
    "ranger", "buster", "soccer", "hockey", "killer", "george",
    "computer", "internet", "servera", "mustang", "tigger", "charlie",
    "andrew", "matthew", "michelle", "chelsea", "amanda", "biteme",
    "hunter", "fuckyou", "trustno1", "batman", "thomas", "robert",
    "anthony", "cookie", "pepper", "banana", "orange1", "purple1",
}

# A small sample dictionary of everyday English words. Real dictionary
# attacks use lists containing hundreds of thousands of words - this is
# a representative subset for demonstration and educational purposes.
DICTIONARY_WORDS = {
    "love", "money", "freedom", "summer", "winter", "spring", "autumn",
    "secret", "master", "shadow", "hello", "world", "computer", "internet",
    "sunshine", "flower", "ocean", "mountain", "river", "forest", "dragon",
    "tiger", "eagle", "wolf", "phoenix", "thunder", "lightning", "storm",
    "diamond", "silver", "golden", "crystal", "angel", "heaven", "paradise",
    "friend", "family", "happy", "smile", "dream", "hope", "peace", "trust",
    "power", "strong", "brave", "hero", "legend", "victory", "champion",
    "warrior", "knight", "wizard", "magic", "mystery", "adventure",
    "journey", "destiny", "future", "forever", "always", "never", "welcome",
    "school", "college", "student", "teacher", "doctor", "engineer",
    "musician", "artist", "writer", "reader", "gamer", "player", "winner",
    "leader", "captain", "soldier", "pirate", "ninja", "samurai", "cricket",
    "football", "basketball", "baseball", "tennis", "hockey", "chicken",
    "elephant", "giraffe", "penguin", "dolphin", "butterfly", "rainbow",
}
