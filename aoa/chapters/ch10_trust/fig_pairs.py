"""Figures: estimates around each tag position, LOS / NLOS / mixed, two pages each -> fig_pairs.pdf (trust flag, method A, LOPO)
and fig_pairs_gated.pdf (valid / not valid of the gated scenario)."""
import numpy as np
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.lines import Line2D
from aoa.common import cache
from aoa.viz import style, maps

ORDER = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1), (2, 2)]


def _pages(cfg, fname, ctxs, labels, title, ctx_u):
    plt = style.apply(12, **{"axes.titlesize": 13, "axes.labelsize": 12, "xtick.labelsize": 10, "ytick.labelsize": 10})
    z = np.load(cfg.path("interim", "pk.npz"))
    gx, gy, anc = z["gx"], z["gy"], z["anc"]
    with PdfPages(style.outdir(cfg) / fname) as pdf:
        for pi, rows in enumerate((ORDER[:4], ORDER[4:])):
            fig, axs = plt.subplots(4, 3, figsize=(8.27, 11.0))
            for r, p in enumerate(rows):
                for c, ch in enumerate((True, False, None)):
                    maps.pair_panel(axs[r, c], p, ch, ctxs[ch], labels=labels)
                a, b = p
                al = sorted({style.ANCHOR_XY[c_][0] for c_ in set(anc[ctx_u & (gx == a) & (gy == b)])})
                axs[r, 0].set_ylabel("tag (%s, %s) m\nanchor %s\ny (m)" % (maps.fm(maps.M[a]), maps.fm(maps.M[b]), " + ".join(al)), fontsize=11.5)
                axs[r, 1].tick_params(labelleft=False); axs[r, 2].tick_params(labelleft=False)
            for c in range(3):
                axs[3, c].set_xlabel("x (m)")
            leg = [Line2D([], [], marker="o", ls="", color=style.GOOD, label=labels[0]), Line2D([], [], marker="o", ls="", color=style.BAD, label=labels[1]),
                   Line2D([], [], marker="*", ls="", color="k", ms=13, label="true tag position"), Line2D([], [], marker="^", ls="", color=style.ANCHOR, ms=11, label="anchor foot"),
                   Line2D([], [], marker="s", ls="", color="gray", mec="k", label="square: anchor .106 at (1.763, 1.763) m")]
            fig.legend(handles=leg, loc="lower center", ncol=5, frameon=False, fontsize=10.5, bbox_to_anchor=(0.5, 0.0), columnspacing=1.0, handletextpad=.3)
            fig.suptitle("%s — page %d of 2" % (title, pi + 1), fontsize=13, y=0.995)
            fig.tight_layout(rect=(0, 0.03, 1, 0.985), h_pad=0.9, w_pad=0.1)
            pdf.savefig(fig); plt.close(fig)


def make(cfg):
    z = np.load(cfg.path("interim", "pk.npz"))
    los = z["los"].astype(bool)
    base = dict(los=los, gx=z["gx"], gy=z["gy"], anc=z["anc"])
    d = cache.load_npz(cfg, "opt_mixed_lopo.npz")
    ctx = dict(base, xh=d["XH_A"], yh=d["YH_A"], tr=d["P_A"] >= d["T_A"], use=d["use"], err=10 * d["ERR"])
    _pages(cfg, "fig_pairs.pdf", {True: ctx, False: ctx, None: ctx}, ("trusted", "not trusted"), "Estimates around each tag position (mixed set, LOPO, method A)", ctx["use"])
    G = {k: cache.load_npz(cfg, f"gated_{k}_lopo.npz") for k in ("los", "nlos", "mixed")}
    gctx = {ch: dict(base, xh=d["XH_A"], yh=d["YH_A"], tr=G[k]["V"], use=G[k]["use"], err=10 * G["mixed"]["ERR"], show_valid_median=True)
            for ch, k in ((True, "los"), (False, "nlos"), (None, "mixed"))}
    _pages(cfg, "fig_pairs_gated.pdf", gctx, ("valid", "not valid"), "Valid and not valid estimates around each tag position (LOPO, gated scenario)", G["mixed"]["use"])
