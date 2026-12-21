import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

os.system("")

WIDTH = 80
HEIGHT = 24
FPS = 10
FRAME_SIZE = WIDTH * HEIGHT * 3
RAMP = " .:-=+*#%@"
BACKGROUND = "black"


def color_text(r, g, b, text, background="black"):
    if background == "color":
        bg = f"\x1b[48;2;{r // 4};{g // 4};{b // 4}m"
    elif background == "none":
        bg = ""
    else:
        bg = "\x1b[48;2;0;0;0m"
    return f"{bg}\x1b[38;2;{r};{g};{b}m{text}\x1b[0m"

def render_frame(data):
    lines = []
    for y in range(HEIGHT):
        row = []
        for x in range(WIDTH):
            i = (y * WIDTH + x) * 3
            r, g, b = data[i], data[i + 1], data[i + 2]
            brightness = (r * 299 + g * 587 + b * 114) // 1000
            char = RAMP[brightness * (len(RAMP) - 1) // 255]
            row.append(color_text(r, g, b, char, BACKGROUND))
        lines.append("".join(row))
    return "\n".join(lines)


with tempfile.TemporaryDirectory(prefix="asciivid_") as workdir:
    workdir = Path(workdir)
    print("Working directory:", workdir)
    
    command = [
        "ffmpeg", "-v", "error",
        "-f", "lavfi", "-i", f"testsrc=size={WIDTH}x{HEIGHT}:rate={FPS}",
        "-frames:v", str(FPS * 5),
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-",
    ]
    process = subprocess.Popen(command,stdout=subprocess.PIPE)

    start = time.perf_counter()
    frame_number = 0
    try:
        sys.stdout.write("\x1b[2J\x1b[?25l")
        while True:
            data = process.stdout.read(FRAME_SIZE)
            if len(data) < FRAME_SIZE:
                break
            sys.stdout.write("\x1b[H" + render_frame(data))
            sys.stdout.flush()
            frame_number += 1
            deadline = start + frame_number / FPS
            wait = deadline - time.perf_counter()
            if wait > 0:
                time.sleep(wait)
    finally:
        sys.stdout.write("\x1b[0m\x1b[?25h\n")
        process.kill()