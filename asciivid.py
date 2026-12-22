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
CELL_ASPECT = 2.0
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


def download_video(url, folder):
    command = [
        "yt-dlp", "--no-playlist",
        "--remote-components", "ejs:github",
        "-f", "bv*[height<=480]+ba/b[height<=480]/b",
        "-o", str(folder / "video.%(ext)s"),
        url,
    ]
    result = subprocess.run(command)
    if result.returncode != 0:
        sys.exit("Download failed. Check the link and your yt-dlp setup.")
    files = list(folder.glob("video.*"))
    return files[0]


if len(sys.argv) < 2:
    sys.exit('Usage: python3 asciivid.py "<youtube-url>"')
url = sys.argv[1]


with tempfile.TemporaryDirectory(prefix="asciivid_") as workdir:
    workdir = Path(workdir)
    video_path = download_video(url, workdir)
    
    command = [
        "ffmpeg", "-v", "error", "-nostdin",
        "-i", str(video_path),
        "-an",
        "-vf", (
            f"scale=iw:ih/{CELL_ASPECT},"
            f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease,"
            f"pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2:black,"
            f"fps={FPS}"
        ),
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