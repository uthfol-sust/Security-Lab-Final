#!/usr/bin/env python3
import argparse
import os
import time
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend

KEY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keys")
AES_128_KEY_FILE = os.path.join(KEY_DIR, "aes_128.key")
AES_256_KEY_FILE = os.path.join(KEY_DIR, "aes_256.key")
AES_IV_FILE = os.path.join(KEY_DIR, "aes_{mode}.iv")


def ensure_key_dir():
    os.makedirs(KEY_DIR, exist_ok=True)


def key_path(bits):
    if bits == 128:
        return AES_128_KEY_FILE
    if bits == 256:
        return AES_256_KEY_FILE
    raise ValueError("Key size must be 128 or 256 bits")


def generate_key(bits, force=False):
    ensure_key_dir()
    path = key_path(bits)
    if os.path.exists(path) and not force:
        return path
    key = os.urandom(bits // 8)
    with open(path, "wb") as f:
        f.write(key)
    return path


def load_key(bits):
    path = key_path(bits)
    if not os.path.exists(path):
        path = generate_key(bits)
    with open(path, "rb") as f:
        key = f.read()
    expected = bits // 8
    if len(key) != expected:
        raise ValueError(f"Invalid key length in {path}: expected {expected} bytes")
    return key


def get_iv(mode_name, force_new=False):
    ensure_key_dir()
    path = AES_IV_FILE.format(mode=mode_name.lower())
    if mode_name.upper() == "ECB":
        return None
    if os.path.exists(path) and not force_new:
        with open(path, "rb") as f:
            iv = f.read()
        if len(iv) == 16:
            return iv
    iv = os.urandom(16)
    with open(path, "wb") as f:
        f.write(iv)
    return iv


def make_cipher(key, mode_name, iv=None):
    mode_name = mode_name.upper()
    if mode_name == "ECB":
        mode = modes.ECB()
    elif mode_name == "CBC":
        if iv is None:
            raise ValueError("CBC mode requires an IV")
        mode = modes.CBC(iv)
    elif mode_name == "CFB":
        if iv is None:
            raise ValueError("CFB mode requires an IV")
        mode = modes.CFB(iv)
    else:
        raise ValueError("Mode must be ECB, CBC, or CFB")
    return Cipher(algorithms.AES(key), mode, backend=default_backend())


def encrypt_bytes(data, key, mode_name):
    iv = get_iv(mode_name, force_new=True)
    cipher = make_cipher(key, mode_name, iv)
    encryptor = cipher.encryptor()
    if mode_name.upper() == "CFB":
        ct = encryptor.update(data) + encryptor.finalize()
    else:
        padder = padding.PKCS7(128).padder()
        padded = padder.update(data) + padder.finalize()
        ct = encryptor.update(padded) + encryptor.finalize()
    return ct


def decrypt_bytes(data, key, mode_name):
    iv = get_iv(mode_name, force_new=False)
    cipher = make_cipher(key, mode_name, iv)
    decryptor = cipher.decryptor()
    if mode_name.upper() == "CFB":
        return decryptor.update(data) + decryptor.finalize()
    padded = decryptor.update(data) + decryptor.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    return unpadder.update(padded) + unpadder.finalize()


def encrypt_file(input_file, output_file, bits, mode_name):
    key = load_key(bits)
    with open(input_file, "rb") as f:
        data = f.read()
    start = time.perf_counter()
    ct = encrypt_bytes(data, key, mode_name)
    elapsed = time.perf_counter() - start
    with open(output_file, "wb") as f:
        f.write(ct)
    return elapsed


def decrypt_file(input_file, output_file=None, bits=128, mode_name="CBC"):
    key = load_key(bits)
    with open(input_file, "rb") as f:
        data = f.read()
    start = time.perf_counter()
    pt = decrypt_bytes(data, key, mode_name)
    elapsed = time.perf_counter() - start
    if output_file:
        with open(output_file, "wb") as f:
            f.write(pt)
    return pt, elapsed


def interactive():
    while True:
        print("\n=== AES (Task 1) ===")
        print("1. Generate AES-128 key")
        print("2. Generate AES-256 key")
        print("3. Encrypt file")
        print("4. Decrypt file")
        print("5. Back/Exit")
        choice = input("Select option: ").strip()
        if choice == "1":
            path = generate_key(128, force=True)
            print(f"Generated AES-128 key: {path}")
        elif choice == "2":
            path = generate_key(256, force=True)
            print(f"Generated AES-256 key: {path}")
        elif choice == "3":
            in_file = input("Input plaintext file: ").strip()
            out_file = input("Output encrypted file: ").strip()
            bits = int(input("Key size (128/256): ").strip())
            mode_name = input("Mode (ECB/CBC/CFB): ").strip().upper()
            generate_key(bits)
            elapsed = encrypt_file(in_file, out_file, bits, mode_name)
            print(f"Encrypted -> {out_file}")
            print(f"Time: {elapsed:.6f} seconds")
        elif choice == "4":
            in_file = input("Input encrypted file: ").strip()
            bits = int(input("Key size (128/256): ").strip())
            mode_name = input("Mode (ECB/CBC/CFB): ").strip().upper()
            pt, elapsed = decrypt_file(in_file, None, bits, mode_name)
            print("Decrypted content:")
            try:
                print(pt.decode("utf-8"))
            except UnicodeDecodeError:
                print(pt)
            print(f"Time: {elapsed:.6f} seconds")
        elif choice == "5":
            break
        else:
            print("Invalid option")


def main():
    parser = argparse.ArgumentParser(description="Task 1: AES encryption/decryption (128/256, ECB/CBC)")
    sub = parser.add_subparsers(dest="command")

    g = sub.add_parser("gen-key", help="Generate AES key")
    g.add_argument("--bits", type=int, choices=[128, 256], required=True)
    g.add_argument("--force", action="store_true")

    e = sub.add_parser("encrypt", help="Encrypt a file")
    e.add_argument("--in", dest="in_file", required=True)
    e.add_argument("--out", dest="out_file", required=True)
    e.add_argument("--bits", type=int, choices=[128, 256], default=128)
    e.add_argument("--mode", choices=["ECB", "CBC", "CFB", "ecb", "cbc", "cfb"], default="CBC")

    d = sub.add_parser("decrypt", help="Decrypt a file")
    d.add_argument("--in", dest="in_file", required=True)
    d.add_argument("--out", dest="out_file")
    d.add_argument("--bits", type=int, choices=[128, 256], default=128)
    d.add_argument("--mode", choices=["ECB", "CBC", "CFB", "ecb", "cbc", "cfb"], default="CBC")

    args = parser.parse_args()
    if not args.command:
        interactive()
        return

    if args.command == "gen-key":
        path = generate_key(args.bits, force=args.force)
        print(path)
    elif args.command == "encrypt":
        generate_key(args.bits)
        elapsed = encrypt_file(args.in_file, args.out_file, args.bits, args.mode.upper())
        print(f"Encrypted file: {args.out_file}")
        print(f"Elapsed time: {elapsed:.6f} seconds")
    elif args.command == "decrypt":
        pt, elapsed = decrypt_file(args.in_file, args.out_file, args.bits, args.mode.upper())
        if args.out_file:
            print(f"Decrypted file: {args.out_file}")
        try:
            print(pt.decode("utf-8"))
        except UnicodeDecodeError:
            sys.stdout.buffer.write(pt)
        print(f"Elapsed time: {elapsed:.6f} seconds")


if __name__ == "__main__":
    import sys
    main()
