"""Task 3: measure corruption propagation across AES modes."""
from common import (
    OUT,
    TEXT,
    crypt,
    flip_one_bit,
    read_file,
    say,
    write_file,
)


def main() -> None:
    write_file(OUT, "plain.txt", TEXT)
    say("Prediction before testing:")
    say("  ECB: entire 16-byte block containing byte 30")
    say("  CBC: that block plus one bit in the next block")
    say("  CFB: corruption affects byte 30 and following bytes")
    say("  OFB: only byte 30")

    for mode in ("ecb", "cbc", "cfb", "ofb"):
        cipher_name = f"aes-128-{mode}"
        crypt(OUT, say, cipher_name, "plain.txt", f"cipher_{mode}.bin")
        cipher = read_file(OUT, f"cipher_{mode}.bin")
        corrupt_cipher = flip_one_bit(cipher, 29)
        write_file(OUT, f"corrupt_{mode}.bin", corrupt_cipher)
        crypt(
            OUT,
            say,
            cipher_name,
            f"corrupt_{mode}.bin",
            f"decrypted_{mode}.txt",
            decrypt=True,
        )
        decrypted = read_file(OUT, f"decrypted_{mode}.txt")
        wrong_bytes = [
            index + 1
            for index, (plain, damaged) in enumerate(zip(TEXT, decrypted))
            if plain != damaged
        ]
        say(
            f"{mode.upper()}: {len(wrong_bytes)} wrong bytes "
            f"{wrong_bytes}; {len(TEXT) - len(wrong_bytes)}/{len(TEXT)} recovered"
        )

    say(
        "ECB and CBC corrupt blocks due to block decryption. "
        "CBC also damages the corresponding bit in the following block. "
        "CFB carries a corrupted ciphertext byte into the feedback register. "
        "OFB uses a keystream independent of ciphertext, so only the flipped byte changes."
    )
    say(
        "Implication: encryption does not provide integrity. "
        "For real systems use authenticated encryption such as AES-GCM."
    )


if __name__ == "__main__":
    main()
