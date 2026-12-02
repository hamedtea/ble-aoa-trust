"""Floor maps: room frame, anchors, tag positions and estimates."""
import numpy as np
from matplotlib.lines import Line2D
from .style import GOOD, BAD, ANCHOR, ANCHOR_XY, SIDE

M = {0: 0.0, 1: 0.839, 2: 1.763}
fm = lambda v: "0" if v == 0 else "%.3f" % v


def room_frame(ax, color="k", lw=1.8):
    ax.plot([0, SIDE, SIDE, 0, 0], [0, 0, SIDE, SIDE, 0], "-", color=color, lw=lw, zorder=1)


def overview(ax, xh, yh, trusted, mask, tx, ty, title, size=15):
    """Trusted / not trusted estimates, anchors, true tag positions with their trusted share."""
    room_frame(ax)
    for t, col, zo in ((False, BAD, 2), (True, GOOD, 3)):
        mm = mask & (trusted == t)
        ax.scatter(xh[mm], yh[mm], s=15, c=col, alpha=.5, edgecolors="none", zorder=zo)
    for k, (nm, (a, b)) in ANCHOR_XY.items():
        ax.plot(a, b, "^", color=ANCHOR, ms=34, mec="w", mew=1.2, zorder=5)
        ax.text(a + (0.12 if a > 0 else -0.12), b + (0.12 if b > 0 else -0.2), nm, fontsize=size, color=ANCHOR, ha="left" if a > 0 else "right", zorder=6)
    for (a, b) in sorted({(round(a, 3), round(b, 3)) for a, b in zip(tx[mask], ty[mask])}):
        mp = mask & (np.abs(tx - a) < 1e-3) & (np.abs(ty - b) < 1e-3)
        ax.plot(a, b, "*", color="k", ms=22, mec="w", mew=1.2, zorder=7)
        ax.text(a, b - 0.26, "%.0f%%" % (100 * trusted[mp].mean()), fontsize=size + 1, ha="center", va="top", fontweight="bold", bbox=dict(fc="w", ec="none", alpha=.8, pad=1), zorder=8)
    ax.set_xlim(-1.4, 3.3); ax.set_ylim(-1.4, 3.3); ax.set_aspect("equal"); ax.grid(alpha=.25)
    ax.set_xticks([-1, 0, 1, 2, 3]); ax.set_yticks([-1, 0, 1, 2, 3]); ax.set_xlabel("x (m)"); ax.set_title(title)


def overview_legend(fig, labels=("trusted", "not trusted")):
    leg = [Line2D([], [], marker="o", ls="", color=GOOD, label=labels[0]), Line2D([], [], marker="o", ls="", color=BAD, label=labels[1]),
           Line2D([], [], marker="*", ls="", color="k", ms=15, label="true tag position (%% %s)" % labels[0]), Line2D([], [], marker="^", ls="", color=ANCHOR, ms=12, label="anchor")]
    fig.legend(handles=leg, loc="lower center", ncol=4, frameon=False, fontsize=16.5, bbox_to_anchor=(0.5, 0.005), columnspacing=1.4, handletextpad=.3)


def pair_panel(ax, p, ch, ctx, W=2.0, labels=("trusted", "not trusted")):
    """One tag position (gx, gy) with LOS (True) / NLOS (False) / both (None). ctx: dict with xh, yh, tr, use, los, gx, gy, anc, err."""
    a, b = p
    m = ctx["use"] & (ctx["gx"] == a) & (ctx["gy"] == b) & ((ctx["los"] == ch) if ch is not None else True)
    cx, cy = M[a], M[b]
    room_frame(ax, "gray", 1.2)
    ax.set_xlim(cx - W, cx + W); ax.set_ylim(cy - W, cy + W); ax.set_aspect("equal"); ax.grid(alpha=.25)
    ax.set_xticks(np.arange(np.ceil(cx - W), np.floor(cx + W) + 1)); ax.set_yticks(np.arange(np.ceil(cy - W), np.floor(cy + W) + 1))
    if m.sum() == 0:
        ax.text(0.5, 0.5, "no data", transform=ax.transAxes, ha="center", va="center", fontsize=14, color="gray")
        ax.set_title("NLOS\nno NLOS packets\n", fontsize=10)
        return
    ancs = sorted(set(ctx["anc"][m]))
    tr = ctx["tr"]
    for t, col, zo in ((False, BAD, 2), (True, GOOD, 3)):
        for k, ca in enumerate(ancs):
            mm = m & (tr == t) & (ctx["anc"] == ca)
            ax.scatter(ctx["xh"][mm], ctx["yh"][mm], s=14, c=col, alpha=.55, edgecolors="none" if k == 0 else "k", linewidths=.3, marker="o" if k == 0 else "s", zorder=zo)
    for ca in ancs:
        nm, (ax_, ay_) = ANCHOR_XY[ca]
        ax.plot(ax_, ay_, "^", color=ANCHOR, ms=16, mec="w", mew=1, zorder=5)
        ax.text(ax_, ay_ - 0.33 if ay_ == 0 else ay_ + 0.2, nm, color=ANCHOR, fontsize=11, ha="center", zorder=6)
    ax.plot(cx, cy, "*", color="k", ms=16, mec="w", mew=1, zorder=7)
    kind = {True: "LOS", False: "NLOS", None: "Mixed"}[ch]
    mv = np.median(ctx["err"][m & tr]) if (m & tr).sum() else float("nan")
    extra = "\nmedian %.1f dm (%s: %s)" % (np.median(ctx["err"][m]), labels[0], "–" if np.isnan(mv) else "%.1f" % mv) if ctx.get("show_valid_median") else "\nmedian %.1f dm" % np.median(ctx["err"][m])
    ax.set_title("%s\nn=%d · %.0f%% %s%s" % (kind, m.sum(), 100 * tr[m].mean(), labels[0], extra), fontsize=10)
