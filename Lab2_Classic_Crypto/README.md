# Lab 2 — Attacking Classic Crypto Systems

## Goal
Break two classic ciphers using code and explain the approach:
1. Caesar cipher (Checkpoint 1)
2. Monoalphabetic substitution cipher (Checkpoint 2)

Manual: `Lab_Manual_-_2_Group_A.pdf`

## Files
| File | Purpose |
|---|---|
| `checkpoint1_caesar.py` | Breaks the given Caesar ciphertext (tries all 26 keys, picks best by chi-squared). |
| `checkpoint2_cipher1.py` | Runs substitution solver on `cipher1.txt` and writes result to `plain1.txt`. |
| `checkpoint2_cipher2.py` | Runs substitution solver on `cipher2.txt` and writes result to `plain2.txt`. |
| `substitution_solver.py` | Shared solver (frequency guess + hill-climbing with quadgram scoring). |
| `cipher1.txt`, `cipher2.txt` | Input ciphertexts provided for the lab. |
| `plain1.txt`, `plain2.txt` | Generated plaintext/report output. |
| `REPORT.md` | Short report (approach + which cipher was easier). |

## Requirements
- Python 3
- No required external package (`wordfreq` is optional; solver has a fallback).

---

## Checkpoint 1 — Caesar Cipher
### Task requirement
- Decrypt this ciphertext:
  - `odroboewscdrolocdcwkbdmyxdbkmdzvkdpybwyeddrobo`
- Find the correct shift/key and show the plaintext.

### How the solution works
- Tries every possible key from `0` to `25`.
- Scores each decrypted candidate with chi-squared against English letter frequencies.
- Selects the key with the lowest score (best English-like text).
- Verifies by re-encrypting the recovered plaintext back to the original ciphertext.

### Run
```bash
cd Lab2_Classic_Crypto
python3 checkpoint1_caesar.py
```

### What to check
- Printed key and plaintext.
- Final line confirms re-encryption matches the original cipher.

---

## Checkpoint 2 — Substitution Ciphers
### Task requirement
- Decrypt `cipher1.txt` and `cipher2.txt` (monoalphabetic substitution ciphers).
- Explain the approach and which one was easier to break.

### How the solution works
- Reads ciphertext and counts letter frequencies.
- Builds an initial key by mapping frequent cipher letters to common English letters (`ETAOINSHRDLCUMWFGYPBVKJXQZ`).
- Improves the key using hill-climbing:
  - swaps two letter mappings,
  - scores plaintext with quadgram language scoring,
  - keeps better scores (with random restarts to avoid bad local results).
- Saves a readable report (key mapping + plaintext) to `plain1.txt` / `plain2.txt`.

### Run
```bash
cd Lab2_Classic_Crypto
python3 checkpoint2_cipher1.py
python3 checkpoint2_cipher2.py
```

### What to check
- `plain1.txt` and `plain2.txt` are generated/updated with deciphered text.
- Console output shows key mapping and English-word recognition ratio.

## Result / Note
- **Cipher-2 is easier** than Cipher-1 because it is longer, so frequency patterns and word context are more reliable (see `REPORT.md`).
