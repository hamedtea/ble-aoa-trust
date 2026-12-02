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
    fig, ax = plt.subplots(1, 3, figsize=(17, 4.8))
    M = np.array([[deg(O[a][p, k]) for k in range(1, 8)] for a in ANCHORS for p in (0, 1)])
    im = ax[0].imshow(M, cmap="coolwarm", vmin=-30, vmax=30, aspect="auto"); plt.colorbar(im, ax=ax[0], label="offset (deg)")
    ax[0].set_yticks(range(8)); ax[0].set_yticklabels([f".10{a} {p}" for a in ANCHORS for p in "VH"]); ax[0].set_xticks(range(7)); ax[0].set_xticklabels([f"A{k}" for k in range(2, 9)]); ax[0].set_title(f"(a) offsets, rms {np.sqrt((M**2).mean()):.0f}°")
    R = {"raw": _resid(d, A, None), "in-sample": _resid(d, A, O)}
    res = []
    for q in sorted(set(F)):
        Oq = fit_offsets(d["Q"], A, d["anc"], d["los"], F != q); mq = d["los"] & (F == q)
        for a in ANCHORS:
            m = mq & (d["anc"] == a)
            if m.any(): res.append(np.angle(d["Q"][m] * np.exp(-1j * Oq[a][None]) * np.conj(A[m])[:, None, :])[:, :, 1:].ravel())
    R["LOPO"] = np.concatenate(res)
    for k, v in R.items():
        ax[1].hist(np.abs(deg(v)), bins=np.linspace(0, 180, 61), histtype="step", density=True, label=f"{k}: median {np.median(np.abs(deg(v))):.0f}°")
    ax[1].legend(); ax[1].set_xlabel("|phase residual| (deg)"); ax[1].set_title("(b) LOS phase residual")
    x = np.arange(5); ax[2].bar(x - .2, [r[1] for r in t5], .4, label="raw"); ax[2].bar(x + .2, [r[2] for r in t5], .4, label="calibrated (LOPO)")
    ax[2].set_xticks(x); ax[2].set_xticklabels([r[0] for r in t5]); ax[2].set_ylabel("LOS median 2D error (deg)"); ax[2].legend(); ax[2].set_title("(c) effect on the LOS error")
    fig.tight_layout(); fig.savefig(outdir(cfg) / "fig09_calibration.png", dpi=130); plt.close(fig)
    return {k: float(np.median(np.abs(deg(v)))) for k, v in R.items()}
