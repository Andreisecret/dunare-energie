import unittest

import numpy as np
import pandas as pd

from study import backtest, intervals


class ForecastCalendar(unittest.TestCase):
    def test_training_excludes_targets_crossing_the_refit_date(self):
        days = pd.date_range("2022-01-01", "2024-12-31", freq="D")
        x = np.arange(len(days))
        frame = pd.DataFrame(dict(target=np.sin(x / 30), x=x, z=np.cos(x / 7),
            target_date=days + pd.Timedelta(days=7)), index=days)
        first = backtest(frame, ["x"], {"extended":["z"]}, 7, "test")
        changed = frame.copy()
        changed.loc[changed.target_date >= "2024-01-01", "target"] = 1e5
        second = backtest(changed, ["x"], {"extended":["z"]}, 7, "test")
        np.testing.assert_array_equal(first.prediction, second.prediction)
        self.assertEqual(first.n_train.unique().tolist(), [723])
        self.assertTrue((first.origin < first.target_date).all())

    def test_competing_models_use_identical_origins(self):
        days = pd.date_range("2022-01-01", "2024-12-31", freq="D")
        frame = pd.DataFrame(dict(x=1., z=2., target=0.,
                                  target_date=days+pd.Timedelta(days=1)), index=days)
        frame.loc["2024-02-20", "z"] = np.nan
        result = backtest(frame, ["x"], {"extra":["z"]}, 1, "test")
        self.assertFalse((result.origin == pd.Timestamp("2024-02-20")).any())
        self.assertEqual(result.groupby("model").size().nunique(), 1)

    def test_gap_cannot_be_a_fourteen_day_block(self):
        dates = pd.date_range("2024-01-01", periods=100, freq="2D")
        self.assertTrue(np.isnan(intervals(pd.Series(1., index=dates))).all())


if __name__ == "__main__":
    unittest.main()
