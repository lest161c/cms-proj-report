# REWORK_RESEARCH_NOTES.md

Consolidated, verified facts for the report rework. **Every worker must use these numbers verbatim** — do not re-derive or guess. Items marked `[VERIFY]` could not be fully resolved and need either a PENDING marker or further investigation.

## 1. Dataset statistics (for the N-bias corrections)

Source: `data/vanvliet/` (33 sequences, 1690 frames, 75,828 cell instances) + labbook.

### vanvliet
- Cells/frame (all frames): min 0, **median 16, mean 44.9**, max 460; p90=129, p95=190.5. Skewed: colonies start sparse, grow dense.
- N per sample (sliding window=4, full frame, all 33 seq): **median 62, mean 165.7, max 1618**; p75=222.5, p90=484; frac N>500 = 9.3%.
- N per sample after 320×320 crop (window=4): median ~53, mean ~87, max ~672, frac N>500 ≈ 0.4%.
- Training+val split (25 sequences, 22 train/2 val): 1,171 windows, mean 162.3, median 61, max 1618, frac N>500 = 9.05%. Pooled: 191,808 objects in 1,187 windows = 161.6 objects/window.
- **CONSEQUENCE:** The report's "real dataset range N≈200–300" is overstated (that is the upper-quartile of full-frame windows). Correct phrasing: refer to the **vanvliet** and **deepcell** datasets with the quantitative analysis above (full numbers can go in the appendix).
- Labbook's old "35 cells/frame → N≈140" numbers apply only to sequence `rpsM/151101_E4-12` (mean 35.0), not the whole dataset.

### deepcell
- **Data NOT available locally** (lives on HPC cluster at `/data/cat/ws/mawe985g-data/data/celltracking/deepcell`). Report claims "12 sequences, 42–71 frames each" — unverifiable here. `[VERIFY]` deepcell N stats; keep only what is certain or mark PENDING.
- Labbook note: "Datasets with >2000 cells per frame (currently none in vanvliet/deepcell)".

### Where to put this
- Add a short statistical-dataset subsection (Methodology) + full table in Appendix. Remove all "real dataset range / N≈200–300 / shaded region" language and instead label by dataset (vanvliet) or remove the shading.

## 2. Training protocol facts (implementation.tex corrections)

- **Data split is 22 train / 2 val, NOT 31/2.** The "31" came from `configs/base-config.yaml` (23 train + 2 val + 6 test). Actual config `bench-transformer-cell-tracking/benchmark_combined/vanvliet_baseline_clean.yaml`: `input_train` = 22 entries, `input_val` = 2 entries. Config files: `results/checkpoints/*/train_config.yaml` and `configs/vanvliet_baseline*.yaml` all use 22/2.
- Val sequences: `recA/151031-03`, `trpL/151021-11`.
- **"5 independently seeded models" is FALSE.** Only seed 42 everywhere. The "5" refers to 5 K configurations (K=-1,4,16,32,64), each trained once with seed 42. Multi-seed (seeds 42/43/44) was planned but never done (labbook 2026-06-01 line 86/129; 2026-06-02 line 14/41). This is a fabrication in `implementation.tex` — must be corrected.
- Config: d_model=320, L=6 enc + 6 dec, n_head=8, window=4, dropout=0.05, crop=[320,320], max_tokens=2048, train_samples=32000, epochs=500, patience=83, AdamW lr (weight decay 1e-4), seed 42. No init_encoder/SSL for the clean K-sweep → genuinely from-scratch.
- Early stopping patience 83 = epochs//6; runs stopped at 237–406 epochs (results_final/results_table.csv).
- From-scratch on 22 sequences is plausible (each = a full session; 32,000 samples/epoch). But it should be phrased honestly: "22 microscopy sessions (many thousands of cell instances)"; not "a tiny 31/2 dataset".
- Evaluation ran on all 32 valid vanvliet experiments (`eval_traccuracy/results.csv`), i.e. in-sample (includes train+val sequences), NOT held-out. Clarify this.

## 3. SSL failure — the correct argumentation (evaluation.tex §SSL + abstract + intro contribution iv))

**Measured, assertable facts:**
- Identity BCE: SSL-finetune val_loss 0.404 vs from-scratch baseline 0.416 after fine-tune (trajectories identical). No improvement.
- NT-Xent: inter-cell cosine similarity ≈0.89; downstream TRA 65.1% (frozen-embedding + Hungarian label-sweep proxy) vs random 64.8% vs dense random 64.3%. Zero improvement.
- CNN feature dropout (p=0.2): 0.035 → 0.016 val_loss (HOCT-style transfer). [Note: report abstract must not overclaim]
- Edge probing (5-fold CV, MLP probe): DINOv2 0.896±0.044 (F1 0.571), HOCT 19D 0.873±0.021, Regionprops 7D 0.860±0.014, CNN NT-Xent 0.703±0.056, CNN e2e 0.500±0.000. Feature engineering ceiling: 7D→19D→384D gives +0.036 over 7D.

**The four articulated failure mechanisms (from labbook 2026-06-08, 2026-06-02):**
1. **Coordinate shortcut / positional dominance:** pos_embed 96-dim (Fourier of t,y,x) vs feat_embed 56-dim; total 152-dim = 63% position, 37% features. Identity BCE solvable by learning distortion inverse T⁻¹ from coordinate pairs; features contribute nothing.
2. **Representational mismatch (encoder-only contrastive):** contrastive-optimal embeddings are cosine-separable, but association needs cross-attendable embeddings. Frozen SSL encoder + random decoder: 65.1% ≈ 64.8% random.
3. **Decoder gap:** encoder ~1.2M (45%), decoder ~1.2M (45%), heads <2% each; ~50% of model starts random-init.
4. **Distortions ≠ biological motion:** under jitter σ=2–8, T(pos)≈pos, objective solved by position similarity; affine is invertible (memorization); per-cell jitter has no inverse.

**The architectural (node-centric) bottleneck — the late finding, supportable but hedged:**
- Edge-probing ceiling + HOCT cross-architecture comparison: HOCT (edge-centric) achieves 59% AOGM reduction via a logistic-regression head on 288D edge tokens with 400 annotations; Trackastra (node-centric) linear-probe analogue ≈2.2%. "30× gap" (exactly 59/2.2 ≈ 26.8×; HOCT-reported, relative AOGM reductions from *different* baselines 1418 vs 4951 — frame as "the HOCT authors report ~30×", approximate).
- CNN injection failure is genuinely architectural: injection after LayerNorm in `_embed()` (trackastra/trackastra/model/model.py:481); `cnn_proj` weight norm stuck at ~10.81 (ratio 1.0034); 0/320 output dims suppressed across variants. Baseline 0.003 beats all 8 CNN variants (0.011–0.077).
- DINOv2 features collapse under the full SSL distortion pipeline (gap 0.292 → 0.040), i.e. features alone don't fix the SSL signal.
- **Hedge:** the decisive in-architecture test (coordinate-free + 7D, prescribed in labbook 2026-06-02:81) was never run; DINOv2-feature full SSL never completed. Use "consistent with / suggests / we attribute the dominant cause to", not bare assertion.

**Wrong claims to fix:**
- "7D regionprops feature space is too low-dimensional to support any SSL objective" — contradicts later findings; replace.
- "−2.2% AOGM with LoRA fine-tuning" — WRONG attribution: HOCT paper Table 5 separates Linear probe (−2.2%) from LoRA (−5.5%/−6.75%); LoRA was never run in this project. Fix to "linear probe".
- Future work "replace 7D regionprops with CNN embeddings" contradicts CNN finding — the future direction should be architectural (edge-centric) + revisit SSL with hedged framing.

## 4. ScaledCNN — NOT a hallucination

- Class literally named `ScaledCNN` in code: `benchmark_ssl/cnn_encoder/cnn_ssl.py:44` (canonical), also `trackastra/trackastra/model/cnn_encoder.py:19`, `cnn_probe.py:42`, `cnn_convergence.py:43`, `h100_convergence.py:58`, `scale_sweep.py:40`, `benchmark_ssl/probe/unified_edge_probe.py:346`.
- Architecture: 1-ch 64×64 grayscale patch → 3/4 conv layers (channels 8/16/32 … 32/64/128/256) → FC → **128-D** embedding. `large` ≈1.47M params (the production one). Input features 7D.
- Pretraining: NT-Xent (τ=0.05, Adam lr 1e-3) on 64×64 patches at cell centroids from vanvliet, geometric distortions only (affine rotation/scale ±25°/0.7–1.3, jitter σ=8, dropout p=0.2). Checkpoint `cnn_ntxent_large.pt`. 128-D out; in Trackastra `cnn_proj: Linear(128,64)` for CONCAT.
- It's a **project-internal codename** (from the `scale` hyperparameter), not a literature term. In the report: either (a) cite the code class or (b) better, describe it descriptively: "a lightweight 128-D ConvNet encoder pretrained with NT-Xent on cell patches".
- Literature chain motivating CNN injection: ASCENT (Han & Lu 2025, ChannelViT + NT-Xent on 64×64×3 patches), DynaCLR (arXiv:2410.11281, `papers/dyna_clr.txt`), Cell-DINO (`papers/cell_dino.pdf`), DINOv2/DINOv3, HOCT (motivated extended ablations). Report currently lacks these motivations — must add.

## 5. Biologically meaningful distortions

- Code (`cnn_ssl.py`) applies **geometric** distortions only (no photometric). Photometric/elastic exist only in the DINO pipeline config (`configs/ssl_dino_pretrain.yaml:25`, `benchmark_ssl/config.yaml:17`: affine, elastic, jitter, dropout, photometric, feature_noise).
- Biologically-plausible rationale documented in labbook 2026-06-22 line 77 ("jitter = Brownian motion, dropout = segmentation failure") and meeting_18_06_26.txt:10 ("compare to DynaCLR and ASCENT").
- Report must state distortions must be biologically meaningful; cite DynaCLR/ASCENT-style CLR papers as the source of that practice.

## 6. Figure inventory (for figure fixes)

Generator for figures 01–13 was `curated/generate_report.py` (688 lines, only in git history; commit `03f5b83` = final 13-panel version). Restored to `/tmp/opencode/curated/generate_report.py`. PDFs in report/resources/figures are SVG→PDF conversions (converter untracked).

| Figure | Data source | Configs included | Configs MISSING (in text, not figure) |
|---|---|---|---|
| 01_speed_vs_n | root `benchmark_sparse_results.csv` (L=1) | dense masked, dense Flash, sparse K=4/16/64 (gather) | mask-KNN, cached-dist, NSA, gather V3 |
| 02_small_n | `benchmark_small_n_results.csv` (N=256) | dense_flash, dense_masked, sparse_v1, sparse_v2 | mask-KNN, cached-dist, NSA |
| 03_mask_vs_gather | `benchmark_mask_vs_gather.csv` (N=256) | dense_flash, **mask_knn**, dense_masked, sparse_gather | cached-dist, NSA, V1–V3 |
| 04_memory_vs_n | root `benchmark_sparse_results.csv` | dense, dense_flash, sparse K=4/16/64 | mask-KNN, cached-dist, NSA |
| 05_convergence | `results_final/convergence.csv` | **ALL 5 (K=-1,4,16,32,64)** ✓ | none |
| 06_tra | HARDCODED means (0.9963/0.9957/0.9972/0.9963/0.9969) | all 5 ✓ | none |
| 07_aogm | HARDCODED (51.0/62.0/37.7/52.6/39.8) | all 5 ✓ | none |
| 08_edge_div_f1 | HARDCODED | all 5 | none |
| 09_per_epoch_time | HARDCODED (1.62–1.64 min) | all 5 | none |
| 10_speedup_heatmap | root CSV (L=1, sparse only) | N×K grid K=4/16/64 | V2/V3, mask-KNN, cached-dist, NSA |
| 11_profiler_breakdown | HARDCODED (N=256; matches profile_gather_results.json) | Sparse Gather 1084µs, KNN Mask 97µs, Dense Flash 54µs | — |
| 12_layer_scaling | root CSV (K=16, L=1&4) | dense, dense_flash, sparse K=16 | mask-KNN, NSA |
| 13_ssl_negative | LEFT hardcoded (0.416/0.404/0.648); RIGHT `benchmark_ssl/runs/ssl_v1/training_log.csv` | — | — |

Other facts:
- NSA data EXISTS in `benchmark_attn/benchmark_sparse_results.csv` (method=nsa) but root CSV lacks it → NSA in no report figure.
- CachedDistAttention data only in `benchmark_attn/knn_methods_results.csv` as `cached_dense` — never plotted.
- Gather V3 — no benchmark data anywhere.
- Text claims N∈{128,256,512,1024,2048,4096,8192} but data only has {128,256,512,2048,8192} (no 1024/4096).
- K=8 appears in appendix `speed_mem.csv` (K=0,4,8,16,32; N=128,256,512) but not in 01–13.
- 05_convergence report version used a MODIFIED uncommitted script (rolling mean window 21 + faint raw) — exact regenerating script LOST; only single-line version is in git.
- **11_profiler_breakdown legend:** `ax.legend(..., loc='upper left')` in generate_report.py line ~387 → overlaps Sparse Gather bar. Fix: `loc='upper right'`. **Pie chart** referenced in report exists as Chart.js doughnut `chStepBreakdown` in `progress_roadmap.html` (Backward 57%, Attention 12L 22%, blockwise_norm 13%, FFN 5%, Optimizer 2%) and matplotlib `ax.pie()` in `scripts/progress_report.py:190` (cdist 58%, masked_fill 13%, add dist decay 13%, SDPA 18%). No matplotlib pie in the report figure pipeline.
- Shaded-region "real dataset" present in 01_speed_vs_n (`ax.axvspan(100,600)`) but appendix `sparse_attention_speed` caption claims it while code draws NONE (only xlim 100–600) — caption mismatch.
- **fig:app / edge probe figures render with "cutoff border view / grey lines"** — that's the `[H]` float + `\resizebox` interacting with page breaks; also table 4 (edge_probe) and figure 8 (edge_probe_bal_acc) — likely `\resizebox{\textwidth}{!}{...}` overflow in a float. Verify and fix width/framing.

## 7. Corrected architecture-decision content (argumentation.tex)

- Dataset regime language: replace "N≈200–300 cells/frame typical" with vanvliet stats (median 62, mean 166, window=4 full-frame).
- The claim "at N≥2048 gather-KNN is the only FlashAttention-compatible sparse variant" — **mask-KNN was never benchmarked at N≥2048** (mask-KNN only measured ≤512). Remarks ask "why didn't we benchmark? not enough VRAM?" — answer or mark PENDING.
- The "mask-KNN worse for N>512" claim in efficient_attention_math.tex — remarks say likely NOT the case; the paper's own Fig. data only goes to N=512 for mask-KNN. Fix/hedge.
- "5.9× speedup at N=8192 with 385MB vs OOM baseline" — this is gather vs dense-masked; gather always loses to the newer mask-KNN at N≤512. Regime-dependent, not "fastest sparse".
- K=16 TRA 0.9972 / AOGM 37.7 vs baseline 0.9963 / 51.0 — verified in results_final CSVs (hardcoded in fig). Note these are single-seed.

## 8. Profiling details

- Profiler: CUDA kernel-level profiling; profiler data files `profiler_out/profile_gather_results.json` (N=256 table: SDPA 533.7µs, index 270.7µs, contiguous 189µs, addmm 36.7µs). The report says profiler used "memory and stack tracing" — verify exact profiler tool (PyTorch profiler / torch.profiler?). `[VERIFY]` cite profiler tool properly.
- Gather 1084µs (SDPA q_len=1 533µs, Gather index 277µs, Copy/reshape 210µs, QKV+out 64µs); scatter 97µs; dense flash 54µs. Breakdown: gather 49% single-query SDPA, 26% indexed gather.
- 82% of attention forward time = mask construction: 58% pairwise distance + 13% masked fill + 13% bias addition (from scripts/progress_report.py:190 pie). Verify against profiler JSON if possible.
- Equivalence validation: 18 configs (N∈{128,256,512}, K∈{4,16}, 3 seeds) fp16 CUDA; cos-sim 0.9995–1.0010, fwd |Δ|<5e-4, grad rel err <8e-4. 2 GPU-min vs 600+ GPU-min. The "2 vs 600" framing is confusing — clarify the point is that equivalence can be verified cheaply without retraining.

## 9. Hardware facts (implementation.tex / appendix)

- Hardware: **NVIDIA RTX A500 Laptop GPU (4 GB VRAM, Ampere)** for attention benchmarks & the K-sweep; **NVIDIA H100 (80 GB VRAM, Hopper)** on TU Dresden Capella cluster for CNN injection + cross-dataset. NOT a 4090 (hallucination) and NOT only A500.
- Software: PyTorch 2.6.0, CUDA 12.4, Python 3.12. Metrics via traccuracy (v0.4.4.dev15). fast-regionprops cited.
- "OOM on 24 GB GPU at N=8192 L=4" — `[VERIFY]` how was this tested? Local is A500 4GB/H100 90GB. Likely theoretical or measured on H100? Fix/hedge.
- "All benchmarks and training runs were conducted on a single GPU architecture (A500)" in conclusion — WRONG, H100 also used. Fix.
- H100/H200 benchmarking in Future Work — remove (don't matter to goal).

## 10. Reproducibility

- Remove "we verified that 60 of 63 configuration parameters are identical" from implementation.tex:9 (appendix.tex:143 too). This claim is repeated everywhere; drop it.
- The "5 seeds" and "31/2" claims are wrong (see §2). The GitHub URL in appendix is `https://github.com/lest161c/bench-transformer-cell-tracking` (master).

## 11. Misc text fixes (collected)

- abstract: remove `(1)`,`(2)` enumeration → prose. Remove "at real dataset sizes (N≈200–300)" → vanvliet/deepcell language. Add probing + feature-injection experiments to abstract.
- introduction: dead refs `[?, ?]` → fix; add probing refs; contributions list formatting; iv) rewrite (see §3).
- background: dead refs (trackastra, FA-1/FA-2, NA, NSA, HOCT, ASCENT, etc.); math eqs must match Trackastra raw tex (`papers/raw_astra/arxiv.tex` eq 374 `x_i=W_inp[Θ(p_i),z_i]`, eq 381 attention, eq 385 mask M_ij, eq 442 parental softmax, eq 467 temporal cutoff) — verify symbols identical. "HOCT" full-word intro before abbrev. Bold-section formatting (Gather-KNN indent vs others) → subsubsection or consistent. Feature dropout numbers need citation. Scheduled Modality Fading: critical — refs only mildly related; justify transfer or drop.
- methodology: focus not on 200–300; add dataset-statistics subsection; verify low-label regime was in proposal (proposal.txt line 32/78 — it IS there). NSA cite.
- implementation: hardware intro; params table; no hyperparameter search statement; vanvliet cite fix; 22/2 split; no 5 seeds; profiler detail + cite; SSL augmentation ranges — justify like CLR lit.
- evaluation: "real dataset" fixes; Figure 1 fixes; profiler legend top-right + appendix pie; K=-1 → "full baseline"; AOGM K=16 explanation (single-seed caveat); SSL section heavy rework (§3); CNN section: ScaledCNN naming, no "two weeks", motivation citations, early-stopping explanation for Table, fewer figures, probing-motivation-first, lambda(t) cite + appendix, "1.0→0.5" to words; DeepCell: citation fix, "held-out" → "different dataset", include KNN approach, expand; Edge probing: move BEFORE CNN, mention in methodology/implementation, fix table/figure cutoff render, one figure to appendix.
- argumentation: cite Gallusser&Weigert properly; roman numerals → prose; N-bias; reduce HOW-recap; mask-KNN@N≥2048 question; equiv validation short ref; "Caveat" rename; KNN-as-regularization = assumption not proof.
- conclusion: remove real-dataset bias; 24GB GPU; two-weeks; hedge "richer features add noise"; dead cites; hedge architectural dominance; DELETE "Summary of Recommendations"; remove NSA paragraph from Limitations; add genuine limitations (no hyperparam opt); Future Work: force page break, remove CNN-next-step contradiction, remove (a)(b)(c) → prose, remove H100/H200, remove ball/grid KNN, add alternative SSL, address HOCT integration, lead to next paper.
- appendix: same figure flaws; N-bias; edge probe table/figure render fix; force page break after Future Work (conclusion) — actually the crop issue is in conclusion.tex Future Work (appendix on same page) → add `\clearpage`.

## 12. Normalization verification (2026-08-10)

### Audit result: probe standardization is leakage-safe

The z-score standardization in `unified_edge_probe.py` is correctly applied
in all three code paths (5-fold CV, non-CV train/val split, shuffled
baseline):

- `fit_feature_standardizer(train_datasets)` (line 1237 CV / line 1476
  non-CV) receives **only** the training fold's datasets.
- `apply_feature_standardizer(val_datasets, ...)` (line 1239 CV / line 1478
  non-CV) transforms the validation fold with the same train-only
  statistics.
- The transform is applied **before** any loader construction or training.
- `apply_feature_standardizer` returns shallow **copies** (`copy.copy`,
  line 752), so the original datasets stay raw and cross-contamination
  between repeated CV invocations (Linear, MLP, shuffled) is prevented.

No leakage path was found.

### Histograms cannot verify normalization

The existing histogram script (`feature_distribution_histograms.py`)
applies z-score normalization and compares "normalized" vs "unnormalized"
histograms.  This is **mathematically incapable** of verifying normalization:

- Z-score is a per-feature **linear** (affine) transform: $z = (x - \mu) / \sigma$.
- Linear transforms preserve distribution **shape** (skew, kurtosis, modality).
- The normalized and unnormalized histograms therefore look **identical**
  (confirmed numerically: `np.allclose` on bin heights → `True`).

### Correct verification: per-feature statistics

A working z-score standardization is verified by per-feature statistics:
after $z = (x - \mu) / \sigma$ every feature must have mean $\approx 0$ and
std $\approx 1$.

A verification script was created at
`benchmark_ssl/probe/verify_normalization.py` that produces per-feature
mean/std bar charts before and after standardization.  Running on 50
frames of the rpsM condition (2612 cells, 21 features at the "hu" level):

| Feature | Raw mean | Raw std | Std mean | Std std |
|---------|----------|---------|----------|---------|
| eq_diam | 35.38 | 4.65 | 0.00 | 1.00 |
| intensity | 0.14 | 0.06 | 0.00 | 1.00 |
| inertia_00 | 198.63 | 198.57 | 0.00 | 1.00 |
| border_dist | 0.00 | 0.00 | 0.00 | 0.00 |
| eccentricity | 0.98 | 0.01 | 0.00 | 1.00 |
| ... | ... | ... | ... | ... |

All features show mean $\approx 0$ and std $\approx 1$ after
standardization, confirming that normalization is correctly applied.

The `border_dist` feature has raw mean = 0 and raw std = 0 (constant
feature), which maps to 0 after standardization (clamped to $10^{-6}$).

### Effect of standardization on probing results

A controlled comparison was run on the regionprops 7D feature type
(5-fold CV, 20 max pairs, 100 epochs, seed 42):

| Probe | Standardized | Unstandardized | Delta |
|-------|-------------|----------------|-------|
| Linear | 0.5207 ± 0.0534 | 0.5664 ± 0.0515 | -0.046 |
| MLP | 0.7179 ± 0.0761 | 0.6777 ± 0.0969 | +0.040 |

Standardization **helps the MLP probe** (+0.040 bal_acc) but **hurts the
linear probe** (-0.046 bal_acc).  This is consistent with the
interpretation that:

1. The linear probe benefits from the raw feature scales (particularly
   inertia, which has values ~200), because the high-magnitude features
   dominate the dot product and are also the most discriminative.
2. The MLP probe benefits from standardization because equalized scales
   prevent the ReLU activations from being saturated by high-magnitude
   features, allowing the optimizer to learn meaningful weights across all
   features.

### Files created/modified

- `benchmark_ssl/probe/verify_normalization.py` — new verification script
  (per-feature mean/std bar charts before and after standardization).
- `results/probes/rp_standardized.json` — probe results with standardization.
- `results/probes/rp_unstandardized.json` — probe results without
  standardization.

## Figure regeneration guidance

- Figures 01–13: restore `curated/generate_report.py` from git (done → /tmp/opencode/curated/generate_report.py), fix panels (legend loc, add configs where data exists, remove "real dataset" shading or relabel), regenerate SVGs → convert to PDF → update report/resources/figures.
- Newer 9 figures: `results/generate_plots.py` (writes results/figures/*.pdf) — but note many are HARDCODED; edge_probe data file `results/probe_results_cv.json` is MISSING (should be regenerated from `benchmark_ssl/probe/unified_edge_probe.py`).
- 05_convergence regenerator script (rolling mean) is LOST — a worker must recreate it from `results_final/convergence.csv`.
- NSA/cached-dist need new benchmark data or a PENDING marker.
