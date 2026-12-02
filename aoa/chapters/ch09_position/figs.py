"""Chapter 9: Figure 30 (side view), Figure 31 (bars of the position error), Figure 32 (CDFs of the position error, K = 10)."""
import numpy as np
from aoa.common import cache
from aoa.common.metrics import cdf
from aoa.viz.style import apply, outdir
from aoa.chapters.ch08_weighting.run import ESTS, WEIGHTS, SCEN

COL = {"equal": "#9E9E9E", "RFF-A": "#0072B2", "RFF-B": "#CC0066", "own": "#2E7D32"}


def fig30(cfg):
    plt = apply(12)
    fig, ax = plt.subplots(figsize=(6, 3.8))
    ax.plot([0, 3.2], [2.6, 2.6], "k-", lw=3); ax.text(.05, 2.72, "ceiling, anchor at 2.6 m")
    ax.plot([0, 3.2], [0, 0], color="#2E7D32", lw=3); ax.text(.05, .1, "tag plane, z = zt")
    ax.plot([.4, 2.4], [2.6, 0], "r-"); ax.plot([2.4], [0], "ro"); ax.text(2.45, .15, "tag (x, y)")
    ax.annotate("", xy=(.4, 0), xytext=(.4, 2.6), arrowprops=dict(arrowstyle="<->")); ax.text(.45, 1.2, "h")
    ax.text(1.5, 1.5, "ray at (az, el)", rotation=-52, color="r"); ax.set_xlim(0, 3.3); ax.set_ylim(-.3, 3.1); ax.axis("off")
    fig.savefig(outdir(cfg) / "fig30_plane_side.png", dpi=130, bbox_inches="tight"); plt.close(fig)


def fig31(cfg, res):
    plt = apply(11)
    fig, ax = plt.subplots(2, 3, figsize=(15, 8), sharey="row")
    for r, K in enumerate((5, 10)):
        for c, sc in enumerate(SCEN):
            a = ax[r, c]
            for i, w in enumerate(WEIGHTS):
                x = np.arange(5) + (i - 1.5) * .2
                a.bar(x, [min(res[(k, w, sc, K)][0], 3) for k in ESTS], .2, color=COL[w], label=w)
                a.plot(x, [min(res[(k, w, sc, K)][1], 3) for k in ESTS], "o", color="k", ms=4)
            a.set_xticks(range(5)); a.set_xticklabels([k.upper() for k in ESTS]); a.set_ylim(0, 3.1); a.set_title(f"{sc}, K = {K}"); a.grid(axis="y", alpha=.3)
            if c == 0: a.set_ylabel("position error (m), capped at 3")
            if r == 0 and c == 0: a.legend(ncol=2)
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig31_position_bars.png", dpi=130); plt.close(fig)


def fig32(cfg):
    """CDFs need the per-draw errors: recomputed here for K = 10."""
    from . import run as r9
    from aoa.chapters.ch08_weighting import run as c8
    plt = apply(10)
    d = dict(np.load(cfg.path("interim", "pk.npz")))
    L = cache.load_npz(cfg, "est_lopo.npz"); P = dict(cache.load_npz(cfg, "pred_lopo.npz"))
    E = {f"{k}_{c}": L[f"{k}_{c}"] for k in ESTS for c in ("az", "el")}
    S = c8.packet_sigmas(cfg, d, E, P)
    h = cfg["geometry"]["anchor_height_m"]
    fig, ax = plt.subplots(3, 5, figsize=(17, 8), sharex=True, sharey=True)
    import aoa.chapters.ch09_position.position_fusion as pf
    from aoa.chapters.ch09_position.plane_position import floor_position
    los = d["los"].astype(bool); pos = d["gx"] * 3 + d["gy"]
    for j, k in enumerate(ESTS):
        a_, e_, x, y = floor_position(d["ax"], d["ay"], E[f"{k}_az"], E[f"{k}_el"], h); Pt = np.stack([x, y], 1)
        for w in WEIGHTS:
            Sig = None if w == "equal" else pf.covariances(a_, e_, *S[(k, w)], h)
            for i, sc in enumerate(SCEN):
                rng = np.random.default_rng(0); errs = []
                for q in np.unique(pos):
                    pools = []
                    for g in np.unique(d["anc"][pos == q]):
                        m = (pos == q) & (d["anc"] == g) & {"LOS": los, "NLOS": ~los, "mixed": np.ones_like(los)}[sc]
                        if m.sum(): pools.append(np.where(m)[0])
                    if not pools: continue
                    tx, ty = d["tx"][pos == q][0], d["ty"][pos == q][0]
                    for _ in range(200):
                        ix = np.concatenate([rng.choice(p, 10, replace=len(p) < 10) for p in pools])
                        f = pf.fuse(Pt[ix], None if Sig is None else Sig[ix]); errs.append(np.hypot(f[0] - tx, f[1] - ty))
                x_, y_ = cdf(np.array(errs)); ax[i, j].plot(x_, y_, color=COL[w], label=w)
        ax[0, j].set_title(k.upper())
    for i, sc in enumerate(SCEN): ax[i, 0].set_ylabel(f"{sc}\nCDF")
    for j in range(5): ax[2, j].set_xlabel("position error (m)"); ax[2, j].set_xlim(0, 3)
    ax[0, 0].legend(); fig.tight_layout(); fig.savefig(outdir(cfg) / "fig32_position_cdf.png", dpi=130); plt.close(fig)
