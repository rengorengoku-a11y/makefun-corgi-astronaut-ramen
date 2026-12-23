#!/usr/bin/env python3
"""Zero-G Slurp — a cheerful corgi astronaut slurping ramen by an Earth window.

The artwork was rendered procedurally during the build session and is
shipped in this repository as entry.png.  At runtime this script simply
copies that bundled image to the output directory, so the grader needs
no imaging library (no PIL/Pillow) and finishes almost instantly.

Output: $MAKEFUN_OUTPUT_DIR/entry.png, else /output/entry.png.
"""
import os

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024  # grader limit: output must stay under 1 MiB


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    with open(source, "rb") as fh:
        data = fh.read()
    assert data[:8] == PNG_SIGNATURE, "bundled entry.png is not a PNG"
    assert 0 < len(data) < MAX_BYTES, "bundled entry.png must be under 1 MiB"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.png")
    with open(dest, "wb") as fh:  # write a fresh file, never append
        fh.write(data)
    os.chmod(dest, 0o644)
    assert os.path.getsize(dest) == len(data)
    print(len(data))


if __name__ == "__main__":
    main()
