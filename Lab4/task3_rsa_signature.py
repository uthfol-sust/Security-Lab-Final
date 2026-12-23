#!/usr/bin/env python3
import argparse
import os
import time
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization, hashes
from cryptography.hazmat.backends import default_backend

KEY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keys")
PRIVATE_KEY_FILE = os.path.join(KEY_DIR, "rsa_private.pem")
PUBLIC_KEY_FILE = os.path.join(KEY_DIR, "rsa_public.pem")


def ensure_key_dir():
    os.makedirs(KEY_DIR, exist_ok=True)


def generate_keys(key_size=2048, force=False):
    ensure_key_dir()
    if (not force) and os.path.exists(PRIVATE_KEY_FILE) and os.path.exists(PUBLIC_KEY_FILE):
        return PRIVATE_KEY_FILE, PUBLIC_KEY_FILE
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=key_size,
        backend=default_backend(),
    )
    public_key = private_key.public_key()
    with open(PRIVATE_KEY_FILE, "wb") as f:
        f.write(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption(),
            )
        )
    with open(PUBLIC_KEY_FILE, "wb") as f:
        f.write(
            public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo,
            )
        )
    return PRIVATE_KEY_FILE, PUBLIC_KEY_FILE


def load_private_key():
    if not os.path.exists(PRIVATE_KEY_FILE):
        generate_keys()
    with open(PRIVATE_KEY_FILE, "rb") as f:
        return serialization.load_pem_private_key(f.read(), password=None, backend=default_backend())


def load_public_key():
    if not os.path.exists(PUBLIC_KEY_FILE):
        generate_keys()
    with open(PUBLIC_KEY_FILE, "rb") as f:
        return serialization.load_pem_public_key(f.read(), backend=default_backend())


def sign_file(input_file, signature_file):
    private_key = load_private_key()
    with open(input_file, "rb") as f:
        data = f.read()
    start = time.perf_counter()
    signature = private_key.sign(
        data,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH,
        ),
        hashes.SHA256(),
    )
    elapsed = time.perf_counter() - start
    with open(signature_file, "wb") as f:
        f.write(signature)
    return elapsed


def verify_file(input_file, signature_file):
    public_key = load_public_key()
    with open(input_file, "rb") as f:
        data = f.read()
    with open(signature_file, "rb") as f:
        signature = f.read()
    start = time.perf_counter()
    try:
        public_key.verify(
            signature,
            data,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH,
            ),
            hashes.SHA256(),
        )
        valid = True
    except Exception:
        valid = False
    elapsed = time.perf_counter() - start
    return valid, elapsed


def interactive():
    while True:
        print("\n=== RSA Signature (Task 3) ===")
        print("1. Generate RSA keys")
        print("2. Sign file")
        print("3. Verify signature")
        print("4. Back/Exit")
        choice = input("Select option: ").strip()
        if choice == "1":
            size = input("Key size (e.g. 2048): ").strip() or "2048"
            priv, pub = generate_keys(key_size=int(size), force=True)
            print(f"Private key: {priv}")
            print(f"Public key:  {pub}")
        elif choice == "2":
            in_file = input("Input file to sign: ").strip()
            sig_file = input("Output signature file: ").strip()
            generate_keys()
            elapsed = sign_file(in_file, sig_file)
            print(f"Signature saved to: {sig_file}")
            print(f"Time: {elapsed:.6f} seconds")
        elif choice == "3":
            in_file = input("Content file: ").strip()
            sig_file = input("Signature file: ").strip()
            valid, elapsed = verify_file(in_file, sig_file)
            print("Verification:", "VALID" if valid else "INVALID")
            print(f"Time: {elapsed:.6f} seconds")
        elif choice == "4":
            break
        else:
            print("Invalid option")


def main():
    parser = argparse.ArgumentParser(description="Task 3: RSA signature generation and verification")
    sub = parser.add_subparsers(dest="command")

    g = sub.add_parser("gen-keys", help="Generate RSA key pair")
    g.add_argument("--bits", type=int, default=2048)
    g.add_argument("--force", action="store_true")

    s = sub.add_parser("sign", help="Sign a file")
    s.add_argument("--in", dest="in_file", required=True)
    s.add_argument("--sig", dest="sig_file", required=True)

    v = sub.add_parser("verify", help="Verify a signature")
    v.add_argument("--in", dest="in_file", required=True)
    v.add_argument("--sig", dest="sig_file", required=True)

    args = parser.parse_args()
    if not args.command:
        interactive()
        return

    if args.command == "gen-keys":
        priv, pub = generate_keys(key_size=args.bits, force=args.force)
        print(f"Private key: {priv}")
        print(f"Public key:  {pub}")
    elif args.command == "sign":
        generate_keys()
        elapsed = sign_file(args.in_file, args.sig_file)
        print(f"Signature file: {args.sig_file}")
        print(f"Elapsed time: {elapsed:.6f} seconds")
    elif args.command == "verify":
        valid, elapsed = verify_file(args.in_file, args.sig_file)
        print("Verification:", "VALID" if valid else "INVALID")
        print(f"Elapsed time: {elapsed:.6f} seconds")


if __name__ == "__main__":
    main()
