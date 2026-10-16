# CRITICAL.md — Adversarial review of the report

**Artifact reviewed:** working tree of `report/` (`main.tex`, `abstract.tex`, `introduction.tex`, `background.tex`, `methodology.tex`, `implementation.tex`, `evaluation.tex`, `conclusion.tex`, `appendix.tex`, `references.bib`).
**Date:** 2026-10-16
**Role:** adversary (defect-finding only; no praise, no rewrites).
**Status:** open — nothing below is resolved.

Severity: CRITICAL = invalidates a result or central claim; MAJOR = would draw reviewer objections; MINOR = polish/clarity.

Verification tag: `[V]` = cross-checked against an on-disk artifact named in EVIDENCE; `[U]` = not resolvable from the report alone (needs cluster/raw data).

---

## Part A — Findings

### A.1 Internal consistency

---
**IC1** SEVERITY: CRITICAL `[V]`
LOCATION: Conclusion, "Attention-Regime Picture", sentence 3 (vs. Results `sec:eval_speed`)
QUOTE: "where a cutoff must be retained, CachedDistAttention is the fastest configuration up to $N{=}4096$, beyond which SparseGather takes over."
ISSUE: Contradicted by the results section (CachedDistAttention is the *slowest* practical configuration; SparseMask undercuts it at every measured N; FlexAttention is faster at large N) and by the source CSV.
EVIDENCE: `benchmark_attn/results/full_bench_v2_h100_cache_on.csv` (mask_knn 0.187 < dense_masked 0.245 at N=256; flex_attn 0.229 < dense_masked 1.307 at N=4096).
CONFIDENCE: high
SUGGESTED FIX: Delete the "fastest up to 4096" clause; state CachedDistAttention is only the dense cutoff-retaining reference.

---
**IC2** SEVERITY: CRITICAL `[V]`
LOCATION: Conclusion, "Architecture Recommendation"
QUOTE: "SparseMask with $K\in\{4,16\}$ reaches $1.41$--$1.46\times$ at $N{=}4096$ and $1.70$--$1.75\times$ at $N{=}8192$"
ISSUE: Does not match the corrected benchmark; the quoted 1.70–1.75× traces to the superseded SPEC.
EVIDENCE: `full_bench_v2_h100_cache_on.csv`: mask_knn vs dense_masked = 1.307/0.373 = 3.50× at N=4096 and 5.109/1.258 = 4.06× at N=8192; the superseded `report/SPEC_update_after_benchmark_fixes.md` gives the old `$1.75\times$`.
CONFIDENCE: high
SUGGESTED FIX: Recompute and replace the ratios from the current CSV.

---
**IC3** SEVERITY: CRITICAL `[V]`
LOCATION: Introduction, Contribution iii (vs. Conclusion)
QUOTE: "at $3$--$8\times$ lower latency for $N \leq 512$"
ISSUE: Contradicts the conclusion ("SparseMask is $1.2$--$1.5\times$ faster at $N \leq 512$") and the corrected benchmark (~1.5× vs SparseGather, ~1.31× vs dense masked). "3–8×" traces only to the retired CSV.
EVIDENCE: `full_bench_v2_h100_cache_on.csv`; old `benchmark_mask_vs_gather.csv` (3.39/7.85/7.99×).
CONFIDENCE: high
SUGGESTED FIX: Replace with the measured 1.2–1.5× and cite the corrected source.

---
**IC4** SEVERITY: CRITICAL `[V]`
LOCATION: Abstract, sentence 6 vs. Conclusion and Results `sec:eval_amdahl`
QUOTE: "yields only $2.2\%$ training speedup: attention occupies just $\sim 5\%$ of step time at $N \approx 166$ (mean full-frame), where data loading and feature extraction dominate."
ISSUE: Three contradictions: body reports attention share s≈0.06 (6%) and predicted 1.026 (2.6%); conclusion says measured speedup "$\sim 3\%$"; and the body measures data wait 0.5% with the normalization chain at 34% dominant.
EVIDENCE: `report/figs/epoch_decomposition.meta.json` (Attention module 5.9, Data wait 0.5); `evaluation.tex` ("${\sim}34\,\%$").
CONFIDENCE: high
SUGGESTED FIX: Use 6% / ~3% and name the normalization chain as dominant.

---
**IC5** SEVERITY: CRITICAL `[V]`
LOCATION: Abstract, sentence 2 vs. Results `sec:eval_speed` vs. Conclusion — SparseGather crossover
QUOTE: "the gather family crosses the cutoff-retaining dense baseline between $N{=}1024$ and $N{=}2048$"
ISSUE: Conclusion says "between $N{=}4096$ and $N{=}8192$"; appendix says launch-bound up to N≈2048. The data support the abstract.
EVIDENCE: `full_bench_v2_h100_cache_on.csv`: gather 0.284 > dense_masked 0.247 at 1024; gather 0.281 < dense_masked 0.338 at 2048.
CONFIDENCE: high
SUGGESTED FIX: Reconcile all three crossover statements.

---
**IC6** SEVERITY: CRITICAL `[V]`
LOCATION: Abstract sentence 3 / Introduction iii vs. Results `sec:equiv_val`
QUOTE: "We prove forward and backward equivalence between SparseGather and SparseMask across $18$ configurations"
ISSUE: "Prove" overclaims a finite numerical comparison, and the underlying metric is impossible (see MS2).
EVIDENCE: `methodology.tex`: "cosine similarity ranged from $0.9995$ to $1.0010$".
CONFIDENCE: high
SUGGESTED FIX: Downgrade to measured agreement and correct the cosine value.

---
**IC7** SEVERITY: MAJOR `[V]`
LOCATION: Abstract sentence 5 vs. Introduction ii vs. Results `sec:eval_speed`
QUOTE: "removing the redundant per-layer distance work alone yields a measured $1.74\times$ forward-time speedup at $N{=}256$ ($1.28\times$ at $N{=}2048$)"
ISSUE: Body and figure report 1.76× / 1.26×; source ratios are 1.755 / 1.257.
EVIDENCE: `report/figs/16_dist_cache_effect.meta.json`.
CONFIDENCE: high
SUGGESTED FIX: Use 1.76 and 1.26.

---
**IC8** SEVERITY: MAJOR `[V]`
LOCATION: Introduction, Contribution ii
QUOTE: "yielding $\sim 1.7$--$1.9\times$ end-to-end attention speedup for $N \leq 256$"
ISSUE: Measured distance-cache effect is 1.26–1.76×; "1.7–1.9×" appears nowhere in tables/figures.
EVIDENCE: `16_dist_cache_effect.meta.json`; `tab:e2e_accounting`.
CONFIDENCE: medium
SUGGESTED FIX: Replace with the measured range.

---
**IC9** SEVERITY: MAJOR `[V]`
LOCATION: Results `sec:eval_speed`, backward paragraph
QUOTE: "The heaviest sparse backward is FlexAttention's at $2.36$\,ms"
ISSUE: False per the report's own backward data: Gather-KNN backward = 2.55 ms > FlexAttention 2.38 ms.
EVIDENCE: `results/figures/backward_pass.meta.json`.
CONFIDENCE: high
SUGGESTED FIX: State Gather-KNN as heaviest or justify its exclusion.

---
**IC10** SEVERITY: MAJOR `[U]`
LOCATION: Results `sec:eval_amdahl`
QUOTE: "The measured training speedup of the DenseFlash configuration, $3.6 \pm 0.0$ versus $3.5 \pm 0.2$\,min per epoch across the three CV seeds --- about $3\,\%$ --- matches this prediction."
ISSUE: Naming DenseFlash first with the larger time (3.6 > 3.5) denotes a slowdown; `tab:e2e_accounting` reports observed 1.028. Which arm is which is unrecoverable.
EVIDENCE: internal arithmetic 3.6/3.5 = 1.029; `tab:e2e_accounting` "observed … 1.028".
CONFIDENCE: high
SUGGESTED FIX: State explicitly which arm is 3.6 and which is 3.5.

---
**IC11** SEVERITY: MAJOR `[V]`
LOCATION: Methodology `sec:sparse_attn`, Table `tab:complexity`
QUOTE: "We compare five attention architectures in a controlled benchmark (\cref{tab:complexity}):"
ISSUE: The list has five entries (incl. CachedDistAttention) but the table has only four rows; CachedDistAttention is missing.
EVIDENCE: `tab:complexity` rows = RelativePositionalAttention, DenseFlash, SparseGather, SparseMask.
CONFIDENCE: high
SUGGESTED FIX: Add the CachedDistAttention row or stop citing the table for all five.

---
**IC12** SEVERITY: MAJOR `[V]`
LOCATION: Results `sec:knn_sweep`, `tab:knn_sweep_multi` caption
QUOTE: "The zero seed spread of the in-sample and in-training columns is a real property"
ISSUE: Only some rows have zero spread; K=2,4,32,64 have nonzero in-sample TRA std.
EVIDENCE: `results/knn_sweep_multiseed/summary.csv`.
CONFIDENCE: high
SUGGESTED FIX: Scope the statement to the specific rows.

---
**IC13** SEVERITY: MAJOR `[V]`
LOCATION: Results `sec:knn_sweep`
QUOTE: "TRA standard deviations are $10^{-5}$--$10^{-4}$ (printed as $\pm 0.0000$ at four decimals)"
ISSUE: Table shows TRA std up to 0.0007 (K=2), outside the stated range.
EVIDENCE: `tab:knn_sweep_multi`; `summary.csv`.
CONFIDENCE: high
SUGGESTED FIX: Correct the range or restrict the statement.

---
**IC14** SEVERITY: MAJOR `[V]`
LOCATION: Conclusion, "Limitations"
QUOTE: "the \texttt{trpL} column ($6$ experiments) is the only held-out measurement and covers a single condition."
ISSUE: Contradicted by `sec:deepcell`, which evaluates a "fully unseen dataset" (DeepCell).
EVIDENCE: `evaluation.tex` `sec:deepcell`.
CONFIDENCE: high
SUGGESTED FIX: Scope to "only held-out vanvliet condition" and acknowledge DeepCell.

---
**IC15** SEVERITY: MAJOR `[V]`
LOCATION: Results `sec:eval_speed`, first paragraph
QUOTE: "CachedDistAttention is uniformly the slowest of the practical configurations"
ISSUE: At N≤1024 SparseGather is slower (0.282–0.284 vs 0.245–0.247 ms); "uniformly" is false unless SparseGather is excluded, which is not stated.
EVIDENCE: `full_bench_v2_h100_cache_on.csv`.
CONFIDENCE: medium
SUGGESTED FIX: Scope to the non-launch-bound configurations.

---
**IC16** SEVERITY: MAJOR `[V]`
LOCATION: Conclusion, "Attention-Regime Picture"
QUOTE: "SparseGather overtakes the masked variants between $N{=}4096$ and $N{=}8192$."
ISSUE: Measured K=16 crossover is between 1024 and 2048.
EVIDENCE: `full_bench_v2_h100_cache_on.csv`.
CONFIDENCE: high
SUGGESTED FIX: Correct the interval.

---
**IC17** SEVERITY: MINOR `[V]`
LOCATION: Results `sec:eval_amdahl`
QUOTE: "The dataloader contributes $0.5\,\%$ of the epoch wall clock and validation $1.1\,\%$; the remaining $97.7\,\%$ is the batch phase"
ISSUE: 0.5 + 1.1 + 97.7 = 99.3, not 100; source decomposition gives batch phase ≈98.3%.
EVIDENCE: `epoch_decomposition.meta.json` (41.6+33.8+5.9+17.0 = 98.3).
CONFIDENCE: medium
SUGGESTED FIX: Correct to ~98.3% or state the residual.

---
**IC18** SEVERITY: MINOR `[V]`
LOCATION: Results `sec:edge_probing`
QUOTE: "where only $\sim 1$--$2\%$ of cell pairs are positive at vanvliet scale"
ISSUE: The same subsection later states the in-sample rate is 3%.
EVIDENCE: `tab:edge_condition_split` caption.
CONFIDENCE: medium
SUGGESTED FIX: Use one consistent rate.

---
**IC19** SEVERITY: MINOR
LOCATION: Abstract, sentences 5–6
QUOTE: "leading to CachedDistAttention, which computes the pairwise distances once and shares across layers, the small-cell regime (N≤256) that dominates the vanvliet dataset, with identical semantics and no approximation"
ISSUE: Grammatically broken; no verb links CachedDistAttention to the regime; meaning ambiguous.
EVIDENCE: verbatim text.
CONFIDENCE: high
SUGGESTED FIX: Rewrite the clause to state what it yields and where.

---
**IC20** SEVERITY: MINOR `[V]`
LOCATION: Results `sec:eval_speed`, first paragraph
QUOTE: "every practical configuration sits between $0.15$ and $0.32$\,ms per forward pass"
ISSUE: DenseFlash is 0.140 ms at N=256, below the stated floor.
EVIDENCE: `full_bench_v2_h100_cache_on.csv`.
CONFIDENCE: medium
SUGGESTED FIX: Lower the floor or exclude DenseFlash.

---

### A.2 Claims & evidence

---
**CE1** SEVERITY: CRITICAL `[V]`
LOCATION: Abstract sentence 2 / Background `sec:flashattention` / Results `sec:eval_speed`
QUOTE: "the unmasked configuration is the only one that dispatches to the plain FlashAttention kernel family" (Results) vs. Background: "any explicit mask forces fallback to the slower EfficientAttention kernel"
ISSUE: Kernel-verified data record `gather_sdpa` backend = `flash` and `mask_knn`/`dense_masked` = `cudnn_flash`, not `EfficientAttention`. The central mechanistic claim (mask disables FlashAttention → non-fused fallback) is contradicted by the recorded dispatch; SparseGather is elsewhere said to "enable FlashAttention".
EVIDENCE: `full_bench_v2_h100_cache_on.csv` backend column.
CONFIDENCE: high
SUGGESTED FIX: Report the actual dispatches and revise the motivation to match the measured stack.

---
**CE2** SEVERITY: MAJOR `[V]`
LOCATION: Results `sec:cnn_injection`, `tab:feature_injection`
QUOTE: "association-competitive with the strongest published row … on held-out DeepCell they stay in the same range ($26.9$ versus $19.9$)"
ISSUE: "Strongest published row" is false per the report's own table: on DeepCell, Original Trackastra (greedy) = 7.4 and General-2D = 23.04 beat the compared SAM2.1 (19.93) and our 26.9. Comparator is cherry-picked; "same range" overclaims (26.9 is ~35% worse).
EVIDENCE: `tab:feature_injection`.
CONFIDENCE: high
SUGGESTED FIX: Compare against the strongest row or scope to frozen-feature rows and soften.

---
**CE3** SEVERITY: MAJOR `[V]`
LOCATION: Abstract, sentence 4
QUOTE: "on Bacteria they match SAM2.1 (AOGM $8.8$ versus $7.0$, with identical detection and matched divisions)"
ISSUE: "Identical detection" rests on equal means (0.56) with different spreads (ours ±0.79, SAM2.1 ±0.96).
EVIDENCE: `tab:app_feature_injection`.
CONFIDENCE: medium
SUGGESTED FIX: Say "equal mean detection error".

---
**CE4** SEVERITY: MAJOR `[U]`
LOCATION: Results `sec:pretext`
QUOTE: "Because a position-only model would fit it, we do not pursue the pretext"
ISSUE: Not demonstrated; only a coordinate solver (86%) is shown. The residual 14% that could supply feature-learning signal is never quantified and no position-only model is trained.
EVIDENCE: `tab:app_pretext`; no position-only-model experiment.
CONFIDENCE: medium
SUGGESTED FIX: Attribute as hypothesis or supply the model result.

---
**CE5** SEVERITY: MAJOR `[V]`
LOCATION: Abstract, sentence 2
QUOTE: "incuring O(N$^2$) cost (8\,GB at $N = 16384$)"
ISSUE: No N=16384 memory measurement exists (measured to N=8192); "8 GB" and its composition are unverifiable from the report.
EVIDENCE: `report/figs/04_memory_vs_n.meta.json` (max N=8192).
CONFIDENCE: medium
SUGGESTED FIX: Cite the extrapolation or drop the figure.

---
**CE6** SEVERITY: MINOR `[V]`
LOCATION: Background `sec:trackastra` / Results `sec:edge_probing`
QUOTE: "found foundation-model features (SAM2.1) to be the strongest frozen extractor"
ISSUE: True only on Bacteria; on DeepCell CoTracker3 (18.62), WRFEAT (19.11), SAM (20.36) beat SAM2.1 (19.93).
EVIDENCE: `tab:app_feature_injection` DeepCell rows.
CONFIDENCE: medium
SUGGESTED FIX: Scope to Bacteria.

---
**CE7** SEVERITY: MINOR
LOCATION: Intro/Abstract
QUOTE: "large volumes of unlabeled microscopy data with only segmentation masks are readily available"
ISSUE: Unsupported generalization; no citation or quantification.
EVIDENCE: none in report.
CONFIDENCE: low
SUGGESTED FIX: Cite or soften.

---

### A.3 Method & statistics

---
**MS1** SEVERITY: CRITICAL `[V]`
LOCATION: Results `sec:eval_cv`; Appendix `tab:cv_results`; Abstract; Introduction iv
QUOTE: "perform indistinguishably across all 6 folds … Removing the spatial cutoff therefore leaves tracking accuracy unchanged in every fold."
ISSUE: The central equivalence claim has no statistical test, p-value, CI, or equivalence margin. The project's own SPEC 0004 required a paired t-test (AOGM t=+0.96, p=0.381; TRA t=−0.78, p=0.470; 95% CI [−6.65,+14.59]) and a "Paired t-test" row that are absent. With per-fold differences spanning −10.0 to +20.9 AOGM at n=6 single-seed folds, "unchanged" cannot be inferred from magnitude.
EVIDENCE: `docs/agent-state/specs/0004-cv-statistical-significance-argumentation/SPEC.md`; current `evaluation.tex`/`appendix.tex`.
CONFIDENCE: high
SUGGESTED FIX: Add the precomputed test, CI, n, seed, α and its scope.

---
**MS2** SEVERITY: MAJOR `[V]`
LOCATION: Methodology `sec:equiv_val`
QUOTE: "The cosine similarity ranged from $0.9995$ to $1.0010$"
ISSUE: Cosine similarity is bounded above by 1; 1.0010 is mathematically impossible. Undermines the equivalence validation behind transfer of SparseGather accuracy to SparseMask.
EVIDENCE: mathematical definition.
CONFIDENCE: high
SUGGESTED FIX: Correct the metric/implementation and re-report.

---
**MS3** SEVERITY: MAJOR `[V]`
LOCATION: Results `sec:eval_speed`, backward paragraph
QUOTE: "so its backward scales with $N \cdot K$ rather than $N^2$"
ISSUE: Scaling claim is not demonstrated across N in the text; the backward meta reports one condition per method.
EVIDENCE: `backward_pass.meta.json`.
CONFIDENCE: medium
SUGGESTED FIX: Show scaling across N or soften to "consistent with".

---
**MS4** SEVERITY: MAJOR `[U]`
LOCATION: Results `sec:edge_probing`
QUOTE: "all significant under Holm-corrected paired per-frame-pair tests"
ISSUE: No test statistic, p-value, test fold count, or effect size is reported; unverifiable from the report.
EVIDENCE: absent from report.
CONFIDENCE: medium
SUGGESTED FIX: Report p-values/effect sizes or tabulate the test.

---
**MS5** SEVERITY: MAJOR `[V]`
LOCATION: Results `sec:edge_probing`
QUOTE: "improve on plain 7D regionprops by $0.13$--$0.16$ balanced accuracy (DINOv2 $+0.163$, CNN DynaCLR $+0.150$, posenc+7D $+0.132$, HOCT+posenc $+0.132$)"
ISSUE: Not reconcilable with `tab:app_edge` means (0.118, 0.105, 0.102, 0.111). Each quoted gain is ~0.03–0.045 higher; the per-frame-pair averaging is never shown.
EVIDENCE: `tab:app_edge`.
CONFIDENCE: medium
SUGGESTED FIX: Give the per-frame-pair means used, or reconcile.

---
**MS6** SEVERITY: MAJOR `[V]`
LOCATION: Results `sec:edge_probing`
QUOTE: "linear probes fail universally (balanced accuracy $0.50$--$0.57$)"
ISSUE: Contradicted by `tab:app_edge_condition_split`, whose linear in-sample results reach 0.5939–0.6958.
EVIDENCE: `tab:app_edge_condition_split`.
CONFIDENCE: high
SUGGESTED FIX: Scope the claim to the 10-fold rpsM protocol.

---
**MS7** SEVERITY: MAJOR `[U]`
LOCATION: Results `sec:deepcell` vs. `sec:knn_sweep`
QUOTE: "the previous-protocol checkpoints … transfer to a fully unseen dataset within seed variance of the dense baseline"
ISSUE: Conflicts with `sec:app_deepcell`, which describes DeepCell as using "the three-seed K-sweep checkpoints" from the corrected protocol. Provenance stated two ways.
EVIDENCE: `sec:app_deepcell`; `sec:knn_sweep`.
CONFIDENCE: medium
SUGGESTED FIX: State one provenance and reconcile.

---
**MS8** SEVERITY: MINOR `[V]`
LOCATION: Implementation `sec:compute_env` vs. Appendix `sec:app_feature_injection`
QUOTE: "tracking metrics were computed with the traccuracy pipeline (v0.4.4.dev15)" vs. "Metrics are computed with traccuracy (v0.3.0)"
ISSUE: Two traccuracy versions without indicating which experiments use which.
EVIDENCE: both verbatim.
CONFIDENCE: high
SUGGESTED FIX: State the version per experiment group.

---
**MS9** SEVERITY: MINOR `[V]`
LOCATION: Appendix `tab:app_dataset_stats`
QUOTE: "windows & $1{,}171$ & -- … pooled windows & $1{,}187$ & --"
ISSUE: Two different window counts in the same split block, unexplained.
EVIDENCE: verbatim table.
CONFIDENCE: medium
SUGGESTED FIX: Explain the discrepancy.

---

### A.4 Citations

---
**CT1** SEVERITY: MAJOR `[V]`
LOCATION: Results `tab:feature_injection` (SAM2.1-Hiera-B+, CoTracker3, DINOv2 rows)
QUOTE: "SAM2.1-Hiera-B+~\cite{achard2025thesis}"
ISSUE: Model results attributed only to the secondary thesis; primary model citations are absent from `references.bib`.
EVIDENCE: `references.bib` has no SAM2.1/CoTracker3/DINOv2 entries.
CONFIDENCE: medium
SUGGESTED FIX: Add primary-model citations.

---
**CT2** SEVERITY: MINOR `[V]`
LOCATION: References (`schwartz2023`, `dao2023flashattention2`)
QUOTE: "@article{schwartz2023, … year={2024}", "@inproceedings{dao2023flashattention2, … year={2024}"
ISSUE: Keys encode years (2023) that disagree with entry years (2024).
EVIDENCE: `references.bib`.
CONFIDENCE: high
SUGGESTED FIX: Rename keys or align year fields.

---
**CT3** SEVERITY: MINOR `[V]`
LOCATION: Background `sec:flashattention` / Implementation `sec:compute_env`
QUOTE: "on the torch 2.12 stack (newer stacks dispatch fused kernels for masked SDPA…)"
ISSUE: Environments are PyTorch 2.6.0 (A500) and 2.14.0 (H100); no torch 2.12 is described.
EVIDENCE: `sec:compute_env`.
CONFIDENCE: medium
SUGGESTED FIX: State the torch version to which the fallback claim applies.

---

### A.5 Logic & argumentation

---
**LG1** SEVERITY: MAJOR `[V]`
LOCATION: Abstract vs. Conclusion
QUOTE: "We find that the true bottleneck is not the N$^2$ attention but the per-layer pairwise distance and mask construction" vs. "the largest single component of the step is the normalization chain ($\sim 34\%$ of the step wall in GPU kernels)"
ISSUE: Two different "true bottlenecks" asserted for the same pipeline; the abstract implicitly scopes to the attention module but never says so.
EVIDENCE: `evaluation.tex` `sec:eval_amdahl`; `conclusion.tex`.
CONFIDENCE: medium
SUGGESTED FIX: Scope the abstract claim and align with the 34% finding.

---
**LG2** SEVERITY: MAJOR `[V]`
LOCATION: Results `sec:eval_cv`
QUOTE: "the spatial cutoff is \emph{purely computational}: it exists to reduce the effective attention density at high $N$, not to regularize the model"
ISSUE: A null result at one seed and one scale cannot establish "purely" or exclude regularization elsewhere; stronger than the 6-fold evidence allows.
EVIDENCE: single-seed (42), vanvliet-only; acknowledged in Limitations.
CONFIDENCE: high
SUGGESTED FIX: Qualify to "no evidence of a regularization effect at the analysed scale".

---
**LG3** SEVERITY: MINOR
LOCATION: Intro/Abstract framing
QUOTE: "annotated tracking data is scarce and expensive to produce, while large volumes of unlabeled microscopy data … are readily available"
ISSUE: Motivation rests on an unquantified premise.
EVIDENCE: none.
CONFIDENCE: low
SUGGESTED FIX: Quantify or cite.

---

### A.6 Precision & ambiguity

---
**PR1** SEVERITY: MAJOR `[V]`
LOCATION: Methodology `sec:sparse_attn` / Results `sec:eval_speed` / `sec:eval_cv`
QUOTE: "SparseMask" / "mask_knn" / "DenseMasked" / "CachedDistAttention" / "RelativePositionalAttention"
ISSUE: Used interchangeably without a mapping; a reader cannot tell whether they denote the same or different mechanisms.
EVIDENCE: `methodology.tex` items 1 and 5; `fig:speed_vs_n` caption; `sec:eval_cv`.
CONFIDENCE: high
SUGGESTED FIX: Add one architecture/key mapping table; one name per concept.

---
**PR2** SEVERITY: MAJOR `[V]`
LOCATION: Abstract, sentence 2
QUOTE: "the KNN-restricted mask variant undercuts the dense masked baseline at every measured sequence length, including vanvliet scale"
ISSUE: Ambiguous which "dense masked baseline" is meant and what "vanvliet scale" denotes; readable as either a crossover or a pointwise claim.
EVIDENCE: `methodology.tex`; `fig:speed_vs_n`.
CONFIDENCE: medium
SUGGESTED FIX: Name the exact baseline and N range.

---
**PR3** SEVERITY: MINOR `[V]`
LOCATION: Results `sec:cnn_injection`
QUOTE: "the head also leans on coordinates and regionprops"
ISSUE: "leans on" is unquantified; the shuffle result (AOGM 9.75 vs 8.81) is presented without interpretation of magnitude.
EVIDENCE: AOGM 9.75 vs 8.81.
CONFIDENCE: low
SUGGESTED FIX: State the delta and interpretation direction.

---
**PR4** SEVERITY: MINOR `[V]`
LOCATION: Appendix `tab:app_dataset_stats`
QUOTE: "(window $= 4$, no spatial crop applied during training or evaluation)"
ISSUE: Conflicts with the injection protocol's "320×320 crops" for the Bacteria arm; "no spatial crop" is unscoped.
EVIDENCE: `sec:injection_protocol`.
CONFIDENCE: medium
SUGGESTED FIX: Scope to the K-sweep/attention experiments.

---

### A.7 Completeness

---
**CP1** SEVERITY: MAJOR `[V]`
LOCATION: Results `sec:eval_speed`
QUOTE: "the ten configurations \texttt{dense\_flash}, \texttt{dense\_masked}, … \texttt{minimax}, and \texttt{nsa}"
ISSUE: `minimax` is listed as benchmarked but never reported; orphaned. Conclusion dismisses `nsa` but never mentions `minimax`.
EVIDENCE: `full_bench_v2_h100_cache_on.csv` contains minimax rows.
CONFIDENCE: high
SUGGESTED FIX: Report or explicitly drop minimax with rationale.

---
**CP2** SEVERITY: MAJOR `[V]`
LOCATION: Results `sec:eval_speed`, backward paragraph
QUOTE: "measures forward, backward, and total step time for six configurations"
ISSUE: Only five are named; Gather-KNN — the sixth and heaviest backward — is omitted, producing the false heaviest-backward claim.
EVIDENCE: `backward_pass.meta.json` (6 methods incl. Gather-KNN).
CONFIDENCE: high
SUGGESTED FIX: Include Gather-KNN in the backward discussion.

---
**CP3** SEVERITY: MINOR `[V]`
LOCATION: Results `sec:edge_probing`
QUOTE: "CNN end-to-end ($0.500 \pm 0.000$)"
ISSUE: Conflicts with `tab:app_edge_loco` (0.5792 ± 0.1013) and the caption stating two of three seeds collapse.
EVIDENCE: `tab:app_edge`, `tab:app_edge_loco`, `tab:app_edge_condition_split`.
CONFIDENCE: low
SUGGESTED FIX: Explain which protocol produces each value or unify.

---
**CP4** SEVERITY: MINOR `[U]`
LOCATION: Appendix `tab:cv_results`
QUOTE: "Difference … $-0.0003$ … $+4.0$"
ISSUE: No reproducibility pointer (unlike probe tables), and SPEC 0038 flags the CV eval pass as an unverified duplicate-artifact risk; the central table's provenance is incomplete.
EVIDENCE: `docs/agent-state/specs/0038-cv-soundness-verifier/SPEC.md`.
CONFIDENCE: medium
SUGGESTED FIX: Add job IDs/artifact paths.

---
**CP5** SEVERITY: MINOR `[V]`
LOCATION: Appendix `sec:app_speed_detail` / Appendix overall
QUOTE: "The configurations omitted as curves are stated numerically: the two alternate SparseGather backends … $9$--$43\%$ of SparseGather"
ISSUE: Alternate backends, `sparse_gather_relpos`, and the sparse-softmax variant are only in prose; no raw values are tabulated.
EVIDENCE: `sec:eval_speed` vs. tables.
CONFIDENCE: low
SUGGESTED FIX: Tabulate or state the omission policy.

---

### A.8 Verification findings (added after the first 51-finding pass)

---
**AM-X1** SEVERITY: MAJOR `[V]`
LOCATION: Results `sec:eval_amdahl` (epoch share / Amdahl accounting) vs. `sec:eval_speed`
QUOTE: "Attention therefore holds $s \approx 0.06$ of the epoch… with the isolated attention speedup of $k \approx 1.7$, the measured ratio of CachedDistAttention to DenseFlash forward time…"
ISSUE: Config mismatch. The epoch profile that measured $s \approx 0.06$ ran `--knn_neighbors 16` (`benchmark_training/scripts/slurm/profile_epoch.slurm:135`), which selects `KNNMaskSparseAttention`. That module's `dist_2d` parameter is "Unused; kept for interface compatibility" (`trackastra/model/model_parts.py:632`), so the distance cache has no on/off arm in the profiled config and the measured attention share is not a CachedDistAttention share. The paired $k \approx 1.7$ is the CachedDistAttention$\to$DenseFlash forward ratio, i.e. the dense baseline `--knn_neighbors -1` (a different configuration). The Amdahl product therefore mixes a K=16 sparse-attention share with a dense-baseline speedup; the claimed end-to-end attribution does not follow.
EVIDENCE: fork `cached-dist-attn` @ `19884ae` — `trackastra/model/model_parts.py:632`; `trackastra/model/model.py:595` (commit `19884ae`) / `:613` (capella worktree) unconditional `dist_2d = torch.cdist(...)`; `benchmark_training/scripts/slurm/profile_epoch.slurm:135` (`--knn_neighbors 16`); `report/evaluation.tex` `sec:eval_amdahl`; `docs/agent-state/specs/0043-report-critical-merge/artifacts/V-EPOCH-CDST.md` (verifier finding D1).
CONFIDENCE: high
SUGGESTED FIX: Either re-profile the epoch decomposition at the dense baseline (`--knn_neighbors -1`, `CachedDistAttention`) so the measured share pairs with the $k \approx 1.7$ CachedDistAttention$\to$DenseFlash ratio, or re-scope the Amdahl text so it does not pair the K=16 share with that ratio. Do not present a K=16-share/cache-speedup pairing.

---

## Part B — Triage

### B.1 Solvable in a single prompt (text correction against existing correct data)

These are reporting defects: the correct value already exists in the report's own tables, CSVs, or meta sidecars, or the fix is a scope/definition change. One focused editing pass (delegated to a coder) resolves each, provided the source of record is fixed per number.

- Number corrections to existing data: IC1, IC2, IC3, IC5, IC7, IC8, IC9, IC16, IC17, IC20, IC13.
- Scope/qualifier corrections: IC12, IC14, IC15, IC18, CE3, CE6, LG1, LG2, PR2.
- Structural/text fixes: IC11 (add missing table row), IC19 (rewrite broken sentence), MS6, MS8, MS9, CT2, CT3, PR1 (add mapping table), PR4, CP1 (report/drop minimax), CP2 (add Gather-KNN), CP5, CT1 (add citations), CE5 (cite/drop extrapolation), CE7, LG3, PR3.
- Statistics that already exist upstream and only need inserting/bounding: MS1-part-1 (insert the SPEC-0004 paired t-test, CI, n, seed, α into `sec:eval_cv` and `tab:cv_results`), MS3 (plot/summarise backward scaling across the Ns already in `sparse_backward_results_v2.csv`), MS5 (recompute the per-frame-pair gains from the existing probe JSONs), MS7 (choose and state one DeepCell checkpoint provenance).
- Caveat: MS4 requires the stored probe outputs to carry the p-values; if they do not, it moves to B.2.
- Caveat: IC10 needs the CV per-epoch times; if unavailable locally it moves to B.2 (raw data `[U]`).

### B.2 Requires rework / recomputation / remeasurement (not a one-line edit)

- **IC6 + MS2** — the equivalence validation. The reported cosine value is impossible, so the metric/implementation must be inspected and the validation re-run (or re-derived) before the "equivalence" claim can stand. Remeasurement on the benchmark harness.
- **CE1** — the FlashAttention-fallback premise. Recorded backends contradict the narrative. Resolving this means (a) confirming what `cudnn_flash`/`flash` labels actually denote (dispatch verification), and (b) rewriting the motivation across abstract, introduction, background, methodology, and evaluation. Substantive reframing, possibly a re-benchmark with corrected expectations.
- **CE2** — the DeepCell competitiveness claim. An honest fix likely requires either re-benchmarking the encoder against stronger DeepCell baselines (Trackastra greedy / General-2D) under a matched split, or re-scoping the contribution. Partial text fix possible, but the headline number is adversarial to the claim.
- **CE4** — the "position-only model would fit it" inference. Needs a position-only-model experiment (or an explicit hypothesis status).
- **MS1-part-2** — if the strong "purely computational / indistinguishable" claim is retained, it needs multi-seed CV re-runs; the existing n=6 single-seed design supports only a bounded null.
- **CP4** — CV provenance verification requires the cluster run artifacts (`$TRK/runs/2026-08-18_*cv*`), not present in the workspace; SPEC 0038 is still DRAFT.
- **Needs-raw-data items `[U]`**: IC10 (CV per-epoch times), the `tab:knn_sweep_multi` "in-training" (trpL-trained) columns, and the CV per-fold table itself. None are locally verifiable; they need cluster access.
- **MS4** — if p-values are not stored, re-run the significance pipeline.

### B.3 Fundamental flaws in the approach

Findings that cannot be repaired by editing — they question the premise, the evidence base, or the contribution itself:

1. **CE1 — the efficiency motivation is built on a mechanism the measurements contradict.** If masked SDPA dispatches to a fused `cudnn_flash` kernel rather than the non-fused EfficientAttention, then the paper's first-half premise ("the mask silently disables FlashAttention") is false on the measured stack, and the *compute* half of the argument collapses to the memory argument (which survives: masked variants are still O(N²) in memory). This is a conceptual rebuild of a claimed contribution, not a wording fix.
2. **IC6/MS2 — the equivalence "proof" has no valid metric.** A cosine similarity above 1 means the validation as reported cannot be correct. Contribution iii (SparseMask inherits SparseGather's accuracy without retraining) currently rests on an invalid instrument and needs re-derivation from scratch.
3. **CE2 — the learned-feature contribution is overclaimed against a cherry-picked comparator.** The report's own table contains a DeepCell row (Trackastra greedy, 7.4 AOGM) far stronger than the SAM2.1 row it compares against (19.93) and far stronger than the presented method (26.9). Either the contribution must be re-scoped to "competitive among frozen-feature extractors" (defensible) or the encoder must be improved. This is a claim-level, not measurement-level, flaw.

Non-fundamental but evidence-gated (do not over-escalate): **LG2/MS1** — the 6-fold single-seed design is methodologically reasonable; the flaw is the strength of the language relative to the design, so it belongs to "strengthen evidence", not "flawed approach".

### B.4 Verification policy and suggested order

1. Fix the source of record per number first (stop quoting stale campaigns): IC1, IC2, IC3, IC5, IC7, IC8, IC16, IC9, IC17, IC20.
2. Then run the B.1 scope/precision pass (IC11–IC15, IC18, IC19, CE3, CE5–CE7, LG1, LG3, MS6–MS9, CT1–CT3, PR1–PR4, CP1–CP5).
3. Investigate the two instrument problems before writing any supporting text: **CE1** (dispatch verification) and **IC6/MS2** (equivalence metric). These gate the strength of the abstract and of Contribution iii.
4. Decide the **CE2** framing (re-scope vs re-benchmark) before touching `tab:feature_injection`.
5. Confirm raw-data items (`[U]`) against the cluster before either asserting or deleting CV/deepcell numbers.
6. This file is a defect log, not a task list; each item still needs an owner decision on whether to fix, scope, or drop.
