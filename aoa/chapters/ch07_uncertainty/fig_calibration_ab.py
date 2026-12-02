"""Figure: calibration of the angle sigma, raw vs methods A and B, three protocols (reliability, per-position 90 % coverage, sigma vs error).
Also writes results/tables/calibration_ab.csv."""
import csv
import numpy as np
from scipy.stats import spearmanr
from aoa.common import cache
from aoa.viz import style, coverage as vc
from .coverage import sigmas

deg = np.degrees


def make(cfg):
    plt = style.apply(15)
    d = np.load(cfg.path("interim", "pk.npz"))
    posn = d["gx"] * 3 + d["gy"]
    levels = np.linspace(0.05, 0.98, 24)
    q90 = -2 * np.log(0.1)
    LAB = {"raw": "Bayesian (raw)", "A": "A: global scale", "B": "B: learned"}
    fig, ax = plt.subplots(3, 3, figsize=(12, 9.0), dpi=100)
    rows = []
    M = {0: "0", 1: ".839", 2: "1.763"}
    for j, (k, nm, _) in enumerate(style.PROTO):
        p = dict(cache.load_npz(cfg, f"pred_{k}.npz"))
        eaz, eel = deg(p["az"] - d["az"]), deg(p["el"] - d["el"])
        e2 = np.hypot(eaz, eel)
        sg = {m: sigmas(p, m) for m in ("raw", "A", "B")}
        a = ax[0, j]; vc.diagonal(a)
        for m in sg:
            vc.nominal_vs_observed(a, (eaz / sg[m][0]) ** 2 + (eel / sg[m][1]) ** 2, levels, style.METHOD[m], LAB[m])
        a.axhline(.9, color="k", ls="--", lw=1.2); style.probability_ticks(a); a.set_title(nm); a.set_xlabel("nominal coverage"); a.set_ylabel("observed coverage" if j == 0 else "")
        a = ax[1, j]; order = sorted(set(posn)); w = .27
        for i, m in enumerate(sg):
            z2 = (eaz / sg[m][0]) ** 2 + (eel / sg[m][1]) ** 2
            a.bar(np.arange(len(order)) + (i - 1) * w, [(z2[posn == q] <= q90).mean() for q in order], w, color=style.METHOD[m], label=LAB[m])
        a.axhline(.9, color="k", ls="--"); a.set_xticks(range(len(order))); a.set_xticklabels(["(%s,%s)" % (M[q // 3], M[q % 3]) for q in order], rotation=60, ha="right", fontsize=10.5)
        a.set_yticks([0, .2, .4, .6, .8, 1]); a.set_yticklabels(["0", "0.2", "0.4", "0.6", "0.8", "1"]); a.set_ylim(0, 1.05); a.set_ylabel("90% coverage" if j == 0 else "")
        a = ax[2, j]
        for m in sg:
            s2 = np.hypot(*sg[m]); b = np.array_split(np.argsort(s2), 10)
            a.plot([np.median(s2[i]) for i in b], [np.median(e2[i]) for i in b], "o-", color=style.METHOD[m], lw=2, ms=5, label=LAB[m])
        a.plot([0, 50], [0, 50 * 1.18], "k--", lw=1); a.set_xlim(0, 45); a.set_ylim(0, 40); a.set_xticks([0, 15, 30, 45]); a.set_xlabel("predicted σ (deg)"); a.set_ylabel("median error (deg)" if j == 0 else "")
        for x in ax[:, j]:
            x.grid(alpha=.25)
        for m in sg:
            z2 = (eaz / sg[m][0]) ** 2 + (eel / sg[m][1]) ** 2; s2 = np.hypot(*sg[m])
            pc = [(z2[posn == q] <= q90).mean() for q in sorted(set(posn))]
            within = np.mean([spearmanr(s2[posn == q], e2[posn == q])[0] for q in sorted(set(posn))])
            rows.append((nm, m, np.median(s2), np.median(e2), (z2 <= q90).mean(), min(pc), max(pc), spearmanr(s2, e2)[0], within))
    h_, l_ = ax[0, 0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="upper center", ncol=3, frameon=False, fontsize=13.5, bbox_to_anchor=(0.5, 0.995))
    fig.tight_layout(w_pad=0.6, h_pad=1.0, rect=(0, 0, 1, 0.955))
    fig.savefig(style.outdir(cfg) / "fig_calibration_ab.png")
    t = cfg.path("results") / "tables"; t.mkdir(parents=True, exist_ok=True)
    with open(t / "calibration_ab.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["protocol", "method", "median_sigma_deg", "median_err_deg", "cov90", "min_pos_cov", "max_pos_cov", "spearman", "within_pos_spearman"]); w.writerows(rows)
