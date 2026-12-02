"""Tables of Chapter 10 as CSV: Table 25 (thresholds), Table 26 (trust flag), Table 30 (gated scenario) -> results/tables/."""
import csv
import numpy as np
from sklearn.metrics import roc_auc_score
from aoa.common import cache
from aoa.common.folds import load_folds

SUBS = ("los", "nlos", "mixed")
PROTOS = ("rand5", "time5", "lopo")


def _rng(x, f="%.2f"):
    return (f + " (" + f + "--" + f + ")") % (np.median(x), np.min(x), np.max(x))


def _write(cfg, name, header, rows):
    d = cfg.path("results") / "tables"
    d.mkdir(parents=True, exist_ok=True)
    with open(d / name, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def _kept(cfg, p, use):
    """Outer folds with test packets in the subset. As in the tutorial, thresholds are summarised over ALL outer folds
    (an empty fold still has a threshold fitted on its inner folds); only the fold count excludes the empty fold."""
    F = load_folds(cfg)[p]
    return [i for i, q in enumerate(sorted(set(F))) if (use & (F == q)).any()]


def table25(cfg):
    rows = []
    for sub in SUBS:
        for p in PROTOS:
            d = cache.load_npz(cfg, f"opt_{sub}_{p}.npz")
            ql = np.unique(10 * d["QL"][d["use"]])
            k = _kept(cfg, p, d["use"])
            rows.append((sub, p, len(k), _rng(ql, "%.1f"), _rng(d["th_A"]), _rng(d["th_B"])))
    _write(cfg, "table25_thresholds.csv", ["subset", "protocol", "folds", "tau_q_dm", "t_star_A", "t_star_B"], rows)


def table26(cfg):
    rows = []
    for sub in SUBS:
        for p in PROTOS:
            d = cache.load_npz(cfg, f"opt_{sub}_{p}.npz")
            u = d["use"]
            good = d["ERR"][u] <= d["QL"][u]
            for m in "AB":
                P, T = d["P_" + m][u], d["T_" + m][u]
                tr = P >= T
                e = 10 * d["ERR"][u]
                rows.append((sub, p, m, _rng(d["th_" + m]), int(tr.sum()), len(tr), "%.2f" % good[tr].mean(), "%.2f" % (good[tr].sum() / good.sum()),
                             "%.2f" % roc_auc_score(good, P), "%.1f / %.1f" % (np.median(e[tr]), np.median(e[~tr])) if (~tr).any() else ""))
    _write(cfg, "table26_trust.csv", ["subset", "protocol", "method", "t_star", "trusted", "n", "precision", "recall", "AUROC", "median_dm_trusted_vs_not"], rows)


def table30(cfg):
    rows = []
    for sub in SUBS:
        for p in PROTOS:
            r = cache.load_json(cfg, f"gated_{p}.json")[sub]
            f = r["final"]
            rows.append((sub, p, f["n"], round(100 * f["yield_"]), "%.1f" % (r["qhat_dm"] or float("nan")), round(100 * (r["cov_qhat"] or float("nan"))),
                         "%.1f" % (100 * f["prec"]) if f["prec"] is not None else "", "%.1f / %.1f" % (r["med_all"], f["med"] or float("nan")),
                         "%.1f / %.1f" % (r["p95_all"], f["p95"] or float("nan")), "%d/%d" % (r["feas_folds"], r["n_folds"])))
    _write(cfg, "table30_gated.csv", ["subset", "protocol", "valid", "yield_pct", "qhat_dm", "coverage_pct", "precision_pct", "median_all_valid_dm", "p95_all_valid_dm", "feasible_folds"], rows)


def make(cfg):
    table25(cfg); table26(cfg); table30(cfg)
