import argparse
import os
import subprocess
import sys
import tempfile
import time
import shutil
from pathlib import Path

os.system("")

CELL_ASPECT = 2.0
RAMP = " .:-=+*#%@"
REQUIRED_TOOLS = {
    "yt-dlp": "downloads the video",
    "ffmpeg": "decodes the video",
    "ffprobe": "reads the video size",
    "ffplay": "plays the audio",
    "deno": "lets yt-dlp solve YouTube's JavaScript checks",
}<


def color_text(r, g, b, text, background="black"):
    if background == "color":
        bg = f"\x1b[48;2;{r // 4};{g // 4};{b // 4}m"
    elif background == "none":
        bg = ""
    else:
        bg = "\x1b[48;2;0;0;0m"
    return f"{bg}\x1b[38;2;{r};{g};{b}m{text}\x1b[0m"


def render_frame(data, width, height, pad_left, background):
    lines = []
    for y in range(height):
        row = []
        for x in range(width):
            i = (y * width + x) * 3
            r, g, b = data[i], data[i + 1], data[i + 2]
            brightness = (r * 299 + g * 587 + b * 114) // 1000
            char = RAMP[brightness * (len(RAMP) - 1) // 255]
            row.append(color_text(r, g, b, char, background))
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


def install_hint():
    if sys.platform == "win32":
        return "Try: winget install Gyan.FFmpeg yt-dlp.yt-dlp DenoLand.Deno"
    if sys.platform == "darwin":
        return "Try: brew install ffmpeg yt-dlp deno"
    return "Install them with your package manager"


def check_tools():
    missing = [name for name in REQUIRED_TOOLS if shutil.which(name) is None]
    if not missing:
        return
    lines = ["Missing required tools:"]
    for name in missing:
        lines.append(f" - {name}: {REQUIRED_TOOLS[name]}")
    lines.append("")
    lines.append(install_hint())
    sys.exit("\n".join(lines))


class HelpFormatter(argparse.HelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        if prefix is None:
            prefix = "Usage: "
        super().add_usage(usage, actions, groups, prefix)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Play a YouTube video as color ASCII art with audio in the terminal.",
        formatter_class=HelpFormatter,
        add_help=False,
    )

    options = parser.add_argument_group("Options")
    options.add_argument(
        "-h", "--help", action="help",
        help="Show this help message and exit"
    )
    options.add_argument(
        "--background",
        choices=["color", "black", "none"],
        default="color",
        help="Cell background: color (dimmed pixel color), black (solid black) or none (terminal default)",
    )
    options.add_argument(
        "--fps", type=int, default=30, metavar="{fps}",
        help="Frames per second to draw (default: 30)",
    )
    options.add_argument(
        "--audio-delay", type=float, default=0.0, metavar="{audio-delay}",
        help="The delay of the audio (default: 0.0)",
    )
    
    video = parser.add_argument_group("Video")
    video.add_argument("url", help="The YouTube link (put it in quotes)")

    args = parser.parse_args()
    if args.fps < 1:
        parser.error("--fps must be at least 1")
    return args


args = parse_args()
check_tools()
url = args.url
fps = args.fps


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
        "-vf", f"scale={width}:{height},fps={fps}",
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

    start = time.perf_counter() + args.audio_delay
    frame_number = 0
    try:
        sys.stdout.write("\x1b[2J\x1b[?25l")
        while True:
            data = process.stdout.read(frame_size)
            if len(data) < frame_size:
                break
            due = start + frame_number / fps
            now = time.perf_counter()
            frame_number += 1
            if now - due > 1 / fps:
                continue
            if due > now:
                time.sleep(due - now)
            sys.stdout.write(
                f"\x1b[{pad_top + 1};1H"
                + render_frame(data, width, height, pad_left, args.background)
            )
            sys.stdout.flush()
    except KeyboardInterrupt:
        pass
    finally:
        sys.stdout.write("\x1b[0m\x1b[?25h\n")
        process.kill()
        audio.kill()
        process.wait()
        audio.wait()