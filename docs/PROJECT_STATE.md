> **Historical log.** Entries before the last section use the numbering of the earlier 95-page layout (Chapter 11 = trust, Chapter 12 = limitations). Since 2026-12-01 Chapter 7 is removed: see the last section for the current numbering (trust = Chapter 10, 94 pages).

# Tutorial state, 2026-11-30
- Deliverable: tutorial_aoa_ch11_nested_trust.pdf (84 pages). Chapter 11 = pp. 66-78 (sections 11.1-11.8); Chapter 12 starts p. 79.
- Sources: latex/ (one .tex per chapter, chapters 9-11 only), code/ch11_analysis (analysis), code/pdf_build (PDF assembly). See READMEs.
- Accepted analysis: nested trust flag under random/time-block/LOPO; label = 79% quantile of training error; thresholds on inner folds; errors in dm.
- Open: stale Chapter 12 text and tables, stage-2 parameter tables for Chapters 2-7 and 12, full LaTeX rebuild of chapters 1-8 and 12 (sources lost), Chapter 11 to-dos (tail bound, other estimators, particle filter, calibrated intervals, more tag positions).

## FREEZE (2026-12-01, by the user)
Chapter 11 sections 11.1-11.6 are FIXED: text, figures 34-39, tables 25-28, boxes. Do not edit them; log a conflict and ask. Sections 11.7 (sigma-EC and limits) and 11.8 (summary) are still open; Chapter 12 text is stale.
Files that implement the frozen sections: code/ch11_analysis (flags_opt, fig_opt2, fig_AB_cv2, plots_map4, plots_pairs, opt_*.npz), latex/chapters/ch11.tex lines up to \subsection{The $\sigma$-EC diagnostic...}, code/pdf_build/mk116_section11_6.py.
- 2026-12-01 (user request, exception to the 11.1-11.6 freeze): Table 27 "Thresholds of Chapter 11" (tau_q, t* A/B per protocol and data set) added at the end of 11.3; later tables renumbered: summary table = Table 28, per-position = Table 29, sigma-EC classes = Table 30. Figure 40 (sigma-EC counts) is in 11.7.

## 2026-12-01 Section 11.7 rewritten on the chi-square_2 reference (user request)
- zeta = p90(||e||)/(2.15 sigma_r), sigma_r = rms of the two axis sigmas; k = 1.19 kept. Old per-axis 1.645 version: ch11_rerun/plot_sigma_ec_perAxis.py, sigma_ec_<strat>.json, fig_sigma_ec_perAxis.png, ch9_11/c_pre_chi2.tex.
- New data: sigma_ec_chi2.py -> zec2_*.npy, sigma_ec_chi2c_<strat>.json (counts), sigma_ec_cond_chi2.json (Table 30). Figure 40 height 4.2 in. Per-axis vs chi2 classes agree for only 75-90% of estimates.
- PDF still 86 pages; chapter 11 build still 22 pages (N=22).
- 2026-12-01: isotonic-map idea box added in 11.7 after Eq. 70 (backup ch9_11/c_pre_iso.tex); Fig 40 now 12x3.6 in, 0.8 textwidth.
- 2026-12-01: isotonic box moved after Eq. 72 with references (backup ch9_11/c_pre_move.tex); Fig 40 width 0.66.
- 2026-12-01: IEEE numbered references [1]-[5] (thebibliography) at end of Chapter 11; N=23 in g3/cfg.py (cfg_22.py = previous); PDF 87 pages; Chapter 12 starts p82. Backup ch9_11/c_pre_bib.tex.
- 2026-12-01: Eqs 70-72 reordered: 70 sigma_C=kappa/2.15, 71 zeta=sigma_C/sigma_r, 72 flag (backup ch9_11/c_pre_eqorder.tex).
- 2026-12-01: sigma-EC tolerance k = sqrt(q.95/q.90) = 1.1406 (83-95% coverage band); Fig 40, Table 30 and 11.7 text rebuilt (backup ch9_11/c_pre_k114.tex; k=1.19 sensitivity in sigma_ec_k_sensitivity.json). PDF 87 pages.
- 2026-12-01: sigma-EC threshold renamed k -> tau_zeta (=1.14); Fig 40 enlarged (12x4.6 in, 0.96 textwidth); symbol table row added.
- 2026-12-01: paragraph 'Precision or recall?' added after Table 30 (backup ch9_11/c_pre_par.tex); per-class threshold for calibrated class untested.
- 2026-12-01: NEW 11.8 'Confidence-aware combination of flags for 2D localization' (idea, trust/sigma-EC definitions, good label g, Table 31 ways to fix tau, to-do box); Summary is now 11.9. N=24 (cfg_23.py = previous); PDF 88 pages, Chapter 12 starts p83. asm3c adds a second outline placeholder; asm7b adds TOC rows 11.8 and 11.9 (backup ch9_11/c_pre_118.tex).
- 2026-12-01: 11.8.1 'Gated best-case scenario' (idea + Figure 41 flow chart, plot_gated_flow.py; not computed). N=25 (cfg_24.py = previous); PDF 89 pages, Chapter 12 starts p84; asm3c adds a level-3 outline placeholder. Backup ch9_11/c_pre_1181.tex.
- 2026-12-01: gated scenario RUN (tau_req=15 dm, 90%): ch11_rerun/gated.py -> gated_<sub>_<strat>.npz/json, plot_gated.py -> Figs 42-44, Table 32 in 11.8.1; to-do box updated. N=27 (cfg_25.py = previous); PDF 91 pages, Chapter 12 starts p86. Backup ch9_11/c_pre_gated.tex. Findings: yield 71/57/22 (LOS), 44/12/3 (NLOS), 68/51/11 (mixed) for random/time/LOPO; qhat 4.2-9.6 dm; coverage 89-97% except NLOS time-block 80%; trust gate does the selecting at 15 dm.
- 2026-12-01: idea box 'Why the quantile level ceil((n+1)(1-alpha))/n' added in 11.8.1 after the training-phase paragraph; references [6]-[8] (Vovk 2005, Lei 2018, Angelopoulos 2021). PDF still 91 pages, N=27 (backup ch9_11/c_pre_conf.tex).
- 2026-12-01: 'ablation' renamed 'gate-combination analysis' in 11.8.1 text, Fig 41 and Fig 43 caption.
- 2026-12-01: wording 'ablation' -> 'gate combinations' (text, Fig 41, Fig 43 caption; image renamed fig_gated_combinations.png).
- 2026-12-01: Figure 45 (+continued): valid/not valid estimates per tag position, LOPO, LOS/NLOS/mixed columns (plots_pairs_gated.py -> fig_pairs_gated.pdf) + paragraph 'Where the gates act' in 11.8.1. N=29 (cfg_27.py = previous); PDF 93 pages, Chapter 12 starts p88. Backup ch9_11/c_pre_fig45.tex.
- 2026-12-01: removed Pitfall box, old Check-yourself box and Summary (old 11.9); new Check yourself after Fig 45 (questions on sigma_C, conformal level, gates, Fig 45). TOC/outline: asm7b no 11.9 row, asm3c pops old 'A flag' outline entry (backups g3/asm3c_pre_nosum.py, asm7b_pre_nosum.py; ch9_11/c_pre_chk.tex). PDF 93 pages, Chapter 12 starts p88. Section 11 now ends with 11.8 / 11.8.1.
- 2026-12-01: Chapter 12 rewritten in LaTeX (ch12/, latex/chapters/ch12.tex): 12.1 limitations, 12.2 checklist, 12.3 open tasks (all To-do boxes, Ch5/10/11), 12.4 repository structure (Fig 46, Table 33); removed FAQ, glossary, numbers note, report block, App A/B/C and Next steps; kept references [1]-[31] (cite links retargeted). '(Appendix B)' in 11.6 -> '(Chapter 10)'. Assembly: g3/asm12.py (u6c.pdf -> u7.pdf). PDF now 92 pages.
- 2026-12-01: 11.8 end: new todobox 'other ways to select or report packets than the gated best case' (5 gate variants, 6 other approaches); listed in 12.3; N=30; PDF 94 pages, Ch12 p89-94.
- 2026-12-01: Chapter 11 references [32]-[39] moved to the reference list at the end of Chapter 12 (hidden bibliography in c.tex with enumiv=31). N=29, PDF 93 pages.
- 2026-12-01: Table 25 rewritten as a grouped longtable covering all symbols of Chapter 11; goal paragraph updated (11.8). N=30, PDF 94 pages, Ch12 from p89.
- 2026-12-01: Table 25: row for sigma, sigma_A, sigma_B added.
- 2026-12-01: Chapter 1 + 'How to read' rewritten in LaTeX (ch1/, latex/chapters/ch01.tex): updated summary and numbers, Figure 1 now (a) original plan + (b) chain after development, 'Full analysis from the report' box removed, 1.1-1.4 kept (Eq. (1) unchanged). Replaces pp. 5-6 and top of p. 7 (asm13.py: u7.pdf -> u8.pdf; run after asm12). Chapter 2 start unchanged.
- 2026-12-01: Title-page abstract rewritten (very short; asm14.py: u8.pdf -> u9.pdf, run after asm13).
- 2026-12-01: Abstract extended with core topic and LOPO results.
- 2026-12-01: Abstract rewritten as continuous prose.
- 2026-12-01: Figure 1(b): band-to-band arrows made visible (thicker, longer final segment, larger heads).
- 2026-12-01: Figure 1(b): wider gaps between boxes so the in-band arrows are visible.
- 2026-12-01: Section 12.4 revised: main.py + preprocess/common/viz packages + one module group per chapter (ch02..ch11) with requires-DAG; Fig 46 redrawn, Table 33 (script mapping), new Table 34 (chapter dependencies). PDF 95 pages (Ch12 pp. 89-95).

## 2026-12-01 Chapter 7 (Results of the angle estimators, 7.1) removed (user request); numbering shifted
- Chapters 8-12 are now 7-11; Tables >=17 shift by -2 (old Tables 15, 16 removed), Figures >=28 by -1 (old Figure 27 removed); equations unchanged; pages after old p. 50 shift by -1: PDF 94 pages (was 95). Chapter 7 mentions on old pp. 32, 33, 47 now cite Table 12. Old Chapter 11 sections 11.1-11.6 (freeze) changed only in chapter/section/table/figure numbers (now 10.1-10.6, Tables 23-26, Figures 33-38).
- Repository: ch07_results removed (its median-error table now runs in the figures stage of ch06_protocols); ch08..ch11 renamed ch07_uncertainty, ch08_weighting [stub], ch09_position, ch10_trust; Table functions table25/table26/table30; manifest/README/LOST_CODE/tests updated.
- LaTeX project: tutorial_v3/latex_project (main.tex; real LaTeX for Chapter 1 and Chapters 8-11; legacy pages 1-4 and 7-57 through pdfpages).

## 2026-12-02: recovery from the PDF (V1 candidate)
- LaTeX of Chapters 2-7 regenerated from the final PDF (tutorial/chapters/ch02-ch07.tex; page starts match, 94 pages).
- Code of Chapters 2-9 re-implemented from the PDF and checked against its numbers (docs/RECOVERY_FROM_PDF.md; manifest/figures.yaml statuses implemented / partial / not_reproducible).
- Open: the filtered u-blox angle `est` and the raw I/Q samples are not in the repository (Table 2 filtered rows, Figure 7 a-b, Table 3, u-blox rows of Table 12); the frozen v0 RFF (16.8 / 23.0 deg) differs from the independent RFF (16.2 / 22.7 deg).
- 2026-12-02: V1.1.0 prepared: raw joblib read directly, filtered u-blox angle and time stamps in pk.npz, Table 2 / Table 12 u-blox rows / Fig 7 exact, RFF width 1/sqrt2 for Chapters 5-6, CHANGELOG added, versions bumped to 1.1.0.
- 2026-12-07: V1.1.1 released: RFF seed 0 for the whole tutorial, time-block folds = k-th time block of every (position, anchor) pair, every data figure drawn by the code, tutorial rebuilt from LaTeX (94 pages), requirements files added.
