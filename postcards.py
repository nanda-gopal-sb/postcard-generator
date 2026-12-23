#!/usr/bin/env python3
"""Generate A6 postcards from a directory of 4 images using Typst."""

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
TEMPLATE = PROJECT_DIR / "postcard.typ"
EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg"}
CARD_COUNT = 4


def natural_key(path):
    """Sort img2 before img10."""
    return [int(p) if p.isdigit() else p for p in re.split(r"(\d+)", path.name.lower())]


def find_images(directory):
    images = sorted(
        (
            p for p in directory.iterdir()
            if p.is_file() and not p.name.startswith(".") and p.suffix.lower() in EXTENSIONS
        ),
        key=natural_key,
    )
    if len(images) != CARD_COUNT:
        found = ", ".join(p.name for p in images) or "none"
        sys.exit(f"Error: expected {CARD_COUNT} images in {directory}, found {len(images)}: {found}")
    return images


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="folder containing 4 images")
    parser.add_argument("-o", "--output", type=Path, help="output PDF (default: <directory>/postcards.pdf)")
    args = parser.parse_args()

    directory = args.directory.expanduser().resolve()
    if not directory.is_dir():
        sys.exit(f"Error: not a directory: {directory}")
    if not shutil.which("typst"):
        sys.exit("Error: 'typst' was not found on your PATH")
    if not TEMPLATE.is_file():
        sys.exit(f"Error: template not found: {TEMPLATE}")

    images = find_images(directory)
    output = (args.output or directory / "postcards.pdf").expanduser().resolve()

    captions = []
    for number, image in enumerate(images, start=1):
        captions.append(input(f"[{number}/{CARD_COUNT}] Description for {image.name}: ").strip())

    # Typst can only read files under its root, so copy the images into a
    # temporary folder inside the project. It is deleted afterwards.
    with tempfile.TemporaryDirectory(prefix=".build-", dir=PROJECT_DIR) as tmp:
        cards = []
        for number, (image, caption) in enumerate(zip(images, captions), start=1):
            copy = Path(tmp) / f"{number}{image.suffix.lower()}"
            shutil.copyfile(image, copy)
            cards.append({"image": copy.relative_to(PROJECT_DIR).as_posix(), "caption": caption})

        result = subprocess.run([
            "typst", "compile",
            "--root", str(PROJECT_DIR),
            "--input", f"cards={json.dumps(cards)}",
            str(TEMPLATE), str(output),
        ])

    if result.returncode != 0:
        sys.exit("Error: Typst compilation failed")
    print(f"Created {output}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        sys.exit("\nCancelled")
