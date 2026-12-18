import os
import tempfile
from pathlib import Path

os.system("")


def color_text(r, g, b, text):
    return f"\x1b[38;2;{r};{g};{b}m{text}\x1b[0m"


with tempfile.TemporaryDirectory(prefix="asciivid_") as workdir:
    workdir = Path(workdir)
    print("Working directory:", workdir)
    width = 80
    for i in range(width):
        red = i * 255 // (width - 1)
        blue = 255 - red
        print(color_text(red, 0, blue, "@"), end="")
    print()