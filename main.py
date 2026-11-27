"""Entry program for the news-image-20261126 bounty (b84, numbers variant).

Standard library only: the grader runs with no network and nothing
installed, so this program only copies the pre-rendered entry.png that
gen.py (Pillow, build-time) produced into the output directory.
The copy is byte-identical on every run: no timestamps, no randomness.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    dst = os.path.join(out_dir, "entry.png")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, dst)


if __name__ == "__main__":
    main()
