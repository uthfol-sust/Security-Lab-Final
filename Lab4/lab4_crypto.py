#!/usr/bin/env python3
"""
CSE 478 - Lab 4: Programming Symmetric & Asymmetric Crypto

Single program providing:
- AES encryption/decryption (128/256-bit, ECB/CBC)
- RSA encryption/decryption
- RSA signature generation/verification
- SHA-256 hashing
- Execution-time measurement for AES/RSA operations

Uses the 'cryptography' package.
"""

import argparse
import os
import sys
import time

try:
    from task1_aes import generate_key as aes_generate_key, encrypt_file as aes_encrypt_file, decrypt_file as aes_decrypt_file
    from task2_rsa import generate_keys as rsa_generate_keys, encrypt_file as rsa_encrypt_file, decrypt_file as rsa_decrypt_file
    from task3_rsa_signature import sign_file as rsa_sign_file, verify_file as rsa_verify_file
    from task4_sha256 import hash_file as sha256_hash_file
except ImportError:
    from Lab4.task1_aes import generate_key as aes_generate_key, encrypt_file as aes_encrypt_file, decrypt_file as aes_decrypt_file
    from Lab4.task2_rsa import generate_keys as rsa_generate_keys, encrypt_file as rsa_encrypt_file, decrypt_file as rsa_decrypt_file
    from Lab4.task3_rsa_signature import sign_file as rsa_sign_file, verify_file as rsa_verify_file
    from Lab4.task4_sha256 import hash_file as sha256_hash_file


def prompt(msg, default=None):
    if default is None:
        return input(msg).strip()
    val = input(f"{msg} [{default}]: ").strip()
    return val if val else default


def menu():
    while True:
        print("\n==============================================")
        print(" CSE478 Lab 4 - Crypto Toolkit")
        print("==============================================")
        print("1. AES - Generate Key")
        print("2. AES - Encrypt File")
        print("3. AES - Decrypt File")
        print("4. RSA - Generate Key Pair")
        print("5. RSA - Encrypt File")
        print("6. RSA - Decrypt File")
        print("7. RSA - Sign File")
        print("8. RSA - Verify Signature")
        print("9. SHA-256 - Hash File")
        print("10. Timing - Measure AES/RSA execution time")
        print("0. Exit")
        choice = prompt("Select option: ")

        try:
            if choice == "1":
                bits = int(prompt("Key size (128/256)", "128"))
                path = aes_generate_key(bits, force=True)
                print(f"AES-{bits} key generated: {path}")

            elif choice == "2":
                in_file = prompt("Input plaintext file")
                out_file = prompt("Output encrypted file", in_file + ".enc")
                bits = int(prompt("Key size (128/256)", "128"))
                mode = prompt("Mode (ECB/CBC/CFB)", "CFB").upper()
                aes_generate_key(bits)
                elapsed = aes_encrypt_file(in_file, out_file, bits, mode)
                print(f"Encrypted -> {out_file}")
                print(f"Execution time: {elapsed:.6f} s")

            elif choice == "3":
                in_file = prompt("Input encrypted file")
                bits = int(prompt("Key size (128/256)", "128"))
                mode = prompt("Mode (ECB/CBC/CFB)", "CFB").upper()
                show = prompt("Save decrypted to file? (y/n)", "n").lower()
                out_file = prompt("Output decrypted file", in_file + ".dec") if show == "y" else None
                pt, elapsed = aes_decrypt_file(in_file, out_file, bits, mode)
                print("Decrypted content:")
                try:
                    print(pt.decode("utf-8"))
                except UnicodeDecodeError:
                    sys.stdout.buffer.write(pt + b"\n")
                if out_file:
                    print(f"Saved -> {out_file}")
                print(f"Execution time: {elapsed:.6f} s")

            elif choice == "4":
                bits = int(prompt("RSA key size", "2048"))
                priv, pub = rsa_generate_keys(key_size=bits, force=True)
                print(f"Private key: {priv}")
                print(f"Public key:  {pub}")

            elif choice == "5":
                in_file = prompt("Input plaintext file")
                out_file = prompt("Output encrypted file", in_file + ".rsa.enc")
                rsa_generate_keys()
                elapsed = rsa_encrypt_file(in_file, out_file)
                print(f"Encrypted -> {out_file}")
                print(f"Execution time: {elapsed:.6f} s")

            elif choice == "6":
                in_file = prompt("Input encrypted file")
                show = prompt("Save decrypted to file? (y/n)", "n").lower()
                out_file = prompt("Output decrypted file", in_file + ".dec") if show == "y" else None
                pt, elapsed = rsa_decrypt_file(in_file, out_file)
                print("Decrypted content:")
                try:
                    print(pt.decode("utf-8"))
                except UnicodeDecodeError:
                    sys.stdout.buffer.write(pt + b"\n")
                if out_file:
                    print(f"Saved -> {out_file}")
                print(f"Execution time: {elapsed:.6f} s")

            elif choice == "7":
                in_file = prompt("Input file to sign")
                sig_file = prompt("Output signature file", in_file + ".sig")
                rsa_generate_keys()
                elapsed = rsa_sign_file(in_file, sig_file)
                print(f"Signature saved -> {sig_file}")
                print(f"Execution time: {elapsed:.6f} s")

            elif choice == "8":
                in_file = prompt("Content file")
                sig_file = prompt("Signature file")
                valid, elapsed = rsa_verify_file(in_file, sig_file)
                print("Verification:", "VALID" if valid else "INVALID")
                print(f"Execution time: {elapsed:.6f} s")

            elif choice == "9":
                in_file = prompt("Input file")
                digest, elapsed = sha256_hash_file(in_file)
                print(f"SHA-256: {digest}")
                print(f"Execution time: {elapsed:.6f} s")

            elif choice == "10":
                print("Running timing measurements (this may take a while for large RSA keys)...")
                # Run task5 as a script for full output/plot
                import subprocess
                script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "task5_timing.py")
                subprocess.run([sys.executable, script], check=False)

            elif choice == "0":
                print("Bye.")
                break
            else:
                print("Invalid option.")
        except Exception as e:
            print(f"Error: {e}")


def main():
    parser = argparse.ArgumentParser(description="CSE478 Lab 4 - Symmetric & Asymmetric Crypto")
    parser.add_argument("--menu", action="store_true", help="Launch interactive menu (default)")
    args, _ = parser.parse_known_args()
    # Default to menu for the single-program requirement
    menu()


if __name__ == "__main__":
    main()
