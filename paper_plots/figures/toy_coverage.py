"""Coverage of xi_hat ± sigma_stat with a fixed nominal response matrix per model."""
from __future__ import annotations

import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D

from figures.common import repo_path, savefig, sha256, write_outputs
from styles import result_plot as rp

NOMINAL = 0.6827


def trials(cfg, key):
    """Return fixed-response trials from the original v9 simulation archive."""
    settings = cfg["trial_settings"]
    path = repo_path(cfg["data_dir"]) / f"fresh-coverage-step{settings['step']}-{key}.json"
    data = json.loads(path.read_text())
    if any(data[k] != v for k, v in settings.items()):
        raise ValueError(f"Unexpected trial settings in {path}")
    model = data["models"][key]
    if any(len(model[str(xi)]["xi_hat"]) != data["n_pe"] for xi in cfg["xis"]):
        raise ValueError(f"Incomplete trials in {path}")
    return model


def stat_inputs(model, xi):
    sample = model[str(xi)]
    xh, s = np.asarray(sample["xi_hat"]), np.asarray(sample["sigma_stat"])
    if xh.ndim != 1 or s.shape != xh.shape or not (
        np.isfinite(xh).all() and np.isfinite(s).all() and (s > 0).all()
    ):
        raise ValueError(f"Invalid estimates or uncertainties at xi={xi}")
    return xh, s


def load(cfg):
    rows = []
    for arm, key in cfg["coverage_key"].items():
        d = trials(cfg, key)
        hits_all, widths_all = [], []
        for xi in cfg["xis"]:
            r = d[str(xi)]
            xh, s = stat_inputs(d, xi)
            hit, w = np.abs(xh - xi) <= s, 2 * s
            hits_all.append(hit)
            widths_all.append(w)
            assert abs(hit.mean() - r["cov_stat_true"]) < 1e-12, (arm, xi)
            rows.append((arm, str(xi), len(hit), hit.mean(), w.mean()))
        hit, w = np.concatenate(hits_all), np.concatenate(widths_all)
        assert abs(hit.mean() - d["all"]["coverage_stat_true"]) < 1e-12
        rows.append((arm, "all", len(hit), hit.mean(), w.mean()))
    tab = pd.DataFrame(rows, columns=["arm", "xi_true", "n_pseudo_experiments", "coverage", "mean_width_2sigma"])
    tab["coverage_binomial_err"] = np.sqrt(tab.coverage * (1 - tab.coverage) / tab.n_pseudo_experiments)
    tab["accepted_band_halfwidth"] = 2 * np.sqrt(NOMINAL * (1 - NOMINAL) / tab.n_pseudo_experiments)
    tab["inside_band"] = (tab.coverage - NOMINAL).abs() <= tab.accepted_band_halfwidth
    return tab


def make(cfg, style, out_root, formats):
    """One row per model, one marker per true xi; colors and names from the toy palette in config.py."""
    tab = load(cfg)
    out = out_root / cfg["out"]
    color, labels, marker = cfg["colors"], cfg["labels"], cfg["markers"]
    order = cfg["rows"]
    off = dict(zip(cfg["xis"], np.linspace(-0.22, 0.22, len(cfg["xis"]))))
    settings = cfg["trial_settings"]
    n = settings["n_pe"]
    half = 2 * np.sqrt(NOMINAL * (1 - NOMINAL) / n)
    with rp.context():
        fig, ax = plt.subplots(figsize=cfg["fig_in"])
        ax.axvspan(NOMINAL - half, NOMINAL + half, color="0.9", zorder=0, lw=0)
        ax.axvline(NOMINAL, color="black", ls="--", lw=rp.REF_LINE_WIDTH, zorder=1)
        for y, arm in enumerate(order):
            for xi in cfg["xis"]:
                r = tab[(tab.arm == arm) & (tab.xi_true == str(xi))].iloc[0]
                ax.errorbar(r.coverage, y + off[xi], xerr=r.coverage_binomial_err, fmt=marker[str(xi)],
                            color=color[arm], ms=9, elinewidth=2.0, capsize=4, capthick=2.0, zorder=3)
        ax.set_yticks(range(len(order)), [labels[a] for a in order])
        for t, arm in zip(ax.get_yticklabels(), order):
            t.set_color("black" if arm in ("target", "pretrained") else color[arm])
        ax.set_ylim(len(order) - 0.5, -0.5)
        ax.set_xlim(*cfg["xlim"])
        ax.set_xlabel("Coverage of the true $\\xi$ (68.27% intervals)")
        rp.style_axis(ax)
        ax.tick_params(axis="y", which="both", left=False)
        ax.xaxis.set_major_formatter(lambda v, _: f"{v:.2f}")
        handles = [Line2D([], [], marker=marker[str(x)], ls="", color="0.3", ms=9) for x in cfg["xis"]]
        handles.append(Line2D([], [], color="black", ls="--", lw=rp.REF_LINE_WIDTH))
        ax.legend(handles, [f"$\\xi$ = {x}" for x in cfg["xis"]] + ["Nominal"], loc="lower center",
                  bbox_to_anchor=(0.5, 1.0), ncol=4, handlelength=1.6)
        written = savefig(fig, out, cfg["stem"], formats)
        plt.close(fig)

    caption = f"""
**Question.** How often does the statistical interval contain the true parameter for a fixed response?

**Caption.** Each point gives the fraction of {n} independent pseudo-experiments of {settings['n_data']:,} events
in which ξ̂ ± σ_stat contains the injected ξ. Each model uses a fixed response matrix.
Only the Poisson variances of the pseudo-data enter σ_stat. Error bars show binomial standard errors.
The dashed line marks 68.27% and the grey band spans two binomial standard deviations on either side.
The target is the exact posterior. Each DGPO variant uses one training run at step {settings['step']:,}.
"""
    paths = (repo_path(cfg["data_dir"]) / f"fresh-coverage-step{settings['step']}-{key}.json"
             for key in cfg["coverage_key"].values())
    inputs = {p.name: sha256(p) for p in paths}
    write_outputs(out, tables={"source-table.csv": tab}, caption=caption,
                  provenance={"inputs": inputs, "policy_step": settings["step"], "nominal": NOMINAL,
                              "interval": "xi_hat +- sigma_stat"})
    return written
