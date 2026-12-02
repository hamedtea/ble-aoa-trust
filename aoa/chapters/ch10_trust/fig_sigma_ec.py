"""Figure: sigma-EC, share of under-confident / calibrated / over-confident estimates per protocol and subset -> fig_sigma_ec.png."""
from aoa.common import cache
from aoa.viz import style, bars


def make(cfg):
    plt = style.apply(15, **{"xtick.labelsize": 13.5, "ytick.labelsize": 14, "legend.fontsize": 13.5})
    R = {s: cache.load_json(cfg, f"sigma_ec_{s}.json") for s, _, _ in style.PROTO}
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.6), sharex=True, sharey=True)
    for ax, (s, nm, _) in zip(axs, style.PROTO):
        bars.share_bars(ax, R[s]); ax.set_title(nm); ax.set_xlabel("share of estimates (%)")
    bars.share_legend(fig)
    fig.tight_layout(rect=(0, 0, 1, 0.93), w_pad=1.2)
    fig.savefig(style.outdir(cfg) / "fig_sigma_ec.png", dpi=150)
