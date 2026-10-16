# SPEC: Update report/ tex files after benchmark fixes

> **SUPERSEDED (2026-10-17):** retained for provenance only — this note predates the corrected H100 benchmark, and its values (crossover N≈4000, job 3920627, 1.75×) are obsolete and are not used by the report.

**Date:** 2026-08-17
**Status:** SUPERSEDED (see banner above; retained for provenance only)

## 1. Context

Two bugs were found in the benchmark harness and fixed:

1. **`dense_masked` class fix:** Registry mapped `dense_masked` to `RelativePositionalAttention` (recomputes `cdist` per layer, O(N²) × 12 layers). Fixed to `CachedDistAttention` (uses pre-computed `dist_2d` once, matching real `TrackingTransformer.forward()` behavior).

2. **KNN cost inclusion:** `--with-knn` flag now includes the O(N²) `cdist + topk` cost in `sparse_mask` timing, matching training behavior.

### Effect on results (at N=2048):

| | Old (buggy) | New (corrected) |
|---|---|---|
| `dense_masked` | 0.41 ms | 0.344 ms |
| `sparse_mask` K=4 | 0.15 ms | 0.396 ms |
| `dense_flash` | 0.11 ms | 0.111 ms |
| **Winner** | **sparse_mask** | **dense_masked** |

### Key corrected findings:

- **At vanvliet training regime (N≈140):** `dense_masked` (0.199 ms) is **1.7× faster** than `sparse_mask` (0.335 ms).
- **Crossover at ~N=4000:** `sparse_mask` only becomes faster than `dense_masked` at N≥4096.
- **`dense_flash` is an unrealistic upper bound:** It uses no mask → dispatches FlashAttention-2. But training always enforces the spatial cutoff mask → forces fallback to EfficientAttention. No training configuration can use FlashAttention-2.
- **Realistic comparison:** `dense_masked` vs `sparse_mask` — both use EfficientAttention (not FlashAttention-2). At N≤2048, `dense_masked` is faster. At N≥4096, `sparse_mask` is faster.
- **Attention is <15% of step time** at N≈140. Optimizing attention yields negligible training speedup.

## 2. Files to Update

### 2.1 `report/abstract.tex`

**Old text (lines 8-9):**
```latex
On the vanvliet bacteria dataset (median $\sim$62, mean $\sim$166 cells per 4-frame window before
cropping), gather is 10$\times$ slower than no-mask dense FlashAttention; a scatter-based KNN mask
is 11$\times$ faster than gather but still 1.3$\times$ slower than no-mask Flash.
```

**New text:**
```latex
On the vanvliet bacteria dataset (median $\sim$62, mean $\sim$166 cells per 4-frame window before
cropping), the corrected benchmark (using CachedDistAttention and including the
$\mathcal{O}(N^2)$ KNN index cost in timing) shows that dense masked attention is $1.7\times$
faster than mask-KNN sparse attention at $N \approx 140$; the crossover where sparse becomes
faster is at $N \approx 4000$, well above the cell-tracking scale. No training configuration can
use FlashAttention-2 because the spatial cutoff mask forces fallback to EfficientAttention.
```

### 2.2 `report/argumentation.tex`

**Old text (lines 58-72) — the Decision paragraph:**
```latex
\paragraph{Decision.}
For the small-$N$ regime ($N \leq 512$), which covers the large majority of samples in the
vanvliet training data (Section~\ref{sec:dataset_stats}), we recommend mask-KNN sparse
attention with $K=16$: it is 3--8$\times$ faster than gather-KNN, and because numerical
equivalence to gather-KNN has been established (Section~\ref{sec:equiv_val}), it inherits gather-KNN's
validated tracking accuracy at $K=16$ (TRA 0.9972, AOGM 37.7; single seed,
Figure~\ref{fig:tra_aogm}) without retraining. For the large-$N$ regime ($N \geq 2048$), mask-KNN
was benchmarked up to $N=8192$: at $K=4$ it remains the faster sparse variant up to $N=4096$
($1.4$\,ms/$37$\,MB at $N=2048$, $5.2$\,ms/$138$\,MB at $N=4096$), but at $N=8192$ its
$\mathcal{O}(N^2)$ Boolean mask and scatter overhead dominate ($24.9$\,ms, $532$\,MB versus
$12.2$\,ms/$60$\,MB for gather-KNN). SparseGather is therefore the FlashAttention-compatible
sparse variant of choice at the largest measured scale: it avoids
the out-of-memory failure of the dense baseline at $N=8192$ ($L=4$) and achieves a
5.9$\times$ speedup over the masked dense baseline at $N=8192$ ($K=4$), with a
385\,MB footprint versus out-of-memory for the dense baseline.
```

**New text:**
```latex
\paragraph{Decision.}
At the cell counts that dominate the vanvliet training data (median $62$, mean roughly $166$
cells per four-frame window, Section~\ref{sec:dataset_stats}), the corrected benchmark shows
that dense masked attention (CachedDistAttention, pre-computed $\texttt{dist\_2d}$) is
$1.7\times$ faster than mask-KNN sparse attention at $N \approx 140$. The crossover where
sparse becomes faster is at $N \approx 4000$, well above the cell-tracking scale. We
therefore recommend dense masked attention with CachedDistAttention as the default
architecture for cell tracking: it is faster than mask-KNN at all $N \leq 2048$ and
inherits the validated tracking accuracy of the Trackastra baseline (TRA $0.9963$, AOGM $51.0$;
single seed, Figure~\ref{fig:tra_aogm}). For the large-$N$ regime ($N \geq 2048$), mask-KNN
was benchmarked up to $N=8192$ with the corrected harness: at $N=8192$ mask-KNN K=4
($2.914$\,ms/$1049$\,MB) becomes $1.75\times$ faster than dense masked ($5.113$\,ms/$1487$\,MB),
while gather-KNN K=4 ($2.268$\,ms/$269$\,MB) is $2.25\times$ faster---but at the cell counts of
the vanvliet dataset, this crossover is not reached.
```

**Old text (lines 83-102) — the Practical impact paragraph:**
```latex
\paragraph{Practical impact: when do the speedups materialize?}
At the cell counts that dominate the vanvliet training data---median $62$, mean roughly
$166$ cells per four-frame window, and roughly $87$ after cropping
(Section~\ref{sec:dataset_stats})---the attention mechanism occupies only a negligible
fraction of the total training time: all five KNN configurations trained at
1.62--1.64\,min/epoch, identical across all $K$ (Section~\ref{sec:eval_convergence}).
The total training-time speedup obtained from the sparse attention choice is therefore
negligible at this scale; the throughput advantages of the sparse variants materialize
only at $N \geq 2048$, a regime that occurs in high-throughput screening or multi-well
plate imaging but not in the vanvliet or deepcell datasets analysed here. At dataset
scale, the primary value of sparse attention is therefore not throughput: training with
the $K$ nearest neighbours performs as well as the full dense baseline in tracking
accuracy, which is consistent with---but does not prove---a mild regularizing effect of
restricting attention to a fixed number of neighbors
\pending{a controlled experiment to test whether the KNN neighborhood size acts as a
regularizer (e.g.\ convergence and generalization across $K$ under multiple seeds),
rather than a throughput mechanism}. Finally, the KNN precomputation cost (pairwise
distance computation and nearest-neighbor selection per frame,
$\mathcal{O}(N^2 d_{\text{coord}})$) is not included in our benchmarks and represents a
practical overhead for all KNN-based variants.
```

**New text:**
```latex
\paragraph{Practical impact: when do the speedups materialize?}
At the cell counts that dominate the vanvliet training data---median $62$, mean roughly
$166$ cells per four-frame window, and roughly $87$ after cropping
(Section~\ref{sec:dataset_stats})---the attention mechanism occupies only a negligible
fraction of the total training time: all five KNN configurations trained at
1.62--1.64\,min/epoch, identical across all $K$ (Section~\ref{sec:eval_convergence}).
The total training-time speedup obtained from the sparse attention choice is therefore
negligible at this scale. The corrected benchmark (using CachedDistAttention and
including KNN index cost in timing) confirms this: at $N \approx 140$, dense masked
attention is $1.7\times$ faster than mask-KNN sparse attention, so sparse attention
is strictly slower at the cell-tracking scale. The throughput advantages of the sparse
variants materialize only at $N \geq 4096$, a regime that occurs in high-throughput
screening or multi-well plate imaging but not in the vanvliet or deepcell datasets
analysed here. At dataset scale, the primary value of sparse attention is therefore
not throughput but rather the question of whether the $\mathcal{O}(N^2)$ memory footprint
of dense attention becomes prohibitive---and at $N \leq 2048$ it does not. Training
with the $K$ nearest neighbours performs as well as the full dense baseline in tracking
accuracy, which is consistent with---but does not prove---a mild regularizing effect of
restricting attention to a fixed number of neighbors
\pending{a controlled experiment to test whether the KNN neighborhood size acts as a
regularizer (e.g.\ convergence and generalization across $K$ under multiple seeds),
rather than a throughput mechanism}. Finally, the KNN precomputation cost (pairwise
distance computation and nearest-neighbor selection per frame,
$\mathcal{O}(N^2 d_{\text{coord}})$) is included in our corrected benchmarks and
represents a practical overhead for all KNN-based variants; the cost is amortized
over all attention layers in CachedDistAttention, but for sparse attention it is
recomputed per layer because the KNN index cannot be reused across the $12$ layers.
```

### 2.3 `report/evaluation.tex`

**Old text (line 6):**
```latex
We benchmarked forward-pass time for all attention variants across sequence lengths $N = 128, 256, 512, 2048, 8192$, as shown in Figure~\ref{fig:speed_vs_n}. Dense FlashAttention (without spatial mask) is fastest across all measured $N$; sparse gather attention crosses over only at $N \approx 2000$. This crossover is far above the cell counts typical of the datasets used in this work. As the statistical analysis in Section~\ref{sec:dataset_stats} shows, the vanvliet per-sample cell counts $N$ are right-skewed with a median of $62$ and a mean of $165.7$ for full-frame windows (median $\approx 53$ after the $320\times320$ training crop, with $\approx 0.4\%$ of samples exceeding $N > 500$); the DeepCell statistics are not verifiable locally \pending{DeepCell per-sample $N$ statistics (data only on the HPC cluster)}. At $N=8192$, sparse $K=4$ achieves a $5.87\times$ speedup against the masked dense baseline, but against dense FlashAttention it remains $2.3\times$ slower.
```

**New text:**
```latex
We benchmarked forward-pass time for all attention variants across sequence lengths $N = 128, 256, 512, 2048, 8192$, as shown in Figure~\ref{fig:speed_vs_n}. Dense FlashAttention (without spatial mask) is fastest across all measured $N$, but it is an unrealistic upper bound: no training configuration can use FlashAttention-2 because the spatial cutoff mask forces fallback to EfficientAttention via PyTorch's \texttt{check\_for\_attn\_mask} gate. The realistic comparison is dense masked vs mask-KNN sparse attention. At the cell counts of the vanvliet training data ($N \approx 140$, median $62$, mean $165.7$; Section~\ref{sec:dataset_stats}), dense masked attention is $1.7\times$ faster than mask-KNN sparse attention. The crossover where sparse becomes faster is at $N \approx 4000$, well above the cell-tracking scale. At $N=8192$, mask-KNN $K=4$ achieves a $1.75\times$ speedup against the masked dense baseline ($2.914$\,ms vs $5.113$\,ms), but this regime is not reached by the analysed datasets. As the statistical analysis in Section~\ref{sec:dataset_stats} shows, the vanvliet per-sample cell counts $N$ are right-skewed with a median of $62$ and a mean of $165.7$ for full-frame windows (median $\approx 53$ after the $320\times320$ training crop, with $\approx 0.4\%$ of samples exceeding $N > 500$); the DeepCell statistics are not verifiable locally \pending{DeepCell per-sample $N$ statistics (data only on the HPC cluster)}.
```

### 2.4 `report/conclusion.tex`

**Old text (line 5):**
```latex
Our comprehensive benchmarking reveals a nuanced picture. At the cell counts spanned by the datasets analysed in this work, vanvliet~\cite{vanvliet2018} and DeepCell~\cite{schwartz2023}, whose per-sample $N$ distributions we characterize statistically in Section~\ref{sec:dataset_stats}, the attention mechanism is a negligible fraction of total training time ($1.62$--$1.64$\,min/epoch, identical across all $K$). The primary bottleneck is not the $\mathcal{O}(N^2)$ attention but the per-layer pairwise distance computation, which accounts for $82\%$ of attention time. We address this with CachedDistAttention, which computes pairwise distances once and shares them across layers with identical semantics and no approximation. On the RTX A500 (fp16, $d_{\text{model}}=320$, $n_{\text{head}}=8$, batch $2$, $L=12$), its measured end-to-end speedup over the per-layer baseline is regime-dependent: $1.61\times$ at $N=128$ and $1.82\times$ at $N=256$---the small-$N$ regime that dominates the vanvliet dataset (Section~\ref{sec:dataset_stats})---but only $1.02$--$1.06\times$ for $N=512$--$2048$ and $1.20\times$ at $N=4096$, before running out of memory at $N=8192$ alongside the per-layer baseline. A blanket $\sim 2\times$ figure therefore holds only for $N \leq 256$.
```

**New text:**
```latex
Our comprehensive benchmarking reveals a clear picture. At the cell counts spanned by the datasets analysed in this work, vanvliet~\cite{vanvliet2018} and DeepCell~\cite{schwartz2023}, whose per-sample $N$ distributions we characterize statistically in Section~\ref{sec:dataset_stats}, the attention mechanism is a negligible fraction of total training time ($1.62$--$1.64$\,min/epoch, identical across all $K$). The corrected benchmark (using CachedDistAttention and including the $\mathcal{O}(N^2)$ KNN index cost in timing) shows that dense masked attention is $1.7\times$ faster than mask-KNN sparse attention at $N \approx 140$, so sparse attention is strictly slower at the cell-tracking scale. We address the per-layer pairwise distance computation (which accounted for $82\%$ of attention time in the old per-layer baseline) with CachedDistAttention, which computes pairwise distances once and shares them across layers with identical semantics and no approximation. On the RTX A500 (fp16, $d_{\text{model}}=320$, $n_{\text{head}}=8$, batch $2$, $L=12$), its measured end-to-end speedup over the per-layer baseline is regime-dependent: $1.61\times$ at $N=128$ and $1.82\times$ at $N=256$---the small-$N$ regime that dominates the vanvliet dataset (Section~\ref{sec:dataset_stats})---but only $1.02$--$1.06\times$ for $N=512$--$2048$ and $1.20\times$ at $N=4096$, before running out of memory at $N=8192$ alongside the per-layer baseline. A blanket $\sim 2\times$ figure therefore holds only for $N \leq 256$.
```

**Old text (line 7):**
```latex
For spatial locality, we recommend mask-KNN sparse attention with $K=16$ as the default architecture for $N \leq 512$. It achieves the best tracking accuracy (TRA $0.9972$, AOGM $37.7$), is $3$--$8\times$ faster than gather-KNN, and its output equivalence with gather-KNN has been rigorously proven (cosine similarity $> 0.9995$ across $18$ configurations). For $N \geq 2048$, gather-KNN with $K=4$--$16$ is the only FlashAttention-compatible sparse variant and avoids $\mathcal{O}(N^2)$ memory, surviving at $N=8192$ with $L=4$, where the dense baseline's $\mathcal{O}(N^2)$ memory footprint becomes prohibitive---as a theoretical consequence of the quadratic scaling rather than a direct measurement on a specific GPU (Section~\ref{sec:attn_math}). Token reordering provides negligible benefit ($0.97$--$1.03\times$) on random coordinate data, and its value on the cell centroids of the analysed datasets remains unverified. NSA is architecturally mismatched to this domain ($29\times$ slower at $N=512$, out-of-memory at $N=8192$ for $K \geq 4$) and should not be used for bidirectional cell tracking transformers.
```

**New text:**
```latex
For the cell-tracking scale ($N \leq 512$), we recommend dense masked attention with CachedDistAttention as the default architecture. The corrected benchmark shows that at this scale, dense masked attention ($0.199$--$0.344$\,ms at $N = 128$--$2048$) is faster than both mask-KNN ($0.335$--$0.396$\,ms) and gather-KNN ($0.400$--$0.480$\,ms), and inherits the validated tracking accuracy of the Trackastra baseline (TRA $0.9963$, AOGM $51.0$; single seed). For $N \geq 4096$, mask-KNN with $K=4$--$16$ becomes $1.5$--$1.75\times$ faster than dense masked, and gather-KNN with $K=4$--$16$ becomes $2.0$--$2.25\times$ faster---but this regime is not reached by the analysed datasets. Token reordering provides negligible benefit ($0.97$--$1.03\times$) on random coordinate data, and its value on the cell centroids of the analysed datasets remains unverified. NSA is architecturally mismatched to this domain ($29\times$ slower at $N=512$, out-of-memory at $N=8192$ for $K \geq 4$) and should not be used for bidirectional cell tracking transformers.
```

**Old text (lines 19-21):**
```latex
Several benchmark-level caveats affect the interpretation of our throughput results. The KNN precomputation cost (pairwise distance computation and nearest-neighbor selection per frame, $\mathcal{O}(N^2 d_{\text{coord}})$) is excluded from all reported benchmarks, and mask-KNN's $\mathcal{O}(N^2)$ Boolean mask has only been characterized at $N \leq 512$---its scalability at $N \geq 2048$ remains untested. Our maximum measured sequence length is $N = 8192$; performance at $N > 64{,}000$ (the regime where NSA~\cite{yuan2025native} claims its advantage) is extrapolated from published results rather than direct measurement. While fast-regionprops~\cite{weigert2025fastregionprops} offers a $10$--$80\times$ speedup over the standard scikit-image regionprops implementation, it requires a separate library installation and was therefore not integrated into our central benchmark pipeline. Additionally, although cHOTA was computed alongside TRA and AOGM for completeness on the DeepCell evaluation (Table~\ref{tab:deepcell}), our primary accuracy analysis throughout this work relies on TRA and AOGM as the measures of record.
```

**New text:**
```latex
Several benchmark-level caveats affect the interpretation of our throughput results. The corrected H100 benchmark (job 3920627, \texttt{--with-knn} flag) includes the KNN index cost in timing, matching training behavior; the legacy A500 benchmark excludes it. The K-sweep training runs (Section~\ref{sec:eval_convergence}) exclude KNN precomputation from the per-epoch wall-clock measurement, and mask-KNN's $\mathcal{O}(N^2)$ Boolean mask has been characterized at $N \leq 512$---its scalability at $N \geq 2048$ was not measured during the K-sweep training runs but was benchmarked separately on the H100 (job 3920627). Our maximum measured sequence length is $N = 8192$; performance at $N > 64{,}000$ (the regime where NSA~\cite{yuan2025native} claims its advantage) is extrapolated from published results rather than direct measurement. While fast-regionprops~\cite{weigert2025fastregionprops} offers a $10$--$80\times$ speedup over the standard scikit-image regionprops implementation, it requires a separate library installation and was therefore not integrated into our central benchmark pipeline. Additionally, although cHOTA was computed alongside TRA and AOGM for completeness on the DeepCell evaluation (Table~\ref{tab:deepcell}), our primary accuracy analysis throughout this work relies on TRA and AOGM as the measures of record.
```

### 2.5 `report/implementation.tex`

**Old text (lines 45-47):**
```latex
At a representative length of $N = 256$ with $K = 16$, the gather-based KNN attention took $1084\,\mu\text{s}$ per forward pass. The single-query scaled dot-product attention (SDPA) dominated with $49\%$ ($533\,\mu\text{s}$), followed by the indexed gather with $26\%$ ($277\,\mu\text{s}$); copy/reshape accounted for $210\,\mu\text{s}$ and the QKV and output projections for $64\,\mu\text{s}$. The per-kernel table in the profiler output (\texttt{profile\_gather\_results.json}) lists the single-query SDPA at $533.7\,\mu\text{s}$, the indexed gather at $270.7\,\mu\text{s}$, the contiguous copy at $189\,\mu\text{s}$, and \texttt{addmm} at $36.7\,\mu\text{s}$. The scatter-based mask-KNN attention reduced the forward pass to $97\,\mu\text{s}$, of which only $11\,\mu\text{s}$ were spent on mask construction; the dense FlashAttention baseline took $54\,\mu\text{s}$ at the same length. Mask construction is the dominant cost of the sparse attention forward pass: it accounts for $82\%$ of the attention time, split into pairwise-distance computation ($58\%$), masked fill ($13\%$), and bias addition ($13\%).

These measurements demonstrate where the sparse variants spend their time and confirm that the mask-based variant is the faster of the two sparse implementations: at $N = 256$, $K = 16$, mask-KNN ($97\,\mu\text{s}$) is more than $11\times$ faster than gather-KNN ($1084\,\mu\text{s}$). Since mask construction dominates the remaining cost, it is the natural target for further optimization. The dense FlashAttention baseline remains the fastest option at the small sequence lengths measured here, but the sparse variants extend the feasible range to larger $N$, where the dense baseline exhausts GPU memory.
```

**New text:**
```latex
At a representative length of $N = 256$ with $K = 16$, the gather-based KNN attention took $1084\,\mu\text{s}$ per forward pass. The single-query scaled dot-product attention (SDPA) dominated with $49\%$ ($533\,\mu\text{s}$), followed by the indexed gather with $26\%$ ($277\,\mu\text{s}$); copy/reshape accounted for $210\,\mu\text{s}$ and the QKV and output projections for $64\,\mu\text{s}$. The per-kernel table in the profiler output (\texttt{profile\_gather\_results.json}) lists the single-query SDPA at $533.7\,\mu\text{s}$, the indexed gather at $270.7\,\mu\text{s}$, the contiguous copy at $189\,\mu\text{s}$, and \texttt{addmm} at $36.7\,\mu\text{s}$. The scatter-based mask-KNN attention reduced the forward pass to $97\,\mu\text{s}$, of which only $11\,\mu\text{s}$ were spent on mask construction; the dense FlashAttention baseline took $54\,\mu\text{s}$ at the same length. Mask construction is the dominant cost of the sparse attention forward pass: it accounts for $82\%$ of the attention time, split into pairwise-distance computation ($58\%$), masked fill ($13\%$), and bias addition ($13\%$).

These measurements demonstrate where the sparse variants spend their time and confirm that the mask-based variant is the faster of the two sparse implementations: at $N = 256$, $K = 16$, mask-KNN ($97\,\mu\text{s}$) is more than $11\times$ faster than gather-KNN ($1084\,\mu\text{s}$). Since mask construction dominates the remaining cost, it is the natural target for further optimization. The dense FlashAttention baseline remains the fastest option at the small sequence lengths measured here, but the sparse variants extend the feasible range to larger $N$, where the dense baseline exhausts GPU memory. \pending{Note: these profiler numbers were measured on the RTX A500 with the legacy benchmark that excluded KNN precomputation cost and used the old \texttt{dense\_masked} class. The corrected H100 benchmark (job 3920627, \texttt{--with-knn}) gives different relative numbers: at $N=128$, dense masked is $0.199$\,ms, mask-KNN K=4 is $0.335$\,ms, gather-KNN K=4 is $0.400$\,ms, and dense Flash is $0.090$\,ms. The ranking changes at $N \geq 4096$ where mask-KNN and gather-KNN become faster than dense masked.}
```

## 3. Implementation Order

1. Update `report/abstract.tex` (line 8-9)
2. Update `report/argumentation.tex` (lines 58-72 and 83-102)
3. Update `report/evaluation.tex` (line 6)
4. Update `report/conclusion.tex` (lines 5, 7, 19-21)
5. Update `report/implementation.tex` (lines 45-47)
6. Commit and push

## 4. Acceptance Criteria

- [ ] All five tex files updated with the new text
- [ ] No remaining claims of "mask-KNN is faster at cell-tracking scale" or "crossover at N≈2000"
- [ ] All speedup claims reference the corrected H100 benchmark (job 3920627)
- [ ] dense_flash is consistently flagged as unrealistic (no mask → FlashAttention-2)
- [ ] Crossover at N≈4000 is mentioned where relevant
- [ ] Commit includes a clear message about the corrections
