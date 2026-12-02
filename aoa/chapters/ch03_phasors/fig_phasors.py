"""Chapter 3: Figure 8, the phasors of one typical LOS packet (packet 5354) against the plane wave at the true direction."""
import numpy as np
from aoa.viz.style import apply, outdir
from aoa.preprocess.geometry import steering

deg = np.degrees


def fig8(cfg, i=5354):
    plt = apply(11); d = dict(np.load(cfg.path("interim", "pk.npz")))
    a = steering(d["lam"][i:i + 1], d["az"][i:i + 1], d["el"][i:i + 1])[0]
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.8), subplot_kw=dict())
    for p, (c, nm) in enumerate((("C0", "V"), ("C3", "H"))):
        for k in range(8):
            ax[0].plot([0, d["Q"][i, p, k].real], [0, d["Q"][i, p, k].imag], c, lw=.9)
        ax[0].plot(d["Q"][i, p].real, d["Q"][i, p].imag, "o", c=c, label=nm)
    ax[0].plot(a.real, a.imag, "ks", mfc="none", label="plane wave"); ax[0].set_aspect("equal"); ax[0].legend(); ax[0].set_title("(a) unit phasors relative to A1")
    k = np.arange(1, 9)
    for p, (c, nm) in enumerate((("C0", "V"), ("C3", "H"))):
        ax[1].plot(k, deg(np.angle(d["Q"][i, p])), "o-", c=c, label=nm)
    ax[1].plot(k, deg(np.angle(a)), "ks--", mfc="none", label="plane wave"); ax[1].set_xlabel("antenna"); ax[1].set_ylabel("phase (deg)"); ax[1].legend(); ax[1].set_title("(b) phase")
    for p, c in enumerate(("C0", "C3")):
        ax[2].bar(k + (p - .5) * .4, deg(np.angle(d["Q"][i, p] * np.conj(a))), .4, color=c)
    ax[2].set_title("(c) phase error against the plane wave"); ax[2].set_xlabel("antenna")
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig08_packet_phasors.png", dpi=130); plt.close(fig)


def fig7c(cfg):
    plt = apply(11); d = np.load(cfg.path("interim", "pk.npz")); fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(d["om"], bins=60); ax.set_xlabel("omega (rad/sample)"); ax.set_title(f"CFO per packet: mean {d['om'].mean():.3f}, std {d['om'].std():.3f}")
    fig.savefig(outdir(cfg) / "fig07c_cfo_hist.png", dpi=130, bbox_inches="tight"); plt.close(fig)
