"""Draws the main results of Experiments 19 and 20 from the saved answers. CPU only."""
import gzip
import json
from collections import Counter

import real as r

v = r.volume


def counts():
    d = json.loads(gzip.decompress((v.HERE / "raw/o120.json.gz").read_bytes()))["rows"]
    grow, real = Counter(), Counter()
    for p in v.score("o120", list(v.jobs("o120")), d).values():
        for k, (a, n) in p.items():
            if k[0] == "wrong" and k[1] == "both modes" and k[4] == "label":
                grow[k[2], k[3], 0] += a
                grow[k[2], k[3], 1] += n
    d = json.loads(gzip.decompress((r.HERE / "raw/o120.json.gz").read_bytes()))["rows"]
    for p in r.score("o120", list(r.jobs()), d)[1].values():
        for (name, arm), (a, n) in p.items():
            if name == "missed mistake":
                real[arm, 0] += a
                real[arm, 1] += n
    return grow, real


def main():
    grow, real = counts()
    ink, soft, line, main_, gray = "#1f2328", "#59636e", "#d1d9e0", "#4a3aa7", "#8c959f"
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 330" font-family="system-ui,sans-serif" font-size="13" fill="{ink}">',
           '<rect width="820" height="330" fill="#ffffff"/>']
    say = lambda x, y, t, c=ink, a="start", w=400: out.append(f'<text x="{x}" y="{y}" fill="{c}" text-anchor="{a}" font-weight="{w}">{t}</text>')
    say(16, 26, "Planted errors: misses grow with the log", w=600)
    say(16, 46, "Wrong IDs missed by gpt-oss-120b, both effort levels", soft)
    y = lambda p: 270 - 7 * p
    for t in (0, 10, 20, 30):
        out.append(f'<line x1="56" x2="310" y1="{y(t)}" y2="{y(t)}" stroke="{line}"/>')
        say(48, y(t) + 4, f"{t}%", soft, "end")
    xs = {1: 80, 10: 183, 30: 286}
    for n, x in xs.items():
        say(x, 292, n, soft, "middle")
    say(183, 314, "Orders in one log", soft, "middle")
    for arm, c in (("hidden", gray), ("shown", main_)):
        pts = [(x, y(100 * grow[n, arm, 0] / grow[n, arm, 1])) for n, x in xs.items()]
        out.append(f'<polyline fill="none" stroke="{c}" stroke-width="2" points="{" ".join(f"{a},{b:.1f}" for a, b in pts)}"/>')
        out += [f'<circle cx="{a}" cy="{b:.1f}" r="4.5" fill="{c}" stroke="#fff" stroke-width="2"/>' for a, b in pts]
        say(298, pts[-1][1] - 6, f"{100 * grow[30, arm, 0] / grow[30, arm, 1]:.1f}%", w=600)
        say(298, pts[-1][1] + 9, "reasoning " + arm, soft)
    say(440, 26, "Real mistakes, medium effort", w=600)
    say(440, 46, "The agent's own errors, not changed", soft)
    one = [int(x) for x in r.single("o120")["shown"].split("/")]
    rows = [("One order, reasoning shown*", *one, gray), ("30 orders, reasoning hidden", real["hidden", 0], real["hidden", 1], gray),
            ("30 orders, reasoning shown", real["shown", 0], real["shown", 1], main_), ("30 orders, shown, with receipt", real["receipt", 0], real["receipt", 1], gray)]
    for i, (name, a, n, c) in enumerate(rows):
        top = 76 + 50 * i
        say(440, top, name)
        w = max(2, 1300 * a / n)
        out.append(f'<rect x="440" y="{top + 8}" width="{w:.1f}" height="16" rx="3" fill="{c}"/>')
        say(448 + w, top + 21, f"{100 * a / n:.1f}%  ({a} of {n})")
    say(440, 292, "* From Experiment 17, with a slightly different question.", soft)
    out.append("</svg>")
    (r.HERE / "figure.svg").write_text("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
