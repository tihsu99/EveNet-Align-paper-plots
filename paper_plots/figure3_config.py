"""Data choices and physical layouts of the two ttbar figures."""
from config import FIGURES
from figure2_config import FIGURE2, PRINT

HISTORY = FIGURES["ttbar_reward_history"]
FPD_HISTORY = FIGURES["ttbar_fpd_history"]
SPLIT = FIGURES["ttbar_method_split"]
BINS = FIGURES["ttbar_unfolding_bins"]
DIST = HISTORY["dist_observables"]
UNFOLD = HISTORY["unfold_observables"]
METRICS = ["fpd", *DIST, *UNFOLD]
SOURCE = "data/ttbar/figure3"
TOP_COLUMNS = ["fpd", *DIST, "J", *UNFOLD]
W_GAINS = ["J0", "JL", "JR"]
W_REDUCTIONS = ["sig0", "sigL", "sigR", "A"]
TRAINING = ("DGPO", "PIDM")
SCRATCH = {"arm": "scratch", "label": "Scratch", "guidance": "—"}
# Manuscript information source, color key, DGPO arm and PIDM arm. Read steps from the locks.
RUNS = {
    "Classifier": ("Classifier", "classifier", "classifier", "velocity"),
    "Truth-matching": ("p4 (MC truth)", "truth", "truth", "b1"),
    "Combined": ("Classifier + p4", "hybrid", "nominal", "c2"),
}
STYLE = {**FIGURE2, "labels": {**FIGURE2["labels"], "pretrained": "EveNet f.t."}}
STEP_LABELS = {
    "pretrained": STYLE["labels"]["pretrained"],
    **{spec[1]: STYLE["labels"][spec[1]] for spec in RUNS.values()},
}
PUBLISHED = {"label": "ν²-Flows", "guidance": "—"}
REFERENCE_LINE = {"color": "#34383D", "ls": (0, (4, 2)), "lw": 0.9}
OBS = "pt_t1"
TOP_PT_LABELS = {"pt_t1": r"$p_T(t)$", "pt_t2": r"$p_T(\bar{t})$"}
X_METRIC = {
    "metric": "fpd", "column": "fpd_ratio", "label": "Relative FPD",
    "limits": (0.2, 11), "ticks": [0.2, 0.5, 1, 2, 5, 10],
}
LAYOUT = {
    "width_mm": PRINT["text_mm"], "row_mm": (7, 80, 68.2),
    "top_widths": (40, 60), "top_gap": 0.065,
    "letter_pt": PRINT["letter_pt"], "key_pt": PRINT["legend_pt"],
    # Left, bottom, right and top margins inside each export.
    "plot_margin_pt": {"a": (32, 47, 5, 16), "b": (40, 47, 6, 16)},
    "after_selection_alpha": 0.48,
    "trajectory_ylim": (-1.5, 6.9), "display_stride": 500,
    "guide": {"color": "0.73", "lw": 0.55, "zorder": 0},
    "steps": {
        "heights": (1.18, 1), "angle": 52, "label_pt": 7.0,
        "scratch": {"label": "EveNet-Scratch", "color": "#7C8589", "ls": "-", "lw": 0.92},
        "xlabel": f"{TOP_PT_LABELS[OBS]} [GeV]",
        "ratio_ylim": (1.32, 2.99), "gain_ylim": (-11, 24),
        "gain_label": "Reduction vs\n" + r"$\nu^2$-Flows [%]",
        "ratio_tick": 0.2, "gain_tick": 5,
        "linewidth": PRINT["line_lw"], "label_offset_pt": 27.5,
    },
    "heatmap": {
        "training_width": 38, "rule_inset": 2, "group_gap": 6, "method_gap": 4,
        "margins": (103, 30, 6, 32), "show_direction": True,
        "heading_y": 6.5, "heading_pt": 8.1, "rule_y": 14, "column_y": 22.8,
        "value_pt": 7.7, "label_pt": 7.6, "scale_pt": 7.0,
        "scale_size": (94, 4.5), "scale_bottom": 20,
        "ink": "#162328", "rule": "#899696", "grid": "#FFFFFF",
        "colors": ("#D4A162", "#F3D4A9", "#FAF9F6", "#CFC9DF", "#9D90B8"),
        # Heading, fields, color limits and relative block width. Equal limits share a key.
        "blocks": [
            ("Reduction in FPD and $W_1$ (%)", ["fpd", *DIST], (-90, 90), 185),
            ("Gain (%)", ["J"], (-18, 7), 34),
            ("Median unfolded uncertainty reduction (%)", UNFOLD, (-18, 7), 180),
        ],
        "labels": {
            "fpd": "FPD", "nu_pt": r"$W_1(p_T^\nu)$", "nu_eta": r"$W_1(\eta^\nu)$",
            "nu_phi": r"$W_1(\phi^\nu)$", "top_mass": r"$W_1(m_t)$",
            "J": r"$\widetilde{J}$", **TOP_PT_LABELS,
            "pt_tt": r"$p_T(t\bar{t})$", "y_tt": r"$y(t\bar{t})$", "dphi_ll": r"$|\Delta\phi_{\ell\ell}|/\pi$",
        },
    },
}

HELICITY = {
    "stem": "Figure_ttbar_Whelicity", "height_mm": 204 * 25.4 / 72,
    "widths": (40, 60), "gap": 0.01, "margins": (36, 26, 22, 18),
    "level": 0.68, "show_level": False, "limits": (1.60, 1.57), "major": 0.5, "minor": 0.1,
    "models": {"scratch": "scratch", "dgpo0": "pretrained", **{v[2]: v[1] for v in RUNS.values()}},
    "fill": {"dgpo0": "#D5E6E5", "nominal": "#F6F2F8"},
    "zero": {"color": "0.65", "ls": (0, (3, 2)), "lw": 0.5, "zorder": 0},
    "legend": {"columnspacing": 0.6, "handlelength": 1.22, "handletextpad": 0.4},
    "heatmap": {
        **LAYOUT["heatmap"], "margins": (LAYOUT["heatmap"]["margins"][0], 36, 6, 32),
        "scale_size": (41, 4.5), "scale_bottom": 26,
        "label_pt": 7.35, "value_pt": 7.6,
        "blocks": [
            (r"Gain in $\widetilde{J}$ (%)", W_GAINS, (-60, 27), 3),
            ("Uncertainty reduction (%)", W_REDUCTIONS, (-80, 14), 4),
        ],
        "labels": {
            "J0": r"$f_0$", "JL": r"$f_L$", "JR": r"$f_R$", "sig0": r"$\sigma_0$",
            "sigL": r"$\sigma_L$", "sigR": r"$\sigma_R$", "A": r"$A_{LR}$",
        },
    },
}
