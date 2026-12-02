"""Section 10.8.1: gated best-case scenario (tau_req = 15 dm, 90 % level).

Training phase per outer fold (inner folds only): trust model and t*, kappa of sigma-EC, conformal bound q_hat of the gated inner packets.
Test phase: gate 1 (claimed 90 % radius b <= tau_req), gate 2 (P >= t_eff), gate 3 (zeta <= tau_zeta)."""
import numpy as np
from aoa.common import cache
from aoa.common.metrics import angle_error_deg
from . import features as Fe, trust_model as TM, sigma_ec as S, gates as Gt
from .context import load_ctx, subset_mask


def run_one(ctx, sub, log=print):
    cfg = ctx.cfg
    tc, gc = cfg["trust"], cfg["gates"]
    TAU, ALPHA = gc["tau_req_m"], gc["alpha"]
    keep = Fe.KEEP["A"]
    use, F, N, z = subset_mask(ctx, sub), ctx.F, ctx.N, ctx.z
    grid = TM.make_grid(cfg)
    nan = lambda: np.full(N, np.nan)
    P, ZT, BT, ERR, THR, TEFF, QH, QH0 = (nan() for _ in range(8))
    FEAS = np.zeros(N, bool)
    for q in sorted(set(F)):
        I = ctx.INN[q]
        ii = I["idx"]
        b = Fe.build_inner(ctx, I)
        m = use[ii]
        U, e, g = b["U"][m][:, keep], b["err"][m], F[ii][m]
        ql = np.quantile(e, tc["label_quantile"])
        y = e <= ql
        oof = TM.inner_oof(U, y, g, tc["logistic_C"])
        thr, _ = TM.threshold(oof, y, grid, tc["precision_target"], tc["min_selected"])
        ea, ee, r = angle_error_deg(I["az"], I["el"], z["az"][ii], z["el"][ii])
        sr = S.sigma_r(b["sAa"][m], b["sAe"][m])
        kappa = S.fit_kappa(sr, r[m], cfg["sigma_ec"]["bins"], cfg["sigma_ec"]["level"])
        zin = kappa(sr) / sr
        bin_ = Gt.gate1_bound(U[:, 0])
        g1, g3 = bin_ <= TAU, zin <= S.TAU_ZETA

        def qh(t):
            sel = g1 & g3 & (oof >= t)
            return Gt.conformal_q(e[sel], ALPHA) if sel.sum() >= tc["min_selected"] else np.nan
        q0, teff, qhat = qh(thr), np.nan, np.nan
        for t in grid[grid >= thr]:
            qq = qh(t)
            if not np.isnan(qq) and qq <= TAU:
                teff, qhat = t, qq
                break
        fn = TM.lr_fit(U, y, tc["logistic_C"])
        te = np.where(F == q)[0]
        o = Fe.build_pred(ctx, te)
        ms = use[te]
        if not ms.sum():
            continue
        ti, Uo = te[ms], o["U"][ms][:, keep]
        sro = S.sigma_r(o["sAa"][ms], o["sAe"][ms])
        P[ti], ZT[ti], BT[ti] = fn(Uo), kappa(sro) / sro, Gt.gate1_bound(Uo[:, 0])
        ERR[ti], THR[ti], TEFF[ti], QH0[ti] = o["err"][ms], thr, teff, q0
        QH[ti] = qhat if not np.isnan(teff) else np.nan
        FEAS[ti] = not np.isnan(teff)
    G1, G2, G3 = BT <= TAU, P >= THR, ZT <= S.TAU_ZETA
    V0 = G1 & G2 & G3
    V = G1 & (P >= TEFF) & G3 & FEAS
    good = ERR <= TAU
    cache.save_npz(cfg, f"gated_{sub}_{ctx.strat}.npz", use=use, ERR=ERR, P=P, Z=ZT, B=BT, THR=THR, TEFF=TEFF, QH=QH, QH0=QH0, FEAS=FEAS,
                   G1=G1, G2=G2, G3=G3, V0=V0, V=V, gx=z["gx"], gy=z["gy"], fold=F)

    def st(M):
        M = M & use
        n = int(M.sum())
        return dict(n=n, yield_=float(n / use.sum()), prec=float(good[M].mean()) if n else None,
                    med=float(10 * np.median(ERR[M])) if n else None, p95=float(10 * np.quantile(ERR[M], 0.95)) if n else None)
    r = dict(N=int(use.sum()), base_prec=float(good[use].mean()), med_all=float(10 * np.median(ERR[use])), p95_all=float(10 * np.quantile(ERR[use], 0.95)),
             final=st(V), base_rule=st(V0), G1=st(G1), G2=st(G2), G3=st(G3), G12=st(G1 & G2), G13=st(G1 & G3), G23=st(G2 & G3),
             cov_qhat=float(np.mean(ERR[V] <= QH[V])) if V.sum() else None,
             qhat_dm=float(10 * np.nanmean(np.unique(QH[V]))) if V.sum() else None,
             feas_folds=int(len(set(F[use & FEAS]))), n_folds=int(len(set(F[use]))))
    f = r["final"]
    log(f"{ctx.strat} {sub}: valid {f['n']} ({100 * f['yield_']:.0f}%) precision {f['prec']} | coverage@qhat {r['cov_qhat']} | qhat {r['qhat_dm']} dm | feasible folds {r['feas_folds']}/{r['n_folds']}")
    return r


def run(cfg, protocols=None):
    for proto in protocols or cfg["protocols"]:
        ctx = load_ctx(cfg, proto)
        out = {sub: run_one(ctx, sub) for sub in cfg["trust"]["subsets"]}
        cache.save_json(cfg, f"gated_{proto}.json", out)
