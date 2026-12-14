import random
from pathlib import Path

STAGES: list[str] = [
    """
      +---+
      |   |
          |
          |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
          |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
      |   |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|   |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
     /    |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
     / \\  |
          |
    =========
    """,
]

DIFFICULTY_RULES: dict[str, tuple[int, int]] = {
    "easy": (4, 5),
    "medium": (6, 8),
    "hard": (9, 14),
}


def load_words(filepath: str = "words.txt") -> list[str]:
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Word list not found at {path.resolve()}")

    words: list[str] = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            cleaned = line.strip().lower()
            if cleaned.isalpha():
                words.append(cleaned)
    return words


def choose_difficulty(words: list[str]) -> tuple[str, list[str]]:
    while True:
        choice = input("Choose difficulty (easy / medium / hard): ").strip().lower()
        if choice not in DIFFICULTY_RULES:
            print("Invalid choice. Type 'easy', 'medium', or 'hard'.")
            continue

        min_len, max_len = DIFFICULTY_RULES[choice]
        filtered = [w for w in words if min_len <= len(w) <= max_len]
        if filtered:
            return choice, filtered
        print(f"No words found for {choice} ({min_len}-{max_len} letters). Pick another mode.")


def render_board(secret: str, guessed: set[str], wrong_guesses: int, max_attempts: int) -> str:
    stage_index = min(wrong_guesses, len(STAGES) - 1)
    masked = " ".join(ch if ch in guessed else "_" for ch in secret)
    guessed_str = ", ".join(sorted(guessed)) if guessed else "none"
    remaining = max_attempts - wrong_guesses

    return (
        f"{STAGES[stage_index]}\n"
        f"Word: {masked}\n"
        f"Lives left: {remaining}/{max_attempts}\n"
        f"Guessed letters: {guessed_str}"
    )


def play_round(words: list[str], difficulty: str) -> None:
    secret = random.choice(words)
    guessed: set[str] = set()
    max_attempts = len(STAGES) - 1
    wrong_guesses = 0

    print(f"\nStarting {difficulty.capitalize()} mode! Word length: {len(secret)} letters.")

    while wrong_guesses < max_attempts:
        print(render_board(secret, guessed, wrong_guesses, max_attempts))

        if all(ch in guessed for ch in secret):
            print(f"\nVictory! You solved '{secret}'.")
            return

        guess = input("Enter a letter: ").strip().lower()
        if len(guess) != 1 or not guess.isalpha():
            print("Please enter a single alphabetic letter (a-z).")
            continue

        if guess in guessed:
            print(f"You already guessed '{guess}'.")
            continue

        guessed.add(guess)
        if guess in secret:
            print(f"Nice hit! '{guess}' is in the word.")
        else:
            wrong_guesses += 1
            print(f"Miss! '{guess}' is not in the word.")

    print(render_board(secret, guessed, wrong_guesses, max_attempts))
    print(f"\nGame over! The word was '{secret}'.")


def main() -> None:
    all_words = load_words("words.txt")
    while True:
        difficulty, pool = choose_difficulty(all_words)
        play_round(pool, difficulty)
        replay = input("\nPlay again? (y/n): ").strip().lower()
        if replay not in {"y", "yes"}:
            print("Thanks for playing!")
            break


if __name__ == "__main__":
    main()