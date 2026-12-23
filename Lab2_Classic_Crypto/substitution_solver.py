"""Automatic substitution-cipher breaker using frequency analysis and hill climbing."""
import math
import random
import re
import string
from collections import Counter
from functools import lru_cache
from pathlib import Path

AZ = string.ascii_lowercase
ENGLISH_ORDER = "etaoinshrdlcumwfgypbvkjxqz"


@lru_cache(maxsize=None)
def language_model():
    grams = Counter()
    try:
        from wordfreq import top_n_list, word_frequency

        for word in top_n_list("en", 60000):
            if re.fullmatch(r"[a-z]+", word):
                weight = word_frequency(word, "en")
                padded = f" {word} "
                for index in range(len(padded) - 3):
                    grams[padded[index:index + 4]] += weight
    except ImportError:
        corpus = (
            "the of and to in a is that for it with as was on be by this "
            "had not but from or have an they which you were her she one "
            "there would their we him been has when who will more no if "
            "out so said what up about into than its time only could people "
            "over then also new some other very after because work before "
            "most made through such where our how each well long between "
            "many while under school important state plain text cipher "
            "substitution key message english letter frequency"
        )
        for word in re.findall(r"[a-z]+", corpus):
            padded = f" {word} "
            for index in range(len(padded) - 3):
                grams[padded[index:index + 4]] += 1

    total = sum(grams.values())
    return {gram: math.log10(count / total) for gram, count in grams.items()}


def break_cipher(cipher: str, restarts: int = 20, seed: int = 1):
    """Return a cipher-to-plain key, plaintext, and restart number."""
    rng = random.Random(seed)
    model = language_model()
    floor = -10.0
    clean = " " + " ".join(re.findall(r"[a-z]+", cipher.lower())) + " "
    grams = Counter(clean[index:index + 4] for index in range(len(clean) - 3))

    def score(key):
        table = str.maketrans(AZ, "".join(key))
        return sum(
            count * model.get(gram.translate(table), floor)
            for gram, count in grams.items()
        )

    cipher_frequency = sorted(AZ, key=lambda letter: -cipher.count(letter))
    guessed = dict(zip(cipher_frequency, ENGLISH_ORDER))
    initial_key = [guessed[letter] for letter in AZ]

    best_key = initial_key[:]
    best_score = score(best_key)
    found_at = 0

    for restart in range(restarts):
        key = initial_key[:] if restart == 0 else best_key[:]
        if restart:
            for _ in range(rng.randint(3, 8)):
                first, second = rng.sample(range(26), 2)
                key[first], key[second] = key[second], key[first]

        current_score = score(key)
        improved = True
        while improved:
            improved = False
            pairs = [(i, j) for i in range(26) for j in range(i + 1, 26)]
            rng.shuffle(pairs)
            for first, second in pairs:
                key[first], key[second] = key[second], key[first]
                candidate_score = score(key)
                if candidate_score > current_score + 1e-9:
                    current_score = candidate_score
                    improved = True
                else:
                    key[first], key[second] = key[second], key[first]

        if current_score > best_score + 1e-6:
            best_key = key[:]
            best_score = current_score
            found_at = restart + 1

    mapping = dict(zip(AZ, best_key))
    plaintext = cipher.translate(str.maketrans(AZ, "".join(best_key)))
    return mapping, plaintext, found_at


def report(cipher_path: Path, output_path: Path) -> None:
    cipher = cipher_path.read_text(encoding="utf-8").lower()
    key, plaintext, found_at = break_cipher(cipher)

    words = re.findall(r"[a-z]+", plaintext)
    try:
        from wordfreq import word_frequency

        known_ratio = sum(word_frequency(word, "en") > 0 for word in words) / len(words)
    except ImportError:
        common_words = set(re.findall(r"[a-z]+", (
            "the of and to in a is that for it with as was on be by this "
            "had not but from or have an they which you were her she one "
            "there would their we him been has when who will more no if "
            "out so said what up about into than its time only could people "
        )))
        known_ratio = sum(word in common_words for word in words) / len(words)

    letters = sum(character in AZ for character in cipher)
    frequencies = Counter(character for character in cipher if character in AZ)
    lines = [
        f"Letters in cipher: {letters}",
        f"Best key found at restart: {found_at}",
        f"Words recognised as English: {known_ratio:.1%}",
        "",
        "Cipher letter frequencies:",
        " ".join(
            f"{letter}:{count / letters:.1%}"
            for letter, count in frequencies.most_common()
        ),
        "",
        "Key (cipher -> plain), only letters present in the cipher:",
        " ".join(
            f"{letter}->{key[letter]}"
            for letter in AZ
            if letter in cipher
        ),
        "",
        "Plaintext:",
        plaintext,
    ]
    report_text = "\n".join(lines)
    print(report_text)
    output_path.write_text(report_text, encoding="utf-8")
