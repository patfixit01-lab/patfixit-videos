"""After synth_k.py and render.py: pad each narration clip to its caption length, join, and mix onto silent.mp4."""
import json, subprocess, sys
out = sys.argv[1]
p = json.load(open("plan.json"))
with open("alist.txt", "w") as f:
    for sc in p:
        for k, c in enumerate(sc["caps"]):
            n = f"{sc['scene']:02d}_{k:02d}"
            subprocess.run(["ffmpeg","-loglevel","error","-y","-i",f"audio/{n}.wav","-af",f"aresample=48000,apad,atrim=0:{c['dur']}",
                            "-ac","1","-ar","48000","-c:a","pcm_s16le",f"audio/{n}_pad.wav"], check=True)
            f.write(f"file 'audio/{n}_pad.wav'\n")
subprocess.run(["ffmpeg","-loglevel","error","-y","-f","concat","-safe","0","-i","alist.txt","-c","copy","voice.wav"], check=True)
subprocess.run(["ffmpeg","-loglevel","error","-y","-i","silent.mp4","-i","voice.wav","-map","0:v","-map","1:a","-c:v","copy",
                "-af","loudnorm=I=-14:TP=-1.5:LRA=11","-c:a","aac","-b:a","192k","-ar","48000","-shortest","-movflags","+faststart",out], check=True)
t = 0
for sc in p:
    print(f"scene {sc['scene']} starts {int(t//60)}:{int(t%60):02d}")
    t += sum(c["dur"] for c in sc["caps"])
print(f"total {t:.1f}s")
