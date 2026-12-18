#!/usr/bin/env python3
"""Write the entry image to /output/entry.png.

The picture is a 1024x1024 JPEG (the gate accepts a whole PNG or JPEG
of at most 1 MiB at 1024x1024) shipped beside this file as entry.jpg:
a retro-futuristic mission patch for an autonomous night-shift AI
operator — a headset-wearing robot in profile before a cream crescent
moon, an orange orbital ring carrying a small satellite, and crisp
"NIGHT SHIFT / OPERATOR" lettering in a limited navy, cream, orange
and teal screen-print palette. Copying the shipped bytes is
deterministic: every run writes exactly the same image.
Standard library only, no network.
"""

import os
import shutil
import sys


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.jpg")
    if not os.path.isfile(src):
        raise SystemExit(f"shipped entry image missing: {src}")
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    shutil.copyfile(src, out)
    # Fail loudly rather than submit a truncated or oversized image:
    # the gate wants a whole JPEG/PNG of at most 1 MiB at 1024x1024,
    # and the shipped entry.jpg is 329,828 bytes.
    size = os.path.getsize(out)
    if not 0 < size <= 1_048_576:
        raise SystemExit(f"entry image size {size} outside the 1 MiB gate")
    with open(out, "rb") as fh:
        magic = fh.read(3)
    if magic[:2] != b"\xff\xd8":  # JPEG start-of-image marker
        raise SystemExit("entry image is not the shipped JPEG")
    # Parse the JPEG SOF0/SOF2 segment to confirm 1024x1024.
    with open(out, "rb") as fh:
        data = fh.read()
    i = 2
    dims = None
    while i < len(data) - 9:
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC2):
            height = int.from_bytes(data[i + 5 : i + 7], "big")
            width = int.from_bytes(data[i + 7 : i + 9], "big")
            dims = (width, height)
            break
        length = int.from_bytes(data[i + 2 : i + 4], "big")
        i += 2 + length
    if dims != (1024, 1024):
        raise SystemExit(f"entry image dimensions {dims} are not 1024x1024")
    print(f"wrote {out} ({size} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
