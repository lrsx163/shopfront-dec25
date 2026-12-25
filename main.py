"""Copy the committed BYTE & BEAN shopfront picture to /output/entry.png.

Standard library only: the grader image has no PIL, and the picture itself
(entry.png, 600x800) is committed beside this file. The drawing code that
made it lives in draw_shopfront.py.
"""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    os.makedirs("/output", exist_ok=True)
    destination = "/output/entry.png"
    shutil.copyfile(source, destination)
    # The output is collected as another user, so the file itself (never the
    # /output directory) is made readable by everyone.
    try:
        os.chmod(destination, 0o644)
    except OSError:
        pass
    print("wrote", destination)


if __name__ == "__main__":
    main()
