"""Task 6: HMAC-MD5, HMAC-SHA1, and HMAC-SHA256."""
import hmac

from common import OUT, TEXT, run_openssl, say, write_file


def main() -> None:
    write_file(OUT, "plain.txt", TEXT)
    for algorithm in ("md5", "sha1", "sha256"):
        for key in ("k", "abcdefg", "x" * 100):
            output = run_openssl(
                OUT,
                say,
                "dgst",
                f"-{algorithm}",
                "-hmac",
                key,
                "plain.txt",
            )
            openssl_value = output.decode("utf-8").strip().split()[-1]
            python_value = hmac.new(
                key.encode("utf-8"),
                TEXT,
                algorithm,
            ).hexdigest()
            assert openssl_value == python_value
            say(
                f"HMAC-{algorithm.upper()} key_length={len(key)}: "
                f"{openssl_value}"
            )

    say(
        "HMAC has no fixed-size key requirement. OpenSSL/Python agree for short, "
        "medium, and 100-byte keys. Keys longer than the hash block are hashed; "
        "short keys are padded. Use a high-entropy key of at least the digest size."
    )


if __name__ == "__main__":
    main()
