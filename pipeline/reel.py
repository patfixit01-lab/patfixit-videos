"""Build a vertical 9:16 Reel from the battery video's scenes, with its own short narration."""
import json, os, subprocess, sys
import cairocffi as cairo
import soundfile as sf
from kokoro_onnx import Kokoro
import scenes
from draw import BG, WHITE, ORANGE, RED, PANEL, rr, text

RW, RH = 1080, 1920
BEATS_DEFAULT = [
    (0, "Your phone dies by lunch? Before you buy a new one, open this screen."),
    (2, "Settings, then Battery. It lists which apps used the most power. Barely opened one near the top? That's your culprit."),
    (3, "Then turn on auto brightness,"),
    (4, "turn off background refresh,"),
    (5, "set location to while using the app,"),
    (6, "use Wi-Fi where signal is weak,"),
    (7, "mute apps you never act on,"),
    (8, "install updates,"),
    (9, "and keep it out of the heat."),
    (10, "Still bad? Check battery health. A new battery costs far less than a new phone."),
    (-1, "Seven fixes in full, on YouTube. Search Patfixit."),
]


BEATS = [tuple(b) for b in json.load(open("reel.json"))] if os.path.exists("reel.json") else BEATS_DEFAULT


def wrap(cr, s, size, maxw):
    cr.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    cr.set_font_size(size)
    lines, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if cr.text_extents(t)[4] > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    lines.append(cur)
    return lines


def frame(scene_idx, cap, out):
    surf = cairo.ImageSurface(cairo.FORMAT_RGB24, RW, RH)
    cr = cairo.Context(surf)
    cr.set_source_rgb(*BG); cr.paint()
    # brand
    rr(cr, 60, 90, 56, 56, 12); cr.set_source_rgb(*ORANGE); cr.fill()
    text(cr, "P", 88, 132, 38, BG, align="center")
    text(cr, "PATFIXIT", 136, 131, 38, WHITE)
    if scene_idx >= 0:
        # draw the 16:9 scene, scaled into the middle of the vertical frame
        s = cairo.ImageSurface(cairo.FORMAT_RGB24, 1920, 1080)
        scenes.SCENES[scene_idx](cairo.Context(s))
        cr.save()
        k = RW / 1320
        cr.translate(-300 * k, 430)
        cr.scale(k, k)
        cr.set_source_surface(s, 0, 0); cr.paint()
        cr.restore()
    else:
        text(cr, "FULL VIDEO", RW / 2, 820, 110, WHITE, align="center")
        text(cr, "ON YOUTUBE", RW / 2, 950, 110, ORANGE, align="center")
        rr(cr, 240, 1040, 600, 120, 60); cr.set_source_rgb(*RED); cr.fill()
        text(cr, "Search Patfixit", RW / 2, 1118, 52, WHITE, align="center")
    # big caption
    lines = wrap(cr, cap, 64, RW - 140)
    top = 1300
    rr(cr, 50, top - 70, RW - 100, len(lines) * 84 + 60, 28)
    cr.set_source_rgba(0, 0, 0, 0.8); cr.fill()
    for i, l in enumerate(lines):
        text(cr, l, RW / 2, top + i * 84, 64, WHITE, align="center")
    surf.write_to_png(out)


def main(out_name):
    os.makedirs("reel", exist_ok=True)
    k = Kokoro("/home/claude/voices/kokoro/kokoro-v1.0.onnx", "/home/claude/voices/kokoro/voices-v1.0.bin")
    clips, auds = [], []
    for i, (sc, line) in enumerate(BEATS):
        a, sr = k.create(line, voice="af_heart", speed=1.05, lang="en-us")
        wav = f"reel/{i:02d}.wav"; sf.write(wav, a, sr)
        dur = round(len(a) / sr + 0.25, 3)
        png = f"reel/{i:02d}.png"; frame(sc, line, png)
        mp4 = f"reel/{i:02d}.mp4"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", "30", "-i", png,
                        "-vf", f"format=yuv420p,loop=-1:1,trim=duration={dur}" + (",fade=t=in:st=0:d=0.2" if i == 0 else ""),
                        "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30", mp4], check=True)
        pad = f"reel/{i:02d}_pad.wav"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", wav, "-af", f"aresample=48000,apad,atrim=0:{dur}",
                        "-ac", "1", "-ar", "48000", pad], check=True)
        clips.append(mp4); auds.append(pad)
    open("reel/v.txt", "w").write("".join(f"file '{os.path.basename(c)}'\n" for c in clips))
    open("reel/a.txt", "w").write("".join(f"file '{os.path.basename(c)}'\n" for c in auds))
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", "reel/v.txt", "-c", "copy", "reel/video.mp4"], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", "reel/a.txt", "-c", "copy", "reel/voice.wav"], check=True)
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", "reel/video.mp4", "-i", "reel/voice.wav", "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-shortest", "-movflags", "+faststart", out_name + ".tmp.mp4"], check=True)
    os.replace(out_name + ".tmp.mp4", out_name)


if __name__ == "__main__":
    main(sys.argv[1])
