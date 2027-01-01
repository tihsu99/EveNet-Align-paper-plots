"""Compare Figure 2 rebuilt from the v9 toys with the fixed-response reference tables."""
import pandas as pd

from Figure2 import FIGURE2, measurements, pull_histograms
from figures.common import repo_path
from figures.toy_coverage import load


def test_fixed_response(tmp_path):
    coverage = FIGURE2["coverage"]
    source = repo_path(coverage["data_dir"])
    expected = pd.read_csv(source / "stat-only-coverage.csv")
    pd.testing.assert_frame_equal(load(coverage), expected, rtol=0, atol=1e-12)

    table, nominal, trials = measurements(FIGURE2, tmp_path)
    injected = expected[expected.xi_true != "all"].copy()
    injected["xi_true"] = injected.xi_true.astype(float)
    keys = ["arm", "xi_true"]
    cols = ["coverage", "inside_band"]
    pd.testing.assert_frame_equal(table.set_index(keys)[cols], injected.set_index(keys)[cols])

    hist, _ = pull_histograms(FIGURE2, tmp_path, trials)
    bins = pd.read_csv(source / "stat-only-histogram.csv")
    pd.testing.assert_frame_equal(hist[bins.columns], bins, rtol=0, atol=1e-12)
    summary = pd.read_csv(source / "stat-only-summary.csv").set_index("arm")
    result = nominal.rename(columns={"n_pe": "n", "sigma_empirical": "spread"})
    tails = hist.groupby("arm")[["underflow", "overflow"]].first()
    result["outside_plot"] = tails.sum(axis=1)
    pd.testing.assert_frame_equal(result[summary.columns], summary, rtol=0, atol=1e-12)
