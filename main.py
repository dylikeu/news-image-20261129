#!/usr/bin/env python3
"""Copy the pre-rendered front page into the grader's output directory.

The image is rendered ahead of time by render.py (PIL, no network).
This program only places the finished PNG where the grader looks for
it, so the entry runs identically every time.
"""
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> None:
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    data = (HERE / "news.png").read_bytes()
    (out_dir / "entry.png").write_bytes(data)


if __name__ == "__main__":
    main()
