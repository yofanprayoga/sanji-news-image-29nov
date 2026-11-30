#!/usr/bin/env python3
"""Entrypoint: copy the pre-rendered front page to the output dir.

The image is rendered deterministically by render_frontpage.py during the
build; this program only ships it. Stdlib only, no network, no randomness.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main():
    os.makedirs(OUT, exist_ok=True)
    shutil.copyfile(os.path.join(HERE, "entry.png"),
                    os.path.join(OUT, "entry.png"))


if __name__ == "__main__":
    main()
