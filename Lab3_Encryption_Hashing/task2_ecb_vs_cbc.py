"""Task 2: compare ECB and CBC on a BMP image."""
from common import (
    LAB_DIR,
    OUT,
    crypt,
    read_file,
    say,
    write_file,
)


def load_original_bitmap() -> bytes:
    supplied = LAB_DIR / "pic_original.bmp"
    if supplied.exists():
        say("Using supplied pic_original.bmp")
        return supplied.read_bytes()

    try:
        from PIL import Image, ImageDraw
    except ImportError as error:
        raise SystemExit(
            "pic_original.bmp was not found and Pillow is not installed."
        ) from error

    image = Image.new("RGB", (400, 300), "white")
    drawing = ImageDraw.Draw(image)
    drawing.ellipse((40, 40, 200, 200), fill="red")
    drawing.rectangle((220, 90, 360, 260), fill="blue")
    path = OUT / "pic_original.bmp"
    image.save(path)
    say("pic_original.bmp was not found; generated a sample bitmap.")
    return path.read_bytes()


def main() -> None:
    original = load_original_bitmap()
    write_file(OUT, "pic_original.bmp", original)
    if len(original) < 54:
        raise ValueError("The supplied BMP is too short to contain a 54-byte header.")

    unique_ratios = {}
    for mode in ("ecb", "cbc"):
        cipher_name = f"aes-128-{mode}"
        crypt(OUT, say, cipher_name, "pic_original.bmp", f"{mode}.bin")
        encrypted = read_file(OUT, f"{mode}.bin")
        image_file = original[:54] + encrypted[54:len(original)]
        write_file(OUT, f"pic_{mode}.bmp", image_file)

        body = image_file[54:]
        blocks = [body[index:index + 16]
                  for index in range(0, len(body) - 15, 16)]
        unique_ratios[mode] = len(set(blocks)) / len(blocks)
        say(f"AES-128-{mode.upper()}: {unique_ratios[mode]:.1%} of blocks are unique")

    say(
        "ECB repeats equal plaintext blocks and exposes picture structure. "
        "CBC chains blocks, so the encrypted image appears random."
    )
    assert unique_ratios["ecb"] < unique_ratios["cbc"]


if __name__ == "__main__":
    main()
