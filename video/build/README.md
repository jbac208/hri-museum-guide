# Building the video

These two files belong on the `hri-video` branch (they use Jay's encounter sim in `perception/`):

- `make_video.py` → repo root
- `video_template.html` → `viz/`

Then, from the repo root on `hri-video`:

```
python3 video/render_video.py            # rebuild page + silent MP4 + cue sheet (~3 min)
python3 video/render_video.py --stills   # one PNG per beat
open video/out/s2_video.html?autoplay=1  # live playback (space = pause, ←/→ = beats)
```

Edit pacing/text in `video/beats.json`; the flowchart comes from `video/make_flowchart.py` → `video/flowchart.svg`.
