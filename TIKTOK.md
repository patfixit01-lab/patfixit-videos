# Patfixit TikTok playbook

How the vertical video (`-reel.mp4`) and `tiktok_caption` should be made. Researched 2026-12-16.
Ranking percentages quoted online are marketers' estimates, not published by TikTok. Nothing guarantees a viral video.

## Patterns worth copying
1. **Hidden in something they already own.** Past iPhone-trick TikToks in the press: Back Tap (1M views in a day),
   little-known iPhone tips (33.1M), a photo-edit recipe (7M), full-page screenshot (4M in two days).
2. **Viewers can try it while watching.** One action, on the phone in their hand.
3. **Finished viewing, shares and saves matter more than likes.** Keep it 15-30 seconds, one idea.
4. **A reason to send it:** a friend, a parent, whoever is about to travel or get a new phone.
5. **Timely beats generic** when it is real (holiday guests, new phones, current FBI/FTC scam warnings).

## Never
- Never fake a feature. Fake iPhone "privacy display" clips got 10M+ views and were then debunked by Macworld.
- Never claim "most people don't know" or any number without a source. Check each menu path on the maker's support site.

## Shape
- 0-2 s: the result or the tension, moving, with no intro or logo. Spoken line and on-screen headline use different words.
- Show the payoff first, then how to switch it on, then one Android or iPhone equivalent.
- Something on screen changes at least every 1-2 seconds. No still slides.
- Captions: 2-4 words at a time, current word in orange, baseline about y=1490 (TikTok's own text covers the bottom).
- Last line runs into the first line so the video loops.
- Start from `pipeline/examples/tiktok-backtap/make.py` (`python3 make.py stills` first, LOOK at sheet.png, then render).

## tiktok_caption (in the video's .json, 2,200 characters max)
First line restates the promise, then the exact menu path, "save this", one real question, 3-5 hashtags ending in #patfixit.
