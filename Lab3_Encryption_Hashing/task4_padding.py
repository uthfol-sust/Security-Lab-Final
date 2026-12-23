"""Task 4: compare padding behavior for four AES modes."""
from common import OUT, crypt, read_file, say, write_file


def main() -> None:
    plaintext = b"0123456789ABCDEFGHIJ"
    write_file(OUT, "plain.txt", plaintext)

    sizes = {}
    for mode in ("ecb", "cbc", "cfb", "ofb"):
        cipher_name = f"aes-128-{mode}"
        crypt(OUT, say, cipher_name, "plain.txt", f"cipher_{mode}.bin")
        size = len(read_file(OUT, f"cipher_{mode}.bin"))
        sizes[mode] = size
        say(
            f"{mode.upper()}: plaintext {len(plaintext)} bytes "
            f"-> ciphertext {size} bytes"
        )

    assert sizes == {"ecb": 32, "cbc": 32, "cfb": 20, "ofb": 20}

    crypt(
        OUT,
        say,
        "aes-128-cbc",
        "cipher_cbc.bin",
        "padded.txt",
        decrypt=True,
        extra_arguments=("-nopad",),
    )
    padding = read_file(OUT, "padded.txt")[len(plaintext):]
    assert padding == bytes([12]) * 12
    say("CBC PKCS#7 padding bytes: " + padding.hex(" "))
    say(
        "ECB and CBC use block padding because they process fixed 16-byte blocks. "
        "CFB and OFB use the block cipher as a keystream generator, "
        "so the ciphertext length equals the plaintext length and no padding is added."
    )


if __name__ == "__main__":
    main()
