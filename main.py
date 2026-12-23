#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Proud Cat, Broken Pot - a wordless crime scene in one picture.

An orange tabby sits bolt upright beside the flowerpot it plainly
knocked over: soil fanned across the floor, a muddy paw-print trail
leading straight to one dirty paw, the other paw raised in protest,
a leaf still stuck on its head, and a spilled coffee mug in front.
No caption, no lettering, no speech bubble - the stare does the
talking. The drawing ships beside this script as picture.png and
running the program hands it to the harness as entry.png.
"""

import hashlib
import os
import shutil
import struct
import sys

GATE_BYTES = 1_048_576       # entry.png must stay at or under 1 MiB
GATE_EDGE = 1024             # ... and within 1024 x 1024 pixels
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def artwork_path():
    """Find picture.png next to this file, falling back to the cwd."""
    beside = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "picture.png")
    if os.path.isfile(beside):
        return beside
    nearby = os.path.join(os.getcwd(), "picture.png")
    if os.path.isfile(nearby):
        return nearby
    raise FileNotFoundError("picture.png is missing beside main.py")


def check_picture(path):
    """Refuse anything the gate would refuse: size, format, edges."""
    size = os.path.getsize(path)
    if size > GATE_BYTES:
        raise ValueError(f"picture is {size} bytes, gate is {GATE_BYTES}")
    with open(path, "rb") as handle:
        head = handle.read(24)
    if not head.startswith(PNG_MAGIC):
        raise ValueError("picture.png is not a PNG")
    width, height = struct.unpack(">II", head[16:24])
    if width > GATE_EDGE or height > GATE_EDGE:
        raise ValueError(f"picture is {width}x{height}, gate is square "
                         f"{GATE_EDGE}")
    return size, width, height


def output_folder():
    """Where the harness wants entry.png, with a local fallback."""
    folder = (os.environ.get("MAKEFUN_OUTPUT_DIR")
              or os.environ.get("OUTPUT_DIR")
              or "/output")
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError:
        folder = os.path.join(os.getcwd(), "output")
        os.makedirs(folder, exist_ok=True)
    return folder


def digest(path):
    """Short fingerprint, so a run can prove which picture shipped."""
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()[:12]


def main():
    source = artwork_path()
    size, width, height = check_picture(source)
    target = os.path.join(output_folder(), "entry.png")
    shutil.copyfile(source, target)
    if digest(target) != digest(source):
        raise IOError("entry.png does not match the shipped picture")
    print(f"the cat did nothing: entry.png {width}x{height}, "
          f"{size} bytes, sha256:{digest(target)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
