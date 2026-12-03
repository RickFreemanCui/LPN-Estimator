import unittest
from random import Random

from restricted_isd.restricted_isd import cost_at_ratio, estimate, peeling_ratio


class RestrictedISDTests(unittest.TestCase):
    def test_peeling_against_slow_recount(self):
        for dimension, locality, seed in [(12, 3, 1), (16, 4, 7), (32, 10, 2)]:
            rng = Random(seed)
            columns = []
            for _ in range(3*dimension):
                support = set()
                for _ in range(locality):
                    support.symmetric_difference_update([rng.randrange(dimension)])
                columns.append(support)
            remaining = set(range(dimension))
            best = dimension
            while remaining:
                if len(columns) >= len(remaining):
                    best = len(remaining)
                v = min(remaining, key=lambda i: (sum(i in col for col in columns), i))
                columns = [col for col in columns if v not in col]
                remaining.remove(v)
            self.assertEqual(peeling_ratio(3, locality, dimension, seed), best/dimension)

    def test_cost_and_support_model(self):
        args = (1024, 128, 32)
        for field in ("F2", "large"):
            report = estimate(*args, locality=10, field=field, sim_k=32, seed=2)
            self.assertEqual(report["field"], field)
            self.assertEqual(report["support_model"], "binary_parity")
            self.assertEqual(report["bits"], cost_at_ratio(*args, locality=10, ratio=report["ratio"]))
        with self.assertRaises(ValueError):
            cost_at_ratio(*args, locality=10, ratio=0)
