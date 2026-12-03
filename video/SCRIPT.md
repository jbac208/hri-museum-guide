# HRI 2027 SDC video: voice-over script (96 s)

Silent MP4: `video/out/s2_video.mp4` (1920×1080, 30 fps). Left: the simulation (Jay's encounter, then the three-stop tour, s2 seed 1). Right: the system flowchart, with the active modules lit. Bottom: a lower-third caption per beat.
Cue times match the current render (`video/out/beat_times.md` is regenerated on each render). Timings come from `video/beats.json`. To change pacing, edit `play_s`/`hold_s` there and re-render. `video/out/beat_times.md` is regenerated with the exact cue times.

**Pace:** about 2.6 words/s, i.e. a calm, conversational read. Each line fits inside its beat. If you run long, the holds (the paused frames) absorb it. Start each line on its cue.

| Cue | Beat | Voice-over | On screen · lit in diagram |
|---|---|---|---|
| 0:00.0 | title | *(silence, or read the title)* | Title card |
| 0:03.0 | arrive | Visitors arrive. Perception gives each an ID for this tour only, notes just child or adult, and groups companions. | Six visitors arrive; IDs appear; companion rings form · **Tour group → Perception** |
| 0:11.0 | greet | Once everyone has settled, the robot greets the whole group. | "Hello, everyone, and welcome!" · **Behaviour** |
| 0:15.0 | smalltalk | Small talk seeds a first impression: one visitor names the compass, kept as a guess, not a fact. | v3's answer → pending chip · **Profile store** |
| 0:22.0 | lead | Then it leads them to the first exhibit. | Walk to the figurehead · **Behaviour** |
| 0:25.5 | core | At each stop, everyone hears the same core, spoken to the whole group. | Stop 1 core, fast-forwarded · **Curated content → Behaviour** |
| 0:30.5 | drift | Visitor five keeps looking at the ship model. Against their own baseline, that's a signal: a small, pending guess. | v5 ringed; drift badge; dashed chip · **Signal layer → Profile store** |
| 0:38.0 | test | The robot tests it with a short addition for everyone. They keep looking, so it's confirmed. | Ship-model preview; v5 keeps looking; chip turns solid · **Test a guess ↔ Profile (confirm / drop loop)** |
| 0:45.0 | route | Between stops, confirmed guesses pick the route: one vote per person, damped for whoever has already been served. | "ship model 0.67 · compass 0" · **Next stop (next-stop loop)** |
| 0:52.0 | excluded | Here the child behind their parent edges in, but can't see. A bid plus a barrier means excluded. | v2 ringed red: excluded · bid · **Signal layer → Exclusion first** |
| 0:59.0 | fix | The robot turns to open the circle, without naming them. Three seconds later, they're in. | Robot turns; v2 steps into the formation · **Exclusion first → Behaviour** |
| 1:05.0 | floor | When their question overlaps its speech, the robot stops and hands them the floor, | Robot stops its addition, gazes to v2 · **Exclusion first → Behaviour** |
| 1:09.5 | answer | then answers the group. | Answer said to the group · **Exclusion first → Behaviour** |
| 1:13.0 | choice | Two options tie, so it names both and follows where the group turns. | "Next we could see the compass or the sea chest" → sea chest · **Next stop** |
| 1:19.0 | behind | Someone falls behind, so it slows down and waits before starting. | v6 behind; slow down; wait · **Next stop / Behaviour** |
| 1:24.0 | end | The quiet visitor was never prompted. And when the tour ends, all per-visitor state is discarded. | v4 ringed (never prompted; no bids, no profile entries) · **Profile store (per-visitor state discarded at tour end)** |
| 1:32.0 | outro | A guide that's fair to the group, without singling anyone out. | Closing card |

Full read, for practice:

> Visitors arrive. Perception gives each an ID for this tour only, notes just child or adult, and groups companions. Once everyone has settled, the robot greets the whole group. Small talk seeds a first impression: one visitor names the compass, kept as a guess, not a fact. Then it leads them to the first exhibit.
> At each stop, everyone hears the same core, spoken to the whole group. Visitor five keeps looking at the ship model. Against their own baseline, that's a signal: a small, pending guess. The robot tests it with a short addition for everyone. They keep looking, so it's confirmed. Between stops, confirmed guesses pick the route: one vote per person, damped for whoever has already been served.
> Here the child behind their parent edges in, but can't see. A bid plus a barrier means excluded. The robot turns to open the circle, without naming them. Three seconds later, they're in. When their question overlaps its speech, the robot stops and hands them the floor, then answers the group.
> Two options tie, so it names both and follows where the group turns. Someone falls behind, so it slows down and waits before starting. The quiet visitor was never prompted. And when the tour ends, all per-visitor state is discarded.
> A guide that's fair to the group, without singling anyone out.

## Don't claim (checked against the run)

- That v3's compass guess leads to the compass being offered. The two-way choice happens because both options tie at 0: pending guesses don't count for the route.
- That a guess gets dropped on screen. No guess is rescinded in this run (misread rate 0). "Confirm / drop" is shown only as the diagram loop.
- That anything is real-world: visitors and perception are simulated (corner label and outro say "Simulated visitors and perception").
- That the child/adult band is spoken. It's internal and only seeds baselines (D4). It's visible in the encounter view, so check you're happy showing it.

- That v4 triggered no events: it had a view-blocked barrier (t=142) and a drift (t=258), but no bid and no profile entries. Say only "never prompted".
- That another visitor talked over the child: the overlap was with the robot's own addition.
- That v5 looked *because of* the addition: it had been looking since t=55; the addition was delivered while it kept looking.

## Recording

1. Play the MP4 muted on one screen and read along to the cue times (QuickTime → New Audio Recording, or record straight into iMovie).
2. iMovie: drag the MP4 in, then the voice track, and nudge the lines to their cues. If a line runs long, extend that clip's held frame rather than speeding up.
3. Export at 1080p. Then upload with the paper on PCS before 23:59 AoE (06:59 Pittsburgh time).
