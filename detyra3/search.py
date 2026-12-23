"""
MiniMax dhe Alpha-Beta Pruning, të implementuar nga zero.

Libraria `chess` përdoret vetëm për rregullat e shahut (lëvizjet e lejuara, shahu, mati, pati).

* I bardhi është MAX (kërkon vlerën më të madhe), i ziu është MIN (kërkon vlerën më të vogël).
* depth = sa gjysmë-lëvizje (ply) shikohen përpara: një lëvizje e njërit lojtar = 1 ply.
* Të dy funksionet kthejnë (vlera, PV), ku PV (Principal Variation) është vargu i lëvizjeve kur të dy
  lojtarët luajnë më së miri. Lëvizja optimale është elementi i parë i PV-së.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import chess

from evaluation import PIECE_VALUE, evaluate

INF = 10**9
MATE = 100_000          # shumë më e madhe se çdo vlerë e evaluate()


@dataclass
class Stats:
    nodes: int = 0      # pozicionet e vizituara (edhe rrënja, edhe gjethet)
    cutoffs: int = 0    # sa herë u ndërpre një nyje sepse alpha >= beta


@dataclass
class Result:
    score: int
    pv: list = field(default_factory=list)
    nodes: int = 0
    cutoffs: int = 0
    ms: float = 0.0

    @property
    def best_move(self):
        return self.pv[0] if self.pv else None


def terminal_value(board: chess.Board, ply: int) -> int:
    """Vlera kur s'ka lëvizje të lejuara: mat ose pat. Mati më i shpejtë vlen më shumë (- ply)."""
    if not board.is_check():
        return 0                                          # pat = barazim
    return -(MATE - ply) if board.turn == chess.WHITE else MATE - ply


def move_priority(board: chess.Board, move: chess.Move) -> int:
    """Sa premtuese duket lëvizja: kapja e figurës më të vlefshme me figurën më të lirë, promovimi."""
    score = 0
    if board.is_capture(move):
        victim = board.piece_type_at(move.to_square) or chess.PAWN     # bosh = en passant
        attacker = board.piece_type_at(move.from_square)
        score += 10 * PIECE_VALUE[victim] - PIECE_VALUE[attacker] + 1000
    if move.promotion:
        score += 10 * PIECE_VALUE[move.promotion]
    return score


def legal_moves(board: chess.Board, ordering: bool) -> list:
    moves = list(board.legal_moves)
    if ordering:
        moves.sort(key=lambda m: move_priority(board, m), reverse=True)
    return moves


def minimax(board, depth, stats, ordering=True, ply=0):
    """MiniMax: viziton të gjithë pemën deri në thellësinë depth."""
    stats.nodes += 1
    moves = legal_moves(board, ordering)
    if not moves:
        return terminal_value(board, ply), []
    if depth == 0:
        return evaluate(board), []

    best_pv = []
    if board.turn == chess.WHITE:                         # MAX
        best = -INF
        for move in moves:
            board.push(move)
            value, pv = minimax(board, depth - 1, stats, ordering, ply + 1)
            board.pop()
            if value > best:
                best, best_pv = value, [move] + pv
    else:                                                 # MIN
        best = INF
        for move in moves:
            board.push(move)
            value, pv = minimax(board, depth - 1, stats, ordering, ply + 1)
            board.pop()
            if value < best:
                best, best_pv = value, [move] + pv
    return best, best_pv


def alphabeta(board, depth, alpha, beta, stats, ordering=True, ply=0):
    """
    I njëjti kërkim si minimax, me dy kufij shtesë:
        alpha = vlera më e mirë që MAX e ka tashmë të siguruar në rrugën deri këtu
        beta  = vlera më e mirë që MIN e ka tashmë të siguruar në rrugën deri këtu
    Kur alpha >= beta, njëri nga lojtarët nuk do ta lejonte kurrë këtë nyje, prandaj lëvizjet e
    mbetura nuk shqyrtohen.
    """
    stats.nodes += 1
    moves = legal_moves(board, ordering)
    if not moves:
        return terminal_value(board, ply), []
    if depth == 0:
        return evaluate(board), []

    best_pv = []
    if board.turn == chess.WHITE:                         # MAX
        best = -INF
        for move in moves:
            board.push(move)
            value, pv = alphabeta(board, depth - 1, alpha, beta, stats, ordering, ply + 1)
            board.pop()
            if value > best:
                best, best_pv = value, [move] + pv
            alpha = max(alpha, best)
            if alpha >= beta:
                stats.cutoffs += 1                        # beta cutoff
                break
    else:                                                 # MIN
        best = INF
        for move in moves:
            board.push(move)
            value, pv = alphabeta(board, depth - 1, alpha, beta, stats, ordering, ply + 1)
            board.pop()
            if value < best:
                best, best_pv = value, [move] + pv
            beta = min(beta, best)
            if alpha >= beta:
                stats.cutoffs += 1                        # alpha cutoff
                break
    return best, best_pv


def run(board: chess.Board, depth: int, algorithm: str, ordering: bool = True) -> Result:
    """Ekzekuton një algoritëm ("minimax" ose "alphabeta") dhe mat nyjet dhe kohën."""
    board = board.copy()
    stats = Stats()
    t0 = time.perf_counter()
    if algorithm == "minimax":
        score, pv = minimax(board, depth, stats, ordering)
    elif algorithm == "alphabeta":
        score, pv = alphabeta(board, depth, -INF, INF, stats, ordering)
    else:
        raise ValueError(f"algoritëm i panjohur: {algorithm}")
    return Result(score, pv, stats.nodes, stats.cutoffs, (time.perf_counter() - t0) * 1000)


def format_score(score: int) -> str:
    """Vlera në ushtarë (+9.35), ose 'mat në n lëvizje'."""
    if abs(score) > MATE - 1000:
        n = (MATE - abs(score) + 1) // 2
        return f"{'+' if score > 0 else '-'}M{n}"
    return f"{score / 100:+.2f}"


def format_pv(board: chess.Board, pv: list) -> str:
    """PV në notacion standard, p.sh. '1. Qxd5 f6 2. Qe6'."""
    return board.variation_san(pv) if pv else "-"
