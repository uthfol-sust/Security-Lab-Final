# Lab 3 — Symmetric Encryption & Hashing (OpenSSL)

## Goal
Practice AES encryption modes, padding/error behavior, hashing, HMAC, and avalanche effect using OpenSSL.

Manual: `Lab_Manual_-_3.pdf`

## Files
| File | Purpose |
|---|---|
| `common.py` | Shared helper functions (runs OpenSSL, fixed key/IV, output/log handling). |
| `task1_aes_modes.py` | Task 1: AES-128 encrypt/decrypt in CBC/CFB/OFB + key-size demo. |
| `task2_ecb_vs_cbc.py` | Task 2: Encrypt BMP with ECB vs CBC and compare visual leakage. |
| `task3_corrupted.py` | Task 3: Flip 1 bit in ciphertext and observe corruption per mode. |
| `task4_padding.py` | Task 4: Show padding behavior (ECB/CBC vs CFB/OFB). |
| `task5_digests.py` | Task 5: Generate MD5/SHA-1/SHA-256/SHA-512 digests. |
| `task6_hmac.py` | Task 6: Generate HMACs with different keys and verify results. |
| `task7_avalanche.py` | Task 7: Flip 1 input bit and compare hash bit differences. |
| `REPORT.md` | Lab observations/results summary. |
| `outputs/` | Generated files/logs for each task (created on run). |

## Requirements
- Python 3
- OpenSSL installed and available as `openssl` in PATH

---

## Task 1 — AES Encryption Modes
### Task requirement
- Create a plaintext file (>= 64 bytes).
- Encrypt/decrypt using **AES-128** in **CBC, CFB, OFB** with given key/IV.
- Study cipher/key-size options.

### How the solution works
- Uses fixed lab key/IV from `common.py`.
- Encrypts and decrypts the same file for CBC/CFB/OFB and checks output matches original.
- Also creates AES-128/192/256-CBC examples to show key-size option usage.

### Run
```bash
cd Lab3_Encryption_Hashing
python3 task1_aes_modes.py
```

### What to check
- Console shows verification for each mode.
- Output files/logs are saved in `outputs/task1_aes_modes/`.

---

## Task 2 — ECB vs CBC (Picture Encryption)
### Task requirement
- Encrypt `pic_original.bmp` with AES-128 ECB and CBC.
- Preserve BMP header (first 54 bytes) so encrypted files remain viewable.
- Compare why ECB leaks patterns and CBC does not.

### How the solution works
- Loads `pic_original.bmp` (or generates a sample BMP if missing).
- Encrypts image bytes using OpenSSL (`aes-128-ecb`, `aes-128-cbc`).
- Rebuilds `.bmp` files by keeping original header + encrypted body.
- Compares repeated 16-byte blocks to show ECB pattern leakage.

### Run
```bash
cd Lab3_Encryption_Hashing
python3 task2_ecb_vs_cbc.py
```

### What to check
- `outputs/task2_ecb_vs_cbc/pic_ecb.bmp` and `pic_cbc.bmp`.
- ECB image still shows structure; CBC looks random/noisy.

---

## Task 3 — Error Propagation (Corrupted Ciphertext)
### Task requirement
- Encrypt a text file (>64 bytes) in ECB/CBC/CFB/OFB.
- Corrupt 1 bit in the **30th byte** of ciphertext.
- Decrypt and observe how much plaintext is damaged.

### How the solution works
- Encrypts the same plaintext in all 4 modes.
- Flips one bit in byte 30 of each ciphertext.
- Decrypts corrupted ciphertext and counts changed bytes.

### Run
```bash
cd Lab3_Encryption_Hashing
python3 task3_corrupted.py
```

### What to check
- Console report of wrong-byte count/positions per mode.
- Expected pattern: ECB/CBC affect block(s), CFB spreads in segment, OFB affects only the flipped bit position.

---

## Task 4 — Padding
### Task requirement
- Use a small file (5-20 bytes) and encrypt with ECB/CBC/CFB/OFB.
- Identify which modes use padding and which do not.

### How the solution works
- Encrypts a 20-byte plaintext in all 4 modes.
- Compares ciphertext sizes (32 bytes for ECB/CBC, 20 bytes for CFB/OFB).
- Decrypts CBC with `-nopad` to reveal PKCS#7 padding bytes.

### Run
```bash
cd Lab3_Encryption_Hashing
python3 task4_padding.py
```

### What to check
- Size comparison in console.
- CBC padding bytes (`0c` repeated) shown in output.

---

## Task 5 — Message Digest
### Task requirement
- Generate digests for a file using multiple hash algorithms (e.g., MD5, SHA-1, SHA-256).

### How the solution works
- Runs `openssl dgst -md5/-sha1/-sha256/-sha512` on the same file.
- Prints digest values and bit lengths.

### Run
```bash
cd Lab3_Encryption_Hashing
python3 task5_digests.py
```

### What to check
- Same input gives fixed-size digest per algorithm.
- Different algorithms produce different digest lengths.

---

## Task 6 — HMAC
### Task requirement
- Create HMACs for a file using different hash types and key sizes.
- Observe whether HMAC needs a fixed key size.

### How the solution works
- Generates HMAC-MD5/SHA1/SHA256 using keys of length 1, 7, and 100 bytes.
- Cross-checks OpenSSL output with Python's `hmac` module for correctness.

### Run
```bash
cd Lab3_Encryption_Hashing
python3 task6_hmac.py
```

### What to check
- HMAC values printed for multiple key lengths.
- OpenSSL and Python values match.

---

## Task 7 — Avalanche Effect (One-bit Change)
### Task requirement
- Hash a file (SHA-256/MD5 etc.).
- Flip one bit in input and hash again.
- Compare how many bits changed.

### How the solution works
- Creates original and 1-bit-modified files.
- Computes MD5 and SHA-256 for both.
- Counts matching and differing bits between the two hashes.

### Run
```bash
cd Lab3_Encryption_Hashing
python3 task7_avalanche.py
```

### What to check
- Two hashes look completely different.
- Large number of bit differences (avalanche effect).

## Notes
- Each script is runnable independently.
- Fixed key/IV are for lab/demo use only.
