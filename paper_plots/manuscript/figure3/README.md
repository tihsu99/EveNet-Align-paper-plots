# Dileptonic top-quark pairs

- Figure 3, reconstruction and unfolding · [PDF](Figure3_ttbar.pdf) · [PNG](Figure3_ttbar.png) · [Heatmap](heatmap.csv)
- W helicity measurements · [PDF](Figure_ttbar_Whelicity.pdf) · [PDF with 68% CL in the title](Figure_ttbar_Whelicity_CL.pdf) · [PNG](Figure_ttbar_Whelicity.png) · [Heatmap](W_helicity_heatmap.csv)

Run from `paper_plots` with the packages in `requirements.txt`.

```sh
python3 Figure3_ttbar.py --output output/figure3
python3 Figure3_ttbar.py --manuscript /path/to/main.tex --output output/figure3
```

Both commands write the two double-column figures and tables. The optional second command compares the 60 original DGPO and PIDM cells with a historical manuscript containing the active `tab:ttbar_methods` table. See the [input notes](../../data/ttbar/figure3/README.md) for the split, projections and reference definitions.

Compile the [REVTeX example](Figure3_ttbar_revtex.tex) with pdfLaTeX to see Figure 3 at the full 510 TeX points. Set `\parts` to 1 to assemble the [legend](Figure3_ttbar_legend.pdf) and panels [(a)](Figure3_ttbar_a.pdf), [(b)](Figure3_ttbar_b.pdf) and [(c)](Figure3_ttbar_c.pdf) at the same size. The [caption](Figure3_ttbar_caption.tex) distinguishes the published reference in (b) from the EveNet reference in (c). The palette, markers and typography come from Figure 2. Both layouts use `figure3_config.py`.

## Retrospective split

[Selection trajectories](trajectories.csv) in (a) use 16,903 MG5 events for FPD and 11,596 after TT2L cuts for unfolding. The reference is the shared epoch-115 prediction at (1, 0). Relative FPD uses the empirical squared Gaussian Fréchet distance in six neutrino Cartesian components, scaled by the MC coordinate sample standard deviations. The vertical axis is the median reduction over 16 joint bins of the top-quark transverse momentum and the pair mass. The [TT2L configuration](https://github.com/YirenNTU/DGPO-NeurIPS-Addon/blob/2902285f4a7b9743647b8f64715a9f1821ac8e8e/configs/tt2l/event_info.yaml#L50-L60) and [unfolding code](https://github.com/YirenNTU/DGPO-NeurIPS-Addon/blob/2902285f4a7b9743647b8f64715a9f1821ac8e8e/RL/Unfolding/run_neurips_neutrino_unfolding.py#L166-L178) identify the branches by lepton charge. The input keys `pt_t1` and `pt_t2` give the transverse momenta of the top (ℓ⁺) and antitop (ℓ⁻), respectively.

Each DGPO run was scanned every 100 updates. The loaders match prediction hashes, recompute all five medians and check the two ranks. The plot connects every 500th update plus the selected and last measurements. Lighter lines follow the selected point. The displayed column identifies every plotted checkpoint.

The [DGPO](../../data/ttbar/ablation/reward-split-30-70/locked-selection.json) and [PIDM](../../data/ttbar/ablation/pidm-split-30-70/locked-selection.json) choices minimize the mean rank of lower FPD and higher mean uncertainty reduction across pT(t), pair pT, pair rapidity and absolute dilepton Δφ/π. Ties go to the earliest checkpoint. The [Scratch selection](../../data/ttbar/ablation/scratch-val30-loss/selection-loss.csv) minimizes diffusion loss over five retained epochs. The full sample had already been monitored, including for selection of the epoch-115 model and retention of candidate checkpoints.

| Guidance | DGPO step | PIDM checkpoint | Selection FPD ratio | Selection median | Evaluation median | Bins improved on evaluation |
|---|---:|---|---:|---:|---:|---:|
| Classifier | 1,300 | Step 50 | 0.361 | 0.16% | 1.92% | 14/16 |
| Truth-matching | 2,900 | Epoch 21 | 5.468 | 4.57% | 4.89% | 16/16 |
| Combined | 4,800 | Step 20 | 0.609 | 2.91% | 4.45% | 16/16 |

The last four columns refer to DGPO. Both medians use pT(t). In both figures, Truth-matching uses the matched top-quark four-momenta from simulation. DGPO uses this information to rank candidates through its reward. PIDM adds a squared four-momentum error to the diffusion loss. Combined also uses the classifier.

## Evaluation

The [pT(t) bins](leading-top-bins.csv) in (b) use 26,789 evaluation events and SVD unfolding with kreg = 7. The upper step plot compares all models to their respective MC-neutrino uncertainties. The lower plot uses the published ν²-Flows ratio as its zero reference. For EveNet f.t., Scratch and the three DGPO variants, each bin shows 100 × (1 − R_model / R_published), where R_model is the upper curve and R_published is the dashed Table V curve. Positive values indicate smaller truth-normalized uncertainties. These cross-study estimates use the published one-decimal ratios and different event selections. The CSV fields ending in _vs_nu2flows_pct supply the lower curves. The original reductions relative to EveNet f.t. remain available for (c). EveNet-Scratch (epoch 296) has a median ratio of 2.015, compared with 2.0 for the published curve. The median absolute binwise difference relative to the published values is 3.4%. The trajectory and bin tables retain the source key `hybrid` for the combined reward.

The dashed ν²-Flows curve in (b) shows the original 16 ratios to ν-Truth from [Raine et al., Table V](https://arxiv.org/pdf/2307.02405#page=18). The paper describes at least two b tags and lepton pT above 15 GeV. On the [released evaluation events](https://github.com/tihsu99/EveNet-Align-paper-plots/tree/ab80cfb577dd43eacd168535ec7e685170b4d1ab/paper_plots/data/ttbar/heldout), the saved `physics_keep` mask matches at least one b tag and both leptons above 25 GeV with |η| < 2.47. Applying the published thresholds to the same 39,440 events gives 19,360 events, of which 14,478 also pass the current mask. The published per-bin ratios cannot establish a paired improvement over EveNet f.t.

The [heatmap](heatmap.csv) in (c) includes seven methods with matched EveNet references. [Unrounded checks](validation.csv) compare these seven methods to the upstream evaluation table. FPD uses the 39,440 events before cuts. W₁ and unfolding use the selected events. The epoch-115 reference uses 4,096-event chunks for DGPO and Scratch and 2,048 for PIDM. The dash in the Scratch row indicates no preference guidance.

The ν²-Flows row in (c) is a cross-study estimate. For each of the four available spectra we take the median of 100 × (1 − R_published / R_EveNet) across 16 corresponding bins. R_published is the [nominal Table V ratio](../../data/ttbar/nu2flows_published/table-v-relative-uncertainty.csv) to ν-Truth. R_EveNet is the [EveNet f.t. ratio](../../data/ttbar/unfolding_bins/source-table.csv) to MC neutrinos in our sample. We map the single published top spectrum to the top column as in (b). The paper gives no separate antitop spectrum, FPD, corresponding W₁ reductions or projected information gain. Those cells show dashes on the same neutral background as zero and are empty in the CSV. The estimates use ratios rounded to one decimal in the paper and different selections. They do not measure a paired model difference.

Lavender indicates improvement, ochre indicates deterioration and off-white marks zero. The left scale saturates at ±90%. The right scale spans −18% to +7% for both the median projected information gain over the five spectra and the five median uncertainty reductions. The two sides of zero scale independently. Values are printed to one decimal place, including those outside the color range.

The three legacy files with `_flat` in their names retain the measurements from revision `c6f4fee` with updated reward names. They show the earlier comparison and heatmap. Use the unsuffixed PDF and the linked panels above for the current figure.

## W helicity

The contours show joint 68% confidence level (CL) regions for fL and fR under the Gaussian approximation. They use the [calibrated covariance matrices](../../data/ttbar/figure3/W_fit_10k.csv) in (fL, fR) and the squared Gaussian radius −2 log(1 − 0.68). Set `HELICITY["show_level"]` to `True` to include “68% CL” in the title. Both coordinates are displayed in units of 10⁻². The three uncertainties follow from f0 = 1 − fL − fR. The area reduction is 100 × [1 − √(det C / det Cref)]. All seven rows use the same matched references as Figure 3. The color limits are [−60, 27]% for projected gains and [−80, 14]% for uncertainty and area reductions.
