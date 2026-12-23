# Lab 4 — Programming Symmetric & Asymmetric Crypto

## Goal
Build a crypto program that can do AES, RSA encryption/decryption, RSA signature, SHA-256 hashing, and measure execution time.

Manual: `Lab Manual - 4.pdf`

## Files
| File | Purpose |
|---|---|
| `lab4_crypto.py` | **Single combined menu program** (all required features in one place). |
| `task1_aes.py` | Task 1: AES encrypt/decrypt (128/256-bit, ECB/CBC/CFB). |
| `task2_rsa.py` | Task 2: RSA key generation + encrypt/decrypt. |
| `task3_rsa_signature.py` | Task 3: RSA sign + verify. |
| `task4_sha256.py` | Task 4: SHA-256 hash of a file. |
| `task5_timing.py` | Task 5: Measure AES/RSA execution time vs key size (CSV/plot). |
| `keys/` | Generated key files (AES keys/IVs, RSA private/public keys). |
| `_extracted.txt` | Extracted manual text (reference). |

## Requirements
- Python 3
- `cryptography` package
  ```bash
  pip install cryptography
  ```
- Optional (for graph): `matplotlib`
  ```bash
  pip install matplotlib
  ```

---

## Task 1 — AES Encryption/Decryption
### Task requirement
- AES with **two key lengths**: 128 and 256 bits.
- AES with **two modes**: ECB and CFB (CBC also supported in code).
- Generate keys on first use and **store/read from files**.
- Encrypt file -> save ciphertext to file.
- Decrypt ciphertext file -> display plaintext.

### How the solution works
- `task1_aes.py` stores AES keys in `keys/aes_128.key` and `keys/aes_256.key`.
- Creates/stores IV files for modes that need IV (CBC/CFB).
- Uses PKCS7 padding for block modes (ECB/CBC); CFB is handled as stream-like mode.
- Provides both CLI mode and interactive mode.

### Run (independent)
```bash
cd Lab4

# generate key (stored in keys/)
python3 task1_aes.py gen-key --bits 128
python3 task1_aes.py gen-key --bits 256

# encrypt
python3 task1_aes.py encrypt --in sample.txt --out sample_128_cfb.enc --bits 128 --mode CFB

# decrypt (prints content)
python3 task1_aes.py decrypt --in sample_128_cfb.enc --bits 128 --mode CFB
```

---

## Task 2 — RSA Encryption/Decryption
### Task requirement
- Implement RSA encryption and decryption.
- Use key files (generate/store/read).
- Encrypt input file to output file; decrypt and display.

### How the solution works
- `task2_rsa.py` generates RSA key pair (`keys/rsa_private.pem`, `keys/rsa_public.pem`).
- Encrypts with RSA-OAEP (SHA-256).
- Supports larger files by chunking plaintext before encryption.

### Run (independent)
```bash
cd Lab4
python3 task2_rsa.py gen-keys --bits 2048
python3 task2_rsa.py encrypt --in sample.txt --out sample.rsa.enc
python3 task2_rsa.py decrypt --in sample.rsa.enc
```

---

## Task 3 — RSA Signature
### Task requirement
- Generate signature for a file and save signature to another file.
- Verify using the content file and signature file.

### How the solution works
- `task3_rsa_signature.py` uses RSA private key to sign and public key to verify.
- Signature scheme: RSA-PSS with SHA-256.
- Verification prints `VALID` or `INVALID`.

### Run (independent)
```bash
cd Lab4
python3 task3_rsa_signature.py gen-keys --bits 2048
python3 task3_rsa_signature.py sign --in sample.txt --sig sample.txt.sig
python3 task3_rsa_signature.py verify --in sample.txt --sig sample.txt.sig
```

---

## Task 4 — SHA-256 Hashing
### Task requirement
- Generate SHA-256 hash of a file.
- Display hash in console.

### How the solution works
- `task4_sha256.py` reads the file in chunks and computes SHA-256.
- Prints the digest in hex format.

### Run (independent)
```bash
cd Lab4
python3 task4_sha256.py --in sample.txt
```

---

## Task 5 — Execution Time (AES/RSA) + Graph
### Task requirement
- Measure execution time of AES/RSA operations.
- Test at least 5 key sizes starting from 16 bits (for AES and RSA).
- Plot graph and include observations in report.

### How the solution works
- `task5_timing.py` benchmarks encrypt/decrypt times.
- AES: standard libraries support 128/192/256-bit keys; unsupported requested sizes are reported as `N/A` (script prints this note).
- RSA: benchmarks multiple key sizes (e.g., 512 to 4096).
- Saves:
  - `timing_results.csv`
  - `timing_plot.png` (if `matplotlib` is installed)

### Run (independent)
```bash
cd Lab4
python3 task5_timing.py
```

---

## Single Combined Program (Required)
The manual asks for a single program with all functionalities. Use:

```bash
cd Lab4
python3 lab4_crypto.py
```

Menu options include:
- AES key generation / encrypt / decrypt
- RSA key generation / encrypt / decrypt
- RSA sign / verify
- SHA-256 hash
- Timing measurement

## Quick Test Tip
Create a sample input file first:
```bash
echo "Hello CSE478 Lab4" > sample.txt
```

## Notes
- Each task file can run independently, and `lab4_crypto.py` combines them.
- Keys are auto-created/stored in `keys/` when needed.
- Do not commit/use real secrets; this is lab/demo crypto only.
