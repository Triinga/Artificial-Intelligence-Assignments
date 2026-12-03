"""
Score-i zyrtar i dorëzimeve, i llogaritur si te kodi i ESA-s (graph_torso_udp + combine_scores):

    fitness(x) = [gjerësia, t];  gjerësia = 501 nëse ndonjë nyje e permutacionit ka grad > 500
    score      = −HV(pikat) me pikë reference (n, n)

    python official_score.py              # vetëm llogarit score-in e submissions/*.json
    python official_score.py --reselect   # rizgjedh 20 pikat më të mira nga të gjitha pragjet t
                                          # të permutacioneve të dorëzuara dhe i rishkruan dorëzimet

Kodi zyrtar: https://api.optimize.esa.int/media/problems/spoc-3-torso-decompositions-small-graph-1711380312223.py
"""

from __future__ import annotations

import argparse
import json
import os

from torso import (CHALLENGE_ID, PROBLEM_IDS, evaluate, front_from_widths, hypervolume, load_graph, outdegrees,
                   pareto_filter, select_best_subset, suffix_widths)

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reselect", action="store_true")
    args = ap.parse_args()
    summary_path = os.path.join(HERE, "results", "summary.json")
    with open(summary_path, encoding="utf-8") as fh:
        summary = json.load(fh)

    for name, pid in PROBLEM_IDS.items():
        g = load_graph(os.path.join(HERE, "data", f"{name}.gr"))
        path = os.path.join(HERE, "submissions", f"{name}_{pid}.json")
        with open(path) as fh:
            sub = json.load(fh)
        xs = sub[0]["decisionVector"]
        pts = [(g.n - s, w) for s, w in (evaluate(g, x) for x in xs)]       # (t, gjerësia)
        before = -hypervolume(pts, g.n)
        invalid = sum(w > 500 for _, w in pts)

        if args.reselect:
            pool = {}                                                       # gjerësia -> (t, perm)
            for x in xs:
                perm = x[:-1]
                for t, w in front_from_widths(suffix_widths(outdegrees(g, perm))):
                    if w not in pool or t < pool[w][0]:
                        pool[w] = (t, perm)
            chosen = select_best_subset(pareto_filter([(t, w) for w, (t, _) in pool.items()]), g.n)
            xs = []
            for t, w in chosen:
                x = list(pool[w][1]) + [t]
                assert evaluate(g, x) == (g.n - t, w), "verifikimi dështoi"
                xs.append(x)
            sub[0]["decisionVector"] = xs
            with open(path, "w") as fh:
                json.dump(sub, fh)
            pts = chosen
            hv = hypervolume(pts, g.n)
            summary["instances"][name].update({
                "hv": hv, "score": -hv, "hv_normalized": hv / (g.n * g.n),
                "points": [{"torso_size": g.n - t, "torso_width": w} for t, w in sorted(pts)]})

        hv = hypervolume(pts, g.n)
        print(f"[{name}] {pid}: {len(xs)} vektorë, score zyrtar = {-hv:,}"
              + (f"  (para rizgjedhjes {before:,}, vektorë me gjerësi 501: {invalid})" if args.reselect else
                 f"  (vektorë me gjerësi 501: {invalid})")
              + f", HV/n² = {hv / (g.n * g.n):.4f}")

    if args.reselect:
        with open(summary_path, "w", encoding="utf-8") as fh:
            json.dump(summary, fh)


if __name__ == "__main__":
    main()
