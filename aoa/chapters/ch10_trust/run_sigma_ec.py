"""Section 10.7: sigma-EC. kappa is fitted on the inner predictions of each outer fold and applied to the outer fold.
Writes cache/zec_<subset>_<protocol>.npy (zeta per packet) and cache/sigma_ec_<protocol>.json (over / calibrated / under counts)."""
import numpy as np
from aoa.common import cache
from aoa.common.metrics import angle_error_deg
from . import features as Fe, sigma_ec as S
from .context import load_ctx, subset_mask


def zeta_per_packet(ctx, use):
    Z = np.full(ctx.N, np.nan)
    for q in sorted(set(ctx.F)):
        I = ctx.INN[q]
        ii = I["idx"]
        b = Fe.build_inner(ctx, I)
        m = use[ii]
        if m.sum() < 50:
            continue
        ea, ee, r = angle_error_deg(I["az"], I["el"], ctx.z["az"][ii], ctx.z["el"][ii])
        sr = S.sigma_r(b["sAa"][m], b["sAe"][m])
        kappa = S.fit_kappa(sr, r[m], ctx.cfg["sigma_ec"]["bins"], ctx.cfg["sigma_ec"]["level"])
        te = np.where(ctx.F == q)[0]
        ms = use[te]
        if not ms.sum():
            continue
        o = Fe.build_pred(ctx, te)
        s2 = S.sigma_r(o["sAa"][ms], o["sAe"][ms])
        Z[te[ms]] = kappa(s2) / s2
    return Z


def run(cfg, protocols=None):
    for proto in protocols or cfg["protocols"]:
        ctx = load_ctx(cfg, proto)
        out = {}
        for sub in cfg["trust"]["subsets"]:
            use = subset_mask(ctx, sub)
            Z = zeta_per_packet(ctx, use)
            z = Z[use]
            over, under = int((z > S.TAU_ZETA).sum()), int((z < 1 / S.TAU_ZETA).sum())
            out[sub] = dict(n=int(use.sum()), over=over, under=under, cal=int(use.sum()) - over - under)
            cache.save_npz(cfg, f"zec_{sub}_{proto}.npz", Z=Z)
            print(proto, sub, out[sub])
        cache.save_json(cfg, f"sigma_ec_{proto}.json", out)
