import unittest

import numpy as np
import pandas as pd

from src.preprocessing import clean, load, monthly
from src.forecast import evaluate, predict


class SalesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = load()
        cls.df, cls.audit = clean(cls.raw)
        cls.series = monthly(cls.df)

    def test_snapshot(self):
        self.assertEqual(self.raw.shape, (10800, 21))
        self.assertEqual(len(self.df), 9994)
        self.assertEqual(self.df["Order ID"].nunique(), 5009)
        self.assertEqual(self.df.loc[self.df.Flagged, "Order ID"].nunique(), 296)
        self.assertEqual(self.df["Postal Code"].eq("Unknown").sum(), 11)
        self.assertFalse(self.df.isna().any().any())

    def test_reconciliation(self):
        self.assertAlmostEqual(self.series.sum(), 2297200.8603, places=4)
        self.assertAlmostEqual(self.df.Profit.sum(), 286397.0217, places=4)
        np.testing.assert_allclose(self.df["Unit revenue"] * self.df.Quantity, self.df.Sales)

    def test_duplicate_policy(self):
        result, audit = clean(pd.concat([self.raw.head(1), self.raw], ignore_index=True))
        self.assertEqual(len(result), 9994)
        self.assertEqual(audit["exact copies removed"], 1)
        self.assertEqual(audit["repeats ignoring row ID"], 1)

    def test_bad_quantity(self):
        raw = self.raw.copy()
        raw.loc[0,"Quantity"] = "0"
        with self.assertRaises(ValueError):
            clean(raw)

    def test_gap(self):
        with self.assertRaises(ValueError):
            monthly(self.df[self.df.Month != self.series.index[3]])

    def test_no_future_sales_in_fit(self):
        history, test = self.series[:36], self.series[36:]
        first, scores = evaluate(history, test)
        second, _ = evaluate(history, test + 100000)
        pd.testing.assert_frame_equal(first.drop(columns="Actual"), second.drop(columns="Actual"))
        np.testing.assert_allclose(first["Last year"], history[-12:])
        self.assertAlmostEqual(scores.loc["Linear","MAE"], 10793.885, places=2)
        self.assertAlmostEqual(scores.loc["Ridge","RMSE"], 14214.319, places=2)

    def test_calendar(self):
        self.assertEqual(len(self.series),48)
        future, _ = predict(self.series)
        self.assertEqual(future.index[0], pd.Timestamp("2019-01-01"))
        self.assertEqual(future.index[-1], pd.Timestamp("2019-12-01"))
        self.assertTrue(np.isfinite(future).all().all())
        with self.assertRaises(ValueError):
            evaluate(self.series[:24], self.series[36:])

