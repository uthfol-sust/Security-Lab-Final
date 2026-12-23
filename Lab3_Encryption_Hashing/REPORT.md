# Lab 3: Symmetric Encryption and Hashing

## Setup

Each task is a standalone Python program. It creates the required text or
binary files and invokes OpenSSL directly.

Run all task programs from this directory:

```powershell
python task1_aes_modes.py
python task2_ecb_vs_cbc.py
python task3_corrupted.py
python task4_padding.py
python task5_digests.py
python task6_hmac.py
python task7_avalanche.py
```

OpenSSL 3.0 or a compatible release must be available on `PATH`.

## Task 1: AES encryption modes

The program encrypts and decrypts a text file using AES-128-CBC,
AES-128-CFB, and AES-128-OFB. It also generates ciphertext with AES-128,
AES-192, and AES-256 in CBC mode to demonstrate cipher/key-size choices.
The fixed laboratory key and IV are:

```text
Key: 00112233445566778889aabbccddeeff
IV:  0102030405060708090a0b0c0d0e0f10
```

Example command pattern:

```powershell
openssl enc -aes-128-cbc -e -nosalt -in plain.txt -out cipher_cbc.bin -K <key> -iv <iv>
openssl enc -aes-128-cbc -d -nosalt -in cipher_cbc.bin -out decrypted_cbc.txt -K <key> -iv <iv>
```

For each mode, decryption is compared byte-for-byte with the original.

## Task 2: ECB versus CBC

The program uses `pic_original.bmp` when it exists in the Lab 3 directory.
Otherwise, it creates a sample BMP. It encrypts the bitmap with AES-128-ECB
and AES-128-CBC, preserves the original 54-byte BMP header, and creates:

```text
outputs/task2_ecb_vs_cbc/pic_ecb.bmp
outputs/task2_ecb_vs_cbc/pic_cbc.bmp
```

ECB reveals the repeated plaintext-block structure, so the image outline
remains recognizable. CBC changes each block using the previous ciphertext
block, making the image appear random and hiding the structure.

Commands:

```powershell
openssl enc -aes-128-ecb -e -nosalt -in pic_original.bmp -out ecb.bin -K <key>
openssl enc -aes-128-cbc -e -nosalt -in pic_original.bmp -out cbc.bin -K <key> -iv <iv>
```

## Task 3: corrupted ciphertext

The program encrypts a text file longer than 64 bytes with ECB, CBC, CFB,
and OFB, flips one bit in ciphertext byte 30, decrypts the damaged file,
and counts wrong bytes.

Observed propagation:

| Mode | Information recovery |
|---|---|
| ECB | 16 bytes in the corrupted block are wrong; the other blocks remain usable |
| CBC | The corrupted block is wrong, plus the corresponding bit in byte 46 of the following block |
| CFB | Byte 30 and bytes 33-48 are wrong |
| OFB | Only byte 30 is wrong |

ECB and CBC process complete blocks, while CFB carries the damaged
ciphertext into feedback. OFB uses a ciphertext-independent keystream,
so a ciphertext bit flip affects only the corresponding plaintext bit.

This is not integrity protection. CBC, CFB, and OFB can also permit an
attacker to flip chosen plaintext bits. Use authenticated encryption such
as AES-GCM or encrypt-then-MAC in real systems.

## Task 4: padding

A 20-byte plaintext is encrypted with ECB, CBC, CFB, and OFB. ECB and CBC
produce 32 bytes because AES must encrypt whole 16-byte blocks and adds
PKCS#7 padding. CFB and OFB produce 20 bytes because they generate a
keystream and XOR it with the plaintext; stream-like operation needs no
padding.

The CBC ciphertext decrypted with `-nopad` shows twelve `0c` padding bytes,
confirming PKCS#7 padding of 12 bytes.

## Task 5: message digests

The program generates MD5, SHA-1, SHA-256, and SHA-512 digests for the same
file:

```powershell
openssl dgst -md5 plain.txt
openssl dgst -sha1 plain.txt
openssl dgst -sha256 plain.txt
openssl dgst -sha512 plain.txt
```

Each digest is deterministic and fixed-length. SHA-256 and SHA-512 are
preferred for new designs; MD5 and SHA-1 are not collision-resistant.

## Task 6: HMAC

The program creates HMAC-MD5, HMAC-SHA1, and HMAC-SHA256 values with 1-byte,
7-byte, and 100-byte keys. It cross-checks every OpenSSL result against
Python's `hmac` module.

HMAC does not require a fixed key size. Keys longer than the hash function's
internal block size are hashed before use, while shorter keys are padded.
For security, use a high-entropy key at least as long as the chosen digest
length.

## Task 7: hash avalanche

The program creates `plain.txt` and `flipped.txt`, changing one bit in the
first byte. It compares MD5 and SHA-256 hashes and counts matching and
different output bits.

The two hash values look unrelated and approximately half of their bits
differ. This is the avalanche effect: a very small change in input changes
the digest in many apparently random positions.
