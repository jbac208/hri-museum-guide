"""Paper figures, generated from the simulated tour (s2_multi_stop).

    python3 paper/figures/make_figures.py        # from the repo root -> paper/figures/fig_replay.pdf

Fig. 1: (a) the child (v2) excluded behind their parent at stop 2, (b) after the robot turned to
open the formation, and (c) a timeline of stop 2 (robot actions, visitor signals, uptake).
Everything is read from the end-of-tour event log, so the figure matches the replay page.
"""
import math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Patch

import json
import run_tour

T_A, T_B = 159.0, 164.0           # just before the fix / just after the child joined
STOP2 = (135.9, 250.9)            # stop 2 (ship model) in s2
ROBOT, CHILD = "#2a78d6", "#eb6834"   # categorical slots 1-2 of the default palette
INK, INK2, MUTED, SURF = "#0b0b0b", "#52514e", "#a9a8a2", "#ecebe7"
ROLE = {"v2": "v2 child", "v3": "v3 parent", "v4": "v4 reserved"}
LABEL_AT = {"v3": (-0.1, -0.3, "right"), "v4": (0.0, 0.32, "center"), "v5": (-0.18, 0.0, "right"),
            "v6": (0.17, 0.0, "left")}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 6.5, "axes.linewidth": 0.5,
    "pdf.fonttype": 42, "axes.edgecolor": MUTED, "xtick.color": INK2, "ytick.color": INK2,
    "xtick.major.width": 0.5, "ytick.major.width": 0, "axes.labelcolor": INK2,
})

gallery = json.load(open(os.path.join(ROOT, "data", "gallery.json")))
POS = {}
for ex in gallery["exhibits"]:
    POS[f"exhibit:{ex['id']}"] = (ex["x"], ex["y"])
    for f in ex.get("features", []):
        POS[f"feature:{f['id']}"] = (f["x"], f["y"])
SHIP = next(e for e in gallery["exhibits"] if e["id"] == "ship_model")

tour, _sim, _, _ = run_tour.run("s2_multi_stop")
records = tour.end_tour()
tracks = [r for r in records if r["type"] == "track"]
actions = [r for r in records if r["type"] == "action"]
events = [r for r in records if r["type"] == "event"]
notes = [r for r in records if r["type"] == "note"]


def frame(t):
    return min(tracks, key=lambda r: abs(r["t"] - t))


def gaze_target(t, fr):
    """Most recent gaze_at target at time t, as a point."""
    g = [a for a in actions if a["kind"] == "gaze_at" and a["t"] <= t]
    if not g:
        return None
    tgt = g[-1]["args"]["target"]
    if tgt.startswith("visitor:"):
        v = next((v for v in fr["visitors"] if v["id"] == tgt.split(":", 1)[1]), None)
        return (v["x"], v["y"]) if v else None
    return POS.get(tgt)


def draw_map(ax, t, title, ghost=None):
    fr = frame(t)
    rb, vs = fr["robot"], fr["visitors"]
    ax.add_patch(Circle((SHIP["x"], SHIP["y"]), SHIP["radius"], fc=SURF, ec=MUTED, lw=0.6, zorder=1))
    ax.text(SHIP["x"], SHIP["y"], "ship\nmodel", ha="center", va="center", color=INK2, fontsize=5.5)
    # companions
    byc = {}
    for v in vs:
        byc.setdefault(v["cluster"], []).append(v)
    for members in byc.values():
        for a, b in zip(members, members[1:]):
            ax.plot([a["x"], b["x"]], [a["y"], b["y"]], color=MUTED, lw=0.8, zorder=2)
    # blocked view of the exhibit
    for v in vs:
        if not v["los_exhibit"]:
            ax.plot([v["x"], SHIP["x"]], [v["y"], SHIP["y"]], color=CHILD, lw=0.8, ls=(0, (2, 1.5)), zorder=2)
    # where things were at `ghost` (faint): the robot's old heading and the child's old spot
    if ghost is not None:
        gf = frame(ghost)
        grb = gf["robot"]
        ax.annotate("", xy=(grb["x"] + 0.55 * math.cos(grb["yaw"]), grb["y"] + 0.55 * math.sin(grb["yaw"])),
                    xytext=(grb["x"], grb["y"]), arrowprops=dict(arrowstyle="-|>", color=ROBOT, lw=0.7,
                    alpha=0.35, mutation_scale=5), zorder=3)
        old = next(v for v in gf["visitors"] if v["id"] == "v2")
        new = next(v for v in vs if v["id"] == "v2")
        ax.plot(old["x"], old["y"], marker="o", ms=5.5, mfc="white", mec=CHILD, mew=0.8, alpha=0.4, zorder=3)
        ax.annotate("", xy=(new["x"] - 0.12, new["y"] - 0.12), xytext=(old["x"] + 0.05, old["y"] + 0.08),
                    arrowprops=dict(arrowstyle="-|>", color=CHILD, lw=0.7, mutation_scale=5), zorder=3)
    # robot gaze + heading
    g = gaze_target(t, fr)
    if g:
        ax.plot([rb["x"], g[0]], [rb["y"], g[1]], color=ROBOT, lw=0.7, ls=(0, (1, 1.2)), zorder=2)
    hx, hy = math.cos(rb["yaw"]), math.sin(rb["yaw"])
    ax.annotate("", xy=(rb["x"] + 0.55 * hx, rb["y"] + 0.55 * hy), xytext=(rb["x"], rb["y"]),
                arrowprops=dict(arrowstyle="-|>", color=ROBOT, lw=1.0, mutation_scale=6), zorder=4)
    ax.plot(rb["x"], rb["y"], marker="s", ms=6, color=ROBOT, mec="white", mew=0.6, zorder=5)
    ax.text(rb["x"] - 0.12, rb["y"] + 0.22, "robot", color=ROBOT, fontsize=6, ha="center", va="bottom")
    # visitors: filled = in the formation, hollow = outside it
    for v in vs:
        c = CHILD if v["id"] == "v2" else INK2
        filled = v["in_formation"]
        ax.plot(v["x"], v["y"], marker="o", ms=5.5, mfc=c if filled else "white", mec=c, mew=1.0, zorder=5)
        hx, hy = math.cos(v["head_yaw"]), math.sin(v["head_yaw"])
        ax.plot([v["x"], v["x"] + 0.28 * hx], [v["y"], v["y"] + 0.28 * hy], color=c, lw=0.8, zorder=4)
        dx, dy, ha = LABEL_AT.get(v["id"], (0.0, -0.3, "center"))
        if ghost is not None and v["id"] == "v2":
            dx, dy, ha = (0.12, -0.3, "left")
        ax.text(v["x"] + dx, v["y"] + dy, ROLE.get(v["id"], v["id"]), ha=ha, va="center",
                fontsize=5.5, color=CHILD if v["id"] == "v2" else INK2)
    ax.set_xlim(2.75, 8.25)
    ax.set_ylim(-4.55, -0.35)
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title(title, fontsize=6.5, color=INK, loc="left", pad=2)


def classify(a):
    r = a.get("reason", "")
    if r.startswith("excluded"):
        return "fix"
    if a["kind"] != "say_to_group":
        return None
    if r.startswith("core"):
        return "core"
    if r.startswith("addition"):
        return "addition"
    if r.startswith("answer"):
        return "answer"
    if "open question" in r:
        return "question"
    return None


def draw_timeline(ax):
    t0, t1 = STOP2
    rows = ["robot", "v1", "v2 child", "v3 parent", "v4 reserved", "v5", "v6"]
    vid = {"v1": "v1", "v2 child": "v2", "v3 parent": "v3", "v4 reserved": "v4", "v5": "v5", "v6": "v6"}
    y = {name: len(rows) - 1 - i for i, name in enumerate(rows)}
    # robot speech
    style = {"core": (SURF, MUTED), "question": ("white", INK2), "addition": (ROBOT, ROBOT), "answer": ("white", ROBOT)}
    for a in actions:
        if not (t0 <= a["t"] <= t1):
            continue
        k = classify(a)
        if k in style:
            fc, ec = style[k]
            ax.barh(y["robot"], max(a.get("duration_s", 0) or 0, 1.2), left=a["t"], height=0.6,
                    color=fc, edgecolor=ec, lw=0.6, zorder=2)
        elif k == "fix" and a["kind"] == "turn_body":
            ax.plot(a["t"], y["robot"], marker="v", ms=5, color=CHILD, zorder=4)
    # visitor signals
    for e in events:
        if not (t0 <= e["t"] <= t1):
            continue
        row = next((r for r, v in vid.items() if v == e["track_id"]), None)
        if row is None:
            continue
        if e["kind"] == "excluded":
            ax.barh(y[row], max(e["t1"] - e["t0"], 1.0), left=e["t0"], height=0.6, color=CHILD, zorder=3)
        elif e["kind"] == "fatigue":
            ax.barh(y[row], min(e["t1"], t1) - e["t0"], left=e["t0"], height=0.25, color=SURF, zorder=1)
        elif e["kind"] in ("linger", "approach", "point_ask", "drift"):
            m = {"linger": "o", "approach": "^", "point_ask": "D", "drift": ">"}[e["kind"]]
            ax.plot(e["t"], y[row], marker=m, ms=3.2, mfc="white", mec=INK2, mew=0.7, ls="", zorder=4)
    # uptake confirms / rescinds a tested guess
    for n in notes:
        if not (t0 <= n["t"] <= t1) or n["note"] not in ("uptake", "no uptake"):
            continue
        row = next((r for r, v in vid.items() if v == n["track_id"]), None)
        ok = n["note"] == "uptake"
        ax.text(n["t"] + 1.5, y[row], "✓" if ok else "✗", ha="left", va="center",
                fontsize=6.5, color=ROBOT if ok else INK2, zorder=5)
    ep = next(n for n in notes if n["note"] == "exclusion episode resolved" and t0 <= n["t"] <= t1)
    ax.annotate(f"robot turns → child joins in {ep['time_to_resolve_s']:.0f} s", xy=(ep["t"], y["v2 child"] - 0.3),
                xytext=(ep["t"] + 3, y["v2 child"] - 0.62), fontsize=5.3, color=CHILD, va="center",
                arrowprops=dict(arrowstyle="-", color=CHILD, lw=0.5))
    ax.set_yticks([y[r] for r in rows], rows)
    ax.set_ylim(-0.6, len(rows) - 0.3)
    ax.set_xlim(t0, t1)
    ax.set_xlabel("time in tour (s)", labelpad=1)
    ax.tick_params(axis="both", length=2, pad=1.5)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.grid(axis="y", color=SURF, lw=0.5, zorder=0)
    ax.set_title("(c) stop 2 timeline", fontsize=6.5, color=INK, loc="left", pad=2)


def legend(fig):
    h = [
        Line2D([], [], marker="s", ls="", color=ROBOT, ms=4, label="robot (arrow: heading)"),
        Line2D([], [], color=ROBOT, lw=0.7, ls=(0, (1, 1.2)), label="robot gaze"),
        Line2D([], [], marker="o", ls="", mfc="white", mec=INK2, ms=4, label="outside formation"),
        Line2D([], [], color=CHILD, lw=0.8, ls=(0, (2, 1.5)), label="exhibit view blocked"),
        Line2D([], [], color=MUTED, lw=0.8, label="companions"),
        Patch(fc=SURF, ec=MUTED, lw=0.6, label="core (same for all)"),
        Patch(fc="white", ec=INK2, lw=0.6, label="open question"),
        Patch(fc=ROBOT, ec=ROBOT, label="addition"),
        Patch(fc="white", ec=ROBOT, lw=0.6, label="answer"),
        Patch(fc=CHILD, label="excluded (bid + barrier)"),
        Line2D([], [], marker="v", ls="", color=CHILD, ms=4, label="fix: open the formation"),
        Patch(fc=SURF, label="fatigued"),
        Line2D([], [], marker="o", ls="", mfc="white", mec=INK2, ms=3, label="linger (△ approach, ◇ ask)"),
        Line2D([], [], marker="$✓$", ls="", color=ROBOT, ms=4, label="guess confirmed (✗ rescinded)"),
    ]
    fig.legend(handles=h, loc="lower center", ncol=3, fontsize=5.0, frameon=False,
               handlelength=1.6, columnspacing=0.9, handletextpad=0.4, borderaxespad=0.1)


def main():
    fig = plt.figure(figsize=(3.33, 3.55))
    gs = fig.add_gridspec(2, 2, height_ratios=[1.0, 1.0], left=0.19, right=0.99, top=0.96,
                          bottom=0.30, hspace=0.22, wspace=0.04)
    draw_map(fig.add_subplot(gs[0, 0]), T_A, f"(a) {T_A:.0f} s: child excluded")
    draw_map(fig.add_subplot(gs[0, 1]), T_B, f"(b) {T_B:.0f} s: child joined", ghost=T_A)
    draw_timeline(fig.add_subplot(gs[1, :]))
    legend(fig)
    out = os.path.join(HERE, "fig_replay.pdf")
    fig.savefig(out)
    fig.savefig(out.replace(".pdf", ".png"), dpi=220)
    print("wrote", out)


if __name__ == "__main__":
    main()
