"""Task 1: AES encryption and decryption using modes and key sizes."""
from common import (
    KEY_128,
    KEY_192,
    KEY_256,
    OUT,
    TEXT,
    crypt,
    read_file,
    say,
    write_file,
)


def main() -> None:
    write_file(OUT, "plain.txt", TEXT)

    for mode in ("cbc", "cfb", "ofb"):
        cipher_name = "aes-128-" + mode
        crypt(OUT, say, cipher_name, "plain.txt", f"cipher_{mode}.bin")
        crypt(
            OUT,
            say,
            cipher_name,
            f"cipher_{mode}.bin",
            f"decrypted_{mode}.txt",
            decrypt=True,
        )
        decrypted = read_file(OUT, f"decrypted_{mode}.txt")
        assert decrypted == TEXT
        say(f"AES-128-{mode.upper()}: encryption/decryption verified")

    for cipher_name, key in (
        ("aes-128-cbc", KEY_128),
        ("aes-192-cbc", KEY_192),
        ("aes-256-cbc", KEY_256),
    ):
        suffix = cipher_name.replace("-", "_")
        crypt(
            OUT,
            say,
            cipher_name,
            "plain.txt",
            f"cipher_{suffix}.bin",
            key=key,
        )
        say(f"{cipher_name.upper()}: alternate AES key size generated")


if __name__ == "__main__":
    main()
