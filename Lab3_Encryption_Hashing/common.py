"""Shared helpers for the independently runnable Lab 3 programs."""
import shutil
import subprocess
import sys
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent

KEY_128 = "00112233445566778889aabbccddeeff"
KEY_192 = "00112233445566778889aabbccddeeff0011223344556677"
KEY_256 = "00112233445566778889aabbccddeefff0e0d0c0b0a09080706050403020100"
IV = "0102030405060708090a0b0c0d0e0f10"

TEXT = (
    b"Line 1: this is a test file for CSE-478 Lab 3.\n"
    b"Line 2: AES and hash functions are demonstrated below.\n"
    b"Line 3: Each program writes reproducible evidence to disk.\n"
    b"Line 4: The fixed key and IV are for laboratory use only.\n"
    b"Line 5: Never reuse static keys in a real application.\n"
)


def output_directory(script_name: str) -> Path:
    directory = LAB_DIR / "outputs" / Path(script_name).stem
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "log.txt").write_text("", encoding="utf-8")
    return directory


def make_logger(directory: Path):
    log_path = directory / "log.txt"

    def say(text: str = "") -> None:
        print(text)
        with log_path.open("a", encoding="utf-8") as log_file:
            log_file.write(str(text) + "\n")

    return say


def require_openssl() -> str:
    executable = shutil.which("openssl")
    if executable is None:
        raise SystemExit(
            "OpenSSL is required. Install it and ensure 'openssl' is on PATH."
        )
    return executable


def run_openssl(directory: Path, say, *arguments: str) -> bytes:
    executable = require_openssl()
    command = [executable, *arguments]
    say("$ " + " ".join(command))
    result = subprocess.run(
        command,
        cwd=directory,
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        error = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(error or f"OpenSSL failed with exit code {result.returncode}")
    if result.stdout:
        say(result.stdout.decode("utf-8", errors="replace").rstrip())
    return result.stdout


def crypt(
    directory: Path,
    say,
    cipher: str,
    source: str,
    destination: str,
    decrypt: bool = False,
    key: str = KEY_128,
    iv: str = IV,
    extra_arguments: tuple[str, ...] = (),
) -> None:
    arguments = [
        "enc",
        f"-{cipher}",
        "-d" if decrypt else "-e",
        "-nosalt",
        "-in",
        source,
        "-out",
        destination,
        "-K",
        key,
    ]
    if cipher != "aes-128-ecb":
        arguments.extend(["-iv", iv])
    arguments.extend(extra_arguments)
    run_openssl(directory, say, *arguments)


def write_file(directory: Path, name: str, data: bytes) -> Path:
    path = directory / name
    path.write_bytes(data)
    return path


def read_file(directory: Path, name: str) -> bytes:
    return (directory / name).read_bytes()


def flip_one_bit(data: bytes, byte_index: int, bit_index: int = 0) -> bytes:
    changed = bytearray(data)
    changed[byte_index] ^= 1 << bit_index
    return bytes(changed)


OUT = output_directory(sys.argv[0])
say = make_logger(OUT)
