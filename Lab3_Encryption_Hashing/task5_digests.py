"""Task 5: generate and compare message digests."""
from common import OUT, TEXT, run_openssl, say, write_file


def digest(algorithm: str) -> str:
    output = run_openssl(
        OUT,
        say,
        "dgst",
        f"-{algorithm}",
        "plain.txt",
    )
    return output.decode("utf-8").strip().split()[-1]


def main() -> None:
    write_file(OUT, "plain.txt", TEXT)
    for algorithm in ("md5", "sha1", "sha256", "sha512"):
        value = digest(algorithm)
        say(f"{algorithm.upper()}: {value} ({len(value) * 4} bits)")

    say(
        "Observation: a digest is deterministic and fixed-length. "
        "MD5 and SHA-1 are not collision-resistant for modern security use."
    )


if __name__ == "__main__":
    main()
