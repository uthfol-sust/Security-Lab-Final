"""Checkpoint 2: break substitution Cipher-2."""
from pathlib import Path
from substitution_solver import report

HERE = Path(__file__).parent

if __name__ == "__main__":
    report(HERE / "cipher2.txt", HERE / "plain2.txt")
