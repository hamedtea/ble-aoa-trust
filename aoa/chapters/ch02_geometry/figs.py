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


TEAL_D, MAGT, ORG = "#1F6F78", "#C2185B", "#E67E00"


def _arrow(ax, p0, p1, col="k", lw=1.6, ms=12):
    from matplotlib.patches import FancyArrowPatch
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=ms, color=col, lw=lw, shrinkA=0, shrinkB=0))


def fig2(cfg):
    """Worked example: tag (0, 0) seen by anchor .102 at (1.763, 0) m, h = 2.6 m."""
    plt = apply(9); h = 2.6; xa = SIDE; az = deg(np.arctan2(xa, h))
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
    a = ax[0]
    a.plot([0, SIDE, SIDE, 0, 0], [0, 0, SIDE, SIDE, 0], c="#BBBBBB", lw=1)
    for k, (nm, (x, y)) in ANCHOR_XY.items():
        a.plot(y, x, "^", c=TEAL_D, ms=10); a.text(y, x + (.13 if x > 1 else -.2), f"{nm} ({x:.2f}, {y:.2f})", ha="center", fontsize=8)
    a.plot(0, 0, "o", c=MAGT, ms=11); a.text(.02, .1, "tag", color=MAGT, ha="right", fontsize=8); _arrow(a, (0, SIDE), (0, .06))
    a.text(.05, 1.0, "Δx = 1.763 m (south)\nΔy = 0", ha="right", fontsize=8)
    a.set_xlim(2.9, -.6); a.set_ylim(-.6, 2.35); a.set_aspect("equal"); a.grid(alpha=.3)
    a.set_xlabel("y (m), west to the left"); a.set_ylabel("x (m), north up"); a.set_title("(a) room frame, top view\naz > 0 towards south, el > 0 towards east", fontsize=9, fontweight="bold")
    a = ax[1]
    a.axhline(h, c="#444", lw=2, xmin=.1, xmax=.85); a.text(-.25, h + .05, "ceiling", fontsize=8); a.axhline(0, c="#999", lw=1, xmin=.1, xmax=.85); a.text(.3, .08, "floor (tag plane)", fontsize=8)
    a.plot([0, xa], [0, h], "k-", lw=1.5); a.plot([xa, xa], [0, h], "k--", lw=1.2); a.plot(xa, h, "^", c=TEAL_D, ms=10); a.plot(0, 0, "o", c=MAGT, ms=10)
    t = np.linspace(0, np.radians(az), 30); r = .7; a.plot(xa - r * np.sin(t), h - r * np.cos(t), c=ORG, lw=2)
    a.text(xa + .05, h - .65, f"az = {az:.1f}°", color=ORG, fontweight="bold"); a.text(xa + .05, 1.3, "h = 2.6 m", fontsize=8); a.text(xa - .05, .75, "boresight\n(down)", ha="right", fontsize=8)
    a.text(0, 3.0, "south", fontsize=8, color="#555"); a.text(2.1, 3.0, "north", fontsize=8, color="#555")
    a.text(1.1, -.32, "az = atan2(x$_a$ − x$_t$, h) = atan2(1.763, 2.6)", ha="center", fontsize=8)
    a.set_xlim(-.35, 3.2); a.set_ylim(-.5, 3.3); a.set_aspect("equal"); a.grid(alpha=.3); a.set_xlabel("x (m), north to the right"); a.set_ylabel("z (m)"); a.set_title("(b) x–z plane: azimuth", fontsize=9, fontweight="bold")
    a = ax[2]
    a.axhline(h, c="#444", lw=2, xmin=.1, xmax=.85); a.axhline(0, c="#999", lw=1, xmin=.1, xmax=.85); a.plot([0, 0], [0, h], "k-", lw=1.5); a.plot(0, h, "^", c=TEAL_D, ms=10); a.plot(0, 0, "o", c=MAGT, ms=10)
    a.text(.1, 1.4, "same y for tag and anchor:\nray vertical, el = 0°", ha="right", fontsize=8); a.text(2.4, 3.0, "west", fontsize=8, color="#555"); a.text(.0, 3.0, "east", fontsize=8, color="#555")
    a.text(1.0, -.32, "el = asin((y$_a$ − y$_t$)/L) = asin(0) = 0", ha="center", fontsize=8)
    a.set_xlim(2.5, -.35); a.set_ylim(-.5, 3.3); a.set_aspect("equal"); a.grid(alpha=.3); a.set_xlabel("y (m), west to the left"); a.set_ylabel("z (m)"); a.set_title("(c) y–z plane: elevation", fontsize=9, fontweight="bold")
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig02_worked_example.png", dpi=150, bbox_inches="tight"); plt.close(fig)


def fig3(cfg, d):
    """Room frame (top view): anchors at the corners of the 1.763 m square, x north up, y west to the left."""
    plt = apply(11); fig, ax = plt.subplots(figsize=(6.2, 4.6))
    ax.add_patch(plt.Rectangle((0, 0), SIDE, SIDE, fc="#F0F0F0", ec="k", lw=1))
    for k, (nm, (x, y)) in ANCHOR_XY.items():
        ax.plot(y, x, "o", c="#004D40", ms=9, zorder=3)
        ax.text(y, x + (.14 if x > 1 else -.24), f"{nm} ({x:.2f}, {y:.2f})" + (" origin" if nm == ".103" else ""), ha="center", fontsize=10)
    ax.plot(SIDE / 2, SIDE / 2, "o", c=ORG, ms=9); ax.text(SIDE / 2, SIDE / 2 - .2, "tag (floor)", ha="center")
    _arrow(ax, (0, 0), (0, 2.25), col="#B71C1C"); ax.text(0, 2.32, "+x north", color="#B71C1C", ha="center", fontsize=12)
    _arrow(ax, (-.0, 0), (-0.0, 0), col="#B71C1C")
    ax.set_xlim(2.5, -1.0); ax.set_ylim(-.45, 2.5)
    _arrow(ax, (0, 0), (2.25, 0), col="#B71C1C"); ax.text(2.3, 0, "+y west", color="#B71C1C", ha="right", va="center", fontsize=12)
    ax.text(-.15, .9, "az positive\ntowards south\n\nel positive\ntowards east", fontsize=10)
    ax.set_aspect("equal"); ax.axis("off")
    fig.savefig(outdir(cfg) / "fig03_room_frame.png", dpi=150, bbox_inches="tight"); plt.close(fig)


def fig4(cfg):
    """Board frame B: (a) front view of the ANT-B10 patches with the offsets d_y, d_z; (b) azimuth; (c) elevation."""
    from aoa.preprocess.geometry import ANT_DY, ANT_DZ
    plt = apply(10); fig, ax = plt.subplots(1, 3, figsize=(14, 4.2), gridspec_kw=dict(width_ratios=[1.2, 1, 1]))
    a = ax[0]; s = 1.0
    for k in range(8):
        y, z = ANT_DY[k] / ANT_DY.max() * 2, ANT_DZ[k] / -ANT_DZ.min() * 2
        a.add_patch(plt.Rectangle((y - .4, z - .4), .8, .8, fc="#D9EEEC", ec=TEAL_D)); a.text(y, z, f"$A_{k + 1}$", ha="center", va="center", fontsize=12)
    a.text(1, -1, "empty", ha="center", va="center", color="grey")
    _arrow(a, (-.9, -2.6), (.4, -2.6), col=ORG); a.text(.5, -2.6, "$d_y$ offsets", color=ORG, va="center")
    _arrow(a, (-.9, -2.6), (-.9, -1.4), col=ORG); a.text(-.9, -1.25, "$d_z$", color=ORG, ha="center")
    a.text(1, .75, "(a) Front view", ha="center", fontweight="bold", fontsize=12); a.set_xlim(-1.2, 2.6); a.set_ylim(-3, 1.1); a.set_aspect("equal"); a.axis("off")
    for a, lab, sgn, txt, ang in ((ax[1], "$y_B$", -1, "az > 0 towards $-y_B$ (left)", "az"), (ax[2], "$z_B$", 1, "el > 0 towards $+z_B$", "el")):
        a.plot([-1, 1], [0, 0], c="#BBBBBB", lw=6); a.text(-1.1, 0, "board", ha="right", va="center", color="grey")
        _arrow(a, (0, 0), (1.3, 0), col="#1A237E"); a.text(1.35, 0, lab, color="#1A237E", va="center", fontsize=12)
        _arrow(a, (0, 0), (0, -1.6), col="#1A237E"); a.text(0, -1.8, "$x_B$", color="#1A237E", ha="center", fontsize=12)
        th = np.radians(35); _arrow(a, (0, 0), (sgn * 1.4 * np.sin(th), -1.4 * np.cos(th)), col="#B71C1C"); a.text(sgn * 1.55 * np.sin(th), -1.55 * np.cos(th), "tag", color="#B71C1C", ha="center")
        t = np.linspace(0, th, 20); a.plot(sgn * .6 * np.sin(t), -.6 * np.cos(t), c="#B71C1C"); a.text(sgn * .45 * np.sin(th / 2) + sgn * .12, -.75, ang, color="#B71C1C", ha="center")
        a.text(0, -2.25, txt, ha="center"); a.set_xlim(-1.8, 1.8); a.set_ylim(-2.5, .7); a.set_aspect("equal"); a.axis("off")
    ax[1].set_title("(b) Azimuth", fontweight="bold", fontsize=12); ax[2].set_title("(c) Elevation", fontweight="bold", fontsize=12)
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig04_board_frame.png", dpi=150, bbox_inches="tight"); plt.close(fig)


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
