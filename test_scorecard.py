import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from scorecard import build_scorecard, load_config, percent_rank  # noqa: E402

CFG = load_config()


def frame(rows):
    return pd.DataFrame(rows, columns=["vendor_id", "month", "orders", "sales_kes", "sales_basis"])


class TestScorecard(unittest.TestCase):
    def test_percent_rank_matches_spreadsheet(self):
        r = percent_rank(pd.Series([1, 2, 3, 4, 5]))
        self.assertEqual(r.tolist(), [0.0, 0.25, 0.5, 0.75, 1.0])

    def test_weights_must_total_100(self):
        bad = Path(__file__).parent / "bad.json"
        bad.write_text('{"weights": {"a": 50}}')
        try:
            with self.assertRaises(ValueError):
                load_config(bad)
        finally:
            bad.unlink()

    def test_active_every_month_beats_one_off(self):
        months = [f"2026-{m:02d}" for m in range(6, 12)]
        rows = [("steady", m, 2, 1000, "customer_paid") for m in months]
        rows.append(("oneoff", "2026-06", 2, 1000, "customer_paid"))
        sc = build_scorecard(frame(rows), CFG).set_index("vendor_id")
        self.assertGreater(sc.loc["steady", "score"], sc.loc["oneoff", "score"])
        self.assertEqual(sc.loc["steady", "months_active"], 6)

    def test_trend_labels(self):
        months = [f"2026-{m:02d}" for m in range(6, 12)]
        rows = [("up", months[0], 1, 100, "customer_paid"), ("up", months[5], 5, 500, "customer_paid"),
                ("down", months[0], 5, 500, "customer_paid"), ("down", months[5], 1, 100, "customer_paid"),
                ("flat", months[1], 2, 200, "customer_paid"), ("flat", months[4], 2, 200, "customer_paid")]
        sc = build_scorecard(frame(rows), CFG).set_index("vendor_id")
        # months are split into an early half and a recent half
        self.assertEqual(sc.loc["up", "trend"], "Growing")
        self.assertEqual(sc.loc["down", "trend"], "Declining")
        self.assertEqual(sc.loc["flat", "trend"], "Stable")

    def test_noncomparable_sales_basis_is_excluded(self):
        months = [f"2026-{m:02d}" for m in range(6, 12)]
        rows = [("a", months[0], 3, 9999, "vendor_amount"), ("a", months[1], 1, 500, "customer_paid"),
                ("b", months[1], 1, 400, "customer_paid")]
        sc = build_scorecard(frame(rows), CFG).set_index("vendor_id")
        self.assertEqual(sc.loc["a", "sales_kes"], 500)

    def test_vendor_with_only_noncomparable_months_has_zero_average(self):
        rows = [("solo", "2026-06", 2, 800, "vendor_amount"), ("other", "2026-07", 1, 400, "customer_paid")]
        sc = build_scorecard(frame(rows), CFG).set_index("vendor_id")
        self.assertEqual(sc.loc["solo", "avg_order_kes"], 0)


if __name__ == "__main__":
    unittest.main()
