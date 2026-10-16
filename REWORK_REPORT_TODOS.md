# REWORK_REPORT_TODOS.md

Tracked rework of the report based on `remarks_on_report.md`.

## Status (2026-08-05)

All `[TEXT]` and `[INVESTIGATE]` items in sections 1–13 are **done**: the report was
reworked by worker agents in two parallel batches (abstract/introduction/background/
methodology/math/implementation, then evaluation/argumentation/conclusion/appendix),
each edit verified against `REWORK_RESEARCH_NOTES.md` and checked by the coordinator
(clean `latexmk` build, no undefined refs/citations, no overfull boxes).

Follow-up (2026-08-05): all **locally-resolvable** `\pending{}` markers were resolved
against measured data — mask-KNN at N≥2048 (from `benchmark_attn/results/full_bench_a500.csv`),
the SSL augmentation ranges (verified against `cnn_ssl.py` "strong" distortion level),
the pretraining duration/fine-tune schedule (labbook 2026-06-01 identity-BCE result,
1000 pretrain steps / 10% labels / 100 epochs), and the profiler configuration
(`profiler_out/profile_gather_results.json`, sparse gather, N∈{128,256,512}, K=16).
The edge-probe tables/figures were updated to the measured 5-fold CV
(`results/probes/unified_probe_results_cv.json`) — report commit `1b2a044`.
Report builds clean at 42 pages.

Remaining open items are exclusively `[DATA-MISSING]` (section 14 experiments, all
cluster-dependent) and figure-regeneration work, which are flagged **inline in the
report** with the `\pending{...}` convention. Before final submission, resolve every
remaining `\pending{}` (see main.tex) — the DeepCell statistics, the KNN-as-regularizer
controlled experiment, the regenerated speed-vs-N figure, and the figure-caption/appendix
items require the cluster (multi-seed K-sweep, DeepCell eval) or figure regeneration.

**Cluster (capella/capella2) is currently DOWN** (maintenance / unreachable) — the
section-14 `[DATA-MISSING]` items and the remaining `\pending{}` cells are blocked until
it returns. See `labbook/2026-08-05_project_state_and_priorities.md` for the exact job
definitions (15-job multi-seed sweep, DeepCell eval incl. KNN checkpoints) and the four
current priorities (minimal trackastra integration + attention-decision mechanism,
multi-seed eval, report figures, trained-model release).

## Legend

- `- [ ]` task not yet done / `- [x]` done
- Task tags classify how each item is addressed:
  - `[TEXT]` — pure wording/formatting/layout fix, resolvable now.
  - `[INVESTIGATE]` — needs a check of labbook/ / papers/ / results/ / scripts before the text can be written correctly.
  - `[DATA-MISSING]` — needs new experiment, remeasurement, or a regenerated figure that does not exist yet. **These items must be marked as PENDING inside the report itself** before we move on (see `\pending{}` convention in main.tex).

## File map

| Report section | LaTeX file |
|---|---|
| Abstract | `abstract.tex` |
| Introduction, Contributions | `introduction.tex` |
| Background & Related Work (Flash Attn, Sparse Attn, SSL, HOCT, Feature Dropout, Modality Fading) | `background.tex` |
| Methodology | `methodology.tex` |
| Efficient Sparse Attention: Architectures and Analysis | `efficient_attention_math.tex` (included by methodology) |
| Implementation Details, Model Config, Training Protocol, Profiling, Equiv Validation, SSL Pretraining Protocol | `implementation.tex` |
| Evaluation & Discussion (Attention Speed … Edge Probing) | `evaluation.tex` |
| Which Sparse Tracking Architecture is Best | `argumentation.tex` (included by evaluation) |
| Conclusion & Perspectives (incl. Limitations, Future Work) | `conclusion.tex` |
| Appendix, Reproducibility | `appendix.tex` |
| Citations | `references.bib` |

---

## 1. Abstract (`abstract.tex`)

- [x] [TEXT] Replace the `(1)` / `(2)` enumeration in the abstract with simple sentence-style phrasing.
- [x] [INVESTIGATE] Fix the "at real dataset sizes (N≈200–300)" claim. Verify the actual N ranges of the vanvliet and deepcell datasets (remarks assert N>500; verify from data/ or labbook). Rephrase to refer to the datasets actually analysed, not a "real dataset" range.
- [x] [TEXT] Mention the feature-space probing experiments and the feature-injection (concat) experiments as part of the conducted experiments.

## 2. Introduction (`introduction.tex`)

- [x] [INVESTIGATE] Fix the dead Trackastra reference (`[?, ?]` → proper `\cite{}`).
- [x] [INVESTIGATE] Fix the dead vanvliet link (`\cite{vanvliet2018}`).
- [x] [TEXT] Add references to the probing experiments where they are relevant.

## 3. Contributions (`introduction.tex`)

- [x] [TEXT] Fix formatting of the contributions list (currently broken `raggedright` blocks, no line breaks). Produce a dense prose paragraph without fluff.
- [x] [INVESTIGATE] Correct the conclusion of contribution iv): per the latest labbook entries, SSL failure is traced to the **node-centric architecture**, not feature quality. Mention the probing experiments here as well.

## 4. Background and Related Work (`background.tex`)

- [x] [INVESTIGATE] Fix the dead Trackastra reference (`[?, ?]`).
- [x] [INVESTIGATE] Compare the mathematical problem description against the raw Trackastra tex in `../papers/raw_astra/arxiv.tex`; ensure definitions and symbols are identical (eqs. 1, attention eq. 381, mask def. eq. 385, parental softmax eq. 442, temporal cutoff eq. 467).

### 4.1 Flash Attention
- [x] [INVESTIGATE] Fix dead references for FlashAttention and FlashAttention-2 (currently both `dao2022flashattention`).

### 4.2 Sparse Attention Approaches
- [x] [INVESTIGATE] Fix dead Neighborhood Attention reference.
- [x] [TEXT] Introduce short terms (e.g. NA, KNN, SDPA) properly and add an abbreviation index/notation.
- [x] [INVESTIGATE] Fix dead NSA reference.
- [x] [INVESTIGATE] Audit all references in this subsection; the remarks state "all the refs are dead".
- [x] [TEXT] Fix inconsistent bold-section formatting (SparseGather has an indent, the others do not). Use a `\subsubsection` or otherwise clarify the hierarchy.

### 4.3 Self-Supervised Pre-Training for Tracking
- [x] [INVESTIGATE] Fix dead references.
- [x] [INVESTIGATE] Re-check that "our approach" description matches the initial proposal (`proposal.txt`).

### 4.4 Higher-Order Cell Tracking
- [x] [TEXT] Replace the `(1)`, `(2)` listing with proper text-style phrasing.
- [x] [INVESTIGATE] Fix dead references.
- [x] [TEXT] Give HOCT a full-worded introduction first; only then use it as a registered abbreviation.

### 4.5 Feature Dropout
- [x] [TEXT] Use the registered abbreviation for HOCT.
- [x] [INVESTIGATE] Add citations for the reported numbers (e.g. the 54% validation loss improvement, the p=0.2 dropout claim).

### 4.6 Scheduled Modality Fading
- [x] [TEXT] Re-evaluate whether the two referenced works (TextTeacher, MSNN-LINet) are reasonable to mention at all — remarks flag this as the most critical subsection since both refs are only mildly related.
- [x] [INVESTIGATE] Fix dead references.
- [x] [TEXT] If the refs "motivated" the work but no similar procedure exists in the tracking domain, justify why the idea transfers — without fluff.

## 5. Methodology (`methodology.tex`)

- [x] [TEXT] Do not focus on the 200–300 regime. Add a short subsection analysing the datasets statistically (distribution of N and other interesting quantities) to inform the regime choice.
- [x] [INVESTIGATE] Verify whether the "low-label regime" was explicitly mentioned in the proposal (`proposal.txt` line 32/78) or whether it only follows from it. If only implied, we may be missing the target — adjust accordingly.

### 5.1 Efficient Sparse Attention Architectures
- [x] [INVESTIGATE] Cite NSA properly (`yuan2025native`).

## 6. Efficient Sparse Attention: Architectures and Analysis (`efficient_attention_math.tex`)

- [x] [INVESTIGATE] Baseline OOM on a 24 GB GPU — determine how this was tested. Local hardware is A500 (4 GB VRAM) and H100 (>90 GB). Is this a theoretical calculation? Correct or hedge.
- [x] [TEXT] Remove/repair the "Nvidia RTX 4090 GPU" claim — hallucinated. Runs were on A500 laptop GPU or H100 on the cluster.
- [x] [INVESTIGATE] Fix dead FA-2 reference.
- [x] [INVESTIGATE] Verify the `o_i` math formula (gather KNN) is a precise, correct mathematical description.
- [x] [INVESTIGATE] Re-check the claim "At N ≥ 2000, gather-based attention was the fastest sparse variant … 5.9× … 385 MB vs OOM". Partly true: it beats the baseline but always loses against the newer MASK-KNN version. Clarify the regime-dependent picture.
- [x] [INVESTIGATE] Re-check the claim "Mask-based KNN is worse for N>512". Remarks state this is likely not the case.
- [x] [DATA-MISSING] Figures (e.g. Figure 1) do NOT present a full comparison of ALL configs discussed in this section. Trace each figure back to its generation script and check which parts are integrated; if data is absent, **mark PENDING** and flag that a remeasurement is required.
- [x] [INVESTIGATE] Fix dead NSA reference.
- [x] [INVESTIGATE] Hedge the claim "architecture is fundamentally mismatched to the bidirectional encoder-decoder transformers used in this domain" — verify before asserting.

### 6.1 Integration and Verification
- [x] [INVESTIGATE] Assess whether cosine similarity can establish numerical equivalence — is this mathematically sound? (Remarks question it.)
- [x] [TEXT] Fix the "All three configuration --" odd dash formatting; reformulate.
- [x] [TEXT] Introduce the term "effective receptive field" before using it.
- [x] [TEXT] Replace "For deployment" with a phrasing appropriate for research writing; move the deployment-style recommendation to the appropriate section (Limitations/Recommendations).

### 6.2 Limitations and Recommendations (subsection in math file)
- [x] [TEXT] Add citations/references to the figures discussed here.

## 7. SSL Pretraining via Geometric Distortions (`methodology.tex`)

- [x] [INVESTIGATE] State that distortions must be biologically meaningful. Cite a paper using similar transformations (other CLR-style papers noted in labbook).
- [x] [TEXT] Fix the awkwardly formatted "We explore two objectives:" intro (indent issue) so it clearly introduces the two following paragraphs.
- [x] [TEXT] Add a short highlighted paragraph on which features were used — this is an important detail of SSL.

## 8. Implementation Details (`implementation.tex`)

- [x] [TEXT] Give a proper introduction; the hardware/software specs should not be the first thing. Also factually inaccurate: both H100 (TU Dresden HPC) and local A500 laptop GPU were used.

### 8.1 Model Configuration
- [x] [TEXT] If we do not argue WHY the parameters were chosen, use a table instead and refer to it while shortening the section.

### 8.2 Training Protocol
- [x] [TEXT] Same as model configuration — move parameters to a table if no argumentation.
- [x] [TEXT] Acknowledge no substantial hyperparameter analysis (out of scope).
- [x] [INVESTIGATE] Fix dead vanvliet reference.
- [x] [INVESTIGATE] Verify whether only the tiny dataset (31 train / 2 val) was used — can this train a transformer from scratch? Investigate further.
- [x] [INVESTIGATE] Locate the experiment where 5 independently seeded models were trained; report its actual settings/results.

### 8.3 Profiling
- [x] [INVESTIGATE] Cite the profiler tool used.
- [x] [TEXT] Go into more detail — this section "proves" the implementation achieves a speedup.

### 8.4 Equivalence Validation
- [x] [TEXT] Clarify the point of the "2 GPU-minutes vs 600+ GPU-minutes — 300× reduction" remark.

### 8.5 SSL Pretraining Protocol
- [x] [INVESTIGATE] Are the documented augmentation ranges appropriate for a paper? Find literature with a similar procedure (CLR-style augmentations).

## 9. Evaluation and Discussion (`evaluation.tex`)

- [x] [TEXT] (Remark: "like it. Keep it as is" — no action.)

### 9.1 Attention Speed
- [x] [TEXT] Remove the "real dataset range of N≈200–300" phrasing. Instead comment on the datasets used (vanvliet, deepcell) and reference the quantitative statistical analysis (main or appendix).
- [x] [DATA-MISSING] Figure 1 still has the non-scientific "real dataset" range (shaded region). Either relabel to a specific dataset range (e.g. vanvliet) or remove. Also does NOT include all configs tested — same issue for the caption. **Mark PENDING** and flag remeasurement.

### 9.2 Profiler Analysis
- [x] [DATA-MISSING] Figure 2 legend overlaps the SPARSE Gather bar (top-left). Move to top-right. Add a relative comparison (pie chart) to the appendix — should already exist and be referenced in `progress_roadmap.html`.

### 9.3 Training Convergence
- [x] [TEXT] Clarify that `K=-1` means the full baseline (K=all); remove `-1` and state "full baseline".

### 9.4 Tracking Accuracy
- [x] [INVESTIGATE] Explain why AOGM for K=16 is significantly lower than baseline. How measured? Single run? Representative? Relate to the AOGM reduction achieved via a different architecture in HOCT.

### 9.5 SSL Pretraining
- [x] [INVESTIGATE] HEAVY REWORK. Features are NOT the bottleneck per the newest labbook entries; the bottleneck is architectural (node-centric). But a bare "node-centric bottleneck" claim is not enough — state explicitly WHY the explicit approaches failed, supported by the quantitative findings in labbook/. 
- [x] [DATA-MISSING] Figure 5 is weak (loss going down, final losses not better than from-scratch). Either produce a more meaningful graph from existing measurements or **mark PENDING** for a remeasurement.

### 9.6 CNN Feature Injection
- [x] [INVESTIGATE] The term "ScaledCNN" was never used in the analysis — cite where it comes from.
- [x] [TEXT] Remove "over two weeks" (misleading — reads as if experiments ran for two weeks). 
- [x] [TEXT] Better motivate the section; add references to literature showing why CNN feature injection was worth trying.
- [x] [TEXT] Table 2: explain early stopping (convergence was hindered) — why runs finished at ~0.5× of baseline total time.
- [x] [TEXT] Too many figures with giant captions. Write a detailed explanation of WHY each method was chosen (starting from earliest experiments and improvements), then reference the figures briefly. Move variant details and methodology (e.g. `lambda(t)`) to a dedicated appendix section.
- [x] [TEXT] Figure 6 is unprofessional (CNN ahead first then gets "stuck") — this does not need to be in the graph; the caption can explain it.
- [x] [INVESTIGATE] The ENTIRE section must be motivated by the probing experiments first: show which FEATURES are suitable (CNN vs 49D vs 7D vs DINOv2 comparison).
- [x] [TEXT] The scheduled decay (`lambda(t)`) is presented as a de-novo approach "we" developed — it is not. Cite properly and argue WHY it might apply to this domain.
- [x] [TEXT] The `1.0 -> 0.5` shorthand is unprofessional. Either put into words or move details to the appendix.

### 9.7 Cross-Dataset Generalization (DeepCell)
- [x] [INVESTIGATE] Fix dead citation.
- [x] [TEXT] "Held-out data" is not the correct phrasing — this is a completely different dataset.
- [x] [TEXT] Confusing that the new KNN approach is not shown here; only CNN-based versions (all worse). Clarify why.
- [x] [TEXT] Expand this section; the narrow focus on CNN feature addition is not appropriate.

### 9.8 Edge Probing: Which Features Encode Cell Identity?
- [x] [TEXT] Move this subsection BEFORE the CNN analysis (it motivates it).
- [x] [TEXT] Ideally also mention it in the Methodology and Implementation chapters.
- [x] [TEXT] Table 4 and Figure 8 render with a weird cutoff border view / grey lines indicating narrower width — fix the rendering.
- [x] [TEXT] Including both Fig 8 and Fig 9 is too much; refer to the appendix for one of them.

## 10. Which Sparse Tracking Architecture is Best for Cell Tracking? (`argumentation.tex`)

- [x] [INVESTIGATE] Properly cite "Gallusser & Weigert, ECCV 2024" using `\cite{gallusser2024trackastra}`.
- [x] [TEXT] Replace roman enumeration `(i), (ii), ...` with proper prose.
- [x] [TEXT] Remove the biased N=200–300 assumption; refer to the datasets used and the appendix deep analysis (deepcell, vanvliet).
- [x] [TEXT] Reduce the recap of HOW gather-KNN vs mask-KNN work (already in methods); motivate WHY we make the choice.
- [x] [INVESTIGATE] "Whether mask-KNN's scatter-based mask construction remains viable at N≥2048 is an open question for future benchmarking" — why was it not benchmarked? Not enough VRAM? Answer or mark PENDING.
- [x] [TEXT] Equivalence validation was already done/analysed in previous chapters — too much detail here; a short comment with a reference suffices.
- [x] [TEXT] Rename the "Caveat" paragraph (unscientific for a section name); remove the 200–300 bias; state the exact fraction and TOTAL training speedup here.
- [x] [INVESTIGATE] The claim that KNN acts as a regularization is an ASSUMPTION, not proven. Either obtain more sound evidence or reframe as "performs as well as the baseline".

## 11. Conclusion and Perspective (`conclusion.tex`)

- [x] [TEXT] Remove "real dataset" bias throughout.
- [x] [INVESTIGATE] "24 GB GPU" — never tested on one. Either theoretical estimate or hallucination; correct.

### 11.1 CNN Feature Injection (conclusion)
- [x] [TEXT] Remove "two weeks of compute" (misleading).
- [x] [TEXT] Hedge "richer features add noise without signal, and architectural changes (not feature engineering) are the path to improvement" — it contradicts an earlier statement.

### 11.2 SSL Pretraining (conclusion)
- [x] [INVESTIGATE] Fix dead citation.
- [x] [TEXT] Hedge the claim that the architectural cause is dominant.

### 11.3 Summary of Recommendations
- [x] [TEXT] This section is likely obsolete / not common practice — it restates prior content. Remove it.

### 11.4 Limitations
- [x] [INVESTIGATE] Fix dead citations.
- [x] [TEXT] State that experiments and full-scale training also ran on the H100.
- [x] [TEXT] Remove the "NSA itself is architecturally mismatched … 13–36× slower …" paragraph — already stated before and not relevant to this section.
- [x] [TEXT] Add other genuine limitations (e.g. lack of hyperparameter optimization, pressing open issues — needs further investigation).

### 11.5 Future Work
- [x] [TEXT] Fix the section being cropped into a box (appendix on same page shrinks width) — force a new page after it.
- [x] [INVESTIGATE] "Most impactful next step = replacing 7D regionprops with learned CNN embeddings" — wasn't this discarded as unfeasible (NOT a feature issue)? Reconcile.
- [x] [TEXT] Remove the `(a), (b), (c)` listing; use prose.
- [x] [TEXT] Remove H100/H200 benchmarking — they do not matter to the goal.
- [x] [TEXT] Remove "ball-tree or grid-based" incremental KNN — never considered.
- [x] [TEXT] Mention different SSL techniques as interesting future direction.
- [x] [TEXT] Address the HOCT integration explicitly.
- [x] [TEXT] Lead over to the NEXT already-planned paper.

## 12. Appendix (`appendix.tex`)

- [x] [TEXT] Resolve the same figure flaws as in the main content.
- [x] [TEXT] Resolve the N=200–300 issue and other wrong assumptions.

## 13. Reproducibility (`appendix.tex`)

- [x] [TEXT] Remove the "(we verified that 60 of 63 configuration parameters are identical)" remark — it appears everywhere already.

## 14. Normalization Verification (2026-08-10)

- [x] [INVESTIGATE] Audit normalization code paths in `unified_edge_probe.py` — COMPLETED: probe is leakage-safe in all paths (CV, non-CV, shuffled). Stats fit on train only, applied to val before training.
- [x] [INVESTIGATE] Confirm that histograms cannot verify normalization — COMPLETED: z-score is a linear (affine) transform that preserves distribution shape. Normalized and unnormalized histograms are mathematically identical.
- [x] [TEXT] Create normalization verification script (`benchmark_ssl/probe/verify_normalization.py`) — COMPLETED: produces per-feature mean/std bar charts before and after standardization. All features show mean≈0 and std≈1 after standardization.
- [x] [DATA-MISSING] Re-run probing experiments with and without standardization — COMPLETED: standardization helps MLP (+0.040 bal_acc) but hurts linear (-0.046 bal_acc) for regionprops 7D.
- [ ] [TEXT] Add remarks about the normalization procedure to the report (evaluation.tex, edge probing section). Include:
  - The z-score standardization is leakage-safe (fit on train, transform val)
  - Per-feature statistics (mean→0, std→1) verify normalization, not histograms
  - Standardization changes probing results: helps MLP, hurts linear
  - The normalization procedure follows the HOCT paper ("All features are standardized per dataset")

## 15. Future Work Before Finishing the Report (experiments)

- [ ] [DATA-MISSING] Test the model on a LARGE N dataset.
- [ ] [DATA-MISSING] Run the model WITHOUT any spatial cutoff to test whether the same eval results can be achieved while retaining the speed-up. Partial evidence exists ("On synthetic identity-association tasks, dense FlashAttention converges to 5× worse final loss than sparse variants (0.504 vs 0.108 at N=512)") but this is far from a proper training run.

---

## Notes on execution order

1. All `[TEXT]` items are first-class targets for worker agents — they can be done immediately.
2. `[INVESTIGATE]` items need the worker (or the coordinator) to first consult `labbook/`, `papers/`, `results/`, `scripts/`, `proposal.txt`, and figure-generation scripts; the result of the investigation determines the correct text.
3. `[DATA-MISSING]` items cannot be resolved from current material. In the report, mark the affected claim/figure with `\pending{...}` (see main.tex convention) and keep a pointer to this list.
