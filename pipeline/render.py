import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import scenes as draw
p = json.load(open("plan.json"))
os.makedirs("frames", exist_ok=True); os.makedirs("clips", exist_ok=True)
jobs = []
for sc in p:
    for k, c in enumerate(sc["caps"]):
        name = f"{sc['scene']:02d}_{k:02d}"
        draw.render(sc["scene"], c["text"], f"frames/{name}.png")
        jobs.append((name, c["dur"], k == 0))
def enc(j):
    name, d, first = j
    vf = f"format=yuv420p,loop=-1:1,trim=duration={d}" + (",fade=t=in:st=0:d=0.3" if first else "")
    tmp = f"clips/{name}.tmp.mp4"
    r = subprocess.run(["ffmpeg","-loglevel","error","-y","-framerate","30","-i",f"frames/{name}.png","-vf",vf,
        "-c:v","libx264","-crf","20","-preset","veryfast","-pix_fmt","yuv420p","-r","30",tmp])
    if r.returncode == 0: os.replace(tmp, f"clips/{name}.mp4")
    return r.returncode
with ThreadPoolExecutor(2) as ex: codes = list(ex.map(enc, jobs))
assert not any(codes), codes
with open("list.txt","w") as f:
    for j in jobs: f.write(f"file 'clips/{j[0]}.mp4'\n")
subprocess.run(["ffmpeg","-loglevel","error","-y","-f","concat","-safe","0","-i","list.txt","-c","copy","-movflags","+faststart","silent.tmp.mp4"],check=True)
os.replace("silent.tmp.mp4","silent.mp4")
print(len(jobs),"clips")
