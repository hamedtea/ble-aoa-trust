"""Bar panels."""
import numpy as np
from matplotlib.patches import Patch

SIGMA_EC_COL = {"under": "#0072B2", "cal": "#DDDDDD", "over": "#D55E00"}


def share_bars(ax, R, subsets=(("los", "LOS"), ("nlos", "NLOS"), ("mixed", "mixed"))):
    """Stacked horizontal bars: under / calibrated / over share per subset. R[sub] = dict(n, under, cal, over)."""
    for k, (sub, _) in enumerate(subsets):
        r, n, y, x0 = R[sub], R[sub]["n"], 2 - k, 0
        for g in ("under", "cal", "over"):
            w = 100 * r[g] / n
            ax.barh(y, w, left=x0, color=SIGMA_EC_COL[g], height=0.62, edgecolor="white", linewidth=0.8)
            if g != "cal":
                if w >= 12:
                    ax.text(x0 + w / 2, y, "%d" % r[g], ha="center", va="center", color="white", fontsize=13, fontweight="bold")
                else:
                    ax.text(0 if g == "under" else 100, y + 0.36, "%d" % r[g], ha="left" if g == "under" else "right", va="bottom", color=SIGMA_EC_COL[g], fontsize=13, fontweight="bold")
            x0 += w
    ax.set_yticks([2, 1, 0]); ax.set_yticklabels(["%s\n(%d)" % (lab, R[s]["n"]) for s, lab in subsets]); ax.set_ylim(-0.6, 2.75)
    ax.set_xlim(0, 100); ax.set_xticks([0, 25, 50, 75, 100]); ax.spines[["top", "right"]].set_visible(False)


def share_legend(fig):
    fig.legend(handles=[Patch(color=SIGMA_EC_COL["under"], label=r"underconfident ($\zeta<1/\tau_\zeta$)"), Patch(color=SIGMA_EC_COL["cal"], label="calibrated"),
                        Patch(color=SIGMA_EC_COL["over"], label=r"overconfident ($\zeta>\tau_\zeta$)")], loc="upper center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 1.02))


def grouped(ax, x, series, width, **kw):
    """series: list of (values, color, label); bars side by side."""
    n = len(series)
    for k, (v, c, lab) in enumerate(series):
        ax.bar(x + (k - (n - 1) / 2) * width, v, width, color=c, label=lab, **kw)
