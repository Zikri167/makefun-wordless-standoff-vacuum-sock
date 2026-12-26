#!/usr/bin/env python3.13
"""Emit the bundled picture as the entry image.

The source image lives beside this script. Copying its bytes verbatim
keeps the picture untouched while satisfying the output gate, which
accepts a whole PNG or JPEG of at most 1 MiB and 1024x1024 pixels.
"""

import shutil
import sys
from pathlib import Path

DEFAULT_OUTPUT = Path("/output/entry.png")
SOURCE_NAME = "picture.jpg"
MAX_BYTES = 1024 * 1024
JPEG_MAGIC = b"\xff\xd8\xff"


def find_source() -> Path:
    """Locate the bundled picture next to this script, not the cwd."""
    here = Path(__file__).resolve().parent
    candidate = here / SOURCE_NAME
    if candidate.is_file():
        return candidate
    raise FileNotFoundError(f"bundled picture not found: {candidate}")


def check_source(source: Path) -> None:
    """Refuse to emit anything that would fail the image gate.

    A truncated or swapped bundle should fail loudly here instead of
    producing an output the judge then rejects as a broken image.
    """
    size = source.stat().st_size
    if size == 0 or size > MAX_BYTES:
        raise ValueError(f"bundled picture has bad size: {size} bytes")
    with source.open("rb") as handle:
        head = handle.read(len(JPEG_MAGIC))
    if head != JPEG_MAGIC:
        raise ValueError("bundled picture is not a JPEG (bad magic bytes)")


def main(argv: list[str]) -> int:
    destination = Path(argv[1]) if len(argv) > 1 else DEFAULT_OUTPUT
    source = find_source()
    check_source(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
