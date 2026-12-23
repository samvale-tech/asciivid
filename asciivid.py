import os
import subprocess
import sys
import tempfile
import time
import shutil
from pathlib import Path

os.system("")

FPS = 10
CELL_ASPECT = 2.0
AUDIO_DELAY = 0.0
RAMP = " .:-=+*#%@"
BACKGROUND = "color"


def color_text(r, g, b, text, background="black"):
    if background == "color":
        bg = f"\x1b[48;2;{r // 4};{g // 4};{b // 4}m"
    elif background == "none":
        bg = ""
    else:
        bg = "\x1b[48;2;0;0;0m"
    return f"{bg}\x1b[38;2;{r};{g};{b}m{text}\x1b[0m"


def render_frame(data, width, height, pad_left):
    lines = []
    for y in range(height):
        row = []
        for x in range(width):
            i = (y * width + x) * 3
            r, g, b = data[i], data[i + 1], data[i + 2]
            brightness = (r * 299 + g * 587 + b * 114) // 1000
            char = RAMP[brightness * (len(RAMP) - 1) // 255]
            row.append(color_text(r, g, b, char, BACKGROUND))
        lines.append(" " * pad_left + "".join(row))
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


def probe_size(path):
    command = [
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height",
        "-of", "csv=p=0",
        str(path),
    ]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode != 0 or "," not in result.stdout:
        sys.exit(f"Could not read the video size.\n{result.stderr}")
    w, h = result.stdout.strip().split(",")
    return int(w), int(h)


def fit_size(src_w, src_h, max_w, max_h):
    width = max_w
    height = round(width * src_h / (src_w * CELL_ASPECT))
    if height > max_h:
        height = max_h
        width = round(height * CELL_ASPECT * src_w / src_h)
    return max(width, 1), max(height, 1)


if len(sys.argv) < 2:
    sys.exit('Usage: python3 asciivid.py "<youtube-url>"')
url = sys.argv[1]


with tempfile.TemporaryDirectory(prefix="asciivid_") as workdir:
    workdir = Path(workdir)
    video_path = download_video(url, workdir)

    src_w, src_h = probe_size(video_path)
    cols, rows = shutil.get_terminal_size()
    width, height = fit_size(src_w, src_h, cols, rows - 1)
    pad_left = (cols - width) // 2
    pad_top = (rows - 1 - height) // 2
    frame_size = width * height * 3
    
    command = [
        "ffmpeg", "-v", "error", "-nostdin",
        "-i", str(video_path),
        "-an",
        "-vf", f"scale={width}:{height},fps={FPS}",
        "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-",
    ]
    process = subprocess.Popen(command,stdout=subprocess.PIPE)

    audio_command = [
        "ffplay", "-nodisp", "-vn", "-autoexit",
        "-loglevel", "quiet",
        str(video_path),
    ]
    audio = subprocess.Popen(
        audio_command,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    start = time.perf_counter() + AUDIO_DELAY
    frame_number = 0
    try:
        sys.stdout.write("\x1b[2J\x1b[?25l")
        while True:
            data = process.stdout.read(frame_size)
            if len(data) < frame_size:
                break
            due = start + frame_number / FPS
            now = time.perf_counter()
            frame_number += 1
            if now - due > 1 / FPS:
                continue
            if due > now:
                time.sleep(due - now)
            sys.stdout.write(
                f"\x1b[{pad_top + 1};1H"
                + render_frame(data, width, height, pad_left)
            )
            sys.stdout.flush()
    finally:
        sys.stdout.write("\x1b[0m\x1b[?25h\n")
        process.kill()
        audio.kill()