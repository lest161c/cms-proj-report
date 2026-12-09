# CMS Project Report

LaTeX source for the project report. The compiled artifact is tracked as
`main.pdf`.

## Build

```bash
make
# or directly:
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Requires `latexmk` and a LaTeX installation. Figures come from `figs/`;
logos and other vendored assets come from `assets/`.

## Layout

- `main.tex` — document entry point
- `evaluation.tex`, `methodology.tex`, `appendix.tex`, … — content sections
- `references.bib` — bibliography
- `figs/` — report figures and `.meta.json` provenance sidecars
- `assets/` — TUD logos and other vendored assets
- `Makefile`, `.latexmkrc` — build configuration

## Provenance

Figure data and most generator scripts live in the benchmarking repository
(`benchmark_attn/`, `benchmark_training/`, `benchmark_ssl/`, `curated/`).
See that repository's `REPRODUCIBILITY.md` for the artifact → figure map.
