"""Chapter 10: the eleven trust features and the per-packet quantities of Section 10.3.

Column order of U: 0 log r_A, 1 log r_B, 2 log v_e, 3 |az|, 4 |el|, 5 RSSI, 6 log eigenvalue ratio of the phasor covariance,
7 log fit cost, 8 distance of the estimate from the floor centre, 9 outside-floor flag, 10 distance of the estimate to the anchor.
Method A uses the columns without 1, method B without 0 (ten features each)."""
import numpy as np
from aoa.preprocess.geometry import steering
from aoa.chapters.ch09_position.plane_position import floor_position, position_error, radius

deg = np.degrees
NAMES = ["log_rA", "log_rB", "log_ve", "abs_az", "abs_el", "rssi", "log_eig_ratio", "log_cost", "dist_centre", "outside", "dist_anchor"]
KEEP = {"A": [i for i in range(11) if i != 1], "B": [i for i in range(11) if i != 0]}


def sigma_axes(v, vN, jaz, jel):
    f = np.sqrt(vN / v)
    return deg(np.sqrt(v) * jaz) * f, deg(np.sqrt(v) * jel) * f


def build(ctx, idx, az, el, jaz, jel, v, ve, vA, vB):
    z, h, side = ctx.z, ctx.h, ctx.cfg["geometry"]["room_side_m"]
    cen = np.array(ctx.cfg["geometry"]["centre_m"])
    a, e, xh, yh = floor_position(z["ax"][idx], z["ay"][idx], az, el, h)
    err = position_error(xh, yh, z["tx"][idx], z["ty"][idx])
    sAa, sAe = sigma_axes(v, vA, jaz, jel)
    sBa, sBe = sigma_axes(v, vB, jaz, jel)
    rA, rB = radius(a, e, sAa, sAe, h), radius(a, e, sBa, sBe, h)
    Ah = steering(z["lam"][idx], az, el)
    Qi = z["Q"][idx]
    cost = np.mean(np.abs(Qi - Ah[:, None, :]) ** 2, axis=(1, 2))
    C = np.einsum("npk,npl->nkl", Qi, np.conj(Qi))
    ev = np.linalg.eigvalsh(C)[:, ::-1]
    lr = np.log(ev[:, 0] / np.maximum(ev[:, 1], 1e-9))
    outside = ((xh < 0) | (xh > side) | (yh < 0) | (yh > side)).astype(float)
    U = np.column_stack([np.log(rA), np.log(rB), np.log(ve), np.abs(deg(a)), np.abs(deg(e)), z["rssi"][idx], lr, np.log(cost),
                         np.hypot(xh - cen[0], yh - cen[1]), outside, np.hypot(xh - z["ax"][idx], yh - z["ay"][idx])])
    return dict(U=U, err=err, sAa=sAa, sAe=sAe, az=az, el=el, xh=xh, yh=yh)


def build_pred(ctx, te):
    """Features of the OUTER predictions of the fold indices te."""
    p = ctx.pn
    return build(ctx, te, p["az"][te], p["el"][te], p["jaz"][te], p["jel"][te], p["v"][te], p["ve"][te], p["vA"][te], p["vB"][te])


def build_inner(ctx, I):
    return build(ctx, I["idx"], I["az"], I["el"], I["jaz"], I["jel"], I["v"], I["ve"], I["vA"], I["vB"])
