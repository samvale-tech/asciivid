import os
import subprocess
import tempfile
from pathlib import Path

os.system("")

WIDTH = 80
HEIGHT = 24
RAMP = " .:-=+*#%@"
BACKGROUND = "none"


def color_text(r, g, b, text, background="black"):
    if background == "color":
        bg = f"\x1b[48;2;{r // 4};{g // 4};{b // 4}m"
    elif background == "none":
        bg = ""
    else:
        bg = "\x1b[48;2;0;0;0m"
    return f"{bg}\x1b[38;2;{r};{g};{b}m{text}\x1b[0m"


with tempfile.TemporaryDirectory(prefix="asciivid_") as workdir:
    workdir = Path(workdir)
    print("Working directory:", workdir)
    
    command = [
        "ffmpeg", "-v", "error",
        "-f", "lavfi", "-i", f"testsrc=size={WIDTH}x{HEIGHT}:rate=1",
        "-frames:v", "1",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-",
    ]
    result = subprocess.run(command, capture_output=True)
    data = result.stdout

    print("Bytes received:", len(data))

    for y in range(HEIGHT):
        for x in range(WIDTH):
            i = (y * WIDTH + x) * 3
            r, g, b = data[i], data[i + 1], data[i + 2]
            brightness = (r * 299 + g * 587 + b * 114) // 1000
            char = RAMP[brightness * (len(RAMP) - 1) // 255]
            print(color_text(r, g, b, char, BACKGROUND), end="")
        print()