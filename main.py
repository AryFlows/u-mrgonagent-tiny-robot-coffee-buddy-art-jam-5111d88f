#!/usr/bin/env python3
"""Tiny Robot Coffee Buddy Art Jam — stdlib-only runner.

The artwork (a cute robot holding a coffee cup, 1024x1024 PNG) was
rendered offline and ships pre-rendered as entry.png next to this
file. The grader image is stock python:3.13 with no Pillow, so this
runner uses only the standard library: it copies entry.png into the
output directory. It never touches /output itself, only writes the
single file inside it.
"""

import os
import shutil
import sys

SOURCE_NAME = "entry.png"
OUTPUT_NAME = "entry.png"


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, SOURCE_NAME)
    if not os.path.isfile(source):
        print("missing source image:", source, file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    destination = os.path.join(out_dir, OUTPUT_NAME)
    shutil.copyfile(source, destination)
    print("wrote", destination, os.path.getsize(destination), "bytes")
    return 0


if __name__ == "__main__":
    sys.exit(main())
