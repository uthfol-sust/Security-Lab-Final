# Lab 2: Attacking Classic Crypto Systems

## Approach

### Checkpoint 1: Caesar cipher

The Caesar cipher has only 26 possible keys, so the program tries every
shift and calculates chi-squared for each result. It compares observed
letter counts with the English frequencies listed in the lab manual and
selects the lowest chi-squared value.

The result was key 10:

```text
ethereum is the best smart contract platform out there
```

The program also reverses the selected shift and verifies that the
re-encrypted text exactly matches the original cipher.

### Checkpoint 2: substitution ciphers

A monoalphabetic substitution has 26! possible keys, so testing every key
is not practical. The solver first estimates a key by matching cipher
letter frequencies to the common English order
`ETAOINSHRDLCUMWFGYPBVKJXQZ`. It then uses hill climbing:

1. Translate the cipher letters using the current key.
2. Score the plaintext using a quadgram language model.
3. Swap pairs of plaintext assignments and keep improvements.
4. Repeat from perturbed best keys to escape local maxima.

The results are saved in `plain1.txt` and `plain2.txt`.

## Which input was easier?

Cipher-2 was easier to break. It contains 1,547 letters, compared with
406 letters in Cipher-1. Its larger sample provides a more stable
frequency distribution and more surrounding words for the quadgram
score. This makes both manual frequency analysis and automatic hill
climbing more reliable.

Cipher-1 is recognizable by the solver but has fewer letters and less
context, so it is more sensitive to small frequency and language-model
errors.

## Running the programs

From this directory:

```powershell
python checkpoint1_caesar.py
python checkpoint2_cipher1.py
python checkpoint2_cipher2.py
```
