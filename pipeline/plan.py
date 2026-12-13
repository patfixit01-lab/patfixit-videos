import re, json, sys

WPM = 150


def chunks(line, maxw=14):
    sents = re.split(r"(?<=[.?!])\s+", line.strip())
    out = []
    for s in sents:
        w = s.split()
        while len(w) > maxw:
            cut = maxw
            for j in range(maxw, 5, -1):
                if w[j - 1].endswith(","):
                    cut = j
                    break
            out.append(" ".join(w[:cut]))
            w = w[cut:]
        if w:
            out.append(" ".join(w))
    return out


lines = [l for l in open(sys.argv[1]).read().split("\n") if l.strip()]
plan, t = [], 0.0
for i, l in enumerate(lines):
    caps = []
    for c in chunks(l):
        d = max(1.2, len(c.split()) / WPM * 60)
        caps.append({"text": c, "dur": round(d, 2)})
        t += d
    plan.append({"scene": i, "caps": caps})
json.dump(plan, open(sys.argv[2], "w"), indent=1)
print(len(plan), "scenes", round(t, 1), "seconds")
