"""Chapter 8: Figure 28 (bars: median, dots: 95th percentile; K = 5 and 10) and Figure 29 (95th percentile, equal vs own sigma, K = 1, 5, 10)."""
import numpy as np
from aoa.viz.style import apply, outdir

ESTS = ["ols", "music", "pdda", "rbf", "rff"]
W = [("equal", "#9E9E9E"), ("RFF-A", "#0072B2"), ("RFF-B", "#CC0066"), ("own", "#2E7D32")]
SC = ["LOS", "NLOS", "mixed"]


def fig28(cfg, res):
    plt = apply(11)
    fig, ax = plt.subplots(2, 3, figsize=(15, 8), sharey="row")
    for r, K in enumerate((5, 10)):
        for c, sc in enumerate(SC):
            a = ax[r, c]
            med = {(k, w): res[(k, w, sc, K)] for k in ESTS for w, _ in W}
            for i, (w, col) in enumerate(W):
                x = np.arange(5) + (i - 1.5) * .2
                a.bar(x, [med[(k, w)][0] for k in ESTS], .2, color=col, label=w)
                a.plot(x, [med[(k, w)][1] for k in ESTS], "o", color="k", ms=4)
            best = [min(W, key=lambda t: med[(k, t[0])][0])[0] for k in ESTS]
            for j, k in enumerate(ESTS):
                i = [w for w, _ in W].index(best[j]); a.plot(j + (i - 1.5) * .2, med[(k, best[j])][0] + .8, "*", color="k", ms=9)
            a.set_xticks(range(5)); a.set_xticklabels([k.upper() for k in ESTS]); a.set_title(f"{sc}, K = {K}"); a.grid(axis="y", alpha=.3)
            if c == 0: a.set_ylabel("2D angle error (deg)")
            if r == 0 and c == 0: a.legend(ncol=2)
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig28_wae_bars.png", dpi=130); plt.close(fig)


def fig29(cfg, res):
    plt = apply(11)
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6), sharey=True)
    for c, sc in enumerate(SC):
        a = ax[c]
        for j, k in enumerate(ESTS):
            for w, ls in (("equal", "--"), ("own", "-")):
                a.plot([1, 5, 10], [res[(k, w, sc, K)][1] for K in (1, 5, 10)], ls, marker="o", color=f"C{j}", label=f"{k.upper()} {w}" if c == 0 else None)
        a.set_xscale("log"); a.set_xticks([1, 5, 10]); a.set_xticklabels(["1", "5", "10"]); a.set_xlabel("packets per anchor K"); a.set_title(sc); a.grid(alpha=.3)
        if c == 0: a.set_ylabel("95th percentile 2D error (deg)"); a.legend(fontsize=7, ncol=2)
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig29_wae_p95.png", dpi=130); plt.close(fig)
