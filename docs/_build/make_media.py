import os
import subprocess

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(HERE)
IMG = os.path.join(SITE, "assets", "img")
VIDEO = os.path.join(SITE, "assets", "video")

CLIPS = ["pong", "sprites"]


def convert(name):
    os.makedirs(VIDEO, exist_ok=True)
    gif = os.path.join(HERE, "media", name + ".gif")
    if not os.path.exists(gif):
        gif = os.path.join(SITE, name + ".gif")
    mp4 = os.path.join(VIDEO, name + ".mp4")
    poster = os.path.join(VIDEO, name + ".webp")
    if os.path.exists(mp4) and os.path.exists(poster) and os.path.getmtime(mp4) >= os.path.getmtime(gif):
        return
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", gif,
        "-movflags", "+faststart", "-pix_fmt", "yuv420p",
        "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2:flags=neighbor",
        "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-an", mp4,
    ], check=True)
    with Image.open(gif) as im:
        im.seek(0)
        im.convert("RGB").save(poster, quality=80, method=6)
    print("wrote", mp4)


for clip in CLIPS:
    convert(clip)
