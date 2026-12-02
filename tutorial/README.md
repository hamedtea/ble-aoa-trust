# LaTeX project of the tutorial "BLE angle-of-arrival with nested trust" (94 pages)

`pdflatex main.tex` (twice) rebuilds the 94-page PDF. The numbering is the one without the former Chapter 7 (Results of the angle
estimators): Chapters 1-11, Tables 1-32, Figures 1-45.

## What is LaTeX and what is not

| Pages | Content | Source |
|---|---|---|
| 1-4 | title page, abstract, contents | `legacy/legacy_pages.pdf` (pages 1-4), patched at PDF level |
| 5-7 (top) | Chapter 1, "How to read this tutorial" | `chapters/ch01.tex` (real LaTeX) |
| 7 (bottom) - 49 | Chapters 2-6 | `chapters/ch02.tex`-`ch06.tex`: LaTeX **regenerated from the final PDF** (text, equations, tables, boxes; figures extracted from the PDF into `figures/`). The original LaTeX and Python sources were lost; the page starts match the final PDF |
| 50-57 | Chapter 7 (Uncertainty of the RFF estimator, formerly 8) | `chapters/ch07.tex`, regenerated from the final PDF in the same way |
| 58-87 | Chapters 8, 9, 10 (formerly 9, 10, 11) | `chapters/ch08.tex`, `ch09.tex`, `ch10.tex` (real LaTeX) |
| 88-94 | Chapter 11 (formerly 12) and the references | `chapters/ch11.tex` (real LaTeX) |

Chapters 2-7 were retyped from the final PDF. Table, figure and equation numbers and section references are written out by hand (as in the other chapters), `\PB` in the sources marks where a page of the original layout starts, so the page count (94) and the page breaks equal the final PDF. Only pages 7-8 wrap a few lines differently.
Figures 2-27 are the images extracted from the final PDF (`figures/`), not regenerated from data; `legacy/legacy_pages.pdf` is now used only for pages 1-4.

## Build

* Needs TeX Live with: `geometry amsmath amssymb bm graphicx booktabs tcolorbox(most) colortbl needspace float longtable tikz enumitem pdfpages`.
* `make` (or `pdflatex main.tex` twice). `figures/fig1b.pdf` is the compiled TikZ of Figure 1(b); `make fig1b` rebuilds it from `figures/fig1b.tex`.
* Page size is A4 (595.276 x 841.89 bp). The text block (464.876 x 719.89 pt) and the footer position are the same as in the standalone builds
  that produced the shipped PDF; counters (`page`, `section`, `equation`, `table`) are set in `main.tex` at the start of each block.

## Things to know

* Chapters 2-7 are PDF pages (included with `pdfpages`). Text, equations and figures there cannot be edited; the build only reproduces them.
  Links (cross-references, contents) of the included pages are not carried over by `pdfpages`, so `main.pdf` has no clickable contents or
  outline. The delivered `tutorial_aoa_ch10_nested_trust.pdf` was assembled at PDF level and keeps them.
* Figures 28-32 and 37 of the LaTeX chapters are raster or PDF files in `figures/` (renamed with the new numbers: `fig28.png`, ... `fig37_map.png`);
  they are produced by `ble-aoa-trust_v0` (`results/figures/`) or are the archived originals.
* Tables and figure numbers are typed in the text (not LaTeX counters), except `equation` and the reference list. If you add or remove a table or
  figure, renumber by hand and check with the cross-reference list in `chapters/`.
* References [1]-[39] are in `chapters/ch11.tex` (`thebibliography`); Chapters 8-10 cite [32]-[39] and need the second `pdflatex` pass.
