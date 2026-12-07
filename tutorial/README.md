# LaTeX project of the tutorial "BLE angle-of-arrival with nested trust" (94 pages)

`pdflatex main.tex` (twice) rebuilds the 94-page PDF. The numbering is the one without the former Chapter 7 (Results of the angle
estimators): Chapters 1-11, Tables 1-32, Figures 1-45.

## What is LaTeX and what is not

| Pages | Content | Source |
|---|---|---|
| 1-4 | title page, abstract, contents | `legacy/legacy_pages.pdf` (pages 1-4), patched at PDF level |
| 5-7 (top) | Chapter 1, "How to read this tutorial" | `chapters/ch01.tex` (real LaTeX) |
| 7 (bottom) - 49 | Chapters 2-6 | `chapters/ch02.tex`-`ch06.tex`: LaTeX **regenerated from the final PDF** (text, equations, tables, boxes; figures are the files written by the code). The original LaTeX and Python sources were lost; the page starts match the final PDF |
| 50-57 | Chapter 7 (Uncertainty of the RFF estimator, formerly 8) | `chapters/ch07.tex`, regenerated from the final PDF in the same way |
| 58-87 | Chapters 8, 9, 10 (formerly 9, 10, 11) | `chapters/ch08.tex`, `ch09.tex`, `ch10.tex` (real LaTeX) |
| 88-94 | Chapter 11 (formerly 12) and the references | `chapters/ch11.tex` (real LaTeX) |

Chapters 2-7 were retyped from the final PDF. Table, figure and equation numbers and section references are written out by hand (as in the other chapters), `\PB` in the sources marks where a page of the original layout starts, so the page count (94) and the page breaks equal the final PDF. Only pages 7-8 wrap a few lines differently.
All data figures (2-45) are files written by the code (`results/figures/`, copied to `figures/`), and the numbers in the text and tables are the code's (V1.1.1: RFF seed 0, time-block fold k = the k-th time block of every (position, anchor) pair). Figure 1 is TikZ (`figures/fig1a.pdf`, `fig1b.pdf`). `legacy/legacy_pages.pdf` is used only for pages 1-4.

## Build

* Needs TeX Live with: `geometry amsmath amssymb bm graphicx booktabs tcolorbox(most) colortbl needspace float longtable tikz enumitem pdfpages`.
* `make` (or `pdflatex main.tex` twice). `figures/fig1b.pdf` is the compiled TikZ of Figure 1(b); `make fig1b` rebuilds it from `figures/fig1b.tex`.
* Page size is A4 (595.276 x 841.89 bp). The text block (464.876 x 719.89 pt) and the footer position are the same as in the standalone builds
  that produced the shipped PDF; counters (`page`, `section`, `equation`, `table`) are set in `main.tex` at the start of each block.

## Things to know

* Only pages 1-4 (title, abstract, contents) are PDF pages (`pdfpages`); their contents list is static and `main.pdf` has no clickable outline.
* The figure files in `figures/` are copies of `results/figures/` (renamed with the tutorial numbers: `fig24.png`, `fig_opt_los.png`, `fig37_map.png`, ...);
  `tests/test_tutorial_matches_code.py::test_tutorial_figures_are_code_output` lists the pairs and checks they are equal.
  After `python main.py all`, copy changed figures before `make`.
* Tables and figure numbers are typed in the text (not LaTeX counters), except `equation` and the reference list. If you add or remove a table or
  figure, renumber by hand and check with the cross-reference list in `chapters/`.
* References [1]-[39] are in `chapters/ch11.tex` (`thebibliography`); Chapters 8-10 cite [32]-[39] and need the second `pdflatex` pass.
