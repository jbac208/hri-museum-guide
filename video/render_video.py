"""Render the video-mode page to a silent MP4, plus the voice-over cue sheet.

    python3 video/render_video.py                         # build the page, render every frame -> video/out/s2_video.mp4
    python3 video/render_video.py --fps 10 --beats drift,test   # quick preview of some beats -> video/out/preview.mp4
    python3 video/render_video.py --stills                # one PNG per beat at mid-hold -> video/out/stills/<beat>.png
    python3 video/render_video.py --no-build              # reuse video/out/s2_video.html

Needs playwright (python) + google-chrome + ffmpeg. Frames are piped to ffmpeg as JPEG (no temp files).
Also writes video/out/beat_times.md: each beat's start/end in video time, tag and VO line.
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
OUT = os.path.join(HERE, "out")
PAGE = os.path.join(OUT, "s2_video.html")
CHROME = "/usr/bin/google-chrome"
FFMPEG = "/usr/local/bin/ffmpeg"


def mmss(s):
    return f"{int(s // 60):02d}:{s % 60:04.1f}"


def cue_sheet(beats, path):
    rows = ["| # | beat | start | end | dur | sim t | tag | voice-over |", "|---|---|---|---|---|---|---|---|"]
    for i, b in enumerate(beats):
        sim = "card" if b["card"] else f"{b['t0']:g} → {b['t1']:g} s"
        tag = (b["tag"] or "").replace("|", "\\|")
        vo = (b["vo"] or "").replace("|", "\\|")
        rows.append(f"| {i + 1} | {b['id']} | {mmss(b['start'])} | {mmss(b['end'])} | {b['end'] - b['start']:.1f} s | {sim} | {tag} | {vo} |")
    total = beats[-1]["end"]
    with open(path, "w") as f:
        f.write(f"# Voice-over cue sheet (s2_video.mp4, {mmss(total)} = {total:.1f} s)\n\n"
                "Times are video time. Each beat plays its sim span, then holds (see video/beats.json).\n\n" + "\n".join(rows) + "\n")


def open_page(pw, page_path):
    browser = pw.chromium.launch(executable_path=CHROME, args=["--hide-scrollbars", "--force-color-profile=srgb"])
    page = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1, color_scheme="light")
    page.goto("file://" + page_path)
    page.wait_for_function("window.renderAt && document.fonts.status === 'loaded'")
    return browser, page


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fps", type=float)
    ap.add_argument("--beats", help="comma-separated beat ids (preview)")
    ap.add_argument("--stills", action="store_true")
    ap.add_argument("--at", help="comma-separated video seconds to save as stills")
    ap.add_argument("--no-build", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if not a.no_build:
        import make_video
        with open(PAGE, "w") as f:
            f.write(make_video.build())
    fps = a.fps or json.load(open(os.path.join(HERE, "beats.json"))).get("fps", 30)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        browser, page = open_page(pw, PAGE)
        beats = page.evaluate("window.BEATS")
        dur = page.evaluate("window.VIDEO_DURATION")
        cue_sheet(beats, os.path.join(OUT, "beat_times.md"))
        if a.stills or a.at:
            d = os.path.join(OUT, "stills")
            os.makedirs(d, exist_ok=True)
            want = set(a.beats.split(",")) if a.beats else None
            shots = []
            if a.at:
                shots = [(f"at_{float(s):06.2f}", float(s)) for s in a.at.split(",")]
            else:
                for b in beats:
                    if want and b["id"] not in want:
                        continue
                    bj = next(x for x in json.load(open(os.path.join(HERE, "beats.json")))["beats"] if x["id"] == b["id"])
                    hold = bj.get("hold_s", 0)
                    sec = b["end"] - hold / 2 if hold > 0 else (b["start"] + b["end"]) / 2
                    shots.append((b["id"], sec))
            for name, sec in shots:
                info = page.evaluate(f"window.renderAt({sec})")
                p = os.path.join(d, f"{name}.png")
                page.screenshot(path=p)
                print(f"{p}  sec={sec:.2f} beat={info['beat']} t={info['t']:.1f} {info['phase']}")
            browser.close()
            return
        spans = [(0.0, dur)]
        if a.beats:
            ids = a.beats.split(",")
            spans = [(b["start"], b["end"]) for b in beats if b["id"] in ids]
        out = a.out or os.path.join(OUT, "preview.mp4" if a.beats or a.fps else "s2_video.mp4")
        n_total = sum(int(round((e - s) * fps)) for s, e in spans)
        ff = subprocess.Popen([FFMPEG, "-y", "-loglevel", "error", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", f"{fps:g}", "-i", "-",
                               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", f"{fps:g}",
                               "-movflags", "+faststart", out], stdin=subprocess.PIPE)
        k = 0
        for s, e in spans:
            for j in range(int(round((e - s) * fps))):
                page.evaluate(f"window.renderAt({s + j / fps})")
                ff.stdin.write(page.screenshot(type="jpeg", quality=92))
                k += 1
                if k % 300 == 0:
                    print(f"{k}/{n_total} frames", file=sys.stderr)
        ff.stdin.close()
        ff.wait()
        browser.close()
    print(f"wrote {out}: {k} frames at {fps:g} fps = {k / fps:.1f} s; cue sheet {os.path.join(OUT, 'beat_times.md')}")


if __name__ == "__main__":
    main()
