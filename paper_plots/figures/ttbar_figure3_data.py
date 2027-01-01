"""Separate the retrospective selection trajectories from locked evaluation results."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from figure3_config import (BINS, DIST, FPD_HISTORY, HISTORY, LAYOUT, METRICS, OBS, PUBLISHED,
                            RUNS, SCRATCH, SOURCE, SPLIT, TOP_COLUMNS,
                            TRAINING, UNFOLD, W_GAINS, W_REDUCTIONS, X_METRIC)
from figures.common import repo_path, sha256
from figures.ttbar_fpd_history import load as load_fpd
from figures.ttbar_method_split import additional, scratch_loss
from figures.ttbar_reward_ablation import load as load_rewards
from figures.ttbar_reward_history import load as load_history

DATA = repo_path(SOURCE)


def table_from_tex(path):
    text = Path(path).read_text().split(r"\label{tab:ttbar_methods}", 1)[1].split(r"\end{tabular}", 1)[0]
    groups = {row[0]: group for group, row in RUNS.items()}
    records = {}
    for line in text.splitlines():
        fields = [v.strip().strip("$") for v in line.split("%")[0].split(r"\\")[0].split("&")]
        if len(fields) < 2 or fields[1] not in TRAINING:
            continue
        if fields[0]:
            group = groups[fields[0]]
        key = (group, fields[1])
        assert key not in records and len(fields) == len(METRICS) + 2
        records[key] = list(map(float, fields[2:]))
    order = pd.MultiIndex.from_product([RUNS, TRAINING], names=["information", "training"])
    assert set(records) == set(order)
    return pd.DataFrame([records[k] for k in order], index=order, columns=METRICS)


def trajectories(scan, lock, digest):
    """Match each FPD measurement to its own selection-set unfolding and prediction."""
    fpd, fmeta = load_fpd(FPD_HISTORY)
    unc, _, umeta = load_history(HISTORY)
    for meta in (fmeta, umeta):
        assert meta["selection_lock_sha256"] == digest and meta["subset"] == "selection"
        assert meta["split_sha256"] == lock["split_sha256"] and meta["winners"] == lock["winners"]
        assert (meta["events"], meta["selected_events"]) == (lock["selection"], lock["selection_after_cuts"])
    assert (fpd.events == lock["selection"]).all()
    fpd = fpd.set_index(["arm", "policy_step"], verify_integrity=True)
    med = unc.pivot(index=["arm", "step"], columns="observable", values="median")
    np.testing.assert_allclose(med.loc[scan.index, UNFOLD], scan[UNFOLD], rtol=0, atol=1e-9)
    np.testing.assert_allclose(med.xs(0, level="step"), 0, atol=1e-9)
    hashes = {(r["arm"], r["step"]): r["candidates_sha256"] for r in lock["predictions"]}
    stride = LAYOUT["display_stride"]
    assert stride % lock["stride"] == 0
    points = []
    for _, model, arm, _ in RUNS.values():
        for step, row in fpd.loc[model].iterrows():
            selected = step == lock["winners"][arm]
            assert row.reported_checkpoint == selected
            assert row.candidates_sha256 == hashes[arm, step] == umeta["inputs"][f"{arm}{step}"]["candidates_sha256"]
            if step:
                np.testing.assert_allclose(row.fpd, scan.loc[(arm, step), "fpd"], rtol=1e-12)
            y = med.loc[(arm, step), OBS]
            shown = step % stride == 0 or selected or step == lock["last"][arm]
            points.append([model, arm, step, row.fpd_ratio, 1-y/100, y, selected, shown])
    assert len(points) == len(med) == len(scan) + len(RUNS)
    points = pd.DataFrame(points, columns=["model", "arm", "step", X_METRIC["column"], "sigma_ratio",
                                           "median_reduction_pct", "reported", "displayed"])
    saved = pd.read_csv(DATA / "selection_trajectory.csv", index_col=["arm", "step"]).sort_index()
    shown = points[points.displayed].set_index(["arm", "step"]).sort_index()
    pd.testing.assert_index_equal(shown.index, saved.index)
    np.testing.assert_array_equal(shown.reported, saved.selected)
    np.testing.assert_allclose(shown[[X_METRIC["column"], "median_reduction_pct"]], saved[["x", "y"]],
                               rtol=0, atol=1e-9)
    return points


def differential(folders, lock, digest, methods):
    """Use indexed t1 on the evaluation sample and preserve the external normalization."""
    source = repo_path(BINS["data"])
    meta = json.loads(source.with_name("provenance.json").read_text())
    assert meta["selection_lock_sha256"] == digest and meta["subset"] == "evaluation"
    assert meta["split_sha256"] == lock["split_sha256"]
    assert (meta["input_events"], meta["selected_events"]) == (lock["evaluation"], lock["evaluation_after_cuts"])
    assert meta["best_step"] == lock["winners"]["nominal"]
    for item in meta["inputs"].values():
        assert item in lock["predictions"]
    spectra = pd.read_csv(source)
    d = spectra[spectra.observable == OBS].sort_values("bin").reset_index(drop=True)
    n = len(BINS["xlabels"][OBS][1])
    np.testing.assert_array_equal(d.bin, np.arange(n * len(BINS["mtt_labels"])))
    np.testing.assert_array_equal(d.bin, n*d.mtt_bin + d.observable_bin)
    assert d.parton_truth_count.sum() == meta["selected_events"]
    assert (d[["sigma_mc_neutrino", "sigma_pretrained"]] > 0).all().all()
    np.testing.assert_allclose(d.sigma_pretrained / d.sigma_mc_neutrino, d.ratio_pretrained_to_mcnu, rtol=1e-12)
    # Both archives use dgpo_sigma for the evaluated model, including Scratch.
    bins = pd.concat(pd.read_csv(folders[key] / "evaluation-bins.csv") for key in ("reward", "scratch"))
    comparisons = [(model, arm, lock["winners"][arm]) for _, model, arm, _ in RUNS.values()]
    comparisons.append((SCRATCH["arm"], SCRATCH["arm"], methods.at[SCRATCH["arm"], "epoch"]))
    for model, arm, step in comparisons:
        rows = bins[(bins.arm == arm) & (bins.observable == OBS)].sort_values(["mass_bin", "observable_bin"])
        assert set(rows.step) == {step}
        np.testing.assert_array_equal(rows[["mass_bin", "observable_bin"]], d[["mtt_bin", "observable_bin"]])
        np.testing.assert_allclose(rows.epoch115_sigma, d.sigma_pretrained, rtol=1e-12)
        sigma = rows.dgpo_sigma.to_numpy()
        assert np.isfinite(sigma).all() and (sigma > 0).all()
        d[f"sigma_{model}"] = sigma
        d[f"ratio_{model}_to_mcnu"] = sigma / d.sigma_mc_neutrino
        d[f"reduction_{model}_pct"] = 100 * (1 - sigma / d.sigma_pretrained)
        np.testing.assert_allclose(d[f"reduction_{model}_pct"].median(),
                                   methods.at[arm, f"unfold_{OBS}_median_reduction_pct"], atol=1e-9)
    np.testing.assert_allclose(d.sigma_hybrid, d.sigma_dgpo, rtol=1e-12)
    np.testing.assert_allclose(d.ratio_hybrid_to_mcnu, d.ratio_dgpo_to_mcnu, rtol=1e-12)
    np.testing.assert_allclose(d.reduction_hybrid_pct, d.reduction_vs_pretrained_percent, atol=1e-9)
    published = pd.read_csv(DATA / "published_TableV_pt.csv").sort_values("bin", ignore_index=True)
    spec = BINS["nu2flows"]
    source = pd.read_csv(repo_path(spec["data"]))
    nominal = source[source.method == spec["method"]]
    reference = nominal[nominal.observable == OBS].sort_values("bin")
    pd.testing.assert_frame_equal(published, reference.reset_index(drop=True), check_dtype=False)
    np.testing.assert_array_equal(published[["bin", "mtt_bin", "x_bin"]], d[["bin", "mtt_bin", "observable_bin"]])
    d["nu2flows_published"] = published.relative_uncertainty_to_nu_truth.to_numpy()
    # Compare ratios to each study's own neutrino truth, not raw errors from different samples.
    for model in ["pretrained", *(name for name, _, _ in comparisons)]:
        d[f"reduction_{model}_vs_nu2flows_pct"] = 100 * (1 - d[f"ratio_{model}_to_mcnu"] / d.nu2flows_published)
    saved = pd.read_csv(DATA / "leading_top.csv").sort_values("bin")
    np.testing.assert_array_equal(d.bin, saved.bin)
    np.testing.assert_array_equal(d.nu2flows_published, saved.nu2flows_published)
    np.testing.assert_allclose(d.ratio_pretrained_to_mcnu, saved.dgpo0, rtol=1e-12)
    for _, model, arm, _ in RUNS.values():
        np.testing.assert_allclose(d[f"ratio_{model}_to_mcnu"], saved[arm], rtol=1e-12)
        np.testing.assert_allclose(d[f"reduction_{model}_pct"], saved[f"{arm}_reduction"], atol=1e-9)
    d = d.drop(columns=["sigma_dgpo", "ratio_dgpo_to_mcnu", "reduction_vs_pretrained_percent"])
    return d, published_estimates(nominal, spectra)


def published_estimates(nominal, spectra):
    """Compare truth-normalized ratios across studies, without pairing event samples."""
    assert set(nominal.observable) == set(BINS["observables"])
    keys = ["observable", "bin", "mtt_bin", "observable_bin"]
    external = nominal.rename(columns={"x_bin": "observable_bin"})
    comparison = external.merge(spectra, on=keys, validate="one_to_one")
    assert len(comparison) == len(nominal)
    for obs, group in comparison.groupby("observable"):
        n = len(BINS["xlabels"][obs][1])
        np.testing.assert_array_equal(group.bin.sort_values(), np.arange(n * len(BINS["mtt_labels"])))
        np.testing.assert_array_equal(group.bin, n * group.mtt_bin + group.observable_bin)
    published = comparison.relative_uncertainty_to_nu_truth
    baseline = comparison.sigma_pretrained / comparison.sigma_mc_neutrino
    np.testing.assert_allclose(baseline, comparison.ratio_pretrained_to_mcnu, rtol=1e-12)
    assert np.isfinite([published, baseline]).all() and (published > 0).all() and (baseline > 0).all()
    delta = 100 * (1 - published / baseline)
    medians = delta.groupby(comparison.observable).median()
    index = pd.MultiIndex.from_tuples([(PUBLISHED["label"], PUBLISHED["guidance"])], names=["training", "guidance"])
    return pd.DataFrame([medians], index=index, columns=TOP_COLUMNS)


def helicity():
    """Read calibrated (fL, fR) covariances once. f0 = 1 - fL - fR."""
    fit = pd.read_csv(DATA / "W_fit_10k.csv", index_col="arm")
    assert fit.index.is_unique
    covariances = {}
    for arm, r in fit.iterrows():
        cov = np.array([[r.C_LL, r.C_LR], [r.C_LR, r.C_RR]])
        assert np.linalg.eigvalsh(cov).min() > 0
        covariances[arm] = cov
        np.testing.assert_allclose([r.sig0, r.sigL, r.sigR, r.A],
                                   np.sqrt([cov.sum(), r.C_LL, r.C_RR, np.linalg.det(cov)]), rtol=1e-9)
    # The common contour radius and pi cancel in the ratio of areas.
    det = pd.Series({arm: np.linalg.det(cov) for arm, cov in covariances.items()})
    for name in W_REDUCTIONS:
        ratio = np.sqrt(det / fit.baseline.map(det)) if name == "A" else fit[name] / fit.baseline.map(fit[name])
        reduction = 100 * (1 - ratio)
        np.testing.assert_allclose(reduction, fit[f"{name}_reduction"], atol=1e-8)
        fit[f"{name}_reduction"] = reduction
    return fit, covariances


def evaluation(methods, folders, lock):
    """Reconcile seven independently recomputed rows with the upstream comparison table."""
    root = folders["reward"].parent
    meta = json.loads((root / "method-comparison-provenance.json").read_text())
    assert meta["subset"] == "evaluation" and meta["split_sha256"] == lock["split_sha256"]
    for folder in folders.values():
        assert meta["locks"][folder.name] == sha256(folder / "locked-selection.json")
    ref = pd.read_csv(root / "methods-comparison.csv").set_index("arm", verify_integrity=True)
    assert (ref.fd_events == lock["evaluation"]).all() and (ref.w1_svd_events == lock["evaluation_after_cuts"]).all()
    keys = [(SCRATCH["label"], SCRATCH["guidance"], SCRATCH["arm"])]
    for i, family in enumerate(TRAINING):
        keys.extend((family, group, spec[2+i]) for group, spec in RUNS.items())
    columns = ["fpd_reduction_pct", *[f"w1_{q}_reduction_pct" for q in DIST],
               *[f"unfold_{q}_median_reduction_pct" for q in UNFOLD]]
    source = ["fd_full_reduction_pct", *[f"w1_{q}_reduction_pct" for q in DIST],
              *[f"svd_{q}_median_reduction_pct" for q in UNFOLD]]
    summary = pd.read_csv(DATA / "comparison_percent.csv", index_col="arm")
    projected = pd.read_csv(DATA / "projected.csv", index_col=["arm", "key"])
    assert summary.index.is_unique and projected.index.is_unique
    np.testing.assert_allclose(projected.fisher_gain_pct,
                               100 * (projected.fisher_info / projected.fisher_info_ref - 1), atol=1e-6)
    fit, covariances = helicity()
    metrics = [*TOP_COLUMNS, *W_GAINS, *W_REDUCTIONS]
    checks = []
    for family, guidance, arm in keys:
        row = methods.loc[arm]
        clock = "epoch" if pd.notna(row.epoch) else "policy_step"
        assert row.family == family and row[clock] == ref.loc[arm, clock]
        baseline = "pidm0" if family == "PIDM" else "dgpo0"
        assert ref.loc[arm, "baseline"] == fit.at[arm, "baseline"] == baseline
        assert set(projected.loc[arm].reference) == {baseline}
        values = row[columns].to_numpy(dtype=float)
        expected = ref.loc[arm, source].to_numpy(dtype=float)
        np.testing.assert_allclose(values, expected, atol=1e-9, rtol=0)
        gains = projected.loc[arm].fisher_gain_pct
        computed = dict(zip(METRICS, values))
        computed["J"] = np.median([gains[f"mtt_{obs}"] for obs in UNFOLD])
        computed.update({k: gains[k.replace("J", "f")] for k in W_GAINS})
        computed.update({k: fit.at[arm, f"{k}_reduction"] for k in W_REDUCTIONS})
        np.testing.assert_allclose([computed[m] for m in metrics], summary.loc[arm, metrics], atol=1e-8, rtol=0)
        for metric in metrics:
            archived = summary.at[arm, metric]
            checks.append([family, guidance, arm, clock, int(row[clock]), metric, computed[metric],
                           archived, round(archived, 1) or 0.0])
    checks = pd.DataFrame(checks, columns=["training", "guidance", "arm", "clock", "checkpoint",
                                           "metric", "recomputed_pct", "source_pct", "display_pct"])
    idx = pd.MultiIndex.from_frame(checks[["training", "guidance"]].drop_duplicates())
    table = checks.pivot(index=["training", "guidance"], columns="metric", values="source_pct").loc[idx, metrics]
    return table, checks, covariances


def load(manuscript=None):
    folders = {key: repo_path(SPLIT[key]) for key in ("reward", "pidm", "scratch")}
    reward, scan, lock = load_rewards(folders["reward"], [(v[2], g) for g, v in RUNS.items()])
    pidm, _ = additional(folders["pidm"], [v[3] for v in RUNS.values()], lock["split_sha256"])
    scratch = scratch_loss(folders["scratch"], lock["split_sha256"])
    methods = pd.concat([reward, pidm, scratch]).set_index("arm", verify_integrity=True)
    digest = sha256(folders["reward"] / "locked-selection.json")
    points = trajectories(scan, lock, digest)
    bins, published = differential(folders, lock, digest, methods)
    heatmap, checks, covariances = evaluation(methods, folders, lock)
    if manuscript:
        printed = table_from_tex(manuscript)
        checks["manuscript_pct"] = [
            printed.loc[(r.guidance, r.training), r.metric] if r.training in TRAINING and r.metric in METRICS
            else np.nan for r in checks.itertuples()]
    table = pd.concat([published, heatmap[TOP_COLUMNS]])
    return table, points, bins, checks, heatmap[W_GAINS + W_REDUCTIONS], covariances
