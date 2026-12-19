import unittest

import pandas as pd

from analysis import DATA, equal_price_pairs, minima, repricing


class WeeklyPrices(unittest.TestCase):
    def test_archive(self):
        manifest = pd.read_csv(DATA / "captures.csv.gz", dtype=str)
        self.assertEqual(len(manifest), 4451)
        self.assertEqual(manifest.host.nunique(), 9)
        self.assertTrue(manifest.sha256.str.fullmatch("[0-9a-f]{64}").all())
        self.assertTrue(manifest.wayback_timestamp.str.fullmatch("[0-9]{14}").all())
        self.assertFalse(manifest.duplicated(["host", "wayback_timestamp"]).any())

    def test_weekly_repricing(self):
        rates = repricing().set_index(["rule", "days"])
        for key, counts in {
            ("snapshot", 6): (5042, 28), ("alias", 6): (4654, 31),
            ("snapshot", 120): (7823, 36), ("alias", 120): (7357, 39)
        }.items():
            self.assertEqual(tuple(rates.loc[key, ["comparisons", "changes"]]), counts)

    def test_minimum_prices(self):
        observed = minima().tracked.dropna()
        expected = pd.read_csv(DATA / "frontier.csv", index_col="week").price
        pd.testing.assert_series_equal(observed, expected, check_names=False, atol=1e-10)
        self.assertEqual(observed.nunique(), 7)
        self.assertAlmostEqual(observed["2024-12-23"] / observed["2024-12-30"], 30)

    def test_channel_comparison(self):
        both = minima().loc["2024-07-01":"2026-10-12"].dropna()
        self.assertEqual(len(both), 120)
        self.assertEqual((both.OpenRouter < both.tracked - 1e-10).sum(), 91)
        self.assertAlmostEqual(both.OpenRouter.iloc[0] / both.OpenRouter.iloc[-1], 6 / .036)
        self.assertAlmostEqual(both.tracked.iloc[0] / both.tracked.iloc[-1], 6 / .13125)

    def test_equal_input_prices(self):
        self.assertEqual(len(pd.read_csv(DATA / "successions.csv")), 28)
        same = equal_price_pairs()
        self.assertEqual(len(same), 11)
        self.assertEqual((same.score_change > 0).sum(), 10)
        self.assertAlmostEqual(same.set_index("new").loc["gpt-5-1", "score_change"], -.24)


if __name__ == "__main__":
    unittest.main()
