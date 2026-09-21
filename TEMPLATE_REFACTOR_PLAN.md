# Template Migration Refactor Plan — TUD `research_assignment`

**Status:** plan (not yet executed)
**Scope:** structural / layout / tooling migration of the report to the TUD corporate-design
template. **Scientific content is NOT rewritten** (the `remarks_on_report.md` rework is
separately tracked in `REWORK_REPORT_TODOS.md` and already complete except
cluster-dependent `[DATA-MISSING]` items).

---

## 0. Source of truth (path correction)

The request references "`../template`". That path **does not exist**. The actual templates
live in `../presentation/template/tud_templates/`:

| Variant | Class | Structure |
|---|---|---|
| `research_assignment` | `tudscrartcl` (article) | title → TOC → sections → bib → appendix |
| `master_thesis` | `tudscrbook` (chapters) | frontmatter (title/declaration/abstract/acronyms) → chapters → bib → appendix |

**Decision (user-confirmed):** migrate to **`research_assignment`**
(`../presentation/template/tud_templates/research_assignment/`).
All references to "the template" below mean this variant.

---

## 1. Current state (inventory)

### 1.1 Document & build
| Aspect | Current state |
|---|---|
| Class | `article`, 10pt, a4paper, pdflatex (`% !TEX program = pdflatex`) |
| Bibliography | bibtex + `\bibliographystyle{ieeetr}` + `cite` package; `\nocite{*}` present (forces **all 24** entries into the bibliography; **7 are never cited**) |
| Cross-references | plain `\ref{}` (24 sites in build-relevant files), no `cleveref` |
| Fonts | default Computer/Latin Modern + OT1 cmtt font-shape warnings in log |
| Links | `hyperref` with `colorlinks=true` (blue/magenta/cyan) |
| Paragraphs | indented (no `parskip`) |
| TOC | **absent** |
| Title page | plain `\maketitle` (title/author/`\today`), no faculty/chair/subject/matriculation |
| Structure | abstract env → Introduction → Background and Related Work → Methodology → Implementation Details → Evaluation and Discussion → Conclusion and Perspectives → appendix → **Acknowledgment (after appendix!)** → bibliography |
| Content files | `abstract.tex`, `introduction.tex`, `background.tex`, `methodology.tex`, `implementation.tex`, `evaluation.tex` (inputs `argumentation.tex`), `conclusion.tex`, `appendix.tex` (242 lines, 7 sections) |
| Hierarchy | ~30 `\subsection`/`\subsubsection` in build-relevant files |
| Floats | **16 `[H]` placements** (12 appendix, 3 evaluation, 1 methodology); tables use `\resizebox{\textwidth}` in 3 cases; booktabs used throughout ✓ |
| Figures | 8 `\includegraphics` used (3 evaluation + 5 appendix); **23 PDFs + 15 SVGs in `resources/figures/`** → **15 figure PDFs unused** by the build |
| Build | `latexmk` via `.latexmkrc` (`$pdf_mode=1`, `$bibtex_use=2`); VS Code latex-workshop recipe "latexmk (pdflatex)" |
| Health | builds clean: 0 undefined citations/references, 2 overfull boxes (~58–61 pt), benign cmtt font-shape warnings, 24 pages |
| Bib | 24 entries (15 `@article`, 7 `@inproceedings`, 2 `@misc`); **all cited keys resolve** (no `?` refs) |

### 1.2 Environment
| Component | Status |
|---|---|
| TeX Live 2023 (Debian noble), `latexmk`, `pdflatex` | ✓ installed |
| `newpxtext`/`newpxmath`, `cleveref`, `csquotes`, `opensans`, `microtype`, `booktabs`, `subcaption` | ✓ installed |
| **`tudscrartcl.cls`** (tudscr bundle) | ✗ **missing** |
| **`biblatex.sty`** | ✗ **missing** |
| **`biber`** | ✗ **missing** (apt candidate `2.19-2` exists → matches TeX Live 2023's biblatex 3.19) |
| sudo | password **required** (no passwordless sudo → I cannot run `apt install`; user must execute one command) |

### 1.3 Repository state
- Branch `master`; **uncommitted WIP**: `appendix.tex`, `conclusion.tex`, `implementation.tex` (staged), `evaluation.tex`, `methodology.tex` (unstaged), deleted `docs/*.md`, modified `pngs/*`.
- `main.pdf` is gitignored (build artifact); `pngs/page-*.png` are **tracked, committed page renders** (24 PNGs matching the current 24-page PDF, committed 2026-08-20 in `fce6edc`).

### 1.4 Staleness verification (user-mandated before deletion)
Verified with repo-wide grep over `*.tex`, `*.md`, `*.json`, `*.rc`, `.latexmkrc`, `.vscode/`:

| Artifact | Verdict | Evidence |
|---|---|---|
| `old_scaffold/` (5 superseded tex files) | **stale → delete** | zero references anywhere; superseded by the reworked content files |
| `efficient_attention_math.tex` (5.6 KB) | **stale orphan → delete** | not `\input` by any build-relevant file (was included by `methodology.tex` per the old file map; current `methodology.tex` no longer inputs it) |
| `pngs/page-01..24.png` | **derived artifact → delete** | pure page renders of the PDF build (tracked, but regenerable); nothing references them; will be instantly stale after re-layout anyway |
| `references.bib` 7 uncited entries (`vaswani2017attention`, `khosla2020supervised`, `ulman2017cell`, `matula2015cell`, `moutakanni2025celldino`, `simeoni2025dinov3`, `hirata2025dynacl`) | **keep in bib, drop from PDF** | dropping `\nocite{*}` removes them from the bibliography; the `.bib` entries stay for potential future citation |
| 15 unused figure PDFs in `resources/figures/` | **keep** (see Ambiguity A4) | candidates for re-inclusion once `[DATA-MISSING]` figures are remeasured |

---

## 2. Future state (target definition)

Exactly the `research_assignment` template, populated with the existing content:

1. **Class:** `\documentclass[paper=a4, fontsize=11pt, english, numbers=noenddot, parskip=half, cdgeometry=symmetric, cd=barcolor, cdfont=false]{tudscrartcl}`
2. **Preamble packages** (template order): `inputenc`, `fontenc[T1]`, `babel`, `microtype`, `xspace`, `graphicx` (`\graphicspath{{assets/}}`), `etoolbox` + TUD-logo `\patchcmd` block, `amsmath/amssymb`, `newpxtext[nohelv]` + `newpxmath` + `\renewcommand{\sfdefault}{opensans-TLF}`, `booktabs`, `subcaption` + `captionsetup{font=small}`, `csquotes`, **`biblatex` (backend=biber, style=numeric, sorting=none)**, `hyperref[hidelinks]`, **`cleveref` (capitalise, noabbrev, nameinlink)**, plus report-specific **`enumitem`** (needed for existing `[noitemsep]` lists).
3. **Metadata:** `\faculty{Faculty of Computer Science}`, `\institute{}`, `\chair{Chair of Machine Learning for Spatial Understanding}`, `\subject{Research Assignment}`, `\title{Efficient sparse attention and self-supervised pretraining for transformer-based cell tracking}`, `\author{Leonard Starke}`, `\date{Matriculation number: \textlangle{}to be supplied\textrangle\\[0.5em]\today}`.
4. **Document skeleton:** `\maketitle` → `\tableofcontents` → `\clearpage` → abstract → sections → **Acknowledgment** (moved **before** the bibliography) → `\printbibliography[heading=bibintoc]` → `\clearpage` → `\appendix` → `appendix.tex`.
5. **Bibliography:** `references.bib` via `\addbibresource`; **cited works only (17 of 24)**; citation-order numbering (`sorting=none`).
6. **Cross-references:** all `\ref` → `cleveref` `\cref`.
7. **Assets:** TUD logos (`TUD-black/blue/white.pdf`) → `assets/`; content figures `resources/figures/*.pdf` → `figs/`.
8. **Build:** `Makefile` (copy from template: `latexmk -pdf`), updated `.latexmkrc`, updated `.gitignore` (`*.bcf`, `*.run.xml`), stale artifacts deleted.

---

## 3. Change list (precise)

| # | Change | Files | Type |
|---|---|---|---|
| C1 | Rewrite `main.tex` preamble: `article` → `tudscrartcl` + full template package set; drop `cite`, `float`, `hyphenat`, `xcolor` (only if unused elsewhere — verify `xcolor`), `hyperref` color setup → `hidelinks` | `main.tex` | rewrite |
| C2 | Typography: 10→11 pt, `parskip=half` (vertical paragraph spacing, no indent), Palatino body (`newpxtext/math`), Open Sans headings, `numbers=noenddot` | global | automatic |
| C3 | Title page: TUD CD metadata block + matriculation number; remove plain `\maketitle`/`\title`/`\date{\today}` | `main.tex` | rewrite |
| C4 | Add `\tableofcontents` + `\clearpage` after title | `main.tex` | add |
| C5 | Bibliography: `\bibliographystyle{ieeetr}`+`\bibliography{references}` → `\addbibresource{references.bib}` + `\printbibliography[heading=bibintoc]`; **delete `\nocite{*}`** (24 → 17 entries) | `main.tex` | rewrite |
| C6 | Move Acknowledgment from post-appendix to pre-bibliography; verify its text (currently credits "DeepSeek-V4" — factually suspicious, see A5) | `main.tex` | move |
| C7 | Copy `definitions.tex` from template; wire `\input{definitions}` (macros available; adopting `\eg`/`\ie`/`\etc` in prose is **optional**, non-blocking) | new file | add |
| C8 | Copy 3 TUD logo PDFs → `assets/`; add `etoolbox` logo-path patch block | new dir + `main.tex` | add |
| C9 | Move 23 figure PDFs (+SVGs) `resources/figures/` → `figs/`; set `\graphicspath{{assets/}{figs/}}` (logos via patch use `assets/`); update 8 `\includegraphics` paths if not covered by graphicspath | file moves | refactor |
| C10 | Floats: convert 16 `[H]` → `[tb]`/`[b]`/`[t]` per template guidance ("wide figures at top or bottom of a page"); expect reflow | appendix/evaluation/methodology | refactor |
| C11 | Cross-references: 24 `\ref` sites → `\cref` (careful: never write "Section~\cref{...}" — `\cref` already inserts the type word; mid-sentence lowercase contexts may need `\cref` vs `\Cref` review) | 7 content files | refactor |
| C12 | Keep `enumitem` (existing `[noitemsep]` lists) — add to preamble (not in template, safe with tudscr) | `main.tex` | add |
| C13 | Re-evaluate `hyphenat[htt]` + `\emergencystretch{3em}`: both are Computer Modern-era overfull hacks; template does not use them. Drop `\emergencystretch`; keep `hyphenat` only if `\texttt` hyphenation still needed under new fonts (test) | `main.tex` | decide+test |
| C14 | Build: new `Makefile`; `.latexmkrc` keep `$pdf_mode=1`, `$bibtex_use=2` (latexmk auto-detects biber via `.bcf`); add `$clean_ext` entries `bcf run.xml`; `.gitignore` add `*.bcf`, `*.run.xml`; `.vscode` clean fileTypes already covers them | build config | update |
| C15 | Delete stale artifacts (verified §1.4): `old_scaffold/`, `efficient_attention_math.tex`, `pngs/` | repo | delete |
| C16 | Appendix: keep `\section{}`-based structure (valid under `tudscrartcl`); ensure `\clearpage` before `\appendix` (fixes the "cropped into a box" remark class of issues) | `appendix.tex`/`main.tex` | verify |
| C17 | Check 3 `\resizebox` tables still fit at 11pt/parskip metrics; keep booktabs style | appendix | verify |

### Content-file diff guard
Mechanical conversions only (`\ref`→`\cref`, float specifiers). Any other diff in content
files during review = bug. This is the scope boundary against the separate scientific rework.

---

## 4. Hazards, problems, risks (ranked)

| ID | Hazard | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| H1 | `tudscrartcl.cls`, `biblatex`, `biber` missing; **no passwordless sudo** → I cannot install them | certain | **blocks everything** | user runs: `sudo apt install -y texlive-publishers biber`; verify `kpsewhich tudscrartcl.cls` + `biber --version`. Fallback (no sudo): vendor tudscr + biblatex from CTAN into `./texmf` + standalone biber binary + `TEXINPUTS`/`PATH` wiring (+1–2 h, fragile) |
| H2 | biber↔biblatex version skew (biber 2.19 must pair with biblatex 3.19) | low | broken bibliography | noble's TeX Live 2023 + apt biber 2.19 are matched; pin both to apt versions, no manual CTAN upgrades |
| H3 | Typography reflow: 11pt + parskip + Palatino grows the document (24 pp → est. **28–33 pp**); float pressure with `[tb]`, possible new overfull boxes | high | layout rework | budget the reflow loop (§5); if a hard page limit exists, see A7 (e.g. keep 10pt) |
| H4 | `cleveref` conversion mistakes: "Section~\cref{x}" double-naming, capitalization mid-sentence, parenthesized refs | medium | cosmetic errors, review churn | mechanical sed + full-log grep for `\cref` after "Section/Figure/Table"; manual pass over all 24 sites |
| H5 | biblatex parses `.bib` stricter than bibtex (field/entry quirks, `@misc` URL fields) | low–medium | build errors / broken entries | trial biber run; fix per-entry; all 24 entries are standard types (`@article/@inproceedings/@misc`) |
| H6 | Dropping `\nocite{*}` removes 7 entries from the printed bibliography | certain (intended) | content-visibility change | user-confirmed; note in commit message |
| H7 | Title page requires **matriculation number** (and exact `\subject` string) | certain | blocked title page | user supplies (A1); placeholder until then |
| H8 | Package interactions under tudscr (`float`, `enumitem`, `subcaption`, `\resizebox`) | low | build errors, odd spacing | early smoke build in P2 before content conversion; drop `float` if `[tb]` makes it unused |
| H9 | Open Sans headings require the class's font pipeline (`cdfont=false` + `\sfdefault=opensans-TLF`) — replicate template lines exactly, incl. logo `\patchcmd` | low | wrong heading font / missing logos | copy template preamble verbatim; only then diverge |
| H10 | `pngs/` deletion while git-tracked | low | none (history preserved) | `git rm -r pngs`; history intact |
| H11 | Uncommitted WIP mixing with refactor diff | certain | unreviewable changes | **P0: commit current WIP first**, then refactor on branch `refactor/tud-template` |
| H12 | Scope bleed: "helpful" content edits during migration | medium | uncontrolled diff | diff guard (§3) |
| H13 | `.latexmkrc` `$bibtex_use=2` with missing biber → confusing failures | low | debugging time | install + verify biber before first build |
| H14 | VS Code latex-workshop recipe pinned to pdflatex — fine (tudscr works with pdflatex); magic-root comment `% !TEX program = pdflatex` stays valid | low | none | no change needed |

---

## 5. Time investment

| Phase | Work | Estimate |
|---|---|---|
| P0 | Git snapshot (commit WIP, branch) | 15 min |
| P1 | Environment: user runs `apt install texlive-publishers biber`; verification + first template smoke build | 0.5–1.5 h *(+1–2 h if vendored fallback needed)* |
| P2 | Preamble/metadata/TOC port + assets/figs moves + smoke build with real content | 1–1.5 h |
| P3 | Bibliography migration (biblatex, cited-only) | 0.5–1 h |
| P4 | Content conversion: 24 `\cref` sites + 16 float placements + overfull/flow fixes | 2–4 h |
| P5 | Cleanup (stale artifacts, gitignore, Makefile, latexmkrc) | 0.5 h |
| P6 | QA loop (checklist §7), final build, commit | 1–2 h |
| **Total** | | **≈ 6.5–11.5 h (1–1.5 working days)** + user-decision latency (A1, A3, A4) |

---

## 6. Ambiguities & open decisions

| ID | Ambiguity | Recommendation |
|---|---|---|
| A1 | Title-page metadata: **matriculation number**, whether `\institute` should be filled, exact `\subject` string ("Research Assignment"?) | **user must supply**; placeholder until then |
| A2 | Keep current 6-section granularity vs collapse to the template's placeholder 4-part skeleton (Introduction/Methods/Results/Conclusion) | **keep current sections** — template titles are placeholders; current structure is richer and remark-approved |
| A3 | Table caption position: template `research_assignment` does **not** set `captions=tableheading` (current report: captions below tables) | keep captions below (consistent with current + template default) |
| A4 | 15 unused figure PDFs (`02,03,04,05,06,07,08,09,10,12`, `cnn_*`, `edge_probe_*`, `knn_tra_parity`) | **keep** — several correspond to `[DATA-MISSING]` re-measurement items that may be re-included; move to `figs/` unchanged |
| A5 | Acknowledgment credits "DeepSeek-V4 (deepseek/deepseek-v4-flash)" — verify this reflects actual tooling before it goes into the final title page-adjacent section | verify/rewrite with user |
| A6 | Adopt `definitions.tex` shorthand macros (`\eg`, `\ie`, `\etc`) in prose | optional; skip unless a pass is done anyway (risk of churn) |
| A7 | **Is there a page limit?** 11pt + parskip grows the document | if a limit exists, consider `fontsize=10pt` or tighter options — user decision |
| A8 | tudscr `abstract` environment styling (position/layout on first page) | resolve empirically in P2; cosmetic |

---

## 7. Execution order

```
P0  git: commit current WIP on master; create branch refactor/tud-template
P1  USER: sudo apt install -y texlive-publishers biber
    verify: kpsewhich tudscrartcl.cls && biber --version
P2  scaffold: copy definitions.tex + assets logos; move figures resources/figures → figs/;
    port main.tex (class, packages, metadata, TOC, skeleton); smoke build
P3  bibliography: addbibresource/printbibliography, drop \nocite{*}; biber run; fix entry quirks
P4  content files: \ref→\cref (24 sites); [H]→[tb] (16 floats); build loop until clean
P5  cleanup: git rm old_scaffold/ efficient_attention_math.tex pngs/; update .latexmkrc,
    .gitignore; add Makefile
P6  QA checklist (§8); merge or PR
```

Dependency notes: P2+ requires P1. P3–P5 are order-flexible. Deletions (P5) only after
P4 build is green, so stale files can still be consulted during conversion.

---

## 8. Verification checklist

- [ ] `kpsewhich tudscrartcl.cls`, `kpsewhich biblatex.sty`, `biber --version` succeed
- [ ] `latexmk` clean build: 0 errors, 0 undefined references/citations (`grep -i "undefined\|Citation.*undefined" main.log`)
- [ ] Title page: TUD CD header (logo, faculty/chair), matriculation number, subject
- [ ] TOC lists all sections + bibliography entry (`bibintoc`)
- [ ] Bibliography: 17 entries, citation-order numbering, no `?` refs
- [ ] `grep -c nocite main.tex` = 0
- [ ] No `[H]` floats remain (except deliberate exceptions, if any)
- [ ] Overfull boxes ≤ current baseline (2); investigate any > 5 pt
- [ ] `git diff` contains only mechanical conversions in content files (diff guard §3)
- [ ] Deleted: `old_scaffold/`, `efficient_attention_math.tex`, `pngs/` — build unaffected
- [ ] Page count recorded before/after; no page-limit violation (A7)

---

## 9. Explicitly out of scope

- Rewriting scientific content (remarks rework is tracked separately in `REWORK_REPORT_TODOS.md`)
- Figure regeneration / re-measurement (`[DATA-MISSING]` items, cluster-dependent)
- Multi-seed / hyperparameter experiments
- Adopting subfigure layouts or new figure designs
