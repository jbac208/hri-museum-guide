"""Generate video/flowchart.svg (abstracted system flowchart for the SDC video)
and video/flowchart_test.html (cycles .on states for checking the highlight look).

Standard library only. Run: python3 video/make_flowchart.py
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
W, H = 760, 860
L, R = 48, 740          # main column
RAIL = 22               # x of the big "group reacts" loop
ACC = "#2f6fdf"

STYLE = f"""
  .bg {{ fill: none; }}
  text {{ font-family: -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
  .t  {{ font-size: 24px; font-weight: 600; fill: #1f2328; }}
  .s  {{ font-size: 20px; fill: #6b7280; }}
  .note {{ font-size: 20px; font-style: italic; fill: #6b7280; }}
  .hdr {{ font-size: 24px; font-weight: 700; fill: #1f2328; letter-spacing: .02em; }}
  .elab {{ font-size: 20px; fill: #6b7280; }}
  .chip {{ fill: #ffffff; }}
  .box {{ fill: #ffffff; stroke: #cfccc5; stroke-width: 1.5; }}
  .pill {{ fill: #f6f5f2; stroke: #cfccc5; stroke-width: 1.5; }}
  .cont {{ fill: #f6f5f2; stroke: #e3e1dc; stroke-width: 1.5; }}
  .cont-chip {{ fill: #f6f5f2; }}
  .line {{ fill: none; stroke: #a3a7ae; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }}
  .head {{ fill: #a3a7ae; stroke: none; }}

  g.mod, g.edge {{ transition: opacity .25s ease; }}
  .box, .pill, .cont, .t, .hdr, .s, .note, .line, .head, .elab {{
    transition: fill .25s ease, stroke .25s ease, stroke-width .25s ease; }}

  g.mod.on .box, g.mod.on .pill {{ stroke: {ACC}; stroke-width: 3; fill: #e8f0fd; }}
  g.mod.on .cont {{ stroke: {ACC}; stroke-width: 3; fill: #f1f6fe; }}
  g.mod.on .t, g.mod.on .hdr {{ fill: {ACC}; }}
  g.mod.on .s, g.mod.on .note {{ fill: #3d5a8a; }}

  g.edge.on .line {{ stroke: {ACC}; stroke-width: 3.5; stroke-dasharray: 11 7;
    animation: flow .9s linear infinite; }}
  g.edge.on .head {{ fill: {ACC}; }}
  g.edge.on .elab {{ fill: {ACC}; font-weight: 600; }}
  @keyframes flow {{ from {{ stroke-dashoffset: 18; }} to {{ stroke-dashoffset: 0; }} }}

  svg.dim g.mod:not(.on), svg.dim g.edge:not(.on) {{ opacity: .35; }}
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def rect(x, y, w, h, cls="box", rx=12):
    return f'<rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>'


def text(x, y, s, cls, anchor="start"):
    a = "" if anchor == "start" else f' text-anchor="{anchor}"'
    return f'<text class="{cls}" x="{x}" y="{y}"{a}>{esc(s)}</text>'


def module(mid, x, y, w, h, title, subs, center=False, extra=""):
    tx = x + w / 2 if center else x + 18
    an = "middle" if center else "start"
    parts = [rect(x, y, w, h), text(tx, y + 34, title, "t", an)]
    for i, s in enumerate(subs):
        parts.append(text(tx, y + 64 + 26 * i, s, "s", an))
    return f'<g id="{mid}" class="mod">{"".join(parts)}{extra}</g>'


def head(x, y, d, s=9):
    """Arrowhead with tip at (x, y) pointing in direction d (up/down/left/right)."""
    if d == "down":
        pts = [(x, y), (x - s, y - 1.6 * s), (x + s, y - 1.6 * s)]
    elif d == "up":
        pts = [(x, y), (x - s, y + 1.6 * s), (x + s, y + 1.6 * s)]
    elif d == "right":
        pts = [(x, y), (x - 1.6 * s, y - s), (x - 1.6 * s, y + s)]
    else:
        pts = [(x, y), (x + 1.6 * s, y - s), (x + 1.6 * s, y + s)]
    return '<path class="head" d="M' + " L".join(f"{a:g},{b:g}" for a, b in pts) + ' Z"/>'


BACK = 14  # line stops this far before the arrow tip (under the head)


def vedge(eid, x, y0, y1, label=None, lx=None, ly=None, anchor="start"):
    d = "down" if y1 > y0 else "up"
    ye = y1 - BACK if d == "down" else y1 + BACK
    parts = [f'<path class="line" d="M{x},{y0} L{x},{ye}"/>', head(x, y1, d)]
    if label:
        parts.append(text(lx, ly, label, "elab", anchor))
    return f'<g id="{eid}" class="edge">{"".join(parts)}</g>'


def build():
    o = []
    cx = (L + R) / 2  # 394

    # ---- rows -------------------------------------------------------------
    gy0, gy1 = 14, 70                  # group pill
    py0, py1 = 114, 190                # perception
    sy0, sy1 = 222, 298                # signals
    ry0, ry1 = 330, 430                # profile + content
    PR = 496                           # profile right edge
    CL = 516                           # content left edge
    dy0, dy1 = 486, 700                # decide container
    my0, my1 = 530, 648                # decide inner modules
    loop_y = 676                       # next-stop loop line
    by0, by1 = 744, 820                # behaviour

    # decide inner columns
    pad, gap = 16, 14
    mw = (R - L - 2 * pad - 2 * gap) / 3
    xs = [L + pad + i * (mw + gap) for i in range(3)]
    mc = [x + mw / 2 for x in xs]      # centres: exclusion, additions, nextstop

    # ---- containers and modules (decide container first, inner modules are siblings) --
    o.append(f'<g id="decide" class="mod">{rect(L, dy0, R - L, dy1 - dy0, "cont", 16)}'
             f'{text(L + 18, dy0 + 32, "Decide", "hdr")}</g>')

    gw = 300
    o.append(f'<g id="group" class="mod">{rect(cx - gw / 2, gy0, gw, gy1 - gy0, "pill", 28)}'
             f'{text(cx, gy0 + 36, "Tour group", "t", "middle")}</g>')

    o.append(module("perception", L, py0, R - L, py1 - py0, "Perception",
                    ["who is here · tour-only IDs · companions · child/adult"]))
    o.append(module("signals", L, sy0, R - L, sy1 - sy0, "Signal layer",
                    ["behaviour vs own baseline → linger · drift · ask · bid · barrier"]))
    note = text(PR - 18, ry0 + 90, "deleted at tour end", "note", "end")
    o.append(module("profile", L, ry0, PR - L, ry1 - ry0, "Profile store",
                    ["pending → confirmed / dropped guesses", "steering credit"], extra=note))
    o.append(module("content", CL, ry0, R - CL, ry1 - ry0, "Curated content",
                    ["core + additions,", "staff-approved"], center=True))

    o.append(module("exclusion", xs[0], my0, mw, my1 - my0, "Exclusion first",
                    ["bid + barrier →", "fix the barrier"]))
    o.append(module("additions", xs[1], my0, mw, my1 - my0, "Test a guess",
                    ["add content ·", "check uptake"]))
    o.append(module("nextstop", xs[2], my0, mw, my1 - my0, "Next stop",
                    ["average without", "misery · pace"]))

    o.append(module("behaviour", L, by0, R - L, by1 - by0, "Behaviour",
                    ["speech to the group · gaze · body turn · pace"]))

    # ---- edges --------------------------------------------------------------
    o.append(vedge("e_sense", cx, gy1, py0, "natural behaviour", cx + 16, gy1 + 30))
    o.append(vedge("e_signals", cx, py1, sy0))
    o.append(vedge("e_profile", (L + PR) / 2, sy1, ry0))
    o.append(vedge("e_decide", mc[0], ry1, dy0))
    o.append(vedge("e_content", (CL + R) / 2, ry1, dy0))
    o.append(vedge("e_act", cx, dy1, by0))

    # within-stop test loop: profile -> additions (down) and additions -> profile (up)
    xa, xb = mc[1] - 30, mc[1] + 30
    o.append('<g id="e_test_loop" class="edge">'
             f'<path class="line" d="M{xa},{ry1} L{xa},{my0 - BACK}"/>{head(xa, my0, "down")}'
             f'<path class="line" d="M{xb},{my0} L{xb},{ry1 + BACK}"/>{head(xb, ry1, "up")}'
             f'{text(xb + 14, ry1 + 34, "confirm / drop", "elab")}</g>')

    # outer stop-to-stop loop inside the decide box: nextstop -> exclusion
    r = 12
    x0, x1 = mc[2], mc[0]
    lab_w = 112
    o.append('<g id="e_next_loop" class="edge">'
             f'<path class="line" d="M{x0},{my1} L{x0},{loop_y - r} Q{x0},{loop_y} {x0 - r},{loop_y} '
             f'L{x1 + r},{loop_y} Q{x1},{loop_y} {x1},{loop_y - r} L{x1},{my1 + BACK}"/>'
             f'{head(x1, my1, "up")}'
             f'<rect class="cont-chip" x="{cx - lab_w / 2}" y="{loop_y - 13}" width="{lab_w}" height="26"/>'
             f'{text(cx, loop_y + 7, "next stop", "elab", "middle")}</g>')

    # main loop: behaviour -> group, up the left rail
    r = 16
    ym = (by0 + by1) / 2
    gym = (gy0 + gy1) / 2
    gl = cx - gw / 2
    o.append('<g id="e_react" class="edge">'
             f'<path class="line" d="M{L},{ym} L{RAIL + r},{ym} Q{RAIL},{ym} {RAIL},{ym - r} '
             f'L{RAIL},{gym + r} Q{RAIL},{gym} {RAIL + r},{gym} L{gl - BACK},{gym}"/>'
             f'{head(gl, gym, "right")}'
             f'{text(RAIL + 22, gym + 30, "group reacts", "elab")}</g>')

    # edges drawn under modules? Draw edges after so heads sit on top of borders.
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
           f'width="{W}" height="{H}" id="flowchart">\n<style>{STYLE}</style>\n'
           + '<g transform="translate(0,13)">\n' + "\n".join(o) + "\n</g>\n</svg>\n")
    return svg


TEST_HTML = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>flowchart highlight test</title>
<style>
  body { margin: 0; background: #f6f5f2; }
  .card { background: #fff; width: 760px; margin: 20px; border: 1px solid #e3e1dc; border-radius: 12px; }
  .card svg { display: block; width: 760px; height: auto; }
  #state { font: 16px sans-serif; color: #6b7280; margin: 0 20px; }
</style></head><body>
<div id="state"></div>
<div class="card">%SVG%</div>
<script>
  // ?s=N shows state N statically; otherwise cycles every 2.5 s.
  const states = [
    {dim: false, on: []},
    {dim: true,  on: ["group", "perception", "e_sense"]},
    {dim: true,  on: ["profile", "additions", "e_test_loop"]},
    {dim: true,  on: ["decide", "exclusion", "e_decide"]},
    {dim: true,  on: ["nextstop", "exclusion", "e_next_loop"]},
    {dim: true,  on: ["behaviour", "group", "e_react", "e_act"]},
  ];
  const svg = document.querySelector("svg");
  function show(i) {
    const s = states[i % states.length];
    svg.querySelectorAll(".on").forEach(e => e.classList.remove("on"));
    s.on.forEach(id => document.getElementById(id).classList.add("on"));
    svg.classList.toggle("dim", s.dim);
    document.getElementById("state").textContent = "state " + (i % states.length) + ": " + s.on.join(", ");
  }
  const q = new URLSearchParams(location.search).get("s");
  if (q !== null) show(+q); else { let i = 0; show(i); setInterval(() => show(++i), 2500); }
</script></body></html>
"""

if __name__ == "__main__":
    svg = build()
    (HERE / "flowchart.svg").write_text(svg, encoding="utf-8")
    (HERE / "flowchart_test.html").write_text(TEST_HTML.replace("%SVG%", svg), encoding="utf-8")
    print("wrote", HERE / "flowchart.svg", "and", HERE / "flowchart_test.html")
