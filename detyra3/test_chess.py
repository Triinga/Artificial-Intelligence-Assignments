"""Teste: python -m unittest test_chess -v"""

import random
import unittest

import chess

from evaluation import COMPONENTS, evaluate, is_isolated, is_passed
from search import MATE, format_score, run
from solve import START_FEN, position


def perft(board, depth):
    """Numri i pozicioneve në thellësinë depth, i numëruar pavarësisht nga algoritmet."""
    if depth == 0:
        return 1
    total = 0
    for move in board.legal_moves:
        board.push(move)
        total += perft(board, depth - 1)
        board.pop()
    return total


def random_positions(n, seed=1):
    """Pozicione të rastësishme: lëvizje të rastit nga pozicioni i detyrës dhe nga fillimi i lojës."""
    rng = random.Random(seed)
    out = []
    while len(out) < n:
        board = position(START_FEN, rng.choice(["white", "black"])) if len(out) % 2 else chess.Board()
        for _ in range(rng.randint(2, 30)):
            moves = list(board.legal_moves)
            if not moves:
                break
            board.push(rng.choice(moves))
        out.append(chess.Board(board.fen()))
    return out


class EvaluationTests(unittest.TestCase):
    def test_symmetry(self):
        """Po t'i ndërrojmë ngjyrat, vlera duhet vetëm të ndërrojë shenjën."""
        for board in random_positions(60):
            self.assertEqual(evaluate(board), -evaluate(board.mirror()), board.fen())

    def test_start_position_is_equal(self):
        self.assertEqual(evaluate(chess.Board()), 0)

    def test_assignment_position(self):
        board = position(START_FEN, "white")
        f = COMPONENTS["Materiali"]
        self.assertEqual(f(board, chess.WHITE), f(board, chess.BLACK))
        self.assertTrue(is_passed(board, chess.D4, chess.WHITE))
        self.assertFalse(is_passed(board, chess.F2, chess.WHITE))
        self.assertTrue(is_isolated(board, chess.D4, chess.WHITE))
        self.assertFalse(is_isolated(board, chess.F7, chess.BLACK))


class SearchTests(unittest.TestCase):
    def test_alphabeta_equals_minimax(self):
        """Vetia kryesore: i njëjti rezultat (vlera, lëvizja, PV), me jo më shumë nyje."""
        boards = random_positions(30) + [position(START_FEN, s) for s in ("white", "black")]
        for board in boards:
            for depth in (1, 2, 3) if len(board.piece_map()) < 10 else (1, 2):
                for ordering in (True, False):
                    mm = run(board, depth, "minimax", ordering)
                    ab = run(board, depth, "alphabeta", ordering)
                    self.assertEqual((mm.score, mm.pv), (ab.score, ab.pv), board.fen())
                    self.assertLessEqual(ab.nodes, mm.nodes)

    def test_minimax_visits_whole_tree(self):
        for side in ("white", "black"):
            board = position(START_FEN, side)
            expected = sum(perft(board, d) for d in range(4))
            self.assertEqual(run(board, 3, "minimax").nodes, expected)

    def test_pv_leads_to_score(self):
        """Duke luajtur PV-në arrijmë te një pozicion me vlerën e raportuar."""
        for side in ("white", "black"):
            board = position(START_FEN, side)
            r = run(board, 4, "alphabeta")
            for move in r.pv:
                self.assertIn(move, board.legal_moves)
                board.push(move)
            self.assertEqual(evaluate(board), r.score)

    def test_mate_in_one(self):
        white = chess.Board("6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1")
        for board, sign in ((white, 1), (white.mirror(), -1)):
            for alg in ("minimax", "alphabeta"):
                r = run(board, 3, alg)
                self.assertEqual(r.score, sign * (MATE - 1))      # mati më i shpejtë
                board.push(r.best_move)
                self.assertTrue(board.is_checkmate())
                board.pop()
        self.assertEqual(format_score(MATE - 1), "+M1")

    def test_stalemate_is_draw(self):
        board = chess.Board("7k/5Q2/6K1/8/8/8/8/8 b - - 0 1")
        self.assertEqual(run(board, 2, "alphabeta").score, 0)


if __name__ == "__main__":
    unittest.main()
