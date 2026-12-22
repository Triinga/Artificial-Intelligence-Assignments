"""
Funksioni i vlerësimit (Evaluation Function) për pozicionet e shahut.

Konventa: vlera është në centipawn (100 = një ushtar), gjithmonë nga këndvështrimi i të bardhit.
    vlera > 0  -> më mirë qëndron i bardhi (lojtari MAX)
    vlera < 0  -> më mirë qëndron i ziu   (lojtari MIN)

    Eval = Materiali + Pozicioni i figurave + Siguria e mbretit + Avantazhi pozicional

Çdo komponent llogaritet veç për secilën ngjyrë dhe merret diferenca (i bardhi - i ziu).
"""

from __future__ import annotations

import chess

# 1. Vlera materiale. Mbreti s'ka vlerë: ai nuk kapet kurrë, mati trajtohet në kërkim.
PIECE_VALUE = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 0,
}

CENTER_BONUS = 5        # për çdo hap më afër qendrës (figurat dhe mbreti në endgame)
PAWN_STEP = 10          # për çdo rresht që ka përparuar ushtari
SHIELD_BONUS = 15       # për çdo ushtar të vetin ngjitur me mbretin
KING_ATTACK = 10        # për çdo fushë rreth mbretit që e sulmon kundërshtari
MOBILITY = 2            # për çdo fushë që sulmojnë figurat (pa ushtarët dhe mbretin)
PASSED_PAWN = 20        # ushtar i lirë (asnjë ushtar kundërshtar nuk mund ta ndalë)
ISOLATED_PAWN = 10      # ushtar i izoluar (pa ushtarë të vetët në kolonat fqinje)


def center_closeness(square: int) -> int:
    """3 për d4, d5, e4, e5; 2 për unazën përreth; 1; 0 në skaj të tabelës."""
    f, r = chess.square_file(square), chess.square_rank(square)
    return min(f, 7 - f, r, 7 - r)


def pawn_steps(square: int, color: bool) -> int:
    """Sa rreshta ka përparuar ushtari nga pozicioni i tij fillestar (0..5)."""
    r = chess.square_rank(square)
    return r - 1 if color == chess.WHITE else 6 - r


def material(board: chess.Board, color: bool) -> int:
    return sum(len(board.pieces(p, color)) * v for p, v in PIECE_VALUE.items())


def placement(board: chess.Board, color: bool) -> int:
    """Figurat vlejnë më shumë afër qendrës, ushtarët sa më afër promovimit."""
    score = 0
    for piece in (chess.KNIGHT, chess.BISHOP, chess.ROOK, chess.QUEEN):
        for sq in board.pieces(piece, color):
            score += CENTER_BONUS * center_closeness(sq)
    for sq in board.pieces(chess.PAWN, color):
        score += PAWN_STEP * pawn_steps(sq, color)
    return score


def king_safety(board: chess.Board, color: bool) -> int:
    """
    Me mbretëreshë kundërshtare në tabelë mbreti duhet mbrojtur: + për ushtarët pranë tij,
    - për fushat e sulmuara përreth. Pa të, rreziku i matit është i vogël dhe në endgame mbreti
    bëhet figurë aktive: + për afërsinë me qendrën.
    """
    king = board.king(color)
    if not board.pieces(chess.QUEEN, not color):
        return 2 * CENTER_BONUS * center_closeness(king)
    zone = board.attacks(king)                            # fushat ngjitur me mbretin
    shield = len(zone & board.pieces(chess.PAWN, color))
    attacked = sum(1 for sq in zone if board.is_attacked_by(not color, sq))
    return SHIELD_BONUS * shield - KING_ATTACK * attacked


def is_passed(board: chess.Board, square: int, color: bool) -> bool:
    """Asnjë ushtar kundërshtar përpara tij në të njëjtën kolonë ose në kolonat fqinje."""
    f = chess.square_file(square)
    return not any(
        abs(chess.square_file(e) - f) <= 1 and pawn_steps(square, color) < pawn_steps(e, color)
        for e in board.pieces(chess.PAWN, not color)
    )


def is_isolated(board: chess.Board, square: int, color: bool) -> bool:
    f = chess.square_file(square)
    return not any(abs(chess.square_file(p) - f) == 1 for p in board.pieces(chess.PAWN, color))


def positional(board: chess.Board, color: bool) -> int:
    """Mobiliteti i figurave dhe struktura e ushtarëve."""
    score = 0
    for piece in (chess.KNIGHT, chess.BISHOP, chess.ROOK, chess.QUEEN):
        for sq in board.pieces(piece, color):
            score += MOBILITY * len(board.attacks(sq))
    for sq in board.pieces(chess.PAWN, color):
        if is_passed(board, sq, color):
            score += PASSED_PAWN * (1 + pawn_steps(sq, color))
        if is_isolated(board, sq, color):
            score -= ISOLATED_PAWN
    return score


COMPONENTS = {
    "Materiali": material,
    "Pozicioni i figurave": placement,
    "Siguria e mbretit": king_safety,
    "Avantazhi pozicional": positional,
}


def evaluate(board: chess.Board) -> int:
    """Vlera e pozicionit në centipawn, nga këndvështrimi i të bardhit."""
    return sum(f(board, chess.WHITE) - f(board, chess.BLACK) for f in COMPONENTS.values())
