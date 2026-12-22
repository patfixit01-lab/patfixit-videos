# Patfixit: make one new video

This repository is the drop-off point for the Patfixit YouTube channel's automatic videos.
Each run makes ONE new video and its Instagram Reel, saves them here, and hands them to Zapier.
Nothing is posted until the owner taps Publish on Telegram; the Zapier flow handles that.

## 0. Set up the workspace

```bash
git clone --depth 1 https://github.com/patfixit01-lab/patfixit-videos /home/claude/patfixit-videos   # if not already there; shallow keeps it fast
pip install --break-system-packages -q kokoro-onnx soundfile cairocffi
mkdir -p /home/claude/voices/kokoro && cd /home/claude/voices/kokoro
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s $f ] || curl -sSL -o $f https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; done
```
Font: Inter (`fc-list | grep -i inter`); ffmpeg must be installed.

## 1. Pick the topic

Read `topics.md`. **Before picking, build the "already covered" list** and never pick anything on it:
- every title in `videos/*.json` (YouTube, Shorts, Reels and TikTok-only videos all count),
- every title already on the channel: Zapier `youtube_find_channel` gives the uploads playlist, then
  `youtube_make_api_get_request` GET `https://www.googleapis.com/youtube/v3/playlistItems?part=snippet&playlistId=<uploads id>&maxResults=50`,
- everything under "Done" in `topics.md`.
Prefer a topic that is trending THIS WEEK (search current tech news, scam warnings from FBI/FTC, big updates)
over an evergreen one, as long as you can verify it. Then take the first unchecked topic under "Up next" (or write a new one in the same
spirit if the list is empty: a practical tech fix, AI/automation how-to, honest gadget/app review, or
tips & hidden features). Never repeat a topic under "Done". Avoid anything that depends on facts newer
than you can verify; if it names a current product version, feature or price, look it up first and
leave it out if you can't confirm it.

## 2. Write the script (yt-script skill)

Use the yt-script skill's method. Faceless channel, natural AI voice: plain, friendly, no hype,
"you" language, short sentences. Never invent statistics, prices or results.
- Write 5 hooks, score them with the skill's `hookscore.py`, keep the best (aim 65+).
- Structure: hook, the turn (what this video will do), then 6–8 numbered beats, recap, ONE ask.
- 250–320 words total (about 1:40–2:10 with the voice). One beat per line in `script.txt`.
  Each line becomes one scene.

## 3. Build the video

```bash
P=/home/claude/work/<slug>; mkdir -p $P && cd $P
cp /home/claude/patfixit-videos/pipeline/*.py .
# write script.txt (one beat per line) and scenes.py (see pipeline/examples/battery/scenes.py)
python3 plan.py script.txt plan.json
python3 -W ignore synth_k.py af_heart      # Kokoro "Heart" voice; fills real timings into plan.json
python3 render.py                           # silent.mp4, 1920x1080
python3 mix.py Patfixit-<Slug>.mp4          # adds the voice; prints each scene's start time for chapters
```
`scenes.py`: copy the battery example and write ONE drawing function per script line, in order, in
the same dark navy + orange Patfixit style (helpers come from draw.py). Draw simple, clear diagrams:
phones, settings panels with toggles, checklists, icons, before/after. No logos, brand marks, real
people or copied artwork. Before rendering, draw 4–6 frames with `scenes.render(i, caption, png)` and
LOOK at them (Read the PNGs); fix overlaps or text running off the frame.

## 4. Build the Reel (Instagram and TikTok, vertical)

Read `TIKTOK.md` first. Make an animated vertical video its way, starting from
`pipeline/examples/tiktok-backtap/make.py`, 15-30 seconds. Only if that fails, use the simpler method below.

Write `reel.json`: a list of `[scene_index, "spoken line"]`, 25–45 seconds total: a punchy hook,
the fixes in quick fragments, and end with `[-1, "Full video on YouTube. Search Patfixit."]`.
```bash
python3 -W ignore reel.py Patfixit-<Slug>-reel.mp4
```

## 5. Title, description, thumbnail

- Title: under 60 characters, the subject in the first 30, with a number. Thumbnail text: 3 words max,
  different words from the title. Check pairs with yt-package `title.py` and keep the best score.
- Thumbnail: 1280x720 PNG in the same style (see the battery one in `videos/`).
- Description: 1–2 sentence summary, "Chapters" using mix.py's start times (first 0:00, every
  chapter at least 10 seconds; merge short ones), a one-line comment question, 3 hashtags incl. #patfixit.
- Write `videos/Patfixit-<Slug>.json`:
  `{"title", "description", "tags": [8 tags], "reel_caption": "<= 2,200 chars, hashtags at the end", "tiktok_caption": "see TIKTOK.md", "made": "<today, YYYY-MM-DD>"}`

## 6. Hand off

```bash
cd /home/claude/patfixit-videos
cp $P/Patfixit-<Slug>.mp4 $P/Patfixit-<Slug>-reel.mp4 $P/Patfixit-<Slug>-thumbnail.png videos/
# also update topics.md: tick the topic and move it under Done with today's date
python3 pipeline/cleanup.py   # removes video files made more than 21 days ago (keeps the .json)
git add -A && git commit -m "Add <Slug> video" && git -c push.negotiate=true push
```
Then, with the Zapier tools, run Google Drive "Upload File" (`google_drive_upload_file`) with:
- folder: `1luiz2iChbySHywmzFs33z91lNWyTMQBj` (Patfixit Uploads)
- file: `https://raw.githubusercontent.com/patfixit01-lab/patfixit-videos/main/videos/Patfixit-<Slug>.mp4`
- new_name: `Patfixit-<Slug>` (no extension; Drive adds .mp4)

That starts the "Patfixit Drive to YouTube Upload (with approval)" Zapier workflow, which reads the
.json, sends the owner a Telegram approval, and uploads on Publish. Do NOT upload to YouTube or
Instagram directly, and do not message the owner on Telegram yourself.

## 7. Check and report

Wait ~1 minute and confirm with `list_workflow_runs` on workflow `01a26e00-a5ca-7b7c-9c6d-1426394f52c9`
that a new run started for the file. Report the title, length and that it is waiting for approval.
If any step fails, stop and report what failed; never post anything any other way.
