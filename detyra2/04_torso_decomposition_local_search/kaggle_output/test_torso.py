"""Teste: python -m unittest test_torso -v"""

import itertools
import random
import unittest

from torso import (Graph, evaluate, front_from_widths, hypervolume, outdegrees, score, select_best_subset,
                   staircase_hv, suffix_widths)

README_EDGES = [(0, 1), (0, 2), (1, 6), (2, 8), (3, 8), (3, 9), (4, 5), (4, 6), (4, 7)]


def literal_outdegrees(g, perm):
    """Procedura zyrtare fjalë për fjalë: skano permutacionin, shto brinjët {v,w} mes fqinjëve dalës."""
    pos = {v: i for i, v in enumerate(perm)}
    adj = {v: set() for v in range(g.n)}
    for u, v in g.edges:
        adj[u].add(v)
        adj[v].add(u)
    for u in perm:
        out = [v for v in adj[u] if pos[v] > pos[u]]
        for v, w in itertools.combinations(out, 2):
            if w not in adj[v]:
                adj[v].add(w)
                adj[w].add(v)
    return [sum(1 for v in adj[u] if pos[v] > pos[u]) for u in perm]


def random_graph(n, p, rng):
    edges = [(i, i + 1) for i in range(n - 1)]          # i lidhur
    edges += [(u, v) for u in range(n) for v in range(u + 2, n) if rng.random() < p]
    return Graph(n, edges)


class Tests(unittest.TestCase):
    def test_readme_example(self):
        g = Graph(10, README_EDGES)
        self.assertEqual(evaluate(g, [0, 1, 2, 4, 5, 3, 6, 8, 9, 7, 6]), (4, 2))

    def test_fill_matches_literal_procedure(self):
        rng = random.Random(0)
        for _ in range(200):
            n = rng.randint(2, 25)
            g = random_graph(n, rng.choice([0.05, 0.15, 0.3]), rng)
            perm = list(range(n))
            rng.shuffle(perm)
            self.assertEqual(outdegrees(g, perm), literal_outdegrees(g, perm))

    def test_hypervolume_and_subset(self):
        w = [5, 5, 4, 4, 3, 2, 2, 1, 0, 0]
        pts = front_from_widths(w)
        self.assertEqual(pts, [(0, 5), (2, 4), (4, 3), (5, 2), (7, 1), (8, 0)])
        self.assertEqual(hypervolume(pts, 10), staircase_hv(w))
        self.assertEqual(score(pts, 10), -hypervolume(pts, 10))       # score = −HV (konventa pygmo)
        # HV me pikë reference (n, n) = numri i qelizave njësi të dominuara (numërim me forcë brutale)
        cells = sum(any(t <= a and wt <= b for t, wt in pts) for a in range(10) for b in range(10))
        self.assertEqual(hypervolume(pts, 10), cells)
        # nën-bashkësia optimale me DP = maksimumi me forcë brutale
        for k in (1, 2, 3, 4):
            best = max(hypervolume(list(c), 10) for c in itertools.combinations(pts, k))
            self.assertEqual(hypervolume(select_best_subset(pts, 10, k), 10), best)

    def test_width_cap_like_official_code(self):
        """Si te kodi i ESA-s: një grad > 500 kudo në permutacion (edhe para t) jep gjerësi 501 për çdo t."""
        self.assertEqual(suffix_widths([600, 3, 1, 0]), [501, 501, 501, 501])
        self.assertEqual(suffix_widths([500, 3, 1, 0]), [500, 3, 1, 0])

    def test_suffix_widths_monotone(self):
        g = random_graph(30, 0.2, random.Random(1))
        w = suffix_widths(outdegrees(g, list(range(30))))
        self.assertTrue(all(a >= b for a, b in zip(w, w[1:])))
        self.assertEqual(w[-1], 0)


class SearchTests(unittest.TestCase):
    def test_order_crossover_gives_permutation(self):
        from search import order_crossover
        rng = random.Random(0)
        for _ in range(200):
            n = rng.randint(2, 30)
            p1, p2 = list(range(n)), list(range(n))
            rng.shuffle(p1)
            rng.shuffle(p2)
            self.assertEqual(sorted(order_crossover(p1, p2, rng)), list(range(n)))

    def test_algorithms_return_valid_permutations(self):
        """HC, SA, ILS dhe GA: rezultati është permutacion dhe HV-ja e tij përputhet me vlerësimin."""
        from search import (Evaluator, genetic_algorithm, hill_climbing, iterated_local_search, min_degree_order,
                            simulated_annealing)
        g = random_graph(40, 0.15, random.Random(2))
        start = min_degree_order(g)
        start_hv = staircase_hv(suffix_widths(outdegrees(g, start)))
        for algo in (hill_climbing, simulated_annealing, iterated_local_search, genetic_algorithm):
            r = algo(g, start, 0.3, seed=1)
            self.assertEqual(sorted(r["best_perm"]), list(range(40)), algo.__name__)
            self.assertEqual(staircase_hv(suffix_widths(outdegrees(g, r["best_perm"]))), r["best_hv"], algo.__name__)
            if algo is not simulated_annealing:          # HC, ILS, GA (me elitizëm) nuk përkeqësohen
                self.assertGreaterEqual(r["best_hv"], start_hv, algo.__name__)


if __name__ == "__main__":
    unittest.main()
