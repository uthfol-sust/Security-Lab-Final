"""Task 7: flip one input bit and observe the hash avalanche effect."""
from common import (
    OUT,
    TEXT,
    flip_one_bit,
    run_openssl,
    say,
    write_file,
)


def digest(algorithm: str, filename: str) -> str:
    output = run_openssl(
        OUT,
        say,
        "dgst",
        f"-{algorithm}",
        filename,
    )
    return output.decode("utf-8").strip().split()[-1]


def main() -> None:
    write_file(OUT, "plain.txt", TEXT)
    write_file(OUT, "flipped.txt", flip_one_bit(TEXT, 0, 0))

    for algorithm in ("md5", "sha256"):
        hash_one = digest(algorithm, "plain.txt")
        hash_two = digest(algorithm, "flipped.txt")
        bit_count = len(hash_one) * 4
        differing_bits = (
            int(hash_one, 16) ^ int(hash_two, 16)
        ).bit_count()
        same_bits = bit_count - differing_bits
        say(f"{algorithm.upper()} H1: {hash_one}")
        say(f"{algorithm.upper()} H2: {hash_two}")
        say(
            f"{algorithm.upper()}: {same_bits}/{bit_count} matching bits "
            f"({same_bits / bit_count:.1%}); "
            f"{differing_bits} differing bits"
        )

    say(
        "H1 and H2 are not visibly similar; approximately half of the output "
        "bits are expected to match by chance, demonstrating the avalanche effect."
    )


if __name__ == "__main__":
    main()
