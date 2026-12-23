"""Checkpoint 1: break the Caesar cipher by testing all 26 keys."""
import string

CIPHER = "odroboewscdrolocdcwkbdmyxdbkmdzvkdpybwyeddrobo"
ENGLISH_FREQUENCIES = (
    8.05, 1.67, 2.23, 5.10, 12.22, 2.14, 2.30, 6.62,
    6.28, 0.19, 0.95, 4.08, 2.33, 6.95, 7.63, 1.66,
    0.06, 5.29, 6.02, 9.67, 2.92, 0.82, 2.60, 0.11,
    2.04, 0.06,
)


def shift(text: str, key: int) -> str:
    """Decrypt text by moving each alphabetic letter back by key."""
    return text.translate(
        str.maketrans(
            string.ascii_lowercase,
            string.ascii_lowercase[-key:] + string.ascii_lowercase[:-key],
        )
    )


def chi_squared(text: str) -> float:
    letters = [character for character in text.lower() if character in string.ascii_lowercase]
    letter_count = len(letters)
    if letter_count == 0:
        return float("inf")

    expected_by_letter = {
        letter: letter_count * frequency / 100
        for letter, frequency in zip(string.ascii_lowercase, ENGLISH_FREQUENCIES)
    }
    observed_by_letter = {letter: letters.count(letter) for letter in string.ascii_lowercase}

    return sum(
        (observed_by_letter[letter] - expected) ** 2 / expected
        for letter, expected in expected_by_letter.items()
    )


def break_caesar(cipher: str) -> tuple[int, str]:
    candidates = [(chi_squared(shift(cipher, key)), key) for key in range(26)]
    _, best_key = min(candidates)
    return best_key, shift(cipher, best_key)


def main() -> None:
    for key in range(26):
        print(f"key {key:2d}: {shift(CIPHER, key)}")

    key, plaintext = break_caesar(CIPHER)
    print(f"\nBest key (lowest chi-squared): {key}")
    print(f"Plaintext: {plaintext}")

    reencrypted = shift(plaintext, 26 - key)
    assert reencrypted == CIPHER, "Re-encryption verification failed"
    print("Verified: re-encrypting reproduces the cipher.")


if __name__ == "__main__":
    main()
