"""Chapter 3: Figure 7 (CFO estimation, Eq. (10)) and Figure 8 (phasors of the LOS packet 5354), drawn as in the tutorial."""
import numpy as np
from aoa.viz.style import apply, outdir
from aoa.preprocess.geometry import steering

deg = np.degrees
BLUE, MAG, ORANGE, GREY = "#0072B2", "#C2185B", "#E67E00", "#78909C"


def _raw(cfg):
    from pathlib import Path
    from aoa.preprocess.loader import load_raw, select_packets
    from aoa.config import ROOT
    raw = Path(cfg["paths"]["raw"]); raw = raw if raw.is_absolute() else ROOT / raw
    return np.stack(select_packets(load_raw(raw)).iq_samples.values) if raw.exists() else None


def _near(ph, ref):
    return ref + (ph - ref + 180) % 360 - 180


def fig8(cfg, i=5354, X=None):
    from aoa.preprocess.phasors import phasors
    plt = apply(10); d = dict(np.load(cfg.path("interim", "pk.npz")))
    A = steering(d["lam"], d["az"], d["el"]); a = A[i]; mod = deg(np.unwrap(np.angle(a / a[0])))
    pos = d["gx"] * 3 + d["gy"]; m = (pos != pos[i]) & d["los"].astype(bool) & (d["anc"] == d["anc"][i])   # LOPO offsets of Eq. (13), as in ch04 fit_offsets
    O = np.angle((d["Q"][m] * np.conj(A[m])[:, None, :]).mean(0))
    Qn = d["Q"][i]; Qc = Qn * np.exp(-1j * O)
    X = _raw(cfg) if X is None else X; Qr = phasors(X[i:i + 1])[0] if X is not None else None
    fig, ax = plt.subplots(1, 3, figsize=(17, 5), gridspec_kw=dict(width_ratios=[1, 1, 1.75]))
    t = np.linspace(0, 2 * np.pi, 200)
    for a_, Q, ttl in ((ax[0], Qn, "(a) after CFO compensation,\nnot calibrated"), (ax[1], Qc, "(b) after CFO compensation\nand phase calibration (LOPO)")):
        a_.plot(np.cos(t), np.sin(t), c="#999", lw=1); a_.axhline(0, c="#DDD", lw=.8, zorder=0); a_.axvline(0, c="#DDD", lw=.8, zorder=0)
        for p, col, nm in ((0, BLUE, "V"), (1, MAG, "H")):
            for k in range(1, 8):
                a_.annotate("", xy=(Q[p, k].real, Q[p, k].imag), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color=col, lw=1.4))
            a_.plot([], [], c=col, label=nm)
        a_.annotate("", xy=(1, 0), xytext=(0, 0), arrowprops=dict(arrowstyle="-|>", color="k", lw=2)); a_.text(1.12, -.05, "A1", fontsize=8, fontweight="bold")
        for k in range(1, 8):
            z = Q[0, k] * 1.2; a_.text(z.real, z.imag, f"A{k + 1}", fontsize=8, fontweight="bold", ha="center", va="center")
        a_.set_aspect("equal"); a_.set_xlim(-1.45, 1.45); a_.set_ylim(-1.45, 1.45); a_.set_xlabel("real"); a_.set_ylabel("imaginary"); a_.legend(loc="lower left")
        a_.set_title(ttl, fontsize=10.5, fontweight="bold")
    k = np.arange(1, 8); ax[2].plot(k, mod[1:], "o-", c="#222", lw=2, label="plane-wave model at the true direction")
    for p, col, nm, dx in ((0, BLUE, "V", -.1), (1, MAG, "H", .1)):
        ax[2].plot(k + dx, _near(deg(np.angle(Qc[p] / Qc[p, 0]))[1:], mod[1:]), "D", c=col, ms=7, ls="none", label=f"{nm}, CFO + calibration")
        ax[2].plot(k + dx, _near(deg(np.angle(Qn[p] / Qn[p, 0]))[1:], mod[1:]), "s", mfc="none", mec=col, ms=8, mew=1.5, ls="none", label=f"{nm}, CFO only")
        if Qr is not None:
            ax[2].plot(k + dx, _near(deg(np.angle(Qr[p] / Qr[p, 0]))[1:], mod[1:]), "x", c=col, ms=7, alpha=.6, ls="none", label=f"{nm}, neither")
    ax[2].set_xticks(k); ax[2].set_xticklabels([f"A{j}" for j in range(2, 9)], fontweight="bold"); ax[2].set_ylabel("phase relative to A1 (deg)"); ax[2].grid(alpha=.3)
    ax[2].legend(ncol=3, fontsize=8, loc="upper center", bbox_to_anchor=(.5, -.1)); ax[2].set_title("(c) phase against antenna (wrap removed)", fontsize=10.5, fontweight="bold")
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig08_packet_phasors.png", dpi=150, bbox_inches="tight"); plt.close(fig)


def fig7c(cfg):
    plt = apply(11); d = np.load(cfg.path("interim", "pk.npz")); fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(d["om"], bins=60); ax.set_xlabel("omega (rad/sample)"); ax.set_title(f"CFO per packet: mean {d['om'].mean():.3f}, std {d['om'].std():.3f}")
    fig.savefig(outdir(cfg) / "fig07c_cfo_hist.png", dpi=130, bbox_inches="tight"); plt.close(fig)


def fig7(cfg, i=2897, X=None):
    """Figure 7 (a-d): CFO estimation with Eq. (10). Needs the raw I/Q samples."""
    from aoa.preprocess.cfo import PAIRS, estimate_omega, derotate
    X = _raw(cfg) if X is None else X
    if X is None:
        print("fig07: raw data not found; only panel c is drawn"); return fig7c(cfg)
    plt = apply(10); d = np.load(cfg.path("interim", "pk.npz")); om = estimate_omega(X); Y = derotate(X, om)
    V = np.array([n for p in PAIRS[:4] for n in p]); H = np.array([n for p in PAIRS[4:] for n in p]); n0 = PAIRS[0][0]
    fig, ax = plt.subplots(2, 2, figsize=(14, 9))
    a = ax[0, 0]
    for idx, col, nm in ((V, BLUE, "V"), (H, MAG, "H")):
        idx = np.sort(idx); r = deg(np.unwrap(np.angle(X[i, idx] * np.conj(X[i, n0])))); y = deg(np.angle(Y[i, idx] * np.conj(Y[i, n0])))
        a.plot(idx, r, "o", mfc="none", mec=col, ms=9, mew=1.8, label=f"{nm}: raw $x[n]$ (unwrapped)"); a.plot(idx, y, "s", c=col, ms=6, label=f"{nm}: after Eq. (10), $y[n]$")
    nn = np.arange(n0, 80); a.plot(nn, deg(om[i] * (nn - n0)), c="#444", lw=1.2, label=r"$\hat\omega\,(n-n_0)$, $n_0$ = first $A_1$ sample")
    a.set_xlabel("sample index n"); a.set_ylabel("phase of $A_1$ samples relative to the first one (deg)"); a.legend(fontsize=8); a.grid(alpha=.3)
    a.set_title(f"(a) one packet (anchor .10{d['anc'][i]}, packet {i}): $\\hat\\omega$={om[i]:.3f} rad/sample", fontsize=10.5, fontweight="bold")
    a = ax[0, 1]; dp = [deg(np.angle(X[i, b] * np.conj(X[i, a_]))) for a_, b in PAIRS]
    a.bar(range(8), dp, color=GREY); a.axhline(deg(8 * om[i]), c="#C62828", lw=2, label=r"$8\hat\omega$ (mean of the 8 pairs)")
    a.set_xticks(range(8)); a.set_xticklabels([f"({p},{q})" for p, q in PAIRS], rotation=30, fontsize=8); a.set_ylabel("phase advance over 8 samples (deg)"); a.legend(); a.grid(axis="y", alpha=.3)
    a.set_title("(b) the 8 sample pairs of Eq. (10) of the same packet", fontsize=10.5, fontweight="bold")
    a = ax[1, 0]; cols = {2: "#5DA5DA", 3: "#F5A04A", 4: "#60A060", 6: "#E0608A"}
    for an in np.unique(d["anc"]):
        m = d["anc"] == an; a.hist(d["om"][m], bins=np.linspace(-.4, .4, 161), alpha=.75, color=cols.get(int(an)), label=f"anchor .10{an} (n={m.sum()})")
    a.axvline(-np.pi / 8, c="k", ls="--"); a.axvline(np.pi / 8, c="k", ls="--"); a.text(np.pi / 8 - .01, a.get_ylim()[1] * .92, r"$\pi/8$: limit", ha="right", fontsize=8)
    a.set_xlabel(r"$\hat\omega$ (rad/sample)"); a.set_ylabel("packets"); a.legend(fontsize=8); a.grid(alpha=.3)
    a.set_title(r"(c) estimated $\hat\omega$ of all packets (limit: $\pm\pi/8$, pair spacing 8 samples)", fontsize=10.5, fontweight="bold")

    def spread(Z):
        r = []
        for idx in (V, H):
            z = Z[:, idx]; z = z / np.maximum(np.abs(z), 1e-12); m = np.angle(z.mean(1))
            r.append(deg(np.sqrt(np.mean(np.angle(z * np.exp(-1j * m[:, None])) ** 2, 1))))
        return np.sqrt((r[0] ** 2 + r[1] ** 2) / 2)
    s0, s1 = spread(X), spread(Y); a = ax[1, 1]
    for s, col, nm in ((s0, GREY, "raw"), (s1, ORANGE, "after Eq. (10)")):
        a.plot(np.sort(s), np.arange(1, len(s) + 1) / len(s), c=col, lw=2.2, label=f"{nm} (median {np.median(s):.0f}°, p90 {np.quantile(s, .9):.0f}°)")
    for yy in (.5, .9): a.axhline(yy, c="#CCC", ls=":", lw=1)
    a.set_xlabel("rms of the $A_1$ sample phases around their mean per polarization (deg)"); a.set_ylabel("CDF"); a.legend(loc="lower right"); a.grid(alpha=.3)
    a.set_title("(d) how flat the $A_1$ phases are, all packets (CDF)", fontsize=10.5, fontweight="bold")
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig07_cfo.png", dpi=150); plt.close(fig)
    pe = deg(np.abs(np.angle(np.stack([X[:, b] * np.conj(X[:, a_]) for a_, b in PAIRS], 1) * np.exp(-1j * 8 * om)[:, None])))
    print(f"fig07: omega packet {i} {om[i]:.3f}; pair scatter median {np.median(pe):.0f} deg, p90 {np.quantile(pe, .9):.0f}; A1 spread median {np.median(s0):.0f} -> {np.median(s1):.0f}")
