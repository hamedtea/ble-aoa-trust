"""Figure: where on the floor are the estimates trusted (LOS and NLOS, LOPO, method A) -> fig_map.png."""
import numpy as np
from aoa.common import cache
from aoa.viz import style, maps


def make(cfg):
    plt = style.apply(19, **{"xtick.labelsize": 17, "ytick.labelsize": 17})
    z = np.load(cfg.path("interim", "pk.npz"))
    d = cache.load_npz(cfg, "opt_mixed_lopo.npz")
    u, tr = d["use"], d["P_A"] >= d["T_A"]
    los = z["los"].astype(bool)
    fig, axs = plt.subplots(1, 2, figsize=(14.4, 8.3), dpi=100)
    for ax, (ch, nm) in zip(axs, ((True, "LOS"), (False, "NLOS"))):
        m = u & (los == ch)
        maps.overview(ax, d["XH_A"], d["YH_A"], tr, m, z["tx"], z["ty"], "%s: %d estimates, %.0f%% trusted" % (nm, m.sum(), 100 * tr[m].mean()), size=15)
    axs[0].set_ylabel("y (m)"); axs[1].tick_params(labelleft=False)
    maps.overview_legend(fig)
    fig.tight_layout(rect=(0, 0.095, 1, 1), w_pad=0.5)
    fig.savefig(style.outdir(cfg) / "fig_map.png", dpi=100)
