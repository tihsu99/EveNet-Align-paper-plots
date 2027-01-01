# Dileptonic top-quark pairs

- Figure 3, reconstruction and unfolding · [PDF](Figure3_ttbar.pdf) · [PNG](Figure3_ttbar.png) · [Heatmap](heatmap.csv) · [ν²-Flows reference](nu2flows-reference.csv)
- W helicity measurements · [PDF](Figure_ttbar_Whelicity.pdf) · [PNG](Figure_ttbar_Whelicity.png) · [Heatmap](W_helicity_heatmap.csv)

Run from `paper_plots` with the packages in `requirements.txt`.

```sh
python3 Figure3_ttbar.py --output output/figure3
python3 Figure3_ttbar.py --manuscript /path/to/main.tex --output output/figure3
```

Both commands write the two double-column figures and tables. The optional second command compares the 60 original DGPO and PIDM cells with a historical manuscript containing the active `tab:ttbar_methods` table. See the [input notes](../../data/ttbar/figure3/README.md) for the split, projections and reference definitions.

Compile the [REVTeX example](Figure3_ttbar_revtex.tex) with pdfLaTeX to see Figure 3 at the full 510 TeX points. Set `\parts` to 1 to assemble the [legend](Figure3_ttbar_legend.pdf) and panels [(a)](Figure3_ttbar_a.pdf), [(b)](Figure3_ttbar_b.pdf) and [(c)](Figure3_ttbar_c.pdf) at the same size. The original [caption](Figure3_ttbar_caption.tex) predates the external reference and projected information column. The palette, markers and typography come from Figure 2. Both layouts use `figure3_config.py`.

## Retrospective split

[Selection trajectories](trajectories.csv) in (a) use 16,903 MG5 events for FPD and 11,596 after TT2L cuts for unfolding. The reference is the shared epoch-115 prediction at (1, 0). Relative FPD uses the empirical squared Gaussian Fréchet distance in six neutrino Cartesian components, scaled by the MC coordinate sample standard deviations. The vertical axis is the median reduction over 16 joint bins of the first top branch's transverse momentum and the pair mass. The t1 and t2 branches are indexed in the input and have no transverse-momentum ordering.

Each DGPO run was scanned every 100 updates. The loaders match prediction hashes, recompute all five medians and check the two ranks. The plot connects every 500th update plus the selected and last measurements. Lighter lines follow the selected point. The displayed column identifies every plotted checkpoint.

The [DGPO](../../data/ttbar/ablation/reward-split-30-70/locked-selection.json) and [PIDM](../../data/ttbar/ablation/pidm-split-30-70/locked-selection.json) choices minimize the mean rank of lower FPD and higher mean uncertainty reduction across pT(t1), pair pT, pair rapidity and absolute dilepton Δφ/π. Ties go to the earliest checkpoint. The [Scratch selection](../../data/ttbar/ablation/scratch-val30-loss/selection-loss.csv) minimizes diffusion loss over five retained epochs. The full sample had already been monitored, including for selection of the epoch-115 model and retention of candidate checkpoints.

| Guidance | DGPO step | PIDM checkpoint | Selection FPD ratio | Selection median | Evaluation median | Bins improved on evaluation |
|---|---:|---|---:|---:|---:|---:|
| Classifier | 1,300 | Step 50 | 0.361 | 0.16% | 1.92% | 14/16 |
| Truth-guided | 2,900 | Epoch 21 | 5.468 | 4.57% | 4.89% | 16/16 |
| Combined | 4,800 | Step 20 | 0.609 | 2.91% | 4.45% | 16/16 |

The last four columns refer to DGPO. Both medians use pT(t1). In both figures, Truth-guided uses the matched top-quark four-momenta from simulation. DGPO uses this information to rank candidates through its reward. PIDM adds a squared four-momentum error to the diffusion loss. Combined also uses the classifier.

## Evaluation

The [pT(t1) bins](leading-top-bins.csv) in (b) use the 26,789 selected evaluation events and SVD unfolding with kreg = 7. The in-house upper curves share the MC-neutrino denominator. The dashed ν²-Flows curve retains the published sample and ν-truth normalization. Only the three paired DGPO comparisons enter the lower panel. Each uses the matched EveNet f.t. uncertainty in each bin. The trajectory and bin tables retain the source key `hybrid` for the combined reward.

The seven colored rows of the [heatmap](heatmap.csv) in (c) show methods evaluated against EveNet f.t. [Unrounded checks](validation.csv) compare every recomputed value to the upstream evaluation table. FPD uses the 39,440 events before cuts. W₁ and unfolding use the selected events. The epoch-115 reference uses 4,096-event chunks for DGPO and Scratch and 2,048 for PIDM. Scratch appears only in (c), with a dash for no preference guidance.

The first row, [ν²-Flows](nu2flows-reference.csv), reports the median of the 16 published uncertainty ratios per observable from [Raine et al., Table V](https://arxiv.org/pdf/2307.02405#page=18). Gray cells marked × use that study’s ν-Truth denominator. The published sample has no paired EveNet baseline, so the two percentage scales apply only to the rows below. The [input table](../../data/ttbar/nu2flows_published/table-v-relative-uncertainty.csv) uses the nominal ν²-Flows model. As in (b), the paper’s single top-quark pT distribution occupies the t1 column. Dashes mark the seven unavailable quantities, including t2. The CSV leaves those cells empty.

Lavender indicates improvement, ochre indicates deterioration and off-white marks zero. The left scale saturates at ±90%. The right scale spans −18% to +7% for both the median projected information gain over the five spectra and the five median uncertainty reductions. The two sides of zero scale independently. Values are printed to one decimal place, including those outside the color range.

The three legacy files with `_flat` in their names retain the measurements from revision `c6f4fee` with updated reward names. They show the earlier comparison and heatmap. Use the unsuffixed PDF and the linked panels above for the current figure.

## W helicity

The contours use the [calibrated covariance matrices](../../data/ttbar/figure3/W_fit_10k.csv) in (fL, fR) and the joint 68.3% Gaussian radius squared, −2 log(1 − 0.683). Both coordinates are displayed in units of 10⁻². The three uncertainties follow from f0 = 1 − fL − fR. The area reduction is 100 × [1 − √(det C / det Cref)]. All seven rows use the same matched references as Figure 3. The color limits are [−60, 27]% for projected gains and [−80, 14]% for uncertainty and area reductions.
