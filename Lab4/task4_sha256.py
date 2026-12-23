#!/usr/bin/env python3
import argparse
import time
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend


def sha256_file(file_path):
    digest = hashes.Hash(hashes.SHA256(), backend=default_backend())
    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(8192)
            if not chunk:
                break
            digest.update(chunk)
    return digest.finalize()


def hash_file(file_path):
    start = time.perf_counter()
    digest = sha256_file(file_path)
    elapsed = time.perf_counter() - start
    return digest.hex(), elapsed


def interactive():
    while True:
        print("\n=== SHA-256 Hashing (Task 4) ===")
        print("1. Hash a file")
        print("2. Back/Exit")
        choice = input("Select option: ").strip()
        if choice == "1":
            in_file = input("Input file: ").strip()
            hex_digest, elapsed = hash_file(in_file)
            print(f"SHA-256: {hex_digest}")
            print(f"Time: {elapsed:.6f} seconds")
        elif choice == "2":
            break
        else:
            print("Invalid option")


def main():
    parser = argparse.ArgumentParser(description="Task 4: SHA-256 hashing of a file")
    parser.add_argument("--in", dest="in_file", help="File to hash")
    args = parser.parse_args()

    if not args.in_file:
        interactive()
        return

    hex_digest, elapsed = hash_file(args.in_file)
    print(f"SHA-256: {hex_digest}")
    print(f"Elapsed time: {elapsed:.6f} seconds")


if __name__ == "__main__":
    main()
