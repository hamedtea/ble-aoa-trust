"""Figures: trust flag per subset (rows: reliability, precision-recall, error CDF; columns: protocols) -> fig_trust_<subset>.png."""
import numpy as np
from aoa.common import cache
from aoa.viz import style, coverage as vc, cdf as vcdf


def make(cfg):
    plt = style.apply(15)
    C = style.METHOD
    for SUB, NM in (("los", "LOS"), ("nlos", "NLOS"), ("mixed", "mixed")):
        fig, ax = plt.subplots(3, 3, figsize=(12, 9.0), dpi=100)
        for i, (k, nm, _) in enumerate(style.PROTO):
            d = cache.load_npz(cfg, f"opt_{SUB}_{k}.npz")
            u = d["use"]; e = 10 * d["ERR"][u]; ql = 10 * d["QL"][u]; good = e <= ql
            a = ax[0, i]; vc.diagonal(a)
            for m in "AB":
                vc.decile_reliability(a, d["P_" + m][u], good, C[m], m, d["th_" + m])
            a.axhline(good.mean(), color="gray", ls=":", lw=1.5); a.axhline(.9, color="k", ls="--", lw=1.2); a.set_xlim(0, 1.02); a.set_ylim(0, 1.02)
            a.set_title(nm); a.set_xlabel("trust score $P$"); a.legend(frameon=False, loc="lower right", handlelength=1.6)
            if i == 0:
                a.set_ylabel("observed share good")
            a = ax[1, i]
            for m in "AB":
                p, t_ = d["P_" + m][u], d["T_" + m][u]
                grid = np.unique(np.quantile(p, np.linspace(0, .995, 250)))
                a.plot([good[p >= t].sum() / good.sum() for t in grid], [good[p >= t].mean() for t in grid], color=C[m], lw=2.4, label=m)
                tr = p >= t_
                a.plot(good[tr].sum() / good.sum(), good[tr].mean(), "*", color=C[m], ms=20, mec="k", mew=1.1)
            a.plot([], [], "*", color="w", mec="k", ms=15, label="selected")
            a.axhline(.9, color="k", ls="--", lw=1.2); a.axhline(good.mean(), color="gray", ls=":", lw=1.5); a.set_ylim(0.8, 1.03); a.set_xlim(0, 1.02)
            a.text(0.03, 0.08, "good: error ≤ %.1f–%.1f dm" % (ql.min(), ql.max()), transform=a.transAxes, va="bottom", ha="left", fontsize=12); a.set_xlabel("recall")
            a.legend(frameon=False, loc="lower left", bbox_to_anchor=(0.0, 0.17), ncol=3, handlelength=1.3, fontsize=11.5, columnspacing=0.9, handletextpad=0.5, borderaxespad=0.2)
            if i == 0:
                a.set_ylabel("precision")
            a = ax[2, i]
            vcdf.ecdf(a, e, color="k", ls="--", lw=2.2, label="all")
            for m in "AB":
                p, t_ = d["P_" + m][u], d["T_" + m][u]; tr = p >= t_
                for sel, ls, lab in ((tr, "-", "trusted"), (~tr, ":", "not trusted")):
                    if sel.sum() >= 30:
                        vcdf.ecdf(a, e[sel], from_zero=True, color=C[m], ls=ls, lw=2.4, label="%s %s" % (m, lab))
            a.axvline(np.median(ql), color="gray", ls=":", lw=1.5); a.axhline(.9, color="k", ls="--", lw=1.2); a.set_ylim(0, 1.02); a.set_xlim(0, 40)
            a.set_xticks([0, 10, 20, 30, 40]); a.set_xlabel("position error (dm)"); a.legend(frameon=False, loc="lower right", handlelength=1.8)
            if i == 0:
                a.set_ylabel("CDF")
            for r_ in (0, 1):
                style.probability_ticks(ax[r_, i], y=False)
            style.probability_ticks(ax[0, i], x=False); style.probability_ticks(ax[2, i], x=False)
            ax[1, i].set_yticks([.8, .85, .9, .95, 1]); ax[1, i].set_yticklabels(["0.8", "", "0.9", "", "1"])
            for x_ in ax[:, i]:
                x_.grid(alpha=.25)
            if i > 0:
                for r in range(3):
                    ax[r, i].tick_params(labelleft=False)
        fig.tight_layout(w_pad=0.6, h_pad=1.2)
        fig.savefig(style.outdir(cfg) / f"fig_trust_{SUB}.png")
        plt.close(fig)
