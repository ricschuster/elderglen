"""V6q6 (note 136, V6): thin the pale wear on the hall key frame (review V6q5, Must).

Run once (the JSON is the source afterwards). Reads `marks-v6q4.json`, keeps every dark scuff, crack, chip and
soot mark, drops all the pale (u) blobs, and redraws about a third of their places as 1 px high, 3 to 5 px
long streaks one step lighter, lying along flag joints (the row under a joint) and along the runner edges.
Never on the wood floors of the end rooms. Writes `marks-v6q6.json`.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import hand_v6q4 as q4  # noqa: E402
import keyframe_hall as h  # noqa: E402

px = h.px


def base_array():
    """The shell without any marks (to find the flag joints)."""
    tmp = os.path.join(HERE, "marks-empty.tmp.json")
    json.dump([], open(tmp, "w"))
    old = h.MARKS
    h.MARKS = tmp
    try:
        g, w, hh = h.load()
        h.G, h.H = g, hh
        t = h.tiles_all()
        return h.shell(g, w, hh, t)
    finally:
        h.MARKS = old
        os.remove(tmp)


def step(a, x, y):
    i = int(a[y, x])
    return px.STEP_OF[i] if i and px.RAMP_OF[i] == "stone" else -1


def on_wood(x, y):
    return any(h.inr(r, x // h.TS, y // h.TS) for r, _ in h.FLOORS)


def main():
    a = base_array()
    keep = [m for m in json.load(open(os.path.join(HERE, "marks-v6q4.json"))) if m[2] != "u"]
    spots = [(x, y) for _, x, y, _ in q4.PATH] + [(x, y) for _, x, y in q4.SCUFF_AT + q4.BENCH_WEAR]
    spots = spots[::3]  # about a third of the places
    streaks, lens = [], (4, 3, 5, 4, 3, 5)
    for n, (cx, cy) in enumerate(spots):
        ln = lens[n % 6]
        done = False
        for dy in sorted(range(-9, 10), key=abs):
            y = cy + dy
            if not (1 <= y < a.shape[0] - 1) or done:
                continue
            for dx in (0, -4, 4, -8, 8):
                x0 = cx + dx - ln // 2
                if x0 < 1 or x0 + ln >= a.shape[1] - 1:
                    continue
                if all(step(a, x, y) in (1, 2) for x in range(x0, x0 + ln)) and \
                        all(step(a, x, y + 1) == 3 for x in range(x0, x0 + ln)) and not on_wood(x0, y + 1):
                    streaks += [[x, y + 1, "u"] for x in range(x0, x0 + ln)]
                    done = True
                    break
    edge = []
    for ry in range(262, 520, 34):  # the runner edges: vertical, 1 px wide, 4 tall, on the flag beside it
        for ex in (414, 449):
            if all(step(a, ex, y) == 3 for y in range(ry, ry + 4)):
                edge += [[ex, y, "u"] for y in range(ry, ry + 4)]
    out = keep + streaks + edge
    json.dump(out, open(os.path.join(HERE, "marks-v6q6.json"), "w"))
    print("V6q6 marks:", len(out), "pale:", len(streaks) + len(edge), "dark etc:", len(keep))


if __name__ == "__main__":
    main()
