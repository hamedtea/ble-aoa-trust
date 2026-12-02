"""Figures of the gated scenario: fig_gated_main.png (yield, coverage, p95), fig_gated_combinations.png (gate combinations), fig_gated_cdf.png."""
import numpy as np
from aoa.common import cache
from aoa.viz import style, cdf as vcdf

SUBS = [("los", "LOS"), ("nlos", "NLOS"), ("mixed", "mixed")]


def make(cfg):
    plt = style.apply(13, **{"axes.labelsize": 13.5, "axes.titlesize": 14.5, "xtick.labelsize": 12.5, "ytick.labelsize": 12.5, "legend.fontsize": 12})
    S = style.PROTO
    R = {s: cache.load_json(cfg, f"gated_{s}.json") for s, _, _ in S}
    out = style.outdir(cfg)
    # main
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.6)); w = 0.26; x = np.arange(3)
    for k, (s, nm, c) in enumerate(S):
        ys = [100 * R[s][u]["final"]["yield_"] for u, _ in SUBS]
        axs[0].bar(x + (k - 1) * w, ys, w, color=c, label=nm)
        for xi, yv in zip(x + (k - 1) * w, ys):
            axs[0].text(xi, yv + 1.2, "%.0f" % yv, ha="center", fontsize=11)
        cv = [100 * R[s][u]["cov_qhat"] if R[s][u]["cov_qhat"] is not None else np.nan for u, _ in SUBS]
        axs[1].bar(x + (k - 1) * w, cv, w, color=c)
        for xi, yv in zip(x + (k - 1) * w, cv):
            axs[1].text(xi, yv + 0.6, "%.0f" % yv, ha="center", fontsize=11)
        axs[2].bar(x + (k - 1) * w, [R[s][u]["p95_all"] for u, _ in SUBS], w, color="#cfcfcf", edgecolor=c, linewidth=1.6)
        axs[2].bar(x + (k - 1) * w, [R[s][u]["final"]["p95"] for u, _ in SUBS], w * 0.55, color=c)
    axs[1].axhline(90, color="k", ls="--", lw=1.3, label="90% target"); axs[1].legend(frameon=False, loc="lower right", fontsize=11.5)
    axs[2].axhline(15, color="k", ls="--", lw=1.3); axs[2].text(2.45, 16.5, "τ_req = 15 dm", ha="right", fontsize=11.5)
    for a, t, yl in zip(axs, ["(a) Yield: share of packets reported as valid", "(b) Coverage of the valid set at q̂", "(c) 95th-percentile error, all vs valid"], ["% of packets", "% with error ≤ q̂", "dm"]):
        a.set_xticks(x); a.set_xticklabels([n for _, n in SUBS]); a.set_title(t, fontsize=13.5, loc="left"); a.set_ylabel(yl); a.spines[["top", "right"]].set_visible(False)
    axs[1].set_ylim(60, 104); axs[0].set_ylim(0, 100); axs[0].legend(frameon=False, loc="upper right", fontsize=11.5)
    fig.tight_layout(); fig.savefig(out / "fig_gated_main.png", dpi=150); plt.close(fig)
    # combinations
    comb = [("G1", "radius"), ("G2", "trust"), ("G3", "σ-EC"), ("G12", "radius+trust"), ("G13", "radius+σ-EC"), ("G23", "trust+σ-EC"), ("final", "all three")]
    cols = [(s, u) for s, _, _ in S for u, _ in SUBS]
    Y = np.array([[100 * R[s][u][k]["yield_"] for s, u in cols] for k, _ in comb])
    Pm = np.array([[100 * (R[s][u][k]["prec"] if R[s][u][k]["prec"] is not None else np.nan) for s, u in cols] for k, _ in comb])
    fig, axs = plt.subplots(1, 2, figsize=(13.2, 4.5), sharey=True)
    for a, M, ttl, cm, vm in ((axs[0], Y, "(a) Yield (% of packets)", "Blues", (0, 100)), (axs[1], Pm, "(b) Precision: share of valid packets with error ≤ 15 dm (%)", "Greens", (70, 100))):
        a.imshow(M, cmap=cm, vmin=vm[0], vmax=vm[1], aspect="auto")
        for i in range(M.shape[0]):
            for j in range(M.shape[1]):
                v = M[i, j]
                a.text(j, i, "–" if np.isnan(v) else "%.0f" % v, ha="center", va="center", fontsize=11.5, color="white" if (not np.isnan(v) and (v - vm[0]) / (vm[1] - vm[0]) > 0.6) else "#111")
        a.set_xticks(range(9)); a.set_xticklabels([u.upper() if u != "mixed" else "mix" for s, u in cols], fontsize=11.5)
        for g, (s, nm, c) in enumerate(S):
            a.text(g * 3 + 1, -0.95, nm.replace(" 5-fold", ""), ha="center", fontsize=12.5, color=c, fontweight="bold")
        for xl in (2.5, 5.5):
            a.axvline(xl, color="white", lw=4)
        a.set_title(ttl, fontsize=13.5, loc="left", pad=34); a.axhline(5.5, color="white", lw=4)
    axs[0].set_yticks(range(len(comb))); axs[0].set_yticklabels([n for _, n in comb])
    fig.tight_layout(); fig.savefig(out / "fig_gated_combinations.png", dpi=150); plt.close(fig)
    # cdf
    fig, axs = plt.subplots(3, 3, figsize=(12.5, 9.2), sharex=True, sharey=True)
    for j, (s, nm, c) in enumerate(S):
        for i, (u, un) in enumerate(SUBS):
            d = cache.load_npz(cfg, f"gated_{u}_{s}.npz"); use, V, E = d["use"], d["V"], 10 * d["ERR"]
            a, xs = axs[i, j], np.linspace(0, 40, 400)
            vcdf.step_cdf(a, E[use], xs, color="#9a9a9a", lw=2.2, label="all packets")
            if V.sum():
                vcdf.step_cdf(a, E[V], xs, color=c, lw=2.6, label="valid (n=%d, %.0f%%)" % (V.sum(), 100 * V.sum() / use.sum()))
                a.axvline(10 * np.nanmean(np.unique(d["QH"][V])), color=c, ls=":", lw=1.8)
            a.axvline(15, color="k", ls="--", lw=1.2); a.axhline(0.9, color="#bbbbbb", lw=0.9); a.set_xlim(0, 40); a.set_ylim(0, 1.02)
            a.spines[["top", "right"]].set_visible(False); a.legend(frameon=False, loc="lower right", fontsize=11)
            if i == 0:
                a.set_title(nm, fontsize=14.5)
            if j == 0:
                a.set_ylabel("%s\nCDF" % un)
            if i == 2:
                a.set_xlabel("position error (dm)")
    fig.tight_layout(); fig.savefig(out / "fig_gated_cdf.png", dpi=150); plt.close(fig)
