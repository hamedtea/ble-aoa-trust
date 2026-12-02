"""Section 10.4-10.6: trust flags under the nested protocol, methods A and B, subsets LOS / NLOS / mixed.
Writes cache/opt_<subset>_<protocol>.npz (trust score P, threshold T, floor estimate, errors)."""
import numpy as np
from sklearn.metrics import roc_auc_score
from aoa.common import cache
from . import features as Fe, trust_model as TM
from .context import load_ctx, subset_mask


def run_one(ctx, sub, log=print):
    cfg, tc = ctx.cfg, ctx.cfg["trust"]
    use, F, N = subset_mask(ctx, sub), ctx.F, ctx.N
    grid = TM.make_grid(cfg)
    res = {}
    for meth in "AB":
        keep = Fe.KEEP[meth]
        P, T, XH, YH, ERR, QL = (np.full(N, np.nan) for _ in range(6))
        ths, fb = [], 0
        for q in sorted(set(F)):
            I = ctx.INN[q]
            ii = I["idx"]
            b = Fe.build_inner(ctx, I)
            m = use[ii]
            U, e, g = b["U"][m][:, keep], b["err"][m], F[ii][m]
            ql = np.quantile(e, tc["label_quantile"])
            y = e <= ql
            oof = TM.inner_oof(U, y, g, tc["logistic_C"])
            thr, fell_back = TM.threshold(oof, y, grid, tc["precision_target"], tc["min_selected"])
            fb += fell_back
            ths.append(thr)
            fn = TM.lr_fit(U, y, tc["logistic_C"])
            te = np.where(F == q)[0]
            o = Fe.build_pred(ctx, te)
            ms = use[te]
            if ms.sum():
                P[te[ms]] = fn(o["U"][ms][:, keep])
            else:
                log(f"  fold {q} has no test packets in this subset")
            T[te], ERR[te], QL[te], XH[te], YH[te] = thr, o["err"], ql, o["xh"], o["yh"]
        good, tr = ERR[use] <= QL[use], P[use] >= T[use]
        log(f"{ctx.strat} {sub} {meth}: thr/fold {np.round(ths, 3)} fallback {fb} | trusted {tr.sum()}/{len(tr)} "
            f"precision {good[tr].mean():.3f} recall {good[tr].sum() / good.sum():.3f} base {good.mean():.3f} AUROC {roc_auc_score(good, P[use]):.3f}")
        res.update({"P_" + meth: P, "T_" + meth: T, "th_" + meth: np.array(ths), "XH_" + meth: XH, "YH_" + meth: YH, "ERR": ERR, "QL": QL})
    cache.save_npz(cfg, f"opt_{sub}_{ctx.strat}.npz", use=use, **res)


def run(cfg, protocols=None):
    for proto in protocols or cfg["protocols"]:
        ctx = load_ctx(cfg, proto)
        for sub in cfg["trust"]["subsets"]:
            run_one(ctx, sub)
