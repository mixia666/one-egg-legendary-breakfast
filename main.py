"""Write one legendary one-egg breakfast photograph to /output/entry.png.

The dish: "The Last Egg" — one perfect sunny-side-up egg with a glossy
yolk and lacy crisp edges, on buttered toasted sourdough, chili crisp,
flaky salt and chives, with roasted cherry tomatoes, crispy garlic
fried rice and black coffee. One egg, stretched by plain kitchen
ingredients into a full breakfast.

The photograph ships in this repository as breakfast.jpg (1024x1024
JPEG, generated for this entry) and this program writes it out
deterministically, byte for byte, on every run. Standard library only:
no network, no randomness, no image libraries at run time. Images under
1 KiB are rejected as too small to be a photograph.
"""

import os

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "breakfast.jpg")
OUTPUT_DIR = "/output"
OUTPUT_FILE = "entry.png"
MAX_BYTES = 1048576
MAX_DIM = 1024


def jpeg_dimensions(data):
    """Parse width/height from a JPEG's Start Of Frame marker (stdlib only)."""
    if data[:2] != b"\xff\xd8":
        raise ValueError("not a JPEG: bad SOI marker")
    i = 2
    while i < len(data) - 1:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        size = (data[i + 2] << 8) | data[i + 3]
        if marker in (0xC0, 0xC1, 0xC2):
            height = (data[i + 5] << 8) | data[i + 6]
            width = (data[i + 7] << 8) | data[i + 8]
            return width, height
        i += 2 + size
    raise ValueError("no SOF marker found in JPEG")


def validate_image(data):
    """The gate needs a whole PNG or JPEG, at most 1 MiB, at most 1024x1024."""
    if len(data) > MAX_BYTES:
        raise ValueError("image must be at most %d bytes, got %d" % (MAX_BYTES, len(data)))
    if len(data) < 1024:
        raise ValueError("image suspiciously small for a photograph: %d bytes" % len(data))
    if len(data) < 2 or data[-2:] != b"\xff\xd9":
        raise ValueError("image is not a whole JPEG: bad EOI marker")
    width, height = jpeg_dimensions(data)
    if width <= 0 or height <= 0:
        raise ValueError("image dimensions must be positive, got %dx%d" % (width, height))
    if width > MAX_DIM or height > MAX_DIM:
        raise ValueError("image must be at most %dx%d, got %dx%d" % (MAX_DIM, MAX_DIM, width, height))
    return width, height


def output_path():
    return os.path.join(OUTPUT_DIR, OUTPUT_FILE)


def write_entry(data):
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = output_path()
    with open(path, "wb") as f:
        f.write(data)
    # The grader reads /output as another user: the file must be world-readable.
    os.chmod(path, 0o644)


def main():
    with open(SOURCE, "rb") as f:
        data = f.read()
    width, height = validate_image(data)
    write_entry(data)
    print("wrote %s (%dx%d, %d bytes)" % (output_path(), width, height, len(data)))


if __name__ == "__main__":
    main()
