import json
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import console
from all_estimator import analysisfor2sparseregular_report, analysisforregular_attacks
from wxl.sparse_wxl import sparse_wxl_point


class SparseWXLTests(unittest.TestCase):
    def test_binary_ferret_sets(self):
        # emp-ot, "The costs on the shipped sets" and "Step 3: t".
        rows = [(9, 2400, 144.2, 2, 630, 4), (10, 2800, 141.3, 1, 135, 4),
                (11, 3800, 142.8, 10, 3691, 3), (12, 4200, 141.2, 16, 546, 3),
                (13, 4500, 141.4, 22, 3183, 3)]
        for depth, t, published, u, f, degree in rows:
            with self.subTest(depth=depth):
                args = (t << depth, 1 << (depth + 7), t)
                point = sparse_wxl_point(*args, locality=10, u=u, f=f)
                self.assertEqual((round(point.bits, 1), point.degree), (published, degree))
                report = analysisfor2sparseregular_report(*args, locality=10)
                self.assertEqual((report["u"], report["f"], report["bits"]), (u, f, point.bits))
                self.assertEqual(report["search"], "heuristic")

    def test_emp_ot_tables(self):
        # Full-precision outputs of emp-ot tools/lpn_security.py at 0f52288.
        path = Path(__file__).parent / "testdata" / "emp_ot_ferret.json"
        reference = json.loads(path.read_text())
        names = ("xfl", "wxl", "restricted_isd", "sparse_wxl")
        cases = [
            (9, 2400, (175.1, 164.7, 148.8, 144.2), (181.9, 171.6, 148.8, 149.5)),
            (10, 2800, (177.9, 164.8, 148.3, 141.3), (180.4, 168.7, 148.3, 143.4)),
            (11, 3800, (166.6, 166.6, 146.0, 142.8), (169.3, 169.3, 146.0, 143.3)),
            (12, 4200, (168.6, 168.2, 146.6, 141.2), (170.1, 169.6, 146.6, 141.2)),
            (13, 4500, (172.3, 171.4, 147.5, 141.4), (173.1, 172.2, 147.5, 141.4)),
        ]
        for depth, t, binary, large in cases:
            for field, expected in [("F2", binary), ("large", large)]:
                with self.subTest(depth=depth, field=field):
                    report = analysisforregular_attacks(t << depth, 1 << (depth+7), t,
                                                       field=field, locality=10)
                    rows = report["algorithms"]
                    self.assertEqual(tuple(round(rows[n]["bits"], 1) for n in names), expected)
                    for name in names:
                        cell = reference[f"b{depth}"][f"{field}/{name}"]
                        self.assertAlmostEqual(rows[name]["bits"], cell["bits"], delta=1e-10)
                        for key in cell.keys() - {"bits"}:
                            self.assertEqual(rows[name][key], cell[key])
                    self.assertEqual(report["lowest_algorithm"], names[expected.index(min(expected))])

    def test_coverage_and_unavailable_guesses(self):
        dense = analysisforregular_attacks(96, 48, 16)
        self.assertEqual(set(dense["algorithms"]), {"xfl", "wxl"})
        with self.assertRaises(ValueError):
            analysisforregular_attacks(96, 48, 16, algorithm="sparse_wxl")
        missing = analysisforregular_attacks(96, 12, 16, algorithm="xfl")
        self.assertEqual(missing["algorithms"]["xfl"]["status"], "no_candidate")
        self.assertIsNone(missing["lowest_bits"])
        with patch("sys.argv", ["console.py", "N=96", "k=48", "t=16", "regular",
                                "attack=wxl", "field=large"]), redirect_stdout(StringIO()) as out:
            console.main()
        self.assertIn("Regular LPN (large)", out.getvalue())
        self.assertIn("Lowest evaluated: wxl", out.getvalue())

    def test_invalid_and_infeasible_guesses(self):
        with self.assertRaises(ValueError):
            analysisfor2sparseregular_report(97, 48, 16, locality=10)
        with self.assertRaises(ValueError):
            analysisfor2sparseregular_report(96, 48, 16, locality=0)
        self.assertIsNone(sparse_wxl_point(96, 48, 16, locality=10, u=3, f=0))

    def test_cli_routes_by_matrix_model(self):
        args = ["console.py", "N=96", "k=48", "t=16", "regular"]
        with patch("sys.argv", args), patch.object(console, "analysisfor2regular") as dense:
            with redirect_stdout(StringIO()):
                console.main()
            dense.assert_called_once_with(96, 48, 16)
        with patch("sys.argv", args + ["locality=10"]), redirect_stdout(StringIO()) as out:
            console.main()
        self.assertIn("Binary sparse WXL (10-local, heuristic search)", out.getvalue())
        with patch("sys.argv", args[:-1] + ["exact", "locality=10"]), self.assertRaises(SystemExit):
            console.main()


if __name__ == "__main__":
    unittest.main()
