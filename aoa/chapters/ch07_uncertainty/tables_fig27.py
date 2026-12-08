"""Chapter 7: Table 16 (raw variance, A and B at unseen positions) and Figure 27 (six calibration panels, LOPO)."""
import csv
import numpy as np
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
from aoa.common import cache
from aoa.viz import style, coverage as vc
from .coverage import sigmas

deg = np.degrees
Q90 = -2 * np.log(0.1)
LAB = {"raw": "Bayesian (raw)", "A": "A: global scale", "B": "B: learned"}


def stats(cfg):
    d = np.load(cfg.path("interim", "pk.npz"))
    p = dict(cache.load_npz(cfg, "pred_lopo.npz"))
    eaz, eel = deg(p["az"] - d["az"]), deg(p["el"] - d["el"])
    e2 = np.hypot(eaz, eel)
    pos = d["gx"] * 3 + d["gy"]
    los = d["los"].astype(bool)
    out = {}
    for m in ("raw", "A", "B"):
        sa, se = sigmas(p, m)
        s2 = np.hypot(sa, se)
        z2 = (eaz / sa) ** 2 + (eel / se) ** 2
        cov = z2 <= Q90
        out[m] = dict(med_los=np.median(s2[los]), med_nlos=np.median(s2[~los]), c_los=cov[los].mean(), c_nlos=cov[~los].mean(), c_all=cov.mean(),
                      std_az=np.std((eaz / sa)[los]), std_el=np.std((eel / se)[los]),
                      pos_min=min(cov[pos == q].mean() for q in set(pos)), pos_max=max(cov[pos == q].mean() for q in set(pos)),
                      auroc=roc_auc_score(~los, s2), spearman=spearmanr(s2, e2)[0])
    return d, p, out


def table16(cfg):
    d, p, S = stats(cfg)
    t = cfg.path("results") / "tables"
    t.mkdir(parents=True, exist_ok=True)
    with open(t / "table16_calibration.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["quantity", "raw", "A", "B"])
        for k in S["raw"]:
            w.writerow([k] + [round(float(S[m][k]), 4) for m in ("raw", "A", "B")])
    return S


def fig27(cfg):
    plt = style.apply(11)
    d, p, _ = stats(cfg)
    eaz, eel = deg(p["az"] - d["az"]), deg(p["el"] - d["el"])
    e2 = np.hypot(eaz, eel)
    pos = d["gx"] * 3 + d["gy"]
    los = d["los"].astype(bool)
    sg = {m: sigmas(p, m) for m in ("raw", "A", "B")}
    lv = np.linspace(0.05, 0.98, 24)
    z2 = {m: (eaz / sg[m][0]) ** 2 + (eel / sg[m][1]) ** 2 for m in sg}
    fig, ax = plt.subplots(2, 3, figsize=(15, 8.6))
    a = ax[0, 0]; vc.diagonal(a)
    for m in sg:
        vc.nominal_vs_observed(a, z2[m], lv, style.METHOD[m], LAB[m])
    a.set_title("Reliability (all packets)"); a.set_xlabel("nominal coverage (chi-square, 2 dof)"); a.set_ylabel("observed coverage"); a.legend()
    a = ax[0, 1]; vc.diagonal(a)
    for m in sg:
        for msk, ls, nm in ((los, "-", "LOS"), (~los, "--", "NLOS")):
            qp = -2 * np.log(1 - lv)
            a.plot(lv, [(z2[m][msk] <= q).mean() for q in qp], ls, color=style.METHOD[m], label=f"{LAB[m]} {nm}")
    a.set_title("Reliability by channel (solid LOS, dashed NLOS)"); a.set_xlabel("nominal coverage"); a.legend(fontsize=6.5)
    a = ax[0, 2]; order = sorted(set(pos)); w = .27
    for i, m in enumerate(sg):
        a.bar(np.arange(len(order)) + (i - 1) * w, [(z2[m][pos == q] <= Q90).mean() for q in order], w, color=style.METHOD[m], label=LAB[m])
    a.axhline(.9, color="k", ls="--", lw=1); a.set_xticks(range(len(order)))
    a.set_xticklabels(["(%d,%d)" % (q // 3, q % 3) for q in order], rotation=60); a.set_title("90% coverage per held-out position"); a.legend(fontsize=7)
    a = ax[1, 0]; a.plot([0, 40], [0, 40 * np.sqrt(np.log(2))], "k--", lw=1, label="ideal (median error = 0.83 sigma_2D)")
    for m in sg:
        s2 = np.hypot(*sg[m]); b = np.array_split(np.argsort(s2), 10)
        a.plot([np.median(s2[i]) for i in b], [np.median(e2[i]) for i in b], "o-", color=style.METHOD[m], label=LAB[m])
    a.set_xlabel("predicted sigma_2D, decile median (deg)"); a.set_ylabel("median actual 2D error (deg)"); a.set_title("Sigma vs actual error"); a.legend(fontsize=7)
    a = ax[1, 1]; kap = np.linspace(.05, 1, 20)
    for m in sg:
        s2 = np.hypot(*sg[m]); o = np.argsort(s2)
        a.plot(kap, [np.median(e2[o[:max(int(k * len(o)), 1)]]) for k in kap], "-", color=style.METHOD[m], label=LAB[m])
    oo = np.argsort(e2); a.plot(kap, [np.median(e2[oo[:max(int(k * len(oo)), 1)]]) for k in kap], ":", color="k", label="oracle (rank by true error)")
    a.axhline(np.median(e2), color="grey", ls="--", label="keep all"); a.set_xlabel("fraction of packets kept (lowest sigma)"); a.set_ylabel("median 2D error (deg)"); a.set_title("Risk-coverage"); a.legend(fontsize=7)
    a = ax[1, 2]
    for m in sg:
        s2 = np.hypot(*sg[m])
        for msk, ls in ((los, "-"), (~los, "--")):
            a.hist(s2[msk], bins=np.linspace(0, 45, 46), histtype="step", density=True, color=style.METHOD[m], ls=ls, lw=1.6)
    a.set_xlabel("sigma_2D (deg)"); a.set_title("Sigma distribution (solid LOS, dashed NLOS)")
    fig.tight_layout(); fig.savefig(style.outdir(cfg) / "fig27_calibration_lopo.png", dpi=130); plt.close(fig)
