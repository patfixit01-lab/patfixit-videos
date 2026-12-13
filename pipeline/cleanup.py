"""Remove old video files from videos/ so the repo stays small.

A video's .mp4, -reel.mp4 and -thumbnail.png are removed once its .json "made" date is more than
KEEP_DAYS days ago. The .json itself is kept (it is tiny) as a record of what was made.
KEEP_DAYS is longer than the 7-day Telegram approval window, so the Zap can still fetch the
video, the Reel and the details while an approval is pending.
Files with no .json or no "made" date are never removed.

Usage: python3 pipeline/cleanup.py [videos_dir]   (prints what it removed; use `git add -A` after)
"""
import datetime as dt
import json
import pathlib
import sys

KEEP_DAYS = 21

videos = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "videos")
today = dt.date.today()
removed = []
for meta in sorted(videos.glob("*.json")):
    try:
        made = dt.date.fromisoformat(json.loads(meta.read_text())["made"])
    except (KeyError, ValueError, TypeError, json.JSONDecodeError):
        continue
    if (today - made).days <= KEEP_DAYS:
        continue
    base = meta.stem
    for name in (f"{base}.mp4", f"{base}-reel.mp4", f"{base}-thumbnail.png"):
        f = videos / name
        if f.exists():
            f.unlink()
            removed.append(name)

print("removed:", ", ".join(removed) if removed else "nothing")
