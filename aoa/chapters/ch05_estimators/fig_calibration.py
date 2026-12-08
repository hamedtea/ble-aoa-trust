"""Chapter 4: Figure 9 (offsets, phase residual raw / in-sample / leave-one-position-out, effect on the LOS error) and Tables 5-6."""
import numpy as np
from aoa.viz.style import apply, outdir
from aoa.common.folds import load_folds
from aoa.preprocess.geometry import steering
from aoa.chapters.ch04_model.calibration import fit_offsets, ANCHORS
from . import calibration_effect as tables

deg = np.degrees


def _resid(d, A, O):
    r = []
    for a in ANCHORS:
        m = d["los"] & (d["anc"] == a)
        q = d["Q"][m] * np.exp(-1j * O[a][None]) if O is not None else d["Q"][m]
        r.append(np.angle(q * np.conj(A[m])[:, None, :])[:, :, 1:].ravel())
    return np.concatenate(r)


def fig9(cfg):
    plt = apply(11); d = dict(np.load(cfg.path("interim", "pk.npz"))); F = load_folds(cfg)["lopo"]
    A = steering(d["lam"], d["az"], d["el"]); allm = np.ones(len(F), bool)
    O = fit_offsets(d["Q"], A, d["anc"], d["los"], allm)
    t5, _ = tables.make(cfg, d, F)
    fig, ax = plt.subplots(1, 3, figsize=(21, 6.4), gridspec_kw=dict(width_ratios=[1.05, 1, 1.05]))
    M = np.array([[deg(O[a][p, k]) for k in range(1, 8)] for a in ANCHORS for p in (0, 1)])
    ax[0].imshow(M, cmap="RdBu_r", vmin=-90, vmax=90, aspect="auto")
    for (r, c), v in np.ndenumerate(M):
        ax[0].text(c, r, f"{v:.0f}", ha="center", va="center", fontsize=12)
    ax[0].set_yticks(range(8)); ax[0].set_yticklabels([f".10{a} {p}" for a in ANCHORS for p in "VH"], fontweight="bold")
    ax[0].set_xticks(range(7)); ax[0].set_xticklabels([f"A{k}" for k in range(2, 9)], fontweight="bold")
    ax[0].set_title("(a) fixed offset per anchor, polarization, antenna (deg, relative to A1)", fontweight="bold", fontsize=12.5)
    R = {"raw": _resid(d, A, None), "in-sample": _resid(d, A, O)}
    res = []
    for q in sorted(set(F)):
        Oq = fit_offsets(d["Q"], A, d["anc"], d["los"], F != q); mq = d["los"] & (F == q)
        for a in ANCHORS:
            m = mq & (d["anc"] == a)
            if m.any(): res.append(np.angle(d["Q"][m] * np.exp(-1j * Oq[a][None]) * np.conj(A[m])[:, None, :])[:, :, 1:].ravel())
    R["LOPO"] = np.concatenate(res)
    lab = {"raw": "raw", "in-sample": "calibrated in-sample, all LOS packets", "LOPO": "calibrated leave-one-position-out"}
    sty = {"raw": dict(color="#78909C", ls="-"), "in-sample": dict(color="#E67E00", ls="--"), "LOPO": dict(color="#C62828", ls="-")}
    for k, v in R.items():
        ax[1].hist(deg(np.angle(np.exp(1j * v))).ravel(), bins=np.linspace(-180, 180, 73), histtype="step", density=True, lw=2.2,
                   label=f"{lab[k]} ({np.median(np.abs(deg(v))):.0f}°)", **sty[k])
    ax[1].legend(fontsize=10.5); ax[1].set_xlabel("phase residual to plane wave (deg), LOS packets"); ax[1].set_ylabel("density"); ax[1].grid(alpha=.3)
    ax[1].set_title("(b) LOS phase residual to the plane wave\n(legend: median |residual|)", fontweight="bold", fontsize=12.5)
    x = np.arange(len(t5)); w = .38
    b0 = ax[2].bar(x - w / 2, [r[1] for r in t5], w, color="#A3B5C0", label="uncalibrated")
    b1 = ax[2].bar(x + w / 2, [r[2] for r in t5], w, color="#E67E00", label="calibrated")
    for bars in (b0, b1):
        for bb in bars:
            ax[2].text(bb.get_x() + bb.get_width() / 2, bb.get_height() - 0.3, f"{bb.get_height():.1f}", ha="center", va="top", fontsize=12, fontweight="bold")
    ax[2].set_xticks(x); ax[2].set_xticklabels([r[0] for r in t5], fontweight="bold"); ax[2].set_ylabel("LOS median 2D error (deg)")
    ax[2].set_ylim(0, 1.3 * max(max(r[1], r[2]) for r in t5)); ax[2].legend(loc="upper left"); ax[2].grid(axis="y", alpha=.3)
    ax[2].set_title("(c) effect on the LOS error (leave-one-position-out)", fontweight="bold", fontsize=12.5)
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig09_calibration.png", dpi=150); plt.close(fig)
    return {k: float(np.median(np.abs(deg(v)))) for k, v in R.items()}
