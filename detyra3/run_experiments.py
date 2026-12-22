"""
Krahasimi MiniMax kundrejt Alpha-Beta për të dy skenarët (~5 minuta):

    python run_experiments.py

* MiniMax: thellësitë 1-4. Alpha-Beta: 1-6 (5 dhe 6 tregojnë sa më thellë arrin në kohë të arsyeshme).
* Alpha-Beta pa renditje të lëvizjeve: 1-5, për të matur ndikimin e renditjes.
* Koha = mediana e 3 ekzekutimeve. Numri i nyjeve është gjithmonë i njëjtë (pa rastësi).

Rezultatet: results/results.md, results/nodes.png, results/time.png
"""

from __future__ import annotations

import os
import platform
import statistics
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from search import format_pv, format_score, run
from solve import START_FEN, position

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
REPEATS = 3
COMMON = range(1, 5)                 # thellësitë ku krahasohen të dy algoritmet
VARIANTS = {                         # emri: (algoritmi, renditja e lëvizjeve, thellësitë)
    "MiniMax": ("minimax", True, COMMON),
    "Alpha-Beta": ("alphabeta", True, range(1, 7)),
    "Alpha-Beta pa renditje": ("alphabeta", False, range(1, 6)),
}
SIDE_NAME = {"white": "White to Move", "black": "Black to Move"}
COLORS = {"MiniMax": "#257de0", "Alpha-Beta": "#f47230"}
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def measure(side: str) -> dict:
    board, data = position(START_FEN, side), {}
    for name, (algorithm, ordering, depths) in VARIANTS.items():
        for d in depths:
            runs = [run(board, d, algorithm, ordering) for _ in range(REPEATS)]
            r = runs[0]
            r.ms = statistics.median(x.ms for x in runs)
            data[name, d] = r
            print(f"{side:<6} {name:<23} d={d} {r.nodes:>8} nyje {r.ms:>10.1f} ms  "
                  f"{format_score(r.score):>7}  {format_pv(board, r.pv)}", flush=True)
    for d in COMMON:                 # vetia kryesore, e kontrolluar edhe këtu
        mm, ab = data["MiniMax", d], data["Alpha-Beta", d]
        assert (mm.score, mm.pv) == (ab.score, ab.pv), (side, d)
        assert mm.score == data["Alpha-Beta pa renditje", d].score
    return data


def table(head, rows) -> list:
    return ["| " + " | ".join(head) + " |", "|" + ":---:|" * len(head)] + \
           ["| " + " | ".join(map(str, r)) + " |" for r in rows] + [""]


def markdown(results: dict) -> str:
    md = ["# Rezultatet – MiniMax dhe Alpha-Beta", "",
          f"Gjeneruar nga `python run_experiments.py` (Python {platform.python_version()}). "
          f"Koha është mediana e {REPEATS} ekzekutimeve dhe varet nga kompjuteri; numri i nyjeve jo. "
          "Vlera është në ushtarë, nga këndvështrimi i të bardhit (+ = më mirë i bardhi).", ""]
    for side, data in results.items():
        board = position(START_FEN, side)
        san = lambda r: board.san(r.best_move)
        md += [f"## {SIDE_NAME[side]}", "", "### Tabela e krahasimit", ""]
        md += table(["Search Depth", "Algorithm", "Nodes Explored", "Execution Time (ms)", "Best Move"],
                    [[f"**{d}**", a, f"{data[a, d].nodes:,}", f"{data[a, d].ms:,.1f}", san(data[a, d])]
                     for d in COMMON for a in ("MiniMax", "Alpha-Beta")])
        md += ["### Evaluation Score dhe Principal Variation", "",
               "Për thellësitë 1–4 janë identike te të dy algoritmet; 5 dhe 6 vetëm me Alpha-Beta.", ""]
        md += table(["Depth", "Best Move", "Score", "Principal Variation", "Nodes (AB)", "Time (AB, ms)"],
                    [[d, san(r), format_score(r.score), format_pv(board, r.pv), f"{r.nodes:,}", f"{r.ms:,.1f}"]
                     for d in VARIANTS["Alpha-Beta"][2] for r in [data["Alpha-Beta", d]]])
        md += ["### Përmirësimi nga Alpha-Beta", ""]
        rows = []
        for d in COMMON:
            mm, ab = data["MiniMax", d], data["Alpha-Beta", d]
            rows.append([d, f"{100 * (1 - ab.nodes / mm.nodes):.1f}%", f"{mm.nodes / ab.nodes:.1f}×",
                         f"{mm.ms / ab.ms:.1f}×", ab.cutoffs])
        md += table(["Depth", "Nyje të kursyera", "Nyje MM / AB", "Kohë MM / AB", "Ndërprerje (cutoffs)"], rows)
        md += ["### Ndikimi i renditjes së lëvizjeve", ""]
        rows = []
        for d in VARIANTS["Alpha-Beta pa renditje"][2]:
            mm = data.get(("MiniMax", d))
            rows.append([d, f"{mm.nodes:,}" if mm else "–", f"{data['Alpha-Beta pa renditje', d].nodes:,}",
                         f"{data['Alpha-Beta', d].nodes:,}"])
        md += table(["Depth", "MiniMax", "Alpha-Beta pa renditje", "Alpha-Beta me renditje"], rows)
    return "\n".join(md)


def chart(results: dict, attr: str, title: str, unit: str, filename: str) -> None:
    """Një panel për skenar, boshti y logaritmik (rritja eksponenciale del si vijë pothuajse e drejtë)."""
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), sharey=True)
    for ax, (side, data) in zip(axes, results.items()):
        for name, color in COLORS.items():
            depths = list(VARIANTS[name][2])
            ys = [getattr(data[name, d], attr) for d in depths]
            ax.plot(depths, ys, color=color, lw=2, marker="o", ms=7, mec="white", mew=1.5, label=name)
            ax.annotate(f"{ys[-1]:,.0f}", (depths[-1], ys[-1]), xytext=(0, 9),
                        textcoords="offset points", ha="center", color=INK, fontsize=9)
        ax.set_yscale("log")
        ax.set_xticks(range(1, 7))
        ax.set_xlim(0.7, 6.4)
        ax.margins(y=0.12)
        ax.set_title(SIDE_NAME[side], color=INK, fontsize=11)
        ax.set_xlabel("Thellësia e kërkimit (ply)", color=MUTED)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(colors=MUTED, which="both", length=0)
        for s in ax.spines.values():
            s.set_visible(False)
    axes[0].set_ylabel(f"{unit} (shkallë logaritmike)", color=MUTED)
    axes[0].legend(frameon=False, loc="upper left", labelcolor=INK)
    fig.suptitle(title, color=INK, fontsize=13)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, filename), dpi=160)
    plt.close(fig)


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    os.makedirs(OUT, exist_ok=True)
    results = {side: measure(side) for side in SIDE_NAME}
    with open(os.path.join(OUT, "results.md"), "w", encoding="utf-8") as fh:
        fh.write(markdown(results))
    chart(results, "nodes", "Nyjet e eksploruara sipas thellësisë", "Nyje", "nodes.png")
    chart(results, "ms", "Koha e ekzekutimit sipas thellësisë", "Koha në ms", "time.png")
    print("\nU ruajtën: results/results.md, nodes.png, time.png")


if __name__ == "__main__":
    main()
