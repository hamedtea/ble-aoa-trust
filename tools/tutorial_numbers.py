#!/usr/bin/env python3
"""Every RFF-dependent number quoted in the text of the tutorial (Chapters 4-9), computed from the cache of this repository.

    python tools/tutorial_numbers.py            # after `python main.py all`; writes results/tables/tutorial_numbers.json

The LaTeX sources in tutorial/ quote these values; tests/test_tutorial_numbers.py checks that they still agree."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from aoa import config                                                  # noqa: E402
from aoa.common import cache                                            # noqa: E402

deg = np.degrees


def r1(x):
    return round(float(x), 1)


def r2(x):
    return round(float(x), 2)


def ch5_learning(cfg):
    """Section 5.5: packet 60 with its position (0, 0.839) m held out (Figures 22, 23)."""
    from aoa.chapters.ch05_estimators import figs_packet as F
    from aoa.chapters.ch05_estimators.grid import cos_to_angles
    from aoa.chapters.ch05_estimators.rff import RFF
    L = F.Learn(cfg); d = L.c.d; i = L.c.i
    out = {}
    for nm, m in (("rbf", L.rbf), ("rff", L.rff)):
        a, e = cos_to_angles(*m.predict(L.fi)[0][0]); out[f"packet60_{nm}"] = r1(np.hypot(deg(a - d["az"][i]), deg(e - d["el"][i])))
        p = m.predict(L.fte)[0]; a, e = cos_to_angles(p[:, 0], p[:, 1]); err = np.hypot(deg(a - d["az"][L.tei]), deg(e - d["el"][L.tei]))
        nl = ~d["los"][L.tei]
        out[f"pos_nlos_median_{nm}"] = r1(np.median(err[nl])); out[f"pos_nlos_below10_{nm}"] = int(round(100 * (err[nl] < 10).mean()))
        out[f"pos_los_median_{nm}"] = r1(np.median(err[~nl]))
    Ph = L.rff.phi(L.ftr); s = np.linalg.eigvalsh(Ph.T @ Ph)
    out.update(n_train=len(L.ftr), trace=int(round(s.sum())), eig_max=int(round(s.max())), eig_above100=int((s > 100).sum()), eig_above1=int((s > 1).sum()),
               eig_median=r2(s[len(s) // 2] if False else np.median(s)), width_s=r2(L.rff.s))
    for lam in (1e-2, 1, 100):
        out[f"eff_params_{lam:g}"] = int(round((s / (s + lam)).sum()))
    m = RFF.from_cfg(cfg, ridge=100).fit(L.ftr, L.T[L.tri]); p = m.predict(L.fte)[0]; a, e = cos_to_angles(p[:, 0], p[:, 1])
    out["pos_nlos_median_rff_lambda100"] = r1(np.median(np.hypot(deg(a - d["az"][L.tei]), deg(e - d["el"][L.tei]))[~d["los"][L.tei]]))
    k = F.fig22(cfg)
    out.update(kernel_rms_1500=r2(k["rms"][1500]), kernel_min=r2(k["kmin"]), kernel_max=r2(k["kmax"]))
    return out


def ch7_uncertainty(cfg):
    """Section 7.3-7.5 (Table 16 and the text around it)."""
    from aoa.chapters.ch07_uncertainty.tables_fig27 import stats
    from aoa.chapters.ch07_uncertainty.coverage import sigmas
    d, p, S = stats(cfg)
    out = {m: {k: (r2(v) if not k.startswith("med") else r1(v)) for k, v in S[m].items()} for m in S}
    eaz, eel = deg(p["az"] - d["az"]), deg(p["el"] - d["el"]); e2 = np.hypot(eaz, eel); los = d["los"].astype(bool)
    out["lopo_median_los"], out["lopo_median_nlos"] = r1(np.median(e2[los])), r1(np.median(e2[~los]))
    eta = np.unique(np.round(p["eta"], 6)); out["eta_min"], out["eta_max"] = r1(eta.min()), r1(eta.max())
    sa, se = sigmas(p, "A"); out["A_axis90_az"], out["A_axis90_el"] = r1(np.median(1.645 * sa)), r1(np.median(1.645 * se))
    s2 = np.hypot(*sigmas(p, "raw")); o = np.argsort(s2); n = len(o)
    for kap in (1.0, 0.8, 0.2):
        keep = o[: int(round(kap * n))]
        out[f"riskcov_median_{kap:g}"], out[f"riskcov_p90_{kap:g}"] = r1(np.median(e2[keep])), r1(np.quantile(e2[keep], .9))
    return out


def ch8_ch9(cfg):
    W = cache.load_pkl(cfg, "wae_lopo.pkl"); P = cache.load_pkl(cfg, "pos_lopo.pkl")
    return {"wae": {"|".join(map(str, k)): [r1(v[0]), r1(v[1])] for k, v in W.items()},
            "pos": {"|".join(map(str, k)): [r2(v[0]), r2(v[1])] for k, v in P.items()}}


def main():
    cfg = config.load()
    out = dict(seed=cfg["rff"]["seed"], ch5=ch5_learning(cfg), ch7=ch7_uncertainty(cfg), **ch8_ch9(cfg))
    f = cfg.path("results") / "tables" / "tutorial_numbers.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(out, indent=1))
    print("wrote", f)
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({k: o[k] for k in ("ch5", "ch7")}, indent=1))
