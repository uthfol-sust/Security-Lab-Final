# CSE-478 lab solutions

Setup (Ubuntu): `sudo apt install openssl python3-pil` and `pip install wordfreq`
(use a virtual environment if pip refuses). Run everything: `python3 run_all.py`.
Each script saves its results under its lab's `outputs/` folder (Lab 2: `plain*.txt`).

## Notes before submitting
- Lab 1: the 25 in-lab questions are supplied separately and are not in the manual. The scripts
  cover the exercises printed in it. Exercise 16-5 answers are from knowledge; check them
  on a machine with openssh-client. Run Lab 1 on your own machine so the output is yours.
- Lab 1, 13-2(b): the manual's sentence is cut off; errors are assumed to go to /dev/null.
- Lab 3 Task 2: put the course `pic_original.bmp` in the Lab3 folder, otherwise a sample is used.
- Lab 3: take the screenshots the manual asks for.

## Lab 2 report notes (approach)
1. Caesar: only 26 keys, so try all and pick the lowest chi-squared against English letter
   frequencies. Key 10: "ethereum is the best smart contract platform out there".
2. Substitution: 26! keys rules out brute force. Start by matching frequency order to
   ETAOIN..., then swap pairs of key letters, keeping swaps that raise a quadgram
   log-probability score, with random restarts.
3. Cipher-2 was easier to break: 1547 letters against 406, so its frequencies are closer to
   normal English (compare `u` at 12.8% -> e) and there is more context. The solver cracks
   both automatically; the difference matters most for manual frequency analysis.
