"""news-image-20261127 entrypoint.

Copies the pre-rendered front page (entry.png, drawn by build_image.py
in this session) into the grader's output directory.

Stdlib only, no network, no clock reads: the copy is a pure byte copy,
so two runs write identical bytes. The file is checked against the
competition's 1 MiB ceiling before it is copied.
"""

import hashlib
import os
import shutil

LIMIT = 1048576  # 1 MiB, per the competition rules

HERE = os.path.dirname(os.path.abspath(__file__))
IMAGE = os.path.join(HERE, "entry.png")


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(1 << 16)
            if not block:
                return h.hexdigest()
            h.update(block)


def main():
    size = os.path.getsize(IMAGE)
    if size > LIMIT:
        raise SystemExit(f"entry.png is {size} bytes, over the 1 MiB cap")
    target = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(target, exist_ok=True)
    out = os.path.join(target, "entry.png")
    shutil.copyfile(IMAGE, out)
    if digest(out) != digest(IMAGE):
        raise SystemExit("entry.png copy failed its byte check")


if __name__ == "__main__":
    main()
