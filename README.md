# YouTube to ASCII

Play a YouTube video as color ASCII in your terminal with synced audio.

https://github.com/user-attachments/assets/841e402b-6bf8-4d1a-a9ac-ef5519df1864

## Requirements
1. Python 3.9 or newer
2. ffmpeg (comes with ffprobe and ffplay)
3. yt-dlp
4. Deno (yt-dlp needs it for YouTube)

Install the tools with your package manager, for example:

**Arch:** `sudo pacman -S ffmpeg yt-dlp deno`
**MacOS:** `brew install ffmpeg yt-dlp deno`
**Windows:** `winget install Gyan.FFmpeg yt-dlp.yt-dlp DenoLand.Deno`

## Install and run
1. `git clone https://github.com/samvale-tech/asciivid.git`
2. `cd asciivid`
3. `python3 asciivid.py "https://youtu.be/video-id"`

On Windows, use `py` instead of `python3`. Always put the link in quotes, and if you don't use git you can use the code button also offers a .zip file download.

## Options
| Option | What it does | Default |
| --- | --- | --- |
| `--background` | Changes background between `color`, `black` or `none` | `color` |
| `--fps` | Frames per second to draw | `30` |
| `--audio-delay` | Shift picture against sound, in seconds | `0.0` |

## How it works
1. yt-dlp downloads the video into a temporary folder, which is deleted when the playback ends.
2. ffprobe reads the video's size, and the program picks a grid that matches its aspect ratio and fits your terminal. Terminal cells are about twice as tall as they are wide, so the height is adjusted to match.
3. ffmpeg shrinks the video to that grid and streams out raw pixels, 3 bytes each (one for red, one for green and another one for blue).
4. Each pixel becomes one character. Its brightness picks the character from a ramp, its color becomes the character's color, and a dimmed version of that color fills the background.
5. ffplay plays the audio while a stopwatch starts at the same moment. Each frame has a due time on that stopwatch, and a frame that is more than one frame late is skipped instead of drawn, so the picture never falls behind the sound.

The video is saved to a temporary folder and deleted when the video ends or when you force stop the program. I have tested this on Arch Linux and on Windows (`py` instead of `python3`), but it should also work on MacOS. Reports are welcome.

## Why I made this
I haven't touched Python in a while, and my skills still aren't the best, so I built this mainly as an excuse to start using it again, and to actually be able to watch YouTube on my older Linux CLI only PCs. It's rough around the edges in places, but I'm happy about how it turned out and I learned plenty along the way, which was the whole point.


