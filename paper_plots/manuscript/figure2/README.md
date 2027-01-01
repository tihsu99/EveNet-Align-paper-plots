# Figure 2 | Two-solution experiment

**For the assembled figure**, use the [print directory](print/). It includes the [complete PDF](print/Figure2_with_legend.pdf), [outlined legend variant](print/Figure2_outlined.pdf), [panels without the key](print/Figure2.pdf), matched individual panels and an editable REVTeX example. To rebuild them, run `python3 Figure2.py --output output/figure2 --assemble` from paper_plots.

## Original standalone exports

From the paper_plots directory, run `python3 Figure2.py --output output/figure2` with the packages in requirements.txt.
Edit figure2_config.py for display names, colours, markers, binning and print sizes. The renderer uses Matplotlib.
Each PDF has a PNG counterpart. Labels (a), (b) and (c) are left for typesetting.

| Asset | Use |
|---|---|
| [Distribution](Figure2_a.pdf) | Original double peak with a two-row model key, a filled reference and four step outlines. The axes retain the original canvas scale. Include at full text width. |
| [Distribution without key](Figure2_a_no_legend.pdf) and [standalone key](Figure2_legend.pdf) | For manual assembly with one shared key. |
| [Precision](Figure2_b.pdf) or [without direct labels](Figure2_b_no_labels.pdf) | 91 mm wide. The grey circle shows the empirical two-sample floor. The guides cross at Diffusion. |
| [Pulls](Figure2_c.pdf) or [horizontal pulls](Figure2_c_horizontal.pdf) | Same nominal trials in five rows at 86.45 mm or five columns at 179.25 mm. |
| [Appendix](Figure2_appendix.pdf) | 179.25 mm wide. The darker grey keeps the reference error bars legible on the coverage band. |

Use Figure2_caption.tex and Figure2_appendix_caption.tex independently. Figure2_include.tex provides an optional REVTeX environment for a manually assembled graphic and separate key. It assumes graphicx and the assets are available in the TeX working directory. For example, after loading this file, use `\FigureTwo{my-panels.pdf}` and `\FigureTwoAppendix`. Replace the original figure environment if reusing its label.

## Data and checks

The inputs are the frozen v9 data in `data/toy/v9/`. The SHA-256 hashes and bootstrap settings are in provenance.json.
The display order is Exact Posterior (`perfect`), Diffusion (`S1`), DGPO (classifier reward, `classifier_only`), DGPO (truth-matching reward, `oracle_only`) and DGPO (combined reward, `oracle30`).
The three post-training runs use step 15,000. The truth-matching term has weight 0.3 in the combined reward.

At ξ = 0.5, coverage in panel (c) is 68.0% for Exact Posterior, 65.0% for Diffusion, 64.4% for the classifier reward, 67.2% for the truth-matching reward and 66.2% for the combined reward. Across all three injections, 14 of 15 estimates lie inside the nominal two-standard-deviation band. The truth-matching reward gives 64.0% at ξ = 0.3. The [upstream reference tables](https://github.com/YirenNTU/EveNet-Align-paper-plots/commit/a1c55a712dc0a8ef7c2d4327569b93bc010c76ef) are stored under `data/toy/v9/coverage/stat-only-*.csv`.

* **Figure2_conditional_bins.csv** holds event counts and densities per signed offset bin and solution. The less probable side appears first. The position columns include the display shift. Each density divides the count by the full event count and bin width, retaining the original normalization even for draws outside the displayed range. The script compares every bin with the independently stored histograms.
* **Figure2_statistics.csv** contains one row per model and injection. The identifiers are arm (plot key), model (raw ID) and method (display label). n_pe, n_data and n_panel count trials, events per trial and response events. w1 and sigma_asimov are nominal-only values from the saved Wasserstein and five-replica Asimov results. The _milli columns scale these by 1,000. w1_kind distinguishes the two-sample floor from model distances. Asimov uncertainties describe data fluctuations at fixed response.
* **Figure2_pulls.csv** records all injections, with zero-based trial numbers for each model and injection. The pull is (xi_hat − xi_true) / sigma_stat. A trial is covered when the absolute pull is at most one. The response mapping is fixed within each model, so only Poisson fluctuations in the reconstructed counts enter the interval. The export retains sigma_resp and sigma_total for diagnostics. The code verifies the mapping against the stored counts and checks coverage against cov_stat_true at every injection.
* **Figure2_pull_bins.csv** gives nominal bin edges, counts, densities and total out-of-range counts per model. Densities use all 500 trials. The dashed curve is the analytical standard normal. Coverage comes from individual pulls, including the endpoints ±1.
* In the statistics file mean_xi_hat and sigma_empirical give the sample mean and standard deviation of the estimates. mean_sigma fields average the respective per-trial uncertainties. Bias is the average residual from the injected value. pull_mean and pull_width are the sample mean and standard deviation of the pulls. Sample standard deviations use N − 1. Columns ending in _se give standard errors, using the sample spread divided by √N for means, a 5,000-resample bootstrap for sample deviations and binomial errors for fractions. hits / n_pe gives coverage. coverage_low and coverage_high bound the nominal two-standard-error band around coverage_nominal = 0.6827. inside_band records membership.
