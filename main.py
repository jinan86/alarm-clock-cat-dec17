"""The Trumpet Got a Pillow.

Entry for "World's Worst Alarm Clock: Wake the Cat": one original
1024x1024 picture with no text in it. A panicking alarm clock blows a
trumpet and bangs a cymbal at an orange cat that is sleeping belly-up
in a tiny bed, one lazy paw stuffing a pillow into the trumpet.

The picture ships beside this file as alarm-cat.jpg. Running this
program copies those exact bytes to entry.png in the output directory
(/output, or MAKEFUN_OUTPUT_DIR when set), so every run is identical.
Standard library only; nothing here touches the network.
"""

import os
import sys
from pathlib import Path

GATE_MAX_BYTES = 1024 * 1024
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
PICTURE_NAME = "alarm-cat.jpg"


def jpeg_dimensions(blob):
    """Return (width, height) parsed from a JPEG start-of-frame block."""
    if len(blob) < 4 or blob[0] != 0xFF or blob[1] != 0xD8:
        raise ValueError("missing JPEG start-of-image marker")
    cursor = 2
    while cursor + 4 <= len(blob):
        if blob[cursor] != 0xFF:
            raise ValueError("expected a JPEG marker at %d" % cursor)
        marker = blob[cursor + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height = int.from_bytes(blob[cursor + 5:cursor + 7], "big")
            width = int.from_bytes(blob[cursor + 7:cursor + 9], "big")
            return width, height
        if marker == 0xD9 or marker == 0xDA:
            break
        segment = int.from_bytes(blob[cursor + 2:cursor + 4], "big")
        if segment < 2:
            raise ValueError("corrupt JPEG segment length")
        cursor += 2 + segment
    raise ValueError("no start-of-frame block in JPEG")


def validate(blob):
    """Check the shipped picture against the gate before writing it."""
    if not blob:
        raise ValueError("picture file is empty")
    if blob[:2] != b"\xff\xd8":
        raise ValueError("picture does not start with a JPEG marker")
    if not blob.endswith(b"\xff\xd9"):
        raise ValueError("picture is truncated: no end-of-image marker")
    if len(blob) > GATE_MAX_BYTES:
        raise ValueError(
            "picture is %d bytes, over the %d byte gate cap"
            % (len(blob), GATE_MAX_BYTES)
        )
    width, height = jpeg_dimensions(blob)
    if width > EXPECTED_WIDTH or height > EXPECTED_HEIGHT:
        raise ValueError(
            "picture is %dx%d, over the %dx%d gate cap"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
        raise ValueError(
            "picture is %dx%d, expected %dx%d"
            % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
        )
    return width, height


def main():
    here = Path(__file__).resolve().parent
    blob = (here / PICTURE_NAME).read_bytes()
    try:
        width, height = validate(blob)
    except ValueError as problem:
        print("refusing to write entry: %s" % problem, file=sys.stderr)
        return 1
    destination_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    destination_dir.mkdir(parents=True, exist_ok=True)
    target = destination_dir / "entry.png"
    target.write_bytes(blob)
    print("wrote %s (%d bytes, %dx%d)" % (target, len(blob), width, height))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
