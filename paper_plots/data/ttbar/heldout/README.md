# Dileptonic top pairs on the MG5 evaluation split

The 2026-12-30 NERSC export contains **39,440 simulated events**, including **26,789** that pass the paper selection. All nine models share the same ordered event IDs, truth, selection mask and visible-object data. Each model contributes one neutrino-pair prediction per event.

## Start with NumPy

Download [ttbar_heldout.npz](ttbar_heldout.npz) for the nine predictions, MC neutrinos, event IDs, paper selection and both lepton azimuths at truth and reconstruction level. [ttbar_extra.npz](ttbar_extra.npz) contains the 41 shared `EXTRA/` fields, event IDs and selection. Each archive opens with NumPy alone.

Run this example from the directory containing `ttbar_heldout.npz`. It extracts physical neutrino coordinates and evaluates the mean squared error of the **magnitude of the vector sum** of the transverse momenta.

```python
import numpy as np

with np.load("ttbar_heldout.npz", allow_pickle=False) as data:
    keep = data["physics_keep"]
    assert len(np.unique(data["event_id"])) == len(keep) == 39440
    assert keep.sum() == 26789

    def pair_pt(key):
        v = data[key][keep].astype(np.float64)
        pt = np.maximum(np.expm1(v[..., 0]), 0.0)
        phi = v[..., 2]
        return np.hypot((pt * np.cos(phi)).sum(axis=1),
                        (pt * np.sin(phi)).sum(axis=1))

    mc = pair_pt("nu/target")
    for arm in ("dgpo0", "classifier", "truth", "nominal",
                "pidm0", "velocity", "b1", "c2", "scratch"):
        pt_pair = pair_pt("nu/predict/" + arm)
        print(arm, np.mean((pt_pair - mc)**2))  # GeV²
```

Use `physics_keep` for the paper cuts. Applying a new cut on `EXTRA/num_bjet` changes the sample. For measurements before the cuts, use the complete arrays. Match any other release by `event_id`. The order here is lexicographic.

## Model keys

| Key | File | Training choice | Checkpoint | Comparison reference |
|---|---|---|---|---|
| `dgpo0` | [dgpo_pretrained.pt](dgpo_pretrained.pt) | Fine-tuned EveNet, DGPO draw | Step 0 | Reference |
| `classifier` | [dgpo_population_only.pt](dgpo_population_only.pt) | DGPO population | Step 1,300 | `dgpo0` |
| `truth` | [dgpo_oracle_only.pt](dgpo_oracle_only.pt) | DGPO oracle | Step 2,900 | `dgpo0` |
| `nominal` | [nominal.pt](nominal.pt) | DGPO combined | Step 4,800 | `dgpo0` |
| `pidm0` | [pidm_pretrained.pt](pidm_pretrained.pt) | Fine-tuned EveNet, PIDM draw | Step 0 | Reference |
| `velocity` | [pidm_population_only.pt](pidm_population_only.pt) | PIDM population | Step 50 | `pidm0` |
| `b1` | [pidm_oracle_only.pt](pidm_oracle_only.pt) | PIDM oracle | Epoch 21 | `pidm0` |
| `c2` | [pidm_combined.pt](pidm_combined.pt) | PIDM combined | Step 20 | `pidm0` |
| `scratch` | [from_scratch.pt](from_scratch.pt) | Training from scratch | Epoch 296 | `dgpo0` |

The two reference predictions are distinct random draws. The key `truth` labels a trained model. Use `nu/target` for the MC truth.

## Array definitions

- `event_id` is a length-39,440 Unicode array. `physics_keep` is a Boolean array of the same length in both archives.
- `nu/target` and `nu/predict/<key>` have shape `(39440, 2, 3)`. The last axis stores the original float32 values of `log1p(pT / GeV)`, η and φ in radians. The code above clips a few negative decoded predictions to zero for the pair-pT calculation. The released arrays preserve every stored value.
- `truth_lepton_phi` and `reco_lepton_phi` have shape `(39440, 2)` in radians. Columns follow the t1 and t2 legs. They come from `EXTRA/truth_t{1,2}/l/phi` and `EXTRA/t{1,2}/l/phi`.
- `ttbar_extra.npz` retains the original field names for the b jets, leptons, truth W bosons, truth top quarks and b-jet multiplicity. These fields come from the `c2` export aligned by event ID. The export lacks detector MET components.
- The nine original `.pt` files contain batches of event data. To inspect one with PyTorch, use `torch.load("nominal.pt", map_location="cpu", weights_only=True)`. For each batch, `batch["neutrinos"]["target"]` and `batch["neutrinos"]["predict"]` each contain `log_pt`, `eta` and `phi` arrays. Concatenating batches in order and stacking those three fields on the last axis reproduces the NumPy arrays.

## Provenance and checks

The binary files come from the `ttbar_heldout` paper release. [manifest.json](manifest.json) retains the source metadata with the machine-specific `validation_dir` paths removed. The `sha256` entry in each model record covers the corresponding original file. The policy and candidate fingerprints link to the [original validation provenance](../ablation/method-comparison-provenance.json). Those candidate fingerprints refer to the full validation pool before the held-out selection.

Run `sha256sum -c SHA256SUMS` from this directory to check the nine original files, the published manifest and both NumPy archives. The two NumPy archives preserve the tensor values and event order. The reference, combined and MC neutrino coordinates after selection agree with the [distribution export](../distributions/ttbar-distribution-events.npz) up to floating-point conversion of transverse momenta.
