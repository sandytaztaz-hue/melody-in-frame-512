#!/usr/bin/env python3
"""Entrypoint for the Melody in Frame make.fun entry (program/v1).

The graded artifact is a pre-rendered 1024x1024 PNG (entry.png, produced
by render_melody.py from the verified melody data). This entrypoint is
stdlib-only and deterministic: it copies entry.png beside it into the
output directory named by $MAKEFUN_OUTPUT_DIR (default /output).
No network, no randomness, no writes anywhere else.
"""

import os
import shutil


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)


if __name__ == "__main__":
    main()

# The artifact is the rendered card itself; see render_melody.py for the
# drawing code and the verified melody data it is drawn from.
