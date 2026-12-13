import json, sys, os
from kokoro_onnx import Kokoro
import soundfile as sf
V = sys.argv[1] if len(sys.argv) > 1 else "af_heart"
k = Kokoro("/home/claude/voices/kokoro/kokoro-v1.0.onnx", "/home/claude/voices/kokoro/voices-v1.0.bin")
p = json.load(open("plan.json"))
os.makedirs("audio", exist_ok=True)
fix = lambda s: s.replace("speedtest dot net", "speed test dot net")
total = 0
for sc in p:
    n = len(sc["caps"])
    for i, c in enumerate(sc["caps"]):
        fn = f"audio/{sc['scene']:02d}_{i:02d}.wav"
        s, sr = k.create(fix(c["text"]), voice=V, speed=1.0, lang="en-us")
        sf.write(fn, s, sr)
        c["dur"] = round(len(s) / sr + (0.6 if i == n - 1 else 0.2), 3)
        total += c["dur"]
json.dump(p, open("plan.json", "w"), indent=1)
print("total", round(total, 1))
