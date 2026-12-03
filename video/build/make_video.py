"""Build the video-mode page for the submission video: one self-contained HTML file (no network).

    python3 make_video.py                      # -> video/out/s2_video.html
    python3 make_video.py --flowchart PATH     # use another flowchart SVG (default video/flowchart.svg)

The page is driven by a pure function of video time: window.renderAt(sec), window.VIDEO_DURATION.
Open it with ?autoplay=1 to play in real time (space = pause, left/right = previous/next beat, ?beat=<id> starts
at a beat), or ?sec=12.5 to show one frame. video/render_video.py turns it into an MP4.

Data: s2_multi_stop with the encounter phase (perception/encounter_sim, seed 1, no LLM tour questions), the same
run as `python3 -m perception.encounter_sim.replay s2_multi_stop --llm replay --no-diagram`.
Storyboard: video/beats.json. Flowchart: video/flowchart.svg, inlined at build time (a placeholder if missing).
"""
import argparse, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import make_replay                                            # build() (not edited; its TEMPLATE is swapped for one call)
from perception.encounter_sim.llm import FakeLLM
from perception.encounter_sim.run import run

TEMPLATE = os.path.join(HERE, "viz", "video_template.html")
BEATS = os.path.join(HERE, "video", "beats.json")
FLOWCHART = os.path.join(HERE, "video", "flowchart.svg")
OUT = os.path.join(HERE, "video", "out", "s2_video.html")

MODS = ["group", "perception", "signals", "profile", "decide", "exclusion", "additions", "nextstop", "content", "behaviour"]
EDGES = ["e_sense", "e_signals", "e_profile", "e_decide", "e_content", "e_act", "e_react", "e_test_loop", "e_next_loop"]


def placeholder_svg():
    """Crude stand-in with the agreed ids, used until video/flowchart.svg exists."""
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 860" id="flowchart"><style>'
         '.box{fill:#fff;stroke:#cfccc5;stroke-width:1.5}.t{font:600 24px sans-serif;fill:#1f2328}'
         '.line{fill:none;stroke:#a3a7ae;stroke-width:2}g.mod.on .box{stroke:#2f6fdf;stroke-width:3;fill:#e8f0fd}'
         'g.edge.on .line{stroke:#2f6fdf;stroke-width:3.5}svg.dim g.mod:not(.on),svg.dim g.edge:not(.on){opacity:.35}</style>']
    for i, m in enumerate(MODS):
        y = 20 + i * 82
        s.append(f'<g id="{m}" class="mod"><rect class="box" x="60" y="{y}" width="640" height="60" rx="10"/>'
                 f'<text class="t" x="80" y="{y + 38}">{m}</text></g>')
    for i, e in enumerate(EDGES):
        y = 80 + i * 82
        s.append(f'<g id="{e}" class="edge"><path class="line" d="M380 {y} V{y + 22}"/></g>')
    return "".join(s) + "</svg>"


def load_flowchart(path):
    if not path or not os.path.exists(path):
        print(f"flowchart: {path} not found, using the placeholder", file=sys.stderr)
        return placeholder_svg()
    svg = open(path).read()
    svg = re.sub(r"<\?xml[^>]*\?>|<!DOCTYPE[^>]*>", "", svg).strip()
    m = re.search(r"<svg\b[^>]*>", svg)
    tag = m.group(0)
    if "viewBox" not in tag:
        w = re.search(r'\bwidth="([\d.]+)', tag); h = re.search(r'\bheight="([\d.]+)', tag)
        tag = tag.replace("<svg", f'<svg viewBox="0 0 {w.group(1)} {h.group(1)}"', 1)
    tag = re.sub(r'\s(width|height)="[^"]*"', "", tag)          # CSS sizes it (fit to the panel)
    missing = [i for i in MODS + EDGES if f'id="{i}"' not in svg]
    if missing:
        print(f"flowchart: ids missing from {path}: {missing}", file=sys.stderr)
    return svg[:m.start()] + tag + svg[m.end():]


def build(flowchart=FLOWCHART, seed=1):
    records, sim, info = run("s2_multi_stop", llm=FakeLLM(), seed=seed, pending=True, tour_questions=False)
    beats = json.load(open(BEATS))
    video = {"beats": beats["beats"], "fps": beats.get("fps", 30), "scenario": beats.get("scenario", "")}
    old = make_replay.TEMPLATE
    make_replay.TEMPLATE = TEMPLATE
    try:
        html = make_replay.build(records, sim)
    finally:
        make_replay.TEMPLATE = old
    blob = json.dumps(video, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    assert "/*VIDEO*/null" in html and "<!--FLOWCHART-->" in html
    return html.replace("/*VIDEO*/null", blob).replace("<!--FLOWCHART-->", load_flowchart(flowchart))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--flowchart", default=FLOWCHART)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", default=OUT)
    a = ap.parse_args()
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w") as f:
        f.write(build(a.flowchart, a.seed))
    print(f"wrote {a.out} ({os.path.getsize(a.out) // 1024} KB)")


if __name__ == "__main__":
    main()
