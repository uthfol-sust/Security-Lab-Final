"""Helpers: run real bash commands, show them with their output, and save a log."""
import subprocess
import sys
import tempfile
from pathlib import Path

OUT = Path(__file__).parent / "outputs"
OUT.mkdir(exist_ok=True)
_log = OUT / (Path(sys.argv[0]).stem + ".txt")
_log.write_text("")


def say(text=""):
    print(text)
    with _log.open("a") as f:
        f.write(str(text) + "\n")


def sh(cmd, cwd=None, show=True, timeout=120):
    r = subprocess.run(["bash", "-c", cmd], cwd=cwd, capture_output=True,
                       text=True, errors="replace", timeout=timeout)
    out = (r.stdout + r.stderr).rstrip()
    if show:
        say(f"$ {cmd}")
        if out:
            say(out)
    return out


def sandbox():
    return tempfile.TemporaryDirectory()


def mode(path):
    return oct(Path(path).stat().st_mode & 0o777)[2:]
