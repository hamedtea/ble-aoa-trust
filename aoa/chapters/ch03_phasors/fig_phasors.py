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


def fig7(cfg, i=2897):
    """Figure 7 (a, b, c, d): CFO estimation with Eq. (10). Needs the raw I/Q samples (data/raw/dfs_ipin2027.pkl)."""
    from pathlib import Path
    from aoa.preprocess.loader import load_raw, select_packets
    from aoa.preprocess.cfo import PAIRS, estimate_omega, derotate
    raw = Path(cfg["paths"]["raw"])
    if not raw.exists():
        print("fig07: raw data not found (data/raw/dfs_ipin2027.pkl); only panel c is drawn"); return fig7c(cfg)
    plt = apply(10); d = np.load(cfg.path("interim", "pk.npz"))
    X = np.stack(select_packets(load_raw(raw)).iq_samples.values); om = estimate_omega(X); Y = derotate(X, om)
    a1 = np.array(sorted({n for p in PAIRS for n in p})); V = np.array([n for p in PAIRS[:4] for n in p]); H = np.array([n for p in PAIRS[4:] for n in p])   # first four pairs V, last four H
    fig, ax = plt.subplots(2, 2, figsize=(11.5, 8))
    ph0 = np.unwrap(np.angle(X[i, a1] * np.conj(X[i, a1[0]]))); ph1 = np.angle(Y[i, a1] * np.conj(Y[i, a1[0]]))
    ax[0, 0].plot(a1, deg(ph0), "o", mfc="none", c="C0", label="raw (unwrapped)"); ax[0, 0].plot(a1, deg(ph1), "s", c="C3", label="derotated")
    ax[0, 0].plot(a1, deg(om[i] * (a1 - a1[0])), "k-", lw=.8, label=r"$\hat\omega\,(n-n_0)$"); ax[0, 0].set_xlabel("sample n"); ax[0, 0].set_ylabel("phase relative to first A1 sample (deg)"); ax[0, 0].legend(); ax[0, 0].set_title(f"(a) packet {i}, anchor .10{d['anc'][i]}")
    dp = [deg(np.angle(X[i, b] * np.conj(X[i, a]))) for a, b in PAIRS]
    ax[0, 1].plot(range(1, 9), dp, "o", c="C0"); ax[0, 1].axhline(deg(8 * om[i]), c="r"); ax[0, 1].set_xlabel("pair"); ax[0, 1].set_ylabel("phase advance over 8 samples (deg)"); ax[0, 1].set_title("(b) the eight pairs")
    for a in np.unique(d["anc"]):
        ax[1, 0].hist(d["om"][d["anc"] == a], bins=50, alpha=.6, label=f".10{a}")
    ax[1, 0].axvline(-np.pi / 8, c="k", ls="--"); ax[1, 0].axvline(np.pi / 8, c="k", ls="--"); ax[1, 0].set_xlabel("omega (rad/sample)"); ax[1, 0].legend(); ax[1, 0].set_title("(c) omega per anchor")
    def spread(Z):
        r = []
        for idx in (V, H):
            z = Z[:, idx]; z = z / np.maximum(np.abs(z), 1e-12); m = np.angle(z.mean(1))
            r.append(deg(np.sqrt(np.mean(np.angle(z * np.exp(-1j * m[:, None])) ** 2, 1))))
        return np.sqrt((r[0] ** 2 + r[1] ** 2) / 2)
    s0, s1 = spread(X), spread(Y)
    for s, nm in ((s0, "raw"), (s1, "after correction")):
        ax[1, 1].plot(np.sort(s), np.arange(1, len(s) + 1) / len(s), label=f"{nm}: median {np.median(s):.0f}°")
    ax[1, 1].set_xlabel("rms deviation of the A1 phases (deg)"); ax[1, 1].set_ylabel("CDF"); ax[1, 1].legend(); ax[1, 1].set_title("(d) effect of the correction")
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig07_cfo.png", dpi=130); plt.close(fig)
    pe = np.abs(np.angle(np.stack([X[:, b] * np.conj(X[:, a]) for a, b in PAIRS], 1) * np.exp(-1j * 8 * om)[:, None])); pe = deg(pe)
    print(f"fig07: omega packet {i} {om[i]:.3f}; pair scatter median {np.median(pe):.0f} deg, p90 {np.quantile(pe, .9):.0f}; A1 spread median {np.median(s0):.0f} -> {np.median(s1):.0f}")
