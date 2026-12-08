"""Matplotlib style shared by all figures (Inter if installed, DejaVu Sans otherwise) and the colour constants."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

METHOD = {"A": "#0072B2", "B": "#CC0066", "raw": "#9E9E9E"}
PROTO = [("rand5", "Random 5-fold", "#0072B2"), ("time5", "Time-block 5-fold", "#009E73"), ("lopo", "LOPO", "#D55E00")]
GOOD, BAD, ANCHOR = "#2E7D32", "#D32F2F", "#1F6F78"
ANCHOR_XY = {2: (".102", (1.763, 0)), 3: (".103", (0, 0)), 4: (".104", (0, 1.763)), 6: (".106", (1.763, 1.763))}
SIDE = 1.763


def apply(size=15, **extra):
    fam = "Inter" if any(f.name == "Inter" for f in font_manager.fontManager.ttflist) else "DejaVu Sans"
    plt.rcParams.update({"font.family": [fam, "DejaVu Sans"], "font.size": size, "axes.labelsize": size, "axes.titlesize": size + 1,
                         "xtick.labelsize": size - 1.5, "ytick.labelsize": size - 1.5, "legend.fontsize": size - 2.5, "axes.linewidth": 1.1, **extra})
    return plt


def outdir(cfg):
    p = cfg.path("results") / "figures"
    p.mkdir(parents=True, exist_ok=True)
    return p


def probability_ticks(ax, x=True, y=True):
    t, l = [0, .2, .4, .6, .8, 1], ["0", ".2", ".4", ".6", ".8", "1"]
    if x:
        ax.set_xticks(t); ax.set_xticklabels(l)
    if y:
        ax.set_yticks(t); ax.set_yticklabels(["0", "0.2", "0.4", "0.6", "0.8", "1"])
