#!/usr/bin/env python3
import argparse
import os
import time
import csv
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding, hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding as asym_padding
from cryptography.hazmat.backends import default_backend


def aes_encrypt_decrypt_time(key_bits, data):
    key = os.urandom(key_bits // 8)
    iv = os.urandom(16)
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())

    padder = padding.PKCS7(128).padder()
    padded = padder.update(data) + padder.finalize()

    start = time.perf_counter()
    encryptor = cipher.encryptor()
    ct = encryptor.update(padded) + encryptor.finalize()
    enc_time = time.perf_counter() - start

    cipher2 = Cipher(algorithms.AES(key), modes.CBC(iv), backend=default_backend())
    start = time.perf_counter()
    decryptor = cipher2.decryptor()
    padded_back = decryptor.update(ct) + decryptor.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    _ = unpadder.update(padded_back) + unpadder.finalize()
    dec_time = time.perf_counter() - start
    return enc_time, dec_time


def rsa_encrypt_decrypt_time(key_bits, data):
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=key_bits, backend=default_backend())
    public_key = private_key.public_key()

    max_len = (public_key.key_size + 7) // 8 - 2 * hashes.SHA256().digest_size - 2
    chunk = data[:max_len]

    start = time.perf_counter()
    ct = public_key.encrypt(
        chunk,
        asym_padding.OAEP(mgf=asym_padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
    )
    enc_time = time.perf_counter() - start

    start = time.perf_counter()
    _ = private_key.decrypt(
        ct,
        asym_padding.OAEP(mgf=asym_padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None),
    )
    dec_time = time.perf_counter() - start
    return enc_time, dec_time


def measure_aes(bits_list, data_size=1024, repeats=5):
    data = os.urandom(data_size)
    results = []
    for bits in bits_list:
        enc_total = dec_total = 0.0
        for _ in range(repeats):
            e, d = aes_encrypt_decrypt_time(bits, data)
            enc_total += e
            dec_total += d
        results.append({
            "algorithm": "AES",
            "bits": bits,
            "encrypt_avg_s": enc_total / repeats,
            "decrypt_avg_s": dec_total / repeats,
        })
    return results


def measure_rsa(bits_list, data_size=32, repeats=3):
    data = os.urandom(data_size)
    results = []
    for bits in bits_list:
        enc_total = dec_total = 0.0
        for _ in range(repeats):
            e, d = rsa_encrypt_decrypt_time(bits, data)
            enc_total += e
            dec_total += d
        results.append({
            "algorithm": "RSA",
            "bits": bits,
            "encrypt_avg_s": enc_total / repeats,
            "decrypt_avg_s": dec_total / repeats,
        })
    return results


def print_results(results):
    print(f"{'Algo':<6}{'Bits':<8}{'Encrypt (s)':<16}{'Decrypt (s)':<16}")
    print("-" * 46)
    for r in results:
        print(f"{r['algorithm']:<6}{r['bits']:<8}{r['encrypt_avg_s']:<16.8f}{r['decrypt_avg_s']:<16.8f}")


def save_csv(results, out_file):
    with open(out_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["algorithm", "bits", "encrypt_avg_s", "decrypt_avg_s"])
        writer.writeheader()
        writer.writerows(results)


def plot_results(results, out_file="timing_plot.png"):
    try:
        import matplotlib.pyplot as plt
    except Exception as e:
        print(f"matplotlib not available, skipping plot: {e}")
        return None

    aes = [r for r in results if r["algorithm"] == "AES"]
    rsa = [r for r in results if r["algorithm"] == "RSA"]

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    if aes:
        x = [r["bits"] for r in aes]
        axes[0].plot(x, [r["encrypt_avg_s"] for r in aes], marker="o", label="Encrypt")
        axes[0].plot(x, [r["decrypt_avg_s"] for r in aes], marker="o", label="Decrypt")
        axes[0].set_title("AES Execution Time vs Key Size")
        axes[0].set_xlabel("Key size (bits)")
        axes[0].set_ylabel("Time (seconds)")
        axes[0].set_xticks(x)
        axes[0].legend()
        axes[0].grid(True, alpha=0.3)

    if rsa:
        x = [r["bits"] for r in rsa]
        axes[1].plot(x, [r["encrypt_avg_s"] for r in rsa], marker="o", label="Encrypt")
        axes[1].plot(x, [r["decrypt_avg_s"] for r in rsa], marker="o", label="Decrypt")
        axes[1].set_title("RSA Execution Time vs Key Size")
        axes[1].set_xlabel("Key size (bits)")
        axes[1].set_ylabel("Time (seconds)")
        axes[1].set_xticks(x)
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)

    plt.tight_layout()
    plt.savefig(out_file, dpi=150)
    plt.close()
    return out_file


def main():
    parser = argparse.ArgumentParser(description="Task 5: Measure AES/RSA execution time vs key size")
    parser.add_argument("--aes-bits", nargs="+", type=int, default=[16, 32, 64, 128, 192, 256],
                        help="AES key sizes to test (note: cryptography supports 128/192/256)")
    parser.add_argument("--rsa-bits", nargs="+", type=int, default=[512, 768, 1024, 1280, 1536, 1792, 2048, 2560, 3072, 4096],
                        help="RSA key sizes to test")
    parser.add_argument("--csv", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "timing_results.csv"))
    parser.add_argument("--plot", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "timing_plot.png"))
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()

    # The lab asks for multiple N values starting from 16 bits for AES and RSA.
    # AES in standard libraries supports only 128/192/256-bit keys; unsupported sizes are reported as N/A.
    requested_aes = args.aes_bits
    # Ensure we show at least 10 values as requested by lab by including the requested range;
    # but only valid AES sizes are benchmarked.
    aes_valid = []
    aes_invalid = []
    for b in requested_aes:
        if b in (128, 192, 256):
            aes_valid.append(b)
        else:
            aes_invalid.append(b)
    # make sure we have at least the standard supported sizes
    if not aes_valid:
        aes_valid = [128, 192, 256]

    print("=== AES Timing ===")
    if aes_invalid:
        print(f"Note: AES supports only 128/192/256-bit keys in standard implementations.")
        print(f"Requested but unsupported AES sizes: {aes_invalid}")
        print("Benchmarking supported AES sizes and reporting unsupported sizes as N/A.\n")

    aes_results = []
    for b in requested_aes:
        if b in (128, 192, 256):
            aes_results.extend(measure_aes([b], repeats=args.repeats))
        else:
            aes_results.append({"algorithm": "AES", "bits": b, "encrypt_avg_s": float('nan'), "decrypt_avg_s": float('nan')})

    print_results(aes_results)

    print("\n=== RSA Timing ===")
    print("(RSA key generation is included in measurement cost context? No - timing measures encrypt/decrypt only.)")
    rsa_results = []
    for b in args.rsa_bits:
        try:
            rsa_results.extend(measure_rsa([b], repeats=max(1, args.repeats - 1)))
        except Exception as e:
            rsa_results.append({"algorithm": "RSA", "bits": b, "encrypt_avg_s": float('nan'), "decrypt_avg_s": float('nan')})
            print(f"RSA {b}-bit skipped: {e}")
    print_results(rsa_results)

    all_results = aes_results + rsa_results
    save_csv(all_results, args.csv)
    print(f"\nCSV saved: {args.csv}")

    plot_path = plot_results(all_results, args.plot)
    if plot_path:
        print(f"Plot saved: {plot_path}")
    else:
        print("Plot not generated (install matplotlib to enable plotting).")

    print("\nObservation guide (add to report):")
    print("- AES timing changes little across supported key sizes because AES rounds differ modestly (10/12/14).")
    print("- RSA encryption/decryption time grows significantly with key size due to large integer modular exponentiation.")


if __name__ == "__main__":
    main()
