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


def _max_plaintext_len(public_key):
    # OAEP with SHA-256 overhead is 2*32 + 2 = 66 bytes
    key_bytes = (public_key.key_size + 7) // 8
    return key_bytes - 2 * hashes.SHA256().digest_size - 2


def encrypt_bytes(data, public_key):
    max_len = _max_plaintext_len(public_key)
    chunks = []
    for i in range(0, len(data), max_len):
        chunk = data[i:i + max_len]
        ct = public_key.encrypt(
            chunk,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        chunks.append(ct)
    # store chunk count and sizes as simple framing: 4-byte big-endian length per chunk
    out = bytearray()
    for ct in chunks:
        out.extend(len(ct).to_bytes(4, "big"))
        out.extend(ct)
    return bytes(out)


def decrypt_bytes(data, private_key):
    offset = 0
    res = bytearray()
    while offset < len(data):
        if offset + 4 > len(data):
            raise ValueError("Invalid encrypted data format")
        chunk_len = int.from_bytes(data[offset:offset + 4], "big")
        offset += 4
        if offset + chunk_len > len(data):
            raise ValueError("Invalid encrypted data format")
        ct = data[offset:offset + chunk_len]
        offset += chunk_len
        pt = private_key.decrypt(
            ct,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None,
            ),
        )
        res.extend(pt)
    return bytes(res)


def encrypt_file(input_file, output_file, key_size=2048):
    generate_keys(key_size=key_size)
    public_key = load_public_key()
    with open(input_file, "rb") as f:
        data = f.read()
    start = time.perf_counter()
    encrypted = encrypt_bytes(data, public_key)
    elapsed = time.perf_counter() - start
    with open(output_file, "wb") as f:
        f.write(encrypted)
    return elapsed


def decrypt_file(input_file, output_file=None):
    private_key = load_private_key()
    with open(input_file, "rb") as f:
        data = f.read()
    start = time.perf_counter()
    decrypted = decrypt_bytes(data, private_key)
    elapsed = time.perf_counter() - start
    if output_file:
        with open(output_file, "wb") as f:
            f.write(decrypted)
    return decrypted, elapsed


def interactive():
    while True:
        print("\n=== RSA Encryption/Decryption (Task 2) ===")
        print("1. Generate RSA keys")
        print("2. Encrypt file")
        print("3. Decrypt file")
        print("4. Back/Exit")
        choice = input("Select option: ").strip()
        if choice == "1":
            size = input("Key size (e.g. 2048): ").strip() or "2048"
            priv, pub = generate_keys(key_size=int(size), force=True)
            print(f"Private key: {priv}")
            print(f"Public key:  {pub}")
        elif choice == "2":
            in_file = input("Input plaintext file: ").strip()
            out_file = input("Output encrypted file: ").strip()
            generate_keys()
            elapsed = encrypt_file(in_file, out_file)
            print(f"Encrypted -> {out_file}")
            print(f"Time: {elapsed:.6f} seconds")
        elif choice == "3":
            in_file = input("Input encrypted file: ").strip()
            pt, elapsed = decrypt_file(in_file, None)
            print("Decrypted content:")
            try:
                print(pt.decode("utf-8"))
            except UnicodeDecodeError:
                print(pt)
            print(f"Time: {elapsed:.6f} seconds")
        elif choice == "4":
            break
        else:
            print("Invalid option")


def main():
    parser = argparse.ArgumentParser(description="Task 2: RSA encryption/decryption")
    sub = parser.add_subparsers(dest="command")

    g = sub.add_parser("gen-keys", help="Generate RSA key pair")
    g.add_argument("--bits", type=int, default=2048)
    g.add_argument("--force", action="store_true")

    e = sub.add_parser("encrypt", help="Encrypt a file")
    e.add_argument("--in", dest="in_file", required=True)
    e.add_argument("--out", dest="out_file", required=True)

    d = sub.add_parser("decrypt", help="Decrypt a file")
    d.add_argument("--in", dest="in_file", required=True)
    d.add_argument("--out", dest="out_file")

    args = parser.parse_args()
    if not args.command:
        interactive()
        return

    if args.command == "gen-keys":
        priv, pub = generate_keys(key_size=args.bits, force=args.force)
        print(f"Private key: {priv}")
        print(f"Public key:  {pub}")
    elif args.command == "encrypt":
        generate_keys()
        elapsed = encrypt_file(args.in_file, args.out_file)
        print(f"Encrypted file: {args.out_file}")
        print(f"Elapsed time: {elapsed:.6f} seconds")
    elif args.command == "decrypt":
        pt, elapsed = decrypt_file(args.in_file, args.out_file)
        if args.out_file:
            print(f"Decrypted file: {args.out_file}")
        try:
            print(pt.decode("utf-8"))
        except UnicodeDecodeError:
            import sys
            sys.stdout.buffer.write(pt)
        print(f"Elapsed time: {elapsed:.6f} seconds")


if __name__ == "__main__":
    main()
