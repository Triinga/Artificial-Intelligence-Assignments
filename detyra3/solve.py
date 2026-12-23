"""
Analiza e një pozicioni nga linja e komandës.

    python solve.py                            # pozicioni i detyrës, të dy skenarët, thellësia 3
    python solve.py --side black --depth 4
    python solve.py --side black --depth 2 --explain
    python solve.py --fen "<FEN>" --side fen   # pozicion tjetër, radha sipas FEN-it
"""

from __future__ import annotations

import argparse
import sys

import chess

from evaluation import COMPONENTS, evaluate
from search import INF, Stats, alphabeta, format_pv, format_score, legal_moves, minimax, run

START_FEN = "8/5pk1/6p1/3q4/3P4/5Q2/5PK1/8 w - - 0 1"
SIDES = {"white": chess.WHITE, "black": chess.BLACK}


def position(fen: str, side: str) -> chess.Board:
    """Tabela nga FEN-i, me radhën e lojtarit të kërkuar ('fen' = si në FEN)."""
    board = chess.Board(fen)
    if side != "fen":
        board.turn = SIDES[side]
    if not board.is_valid():
        raise ValueError(f"pozicion i pavlefshëm: {board.status()!r}")
    return board


def print_evaluation(board: chess.Board) -> None:
    print(f"{'Vlerësimi statik (centipawn)':<30}{'i bardhi':>10}{'i ziu':>8}{'dif.':>8}")
    for name, f in COMPONENTS.items():
        w, b = f(board, chess.WHITE), f(board, chess.BLACK)
        print(f"  {name:<28}{w:>10}{b:>8}{w - b:>+8}")
    print(f"  {'Gjithsej':<28}{'':>18}{evaluate(board):>+8}")


def explain_root(board: chess.Board, depth: int) -> None:
    """
    Për çdo lëvizje të rrënjës: vlera e saktë nga MiniMax, përgjigjja më e mirë e kundërshtarit dhe
    sa nyje vizitoi secili algoritëm. Alpha-Beta ndjek dritaren (alpha, beta) si në kërkimin e vërtetë.
    """
    board = board.copy()
    alpha, beta = -INF, INF
    print(f"{'lëvizja':<9}{'MiniMax':>9}  {'përgjigjja':<11}{'nyje MM':>9}{'nyje AB':>9}  Alpha-Beta")
    for move in legal_moves(board, ordering=True):
        san = board.san(move)
        board.push(move)
        mm, ab = Stats(), Stats()
        exact, pv = minimax(board, depth - 1, mm, ply=1)
        value, _ = alphabeta(board, depth - 1, alpha, beta, ab, ply=1)
        reply = board.san(pv[0]) if pv else "-"
        board.pop()
        if board.turn == chess.WHITE:
            better, alpha = value > alpha, max(alpha, value)
        else:
            better, beta = value < beta, min(beta, value)
        note = "lëvizja më e mirë deri tani" if better else "s'e përmirëson"
        if ab.nodes < mm.nodes:
            note += ", me krasitje"
        print(f"{san:<9}{format_score(exact):>9}  {reply:<11}{mm.nodes:>9}{ab.nodes:>9}  {note}")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="MiniMax dhe Alpha-Beta për shah")
    ap.add_argument("--fen", default=START_FEN)
    ap.add_argument("--side", choices=["both", "white", "black", "fen"], default="both")
    ap.add_argument("--depth", type=int, default=3)
    ap.add_argument("--algorithm", choices=["both", "minimax", "alphabeta"], default="both")
    ap.add_argument("--explain", action="store_true", help="tabela e lëvizjeve të rrënjës")
    args = ap.parse_args()
    if args.depth < 1:
        ap.error("--depth duhet të jetë të paktën 1")

    algorithms = ["minimax", "alphabeta"] if args.algorithm == "both" else [args.algorithm]
    for side in (["white", "black"] if args.side == "both" else [args.side]):
        try:
            board = position(args.fen, side)
        except ValueError as e:
            ap.error(str(e))
        print("=" * 72)
        print("Radha e", "të bardhit (MAX)" if board.turn else "të ziut (MIN)", "| thellësia", args.depth)
        print("=" * 72)
        print(board, "\n")
        print_evaluation(board)
        for alg in algorithms:
            r = run(board, args.depth, alg)
            print(f"\n{'MiniMax' if alg == 'minimax' else 'Alpha-Beta'}")
            print(f"  Best Move            {board.san(r.best_move) if r.best_move else '-'}")
            print(f"  Evaluation Score     {format_score(r.score)}")
            print(f"  Principal Variation  {format_pv(board, r.pv)}")
            print(f"  Nodes Explored       {r.nodes:,}")
            print(f"  Execution Time       {r.ms:.1f} ms")
        if args.explain:
            print()
            explain_root(board, args.depth)
        print()


if __name__ == "__main__":
    main()
