"""Chapter 6: Figure 24 (the three protocols), Figure 25 (error CDFs per protocol) and Figure 26 (LOPO error against angle novelty)."""
import numpy as np
from aoa.viz.style import apply, outdir
from aoa.common.metrics import angle_error_deg, cdf
from .tables import METHODS, get, table14

BLUE, ORANGE = "#4C78A8", "#F58518"
COL = dict(rbf="#E07B00", rff="#C2185B", music="#5E35B1", pdda="#2CA02C")
NAMES = dict(rbf="RBF", rff="RFF", music="MUSIC", pdda="PDDA")


def fig24(cfg, d, F, E):
    plt = apply(11)
    pair = d["gx"] * 30 + d["gy"] * 10 + d["anc"]
    keys = sorted(set(pair), key=lambda g: (g // 30, (g // 10) % 3, g % 10))
    fig = plt.figure(figsize=(14, 7.5))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.25, 1], hspace=0.38)
    for j, (proto, ttl, q) in enumerate((("rand5", "(a) random 5-fold", 0), ("time5", "(b) time-block 5-fold", 2), ("lopo", "(c) leave-one-position-out", 8))):
        ax = fig.add_subplot(gs[0, j])
        for r, g in enumerate(keys):
            i = np.where(pair == g)[0]
            i = i[np.argsort(d["ts"][i], kind="stable")]     # packets of the pair in time order (time stamps of the raw file)
            test = F[proto][i] == (q if proto != "lopo" else 8)
            ax.imshow(np.where(test, 1, 0)[None], aspect="auto", extent=(0, 1, r + 1, r), cmap=plt.matplotlib.colors.ListedColormap([BLUE, ORANGE]), vmin=0, vmax=1, interpolation="nearest")
        ax.set_ylim(len(keys), 0); ax.set_xticks([]); ax.set_title(ttl, loc="left", fontweight="bold")
        ax.set_xlabel("packets of the pair in time order →")
        if j == 0:
            ax.set_yticks(np.arange(len(keys)) + .5)
            ax.set_yticklabels([f".10{g % 10} ({d['tx'][pair == g][0]:.3f}, {d['ty'][pair == g][0]:.3f}) m" for g in keys], fontsize=8)
        else:
            ax.set_yticks([])
    ax = fig.add_subplot(gs[1, :])
    from .table_angle import constant_baseline
    cb = constant_baseline(d, F["lopo"])
    base = round(float(np.median(angle_error_deg(cb["az"], cb["el"], d["az"], d["el"])[2])), 1)
    x = np.arange(3); w = .2
    for k, (m, sub, c, sm) in enumerate((("rbf", "LOS", "#2E7D32", d["los"]), ("rbf", "NLOS", "#A5D6A7", ~d["los"]), ("rff", "LOS", "#C2185B", d["los"]), ("rff", "NLOS", "#F48FB1", ~d["los"]))):
        v = [np.median(angle_error_deg(*get(E, p, m), d["az"], d["el"])[2][sm]) for p in ("rand5", "time5", "lopo")]
        b = ax.bar(x + (k - 1.5) * w, v, w, color=c, label=f"{NAMES[m]} {sub}")
        for xi, vi in zip(x + (k - 1.5) * w, v):
            ax.text(xi, vi + .4, f"{vi:.1f}", ha="center", fontsize=9)
    ax.axhline(base, color="k", ls="--"); ax.text(-.45, base + .6, f"constant direction: {base}°", fontsize=9)
    ax.set_xticks(x); ax.set_xticklabels(["random 5-fold", "time-block 5-fold", "leave-one-position-out"]); ax.set_ylim(0, 30)
    ax.set_ylabel("median 2D angle error (deg)"); ax.legend(ncol=4, loc="upper center"); ax.grid(axis="y", alpha=.3)
    ax.set_title("(d) the same RBF and RFF models under the three protocols", loc="left", fontweight="bold")
    fig.savefig(outdir(cfg) / "fig24_protocols.png", dpi=130, bbox_inches="tight"); plt.close(fig)


def fig25(cfg, d, E):
    plt = apply(11)
    fig, axs = plt.subplots(2, 3, figsize=(15, 7), sharex=True, sharey=True)
    for i, (sub, sm) in enumerate((("LOS", d["los"]), ("NLOS", ~d["los"]))):
        for j, (proto, nm) in enumerate((("rand5", "Random 5-fold"), ("time5", "Time-block 5-fold"), ("lopo", "Leave-one-position-out"))):
            ax = axs[i, j]
            for m in ("rbf", "rff", "music", "pdda"):
                e = angle_error_deg(*get(E, proto, m), d["az"], d["el"])[2][sm]
                x, y = cdf(e)
                ax.plot(x, y, color=COL[m], lw=2.6 if m in ("rbf", "rff") else 1.8, ls="-" if m in ("rbf", "rff") else "--",
                        label=f"{NAMES[m]}: {np.median(e):.1f} / {np.quantile(e, .9):.1f}°")
            eu = np.hypot(d["est"][:, 0] - np.degrees(d["az"]), d["est"][:, 1] - np.degrees(d["el"]))[sm]; xu, yu = cdf(eu)
            ax.plot(xu, yu, color="#555555", lw=1.8, ls=":", label=f"u-blox est: {np.median(eu):.1f} / {np.quantile(eu, .9):.1f}°")
            ax.axhline(.5, color="grey", lw=.7); ax.axhline(.9, color="grey", lw=.7)
            ax.set_xlim(0, 90); ax.set_ylim(0, 1); ax.set_title(f"{sub}: {nm}", fontweight="bold"); ax.grid(alpha=.3)
            ax.legend(title="median / 90th pct", loc="lower right", fontsize=8.5)
            if j == 0: ax.set_ylabel("CDF")
            if i == 1: ax.set_xlabel("2D angle error (deg)")
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig25_cdf_protocols.png", dpi=130); plt.close(fig)


def fig26(cfg, d, E):
    plt = apply(12)
    rows = table14(d, E)
    fig, ax = plt.subplots(1, 1, figsize=(8, 5.5))
    for n, r in enumerate(rows, 1):
        for sub, c, mk in (("LOS", "#2E7D32", "o"), ("NLOS", "#D55E00", "s")):
            v = r[f"rbf_{sub}"]
            if v is not None:
                ax.scatter(r["nearest"], v, c=c, marker=mk, s=60); ax.annotate(str(n), (r["nearest"], v), textcoords="offset points", xytext=(5, 4), fontsize=8)
    ax.scatter([], [], c="#2E7D32", marker="o", label="LOS"); ax.scatter([], [], c="#D55E00", marker="s", label="NLOS"); ax.legend()
    ax.set_xlabel("angular distance of the true angle to the nearest training angle (deg)"); ax.set_ylabel("LOPO median 2D error, RBF (deg)"); ax.grid(alpha=.3)
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig26_novelty.png", dpi=130); plt.close(fig)
