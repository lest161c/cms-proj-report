# Labbook Entry: Scaling Anomaly in Flex Attention (N=512 to N=1024)

**Date:** 2026-10-08
**Subject:** Observed jump from near-linear to quadratic scaling in `flex_spatial` benchmarks.

## Observation
In the `flex_spatial_results.csv` benchmarks, a significant discontinuity in scaling behavior occurs when transitioning from $N=512$ ($2^9$) to $N=1024$ ($2^{10}$). 

**Benchmark Data (flex_hard_ms):**
- $N=256 \rightarrow 512$: $\approx 1.78\times$ increase (0.081 $\rightarrow$ 0.1447 ms) — *Near-linear regime*
- $N=512 \rightarrow 1024$: $\approx 4.11\times$ increase (0.1447 $\rightarrow$ 0.5958 ms) — *Quadratic regime jump*

## Analysis & Root Cause
The scaling of the attention mechanism itself (the sparse computation) remains efficient, but the total execution time is dominated by the **mask construction pipeline**.

1.  **The Masking Bottleneck:** Profiling data indicates that **82% of the attention forward time** is dedicated to mask construction:
    - 58% Pairwise distance calculation ($O(N^2)$)
    - 13% Masked fill
    - 13% Bias addition
2.  **Complexity Crossover:** 
    - At lower $N$ ($\le 512$), the overhead of the $O(N^2)$ distance matrix and subsequent mask operations is relatively small compared to the total workload.
    - At $N=1024$, the quadratic growth of the pairwise distance calculation ($N^2$ elements) reaches a critical threshold where it becomes the primary driver of latency, effectively masking the efficiency of the sparse attention kernel.

## Conclusion
The "anomaly" is not a failure of the sparse attention mechanism, but rather the point where the **$O(N^2)$ complexity of the mask generation process** overtakes the $O(N)$ or $O(NK)$ scaling of the sparse attention computation. The scaling curve "jumps" because the dominant term in the complexity equation switches from the attention mechanism to the mask construction.

## Related Files
- `benchmark_attn/results/flex_spatial_results.csv`
- `REWORK_RESEARCH_NOTES.md` (Section 8: Profiling details)
