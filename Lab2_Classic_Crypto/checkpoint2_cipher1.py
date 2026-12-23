"""Checkpoint 2: break substitution Cipher-1."""
from pathlib import Path
from substitution_solver import report

HERE = Path(__file__).parent

if __name__ == "__main__":
    report(HERE / "cipher1.txt", HERE / "plain1.txt")
