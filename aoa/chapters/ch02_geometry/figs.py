"""Chapter 2: Table 1 (geometric reference per tag position and anchor), Table 2 (u-blox est_raw and filtered est against the geometry), Figures 2-6.

The filtered u-blox angle `est` (integer degrees) and the time stamps `ts` are in data/interim/pk.npz (rebuilt from the raw file)."""
import csv
import numpy as np
from aoa.viz.style import apply, outdir, ANCHOR_XY, SIDE
from aoa.common.metrics import cdf

deg = np.degrees


def load(cfg):
    return dict(np.load(cfg.path("interim", "pk.npz")))


def table1(cfg, d):
    pair = d["gx"] * 30 + d["gy"] * 10 + d["anc"]
    rows = []
    for g in np.unique(pair):
        m = pair == g
        i = np.where(m)[0][0]
        L = np.sqrt((d["ax"][i] - d["tx"][i]) ** 2 + (d["ay"][i] - d["ty"][i]) ** 2 + cfg["geometry"]["anchor_height_m"] ** 2)
        rows.append([f"({d['gx'][i]}, {d['gy'][i]})", round(d["tx"][i], 3), round(d["ty"][i], 3), f".10{d['anc'][i]}", f"({d['ax'][i]:.3f}, {d['ay'][i]:.3f})", round(deg(d["az"][i]), 1) + 0.0, round(deg(d["el"][i]), 1) + 0.0, round(L, 2), int((m & d["los"]).sum()), int((m & ~d["los"]).sum())])
    out = cfg.path("results") / "tables"; out.mkdir(parents=True, exist_ok=True)
    with open(out / "table01_geometry.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["tag_grid", "x_tr", "y_tr", "anchor", "anchor_xy", "az_geo", "el_geo", "L", "LOS", "NLOS"]); w.writerows(rows)


def ublox_err(d):
    return d["est_raw"][:, 0] - deg(d["az"]), d["est_raw"][:, 1] - deg(d["el"])   # est_raw is stored in degrees


def table2(cfg, d):
    rows = []
    for nm, m in (("LOS", d["los"]), ("NLOS", ~d["los"])):
        for lab, k in (("est raw", "est_raw"), ("filtered est", "est")):
            ea, ee = d[k][:, 0] - deg(d["az"]), d[k][:, 1] - deg(d["el"]); e2 = np.hypot(ea, ee)
            rows.append([f"{nm}, {lab}", round(float(np.median(np.abs(ea[m]))), 1), round(float(np.median(np.abs(ee[m]))), 1), round(float(np.median(e2[m])), 1), round(float(np.quantile(e2[m], .9)), 1)])
    out = cfg.path("results") / "tables"
    with open(out / "table02_ublox.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["subset", "azimuth_median", "elevation_median", "2D_median", "2D_p90"]); w.writerows(rows)


def fig2(cfg):
    plt = apply(11); fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
    ax[0].plot([0, 1.763], [0, 0], "ko-"); ax[0].text(1.763, .05, "anchor .102\n(1.763, 0)"); ax[0].text(0, .05, "tag (0, 0)"); ax[0].annotate("", xy=(0, -.15), xytext=(1.763, -.15), arrowprops=dict(arrowstyle="<->")); ax[0].text(.6, -.3, "Δx = 1.763 m"); ax[0].set_ylim(-.5, .6); ax[0].set_title("top view"); ax[0].set_aspect("equal")
    ax[1].plot([0, 1.763], [0, 2.6], "r-"); ax[1].plot([1.763], [2.6], "ks"); ax[1].plot([0], [0], "go"); ax[1].set_title("side view: az = atan2(Δx, h) = 34.1°, h = 2.6 m"); ax[1].set_xlabel("Δx (m)"); ax[1].set_ylabel("z (m)")
    fig.savefig(outdir(cfg) / "fig02_worked_example.png", dpi=130, bbox_inches="tight"); plt.close(fig)


def fig3(cfg, d):
    plt = apply(11); fig, ax = plt.subplots(figsize=(5.6, 5.4))
    for a, (nm, (x, y)) in ANCHOR_XY.items():
        ax.plot(x, y, "s", c="#1F6F78", ms=12); ax.text(x + .05, y + .05, nm)
    P = np.unique(np.stack([d["tx"], d["ty"]], 1), axis=0); ax.plot(P[:, 0], P[:, 1], "o", c="#D55E00"); ax.set_xlabel("x north (m)"); ax.set_ylabel("y west (m)"); ax.set_aspect("equal"); ax.set_title("Room frame (top view)"); ax.grid(alpha=.3)
    fig.savefig(outdir(cfg) / "fig03_room_frame.png", dpi=130, bbox_inches="tight"); plt.close(fig)


def fig4(cfg):
    from aoa.preprocess.geometry import ANT_DY, ANT_DZ
    plt = apply(11); fig, ax = plt.subplots(figsize=(4.6, 4.6))
    ax.plot(ANT_DY * 1000, ANT_DZ * 1000, "s", c="#1F6F78", ms=18)
    for k in range(8): ax.text(ANT_DY[k] * 1000, ANT_DZ[k] * 1000, f"A{k+1}", ha="center", va="center", color="w", fontsize=8)
    ax.set_xlabel("yB (mm)"); ax.set_ylabel("zB (mm)"); ax.set_title("ANT-B10 front view, A1 = phase reference"); ax.set_aspect("equal")
    fig.savefig(outdir(cfg) / "fig04_board_frame.png", dpi=130, bbox_inches="tight"); plt.close(fig)


TEAL, ORANGE = "#1F6F78", "#D55E00"


def fig5(cfg, d):
    """Box plots of the est_raw error per (tag position, anchor) pair, as in the PDF: only the pairs present in each panel."""
    plt = apply(10); ea, ee = ublox_err(d); pair = d["gx"] * 30 + d["gy"] * 10 + d["anc"]
    fig, ax = plt.subplots(2, 2, figsize=(13, 7))
    for r, (e, nm) in enumerate(((ea, "Azimuth"), (ee, "Elevation"))):
        for c, (m, ttl, col) in enumerate(((d["los"], "LOS", TEAL), (~d["los"], "NLOS", ORANGE))):
            keys = np.unique(pair[m]); data = [e[(pair == g) & m] for g in keys]
            bp = ax[r, c].boxplot(data, showfliers=False, patch_artist=True, medianprops=dict(color="#E66100"))
            for b in bp["boxes"]:
                b.set(facecolor=col, alpha=.5)
            ax[r, c].axhline(0, c="k", lw=.7); ax[r, c].grid(axis="y", alpha=.3)
            ax[r, c].set_xticks(range(1, len(keys) + 1)); ax[r, c].set_xticklabels([f"({g // 30},{(g // 10) % 3})\n.10{g % 10}" for g in keys], fontsize=6)
            ax[r, c].set_title(f"{nm} error (u-blox − geometry), deg — {ttl}", fontsize=9)
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig05_ublox_error.png", dpi=130); plt.close(fig)


def fig6(cfg, d):
    """est_raw against the geometric angle, and CDFs of the 2D error of est_raw (solid) and the filtered est (dotted)."""
    plt = apply(11); fig, ax = plt.subplots(1, 3, figsize=(15, 4.6)); jit = np.random.default_rng(0).normal(0, .6, len(d["az"]))
    for i, (k, nm) in enumerate((("az", "Azimuth"), ("el", "Elevation"))):
        for m, col, lab in ((~d["los"], ORANGE, "NLOS"), (d["los"], TEAL, "LOS")):
            ax[i].scatter(deg(d[k])[m] + jit[m], d["est_raw"][m, i], s=2, c=col, alpha=.35, label=lab)
        ax[i].plot([-60, 60], [-60, 60], "k--", lw=.8); ax[i].set_title(nm); ax[i].legend(markerscale=4, fontsize=8)
        ax[i].set_xlabel(f"Geometric {nm.lower()} (deg)"); ax[i].set_ylabel(f"u-blox est_raw {nm.lower()} (deg)"); ax[i].grid(alpha=.3)
    for key, ls, tag in (("est_raw", "-", "est_raw"), ("est", ":", "est (filtered)")):
        e2 = np.hypot(d[key][:, 0] - deg(d["az"]), d[key][:, 1] - deg(d["el"]))
        for m, col, nm in ((d["los"], TEAL, "LOS"), (~d["los"], ORANGE, "NLOS")):
            x, y = cdf(e2[m]); ax[2].plot(x, y, color=col, ls=ls, label=f"{nm} {tag}")
    h, l = ax[2].get_legend_handles_labels(); order = [0, 2, 1, 3]
    ax[2].legend([h[j] for j in order], [l[j] for j in order], fontsize=8, loc="lower right")
    ax[2].set_xlim(0, 80); ax[2].set_xlabel("2D angle error (deg)"); ax[2].set_ylabel("CDF"); ax[2].set_title("2D angular error vs geometry"); ax[2].grid(alpha=.3)
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig06_ublox_vs_geometry.png", dpi=130); plt.close(fig)


def make(cfg):
    d = load(cfg); table1(cfg, d); table2(cfg, d); fig2(cfg); fig3(cfg, d); fig4(cfg); fig5(cfg, d); fig6(cfg, d)
