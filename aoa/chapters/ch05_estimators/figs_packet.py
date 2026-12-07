"""Chapter 5 figures that follow one packet: Figures 10-17 (physics estimators, packet 5354) and 18-23 (RBF/RFF, packet 60).

Every figure uses the calibrated phasors of the leave-one-position-out fold of the packet (offsets from the other seven positions)."""
import numpy as np
from scipy.spatial.distance import cdist
from aoa.viz.style import apply, outdir
from aoa.preprocess.geometry import steering, direction_cosines, ANT_DY, ANT_DZ
from aoa.chapters.ch04_model.calibration import fit_offsets, phase_features, ANCHORS
from . import ols, music, pdda
from .grid import steer_grid, AX, N_AX, AZ_G, EL_G, YB_G, ZB_G, cos_to_angles
from .protocols import calibrate
from .rbf import RBF
from .rff import RFF

deg = np.degrees
P_LOS, P_NLOS = 5354, 60


class Ctx:
    def __init__(self, cfg, i):
        self.cfg, self.i = cfg, i
        self.d = d = dict(np.load(cfg.path("interim", "pk.npz")))
        self.q = d["gx"][i] * 3 + d["gy"][i]
        self.fold = d["gx"] * 3 + d["gy"]
        A_true = steering(d["lam"], d["az"], d["el"])
        self.tr = self.fold != self.q
        self.O = fit_offsets(d["Q"], A_true, d["anc"], d["los"], self.tr)
        self.Qc = calibrate(d, self.O)
        self.q1 = self.Qc[i:i + 1]
        self.lam = d["lam"][i]
        self.A = steer_grid(self.lam)
        self.truth = (deg(d["az"][i]), deg(d["el"][i]))

    def mapimg(self, v):
        return v.reshape(N_AX, N_AX).T       # rows elevation, columns azimuth


def _save(cfg, fig, name):
    fig.savefig(outdir(cfg) / name, dpi=130, bbox_inches="tight")
    import matplotlib.pyplot as plt
    plt.close(fig)


BLUE, MAG, ORANGE, GREY, GREEN, TEAL = "#0072B2", "#C2185B", "#E67E00", "#78909C", "#2E7D32", "#00897B"
ANT = [f"A{k}" for k in range(2, 9)]


def _t(ax, s, fs=10.5):
    ax.set_title(s, fontsize=fs, fontweight="bold")


def _model_phase(a):
    return deg(np.unwrap(np.angle(a / a[0])))


def _near(ph, ref):
    """Phase (deg) wrapped to within 180 deg of the reference curve, so that it can be drawn next to it."""
    return ref + (ph - ref + 180) % 360 - 180


def _a_true(c):
    return steering(np.array([c.lam]), np.array([c.d["az"][c.i]]), np.array([c.d["el"][c.i]]))[0]


def _a_at(c, az, el):
    yB, zB = direction_cosines(np.radians(np.array([az])), np.radians(np.array([el])))
    return np.exp(1j * (2 * np.pi / c.lam) * (ANT_DY * yB[0] + ANT_DZ * zB[0]))


def _err(c, az, el):
    return float(np.hypot(az - c.truth[0], el - c.truth[1]))


def fig10(cfg):
    plt = apply(10); c = Ctx(cfg, P_LOS)
    B = ols.bartlett(c.q1, c.A)[0]; az, el, agp, egp = ols.estimate(c.q1, np.array([c.lam]), return_peak=True)
    pa, pe, ra, re = deg(agp[0]), deg(egp[0]), deg(az[0]), deg(el[0])
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw=dict(width_ratios=[1, 1.15]))
    im = ax[0].imshow(c.mapimg(B / B.max()), origin="lower", extent=(-90, 90, -90, 90), cmap="viridis"); plt.colorbar(im, ax=ax[0], label="power / peak power")
    ax[0].plot(*c.truth, "o", mfc="none", mec="white", ms=11, mew=2, label=f"true direction ({c.truth[0]:.0f}°, {c.truth[1]:.0f}°)")
    ax[0].plot(pa, pe, "x", c=ORANGE, ms=11, mew=2.5, label=f"Bartlett peak $\\mathbf{{u}}_0$ ({pa:.1f}°, {pe:.1f}°)")
    ax[0].plot(ra, re, "+", c="#FF5A36", ms=13, mew=2.5, label=f"after stage 2 ({ra:.1f}°, {re:.1f}°)")
    ax[0].legend(loc="lower left", fontsize=8); ax[0].set_xlabel("azimuth (deg)"); ax[0].set_ylabel("elevation (deg)"); _t(ax[0], "(a) beamformer power over the 1.5° direction grid")
    M = c.mapimg(B / B.max()); ia, ie = np.abs(AX - pa).argmin(), np.abs(AX - pe).argmin()
    ax[1].plot(AX, M[ie], c=BLUE, lw=2, label=f"along azimuth at el = {pe:.1f}°"); ax[1].plot(AX, M[:, ia], c=MAG, lw=2, label=f"along elevation at az = {pa:.1f}°")
    ax[1].axvline(c.truth[0], ls=":", c=BLUE); ax[1].axvline(c.truth[1], ls=":", c=MAG); ax[1].axhline(1, c="#BBBBBB", lw=.8)
    ax[1].set_xlim(-90, 90); ax[1].set_ylim(0, 1.05); ax[1].set_xlabel("angle (deg)"); ax[1].set_ylabel("power / peak power"); ax[1].legend(fontsize=8.5); ax[1].grid(alpha=.3)
    _t(ax[1], "(b) cuts through the peak (dotted: true az / el)")
    fig.tight_layout(); _save(cfg, fig, "fig10_bartlett.png")


def fig11(cfg):
    plt = apply(10); c = Ctx(cfg, P_LOS); q = c.q1[0]
    R = 0.5 * (q[0][:, None] * np.conj(q[0])[None] + q[1][:, None] * np.conj(q[1])[None]); a = _a_true(c)
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.8))
    pan = ((np.abs(R), "(a) $|R_{kl}|$ (1: V and H show the same\nphase difference between $k$ and $l$)", "viridis", (0, 1), None),
           (deg(np.angle(R)), "(b) arg $R_{kl}$: measured phase\ndifference antenna $k$ minus $l$", "twilight", (-180, 180), "deg"),
           (deg(np.angle(a[:, None] * np.conj(a)[None])), "(c) the same for the plane wave at\nthe true direction, arg $a_k a_l^*$", "twilight", (-180, 180), "deg"))
    for a_, (M, t, cm, lim, lab) in zip(ax, pan):
        im = a_.imshow(M, cmap=cm, vmin=lim[0], vmax=lim[1]); lbl = [f"A{k + 1}" for k in range(8)]
        a_.set_xticks(range(8)); a_.set_xticklabels(lbl, fontsize=8); a_.set_yticks(range(8)); a_.set_yticklabels(lbl, fontsize=8); _t(a_, t, 9.5)
        cb = plt.colorbar(im, ax=a_, fraction=.046); cb.set_label(lab) if lab else None
    fig.tight_layout(); _save(cfg, fig, "fig11_music_covariance.png")


def fig12(cfg):
    plt = apply(10); c = Ctx(cfg, P_LOS); q = c.q1
    e1, l1, l2, ac = music.eigvec(q)
    R = 0.5 * sum(q[0, p][:, None] * np.conj(q[0, p])[None] for p in (0, 1)); ev = np.clip(np.sort(np.linalg.eigvalsh(R))[::-1], 0, None)
    a = _a_true(c); mod = _model_phase(a); k = np.arange(2, 9)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8), gridspec_kw=dict(width_ratios=[1, 1.35]))
    ax[0].bar(range(1, 9), ev, color=[BLUE, MAG] + ["#CCCCCC"] * 6); ax[0].plot([1, 2], [l1[0], l2[0]], "k*", ms=12, label="closed form")
    for x, v in ((1, ev[0]), (2, ev[1])): ax[0].text(x, v + .08, f"{v:.2f}", ha="center", fontweight="bold")
    ax[0].set_xticks(range(1, 9)); ax[0].set_xlabel("eigenvalue index"); ax[0].set_ylabel("eigenvalue"); ax[0].legend(); ax[0].set_ylim(0, 1.15 * ev[0])
    _t(ax[0], f"(a) eigenvalues of $R$: only two are non-zero\n$\\lambda_1/\\lambda_2$ = {l1[0] / l2[0]:.1f}, $|c|$ = {ac[0]:.1f}")
    ax[1].plot(k, mod[1:], "o-", c="k", lw=2, label="plane-wave model at the true direction")
    e = e1[0] * np.conj(e1[0][0]) / abs(e1[0][0])
    for v, mk, col, lab, dx in ((q[0, 0], "s", BLUE, "$q_V$", -.12), (q[0, 1], "s", MAG, "$q_H$", .12), (e, "D", ORANGE, "$e_1$ (dominant eigenvector)", 0)):
        ax[1].plot(k + dx, _near(deg(np.angle(v / v[0]))[1:], mod[1:]), mk, c=col, ms=8 if mk == "D" else 6, ls="none", label=lab)
    ax[1].set_xticks(k); ax[1].set_xticklabels(ANT, fontweight="bold"); ax[1].set_ylabel("phase relative to A1 (deg)"); ax[1].legend(fontsize=8.5); ax[1].grid(alpha=.3)
    _t(ax[1], "(b) $e_1$ combines the V and H phasor vectors")
    fig.tight_layout(); _save(cfg, fig, "fig12_music_eigen.png")


def fig13(cfg):
    plt = apply(11); c = Ctx(cfg, P_LOS)
    C = music.cost(music.eigvec(c.q1)[0], c.A)[0]; M = c.mapimg(C); g = C.argmin(); ga, ge = deg(AZ_G[g]), deg(EL_G[g])
    ti = np.abs(AX - c.truth[0]).argmin(), np.abs(AX - c.truth[1]).argmin(); ct = M[ti[1], ti[0]]
    fig = plt.figure(figsize=(10, 6.2)); ax = fig.add_subplot(111, projection="3d")
    X, Y = np.meshgrid(AX[::2], AX[::2]); Z = M[::2, ::2]
    ax.plot_surface(X, Y, Z, cmap="viridis_r", linewidth=0, antialiased=True, rstride=1, cstride=1)
    ax.contourf(X, Y, Z, zdir="z", offset=1.0, cmap="viridis_r", levels=20)
    h = 0.12
    ax.plot([ga, ga], [ge, ge], [C[g], C[g] - h], c=ORANGE, lw=2.5); ax.scatter([ga], [ge], [C[g] - h], c=ORANGE, s=80, depthshade=False, label=f"MUSIC minimum ({ga:.1f}°, {ge:.1f}°), $C_{{\\min}}$={C[g]:.2f}")
    ax.plot([c.truth[0]] * 2, [c.truth[1]] * 2, [ct, C[g] - h], "k:", lw=2); ax.scatter([c.truth[0]], [c.truth[1]], [C[g] - h], facecolors="none", edgecolors="k", s=90, linewidths=2, depthshade=False, label=f"true direction ({c.truth[0]:.0f}°, {c.truth[1]:.0f}°)")
    ax.set_zlim(1.0, 0.0); ax.set_xlabel("azimuth (deg)"); ax.set_ylabel("elevation (deg)"); ax.set_zlabel("MUSIC cost $C_M$ (axis inverted: best = top)")
    ax.view_init(elev=28, azim=-55); ax.legend(loc="upper left", fontsize=9)
    _save(cfg, fig, "fig13_music_cost.png")


def fig14(cfg):
    plt = apply(10); c = Ctx(cfg, P_LOS); q = c.q1[0]; x = q.mean(0)[1:]; a = _a_true(c)[1:]
    fig, ax = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw=dict(width_ratios=[1, 1.3]))
    t = np.linspace(0, 2 * np.pi, 200); ax[0].plot(np.cos(t), np.sin(t), c="grey", lw=1)
    for kk in range(7):
        ax[0].plot([0, q[0, kk + 1].real], [0, q[0, kk + 1].imag], c=BLUE, lw=.8, alpha=.35, label="$q_{V,k}$" if kk == 0 else None)
        ax[0].plot([0, q[1, kk + 1].real], [0, q[1, kk + 1].imag], c=MAG, lw=.8, alpha=.35, label="$q_{H,k}$" if kk == 0 else None)
        ax[0].plot([x[kk].real, a[kk].real], [x[kk].imag, a[kk].imag], "k--", lw=1, label="distance $|\\bar x_k-a_k|$ (cost term)" if kk == 0 else None)
    ax[0].plot(x.real, x.imag, "D", c=ORANGE, ms=7, ls="none", label="mean $\\bar x_k$ (Eq. ratio)"); ax[0].plot(a.real, a.imag, "o", mfc="none", mec="k", ms=8, mew=1.5, ls="none", label="model $a_k$ at the true direction")
    ax[0].axhline(0, c="#DDDDDD", lw=.8, zorder=0); ax[0].axvline(0, c="#DDDDDD", lw=.8, zorder=0)
    ax[0].set_aspect("equal"); ax[0].set_xlim(-1.4, 1.4); ax[0].set_ylim(-1.4, 1.4); ax[0].set_xlabel("real"); ax[0].set_ylabel("imaginary"); ax[0].legend(fontsize=7.5, loc="lower left")
    _t(ax[0], "(a) V and H phasors, their mean and the model")
    dk = np.angle(q[0, 1:] * np.conj(q[1, 1:])); kk = np.arange(7)
    ax[1].bar(kk - .19, np.abs(x), .38, color=ORANGE, label="$|\\bar x_k|$"); ax[1].bar(kk + .19, np.abs(np.cos(dk / 2)), .38, color=GREY, label="$|\\cos(\\Delta_k/2)|$, $\\Delta_k$ = V−H phase difference")
    ax[1].axhline(1, ls="--", c="k", lw=1); ax[1].text(6.4, 1.02, "model: 1", ha="right", fontsize=8)
    ax[1].set_xticks(kk); ax[1].set_xticklabels(ANT); ax[1].set_ylim(0, 1.12); ax[1].set_ylabel("modulus"); ax[1].legend(fontsize=8, loc="lower left"); ax[1].grid(axis="y", alpha=.3)
    _t(ax[1], "(b) modulus of the ratio: 1 only if V and H agree")
    fig.tight_layout(); _save(cfg, fig, "fig14_pdda_ratios.png")


def _votes(c, u_az, u_el):
    a = _a_at(c, u_az, u_el); x = c.q1[0].mean(0)
    return np.abs(x[1:]) * np.cos(np.angle(x[1:]) - np.angle(a[1:])), np.abs(x[1:])


def _pdda_win(c):
    S = pdda.vote(c.q1, c.A)[0]; g = S.argmax()
    return S, (deg(AZ_G[g]), deg(EL_G[g]))


def fig15(cfg):
    plt = apply(10); c = Ctx(cfg, P_LOS); S, win = _pdda_win(c)
    v0, w = _votes(c, *c.truth); v1, _ = _votes(c, *win); kk = np.arange(7)
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    ax[0].bar(kk - .27, w, .27, color="#BDBDBD", label="weight $|\\bar x_k|$ (largest possible vote)")
    ax[0].bar(kk, v0, .27, color="#222222", label=f"vote at the true direction (sum {v0.sum():.2f})"); ax[0].bar(kk + .27, v1, .27, color="#FF6D00", label=f"vote at the PDDA minimum (sum {v1.sum():.2f})")
    ax[0].set_xticks(kk); ax[0].set_xticklabels(ANT, fontweight="bold"); ax[0].set_ylabel("vote $|\\bar x_k|\\cos(\\arg\\bar x_k-\\arg a_k)$"); ax[0].legend(fontsize=8); ax[0].grid(axis="y", alpha=.3)
    _t(ax[0], "(a) vote of each antenna in the weighted cosine fit")
    x = c.q1[0].mean(0)[1:]
    for (az, el), col, lab, dx in ((c.truth, "#222222", "at the true direction", -.19), (win, "#FF6D00", "at the PDDA minimum", .19)):
        ax[1].bar(kk + dx, deg(np.angle(x * np.conj(_a_at(c, az, el)[1:]))), .38, color=col, label=lab)
    ax[1].axhline(0, c="k", lw=.8); ax[1].set_xticks(kk); ax[1].set_xticklabels(ANT, fontweight="bold"); ax[1].set_ylabel("phase error arg $\\bar x_k$ − arg $a_k$ (deg)"); ax[1].legend(fontsize=8); ax[1].grid(axis="y", alpha=.3)
    _t(ax[1], "(b) phase error behind the votes")
    fig.tight_layout(); _save(cfg, fig, "fig15_pdda_votes.png")


def fig16(cfg):
    plt = apply(10); c = Ctx(cfg, P_LOS); S, win = _pdda_win(c)
    far = np.hypot(deg(AZ_G) - win[0], deg(EL_G) - win[1]) >= 40; g2 = np.where(far)[0][S[far].argmax()]; hill = (deg(AZ_G[g2]), deg(EL_G[g2]))
    cands = [("true\ndirection", *c.truth), ("PDDA\nwinner", *win), ("winner\n+15° az", win[0] + 15, win[1]), ("winner\n+30° az", win[0] + 30, win[1]), ("second\nhill", *hill), ("opposite\nside", 60.0, -60.0)]
    V = np.array([_votes(c, a, e)[0] for _, a, e in cands]); cols = ["#BBDEFB", "#64B5F6", "#1565C0", "#A5D6A7", "#43A047", "#1B5E20", "#FFB74D"]
    fig = plt.figure(figsize=(15, 5.4)); ax0 = fig.add_subplot(1, 2, 1); ax1 = fig.add_subplot(1, 2, 2, projection="3d")
    bp = np.zeros(len(cands)); bn = np.zeros(len(cands))
    for kk in range(7):
        pos = np.clip(V[:, kk], 0, None); neg = np.clip(V[:, kk], None, 0)
        ax0.bar(range(6), pos, .7, bottom=bp, color=cols[kk], label=f"A{kk + 2}"); ax0.bar(range(6), neg, .7, bottom=bn, color=cols[kk]); bp += pos; bn += neg
    s = V.sum(1); ax0.plot(range(6), s, "kD", ms=7, label="sum S", zorder=5)
    for j, v in enumerate(s): ax0.text(j, bp[j] + .1, f"S = {v:.2f}", ha="center", fontweight="bold", color="#D32F2F" if j == 1 else "k")
    ax0.axhline(0, c="k", lw=.8); ax0.set_xticks(range(6)); ax0.set_xticklabels([f"{n}\n({a:.0f}°, {e:.0f}°)" for n, a, e in cands], fontsize=8)
    ax0.set_ylabel("votes of A2–A8, stacked"); ax0.legend(ncol=8, fontsize=7.5, loc="upper center"); ax0.set_ylim(bn.min() - .2, bp.max() + .8); _t(ax0, "(a) sum the votes for each candidate direction")
    X, Y = np.meshgrid(AX[::2], AX[::2]); Z = c.mapimg(S)[::2, ::2]
    ax1.plot_surface(X, Y, Z, cmap="viridis", linewidth=0, alpha=.95)
    Sm = c.mapimg(S)
    for (az, el), col, lab in ((c.truth, "white", "true direction"), (win, "#E53935", "PDDA winner"), ((win[0] + 15, win[1]), ORANGE, "winner +15°, +30° az"), (hill, "#6A1B9A", "second hill, opposite side")):
        z0 = Sm[np.abs(AX - el).argmin(), np.abs(AX - min(az, 90)).argmin()] + .35
        ax1.scatter([az], [el], [z0], color=col, edgecolors="k", s=60, depthshade=False, label=lab)
    ax1.set_xlabel("azimuth (deg)"); ax1.set_ylabel("elevation (deg)"); ax1.set_zlabel("total vote S(u)"); ax1.legend(fontsize=8, loc="upper left"); ax1.view_init(elev=30, azim=-125)
    ax1.set_title("(b) total vote over all grid directions: the highest point is the estimate", fontsize=10.5, fontweight="bold")
    fig.tight_layout(); _save(cfg, fig, "fig16_pdda_sum.png")


def fig17(cfg):
    plt = apply(10); c = Ctx(cfg, P_LOS)
    B = ols.bartlett(c.q1, c.A)[0]; CM = 1 - music.cost(music.eigvec(c.q1)[0], c.A)[0]; S = pdda.vote(c.q1, c.A)[0]
    az, el, agp, egp = ols.estimate(c.q1, np.array([c.lam]), return_peak=True); ma = music.estimate(c.q1, np.array([c.lam])); pa = pdda.estimate(c.q1, np.array([c.lam]))
    fig, ax = plt.subplots(1, 3, figsize=(16, 5), gridspec_kw=dict(width_ratios=[1.25, 1, 1]))
    for v, col, nm in ((B / B.max(), BLUE, "OLS (Bartlett power)"), (CM / CM.max(), GREEN, "MUSIC (1 − C_M)"), ((S - S.min()) / (S.max() - S.min()), MAG, "PDDA (total vote S)")):
        ax[0].contour(AX, AX, c.mapimg(v), levels=[.5, .8], colors=col, linestyles=["--", "-"], linewidths=1.6); ax[0].plot([], [], c=col, label=nm)
    ax[0].plot([], [], c="grey", label="normalised fit = 0.8 (solid), 0.5 (dashed)")
    ax[0].plot(deg(az), deg(el), "+", c=BLUE, ms=12, mew=2); ax[0].plot(deg(agp), deg(egp), ".", c=BLUE, ms=9); ax[0].plot(deg(ma[0]), deg(ma[1]), "x", c=GREEN, ms=10, mew=2); ax[0].plot(deg(pa[0]), deg(pa[1]), "*", c=MAG, ms=13)
    ax[0].plot(*c.truth, "o", mfc="none", mec="k", ms=11, mew=2, label="true direction"); ax[0].set_xlim(-65, 5); ax[0].set_ylim(-30, 40)
    ax[0].set_xlabel("azimuth (deg)"); ax[0].set_ylabel("elevation (deg)"); ax[0].legend(fontsize=7.5, loc="upper right"); ax[0].grid(alpha=.3)
    _t(ax[0], "(a) estimates and fit contours around the truth\n(marker: + OLS after refinement, dot: its grid peak, x MUSIC, * PDDA)", 9.5)
    e = [_err(c, deg(az[0]), deg(el[0])), _err(c, deg(ma[0][0]), deg(ma[1][0])), _err(c, deg(pa[0][0]), deg(pa[1][0]))]; cols = [BLUE, GREEN, MAG]
    b = ax[1].bar(["OLS", "MUSIC", "PDDA"], e, color=cols); ax[1].axhline(_err(c, deg(agp[0]), deg(egp[0])), ls=":", c=BLUE)
    for bb, v in zip(b, e): ax[1].text(bb.get_x() + bb.get_width() / 2, v + .1, f"{v:.1f}°", ha="center", fontweight="bold")
    ax[1].set_ylabel("2D angle error of this packet (deg)"); ax[1].grid(axis="y", alpha=.3); _t(ax[1], "(b) error")
    rat = []
    for v in (B, CM, S):
        g = v.argmax(); far = np.hypot(deg(AZ_G) - deg(AZ_G[g]), deg(EL_G) - deg(EL_G[g])) >= 40; rat.append(v[far].max() / v[g])
    b = ax[2].bar(["OLS", "MUSIC", "PDDA"], rat, color=cols)
    for bb, v in zip(b, rat): ax[2].text(bb.get_x() + bb.get_width() / 2, v + .01, f"{v:.2f}", ha="center", fontweight="bold")
    ax[2].set_ylim(0, 1.05); ax[2].set_ylabel("second lobe / main lobe (lower = better)"); ax[2].grid(axis="y", alpha=.3); _t(ax[2], "(c) lobe separation")
    fig.tight_layout(); _save(cfg, fig, "fig17_compare.png")


class Learn:
    """RBF and RFF trained on the other seven positions (the fold of the example packet)."""
    def __init__(self, cfg, i=P_NLOS):
        self.c = Ctx(cfg, i); d = self.c.d
        yB, zB = direction_cosines(d["az"], d["el"]); self.T = np.stack([yB, zB], 1)
        self.tri = np.where(self.c.tr)[0]; self.tei = np.where(~self.c.tr)[0]
        self.ftr = phase_features(d["Q"], d["anc"], self.tri, self.c.O); self.fte = phase_features(d["Q"], d["anc"], self.tei, self.c.O)
        self.rbf = RBF().fit(self.ftr, self.T[self.tri]); self.rff = RFF.from_cfg(cfg).fit(self.ftr, self.T[self.tri])
        self.fi = phase_features(d["Q"], d["anc"], np.array([i]), self.c.O)


def fig18(cfg):
    plt = apply(10); L = Learn(cfg); d = L.c.d; i = L.c.i; f = L.fi[0]
    fig, ax = plt.subplots(1, 2, figsize=(14, 4.8), gridspec_kw=dict(width_ratios=[1.6, 1]))
    kk = np.arange(7); w = .2
    for j, (vals, col, hat, lab) in enumerate(((f[0:7], BLUE, None, "cos, V"), (f[14:21], BLUE, "///", "sin, V"), (f[7:14], MAG, None, "cos, H"), (f[21:28], MAG, "///", "sin, H"))):
        ax[0].bar(kk + (j - 1.5) * w, vals, w, color=col if hat is None else "white", edgecolor=col, hatch=hat, label=lab)
    ax[0].axhline(0, c="k", lw=.8); ax[0].set_xticks(kk); ax[0].set_xticklabels([f"$A_{k}$" for k in range(2, 9)]); ax[0].set_ylabel("feature value"); ax[0].set_ylim(-1.08, 1.08)
    ax[0].legend(ncol=4, fontsize=8, loc="lower right"); ax[0].grid(axis="y", alpha=.3); ax[0].set_title("(a) the 28 features of one packet (cos and sin of the calibrated phase)")
    t = np.linspace(0, 2 * np.pi, 200); ax[1].plot(np.cos(t), np.sin(t), c="k", lw=.8)
    ax[1].scatter(*L.T[L.tri].T, c="#E57373", s=3, label=f"training targets ({len(L.tri)} packets)"); ax[1].scatter(*L.T[L.tei].T, c="k", s=3, label="held-out position")
    ax[1].plot(*L.T[i], "o", mfc="none", mec="k", ms=12, mew=2, label=f"packet {i}: az {deg(d['az'][i]):.0f}°, el {deg(d['el'][i]):.0f}°")
    ax[1].set_aspect("equal"); ax[1].set_xlabel("$y_B$"); ax[1].set_ylabel("$z_B$"); ax[1].legend(fontsize=7.5, loc="upper left"); ax[1].grid(alpha=.3); ax[1].set_title("(b) target: direction cosines")
    fig.tight_layout(); _save(cfg, fig, "fig18_learn_stage1.png")


def fig19(cfg):
    plt = apply(9); L = Learn(cfg); f = L.fi[0]; act = L.rbf.phi(L.fi)[0]; contrib = act[:, None] * L.rbf.W
    top = np.argsort(-np.abs(contrib).sum(1))[:8]; rest = contrib.sum(0) - contrib[top].sum(0)
    p = L.rbf.predict(L.fi)[0][0]; T = L.T[L.c.i]; a_, e_ = cos_to_angles(np.array([p[0]]), np.array([p[1]]))
    fig, ax = plt.subplots(figsize=(13, 7)); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(-.12, 1.05)
    names = [f"cos {'VH'[k // 7]}$_{k % 7 + 2}$" for k in range(14)] + [f"sin {'VH'[k // 7]}$_{k % 7 + 2}$" for k in range(14)]
    ys = np.linspace(.92, .05, 28); ax.add_patch(plt.Rectangle((.13, .03), .17, .91, color="#E8E8E8", zorder=0))
    for k in range(28):
        ax.scatter([.105], [ys[k]], s=45, color=plt.cm.coolwarm((f[k] + 1) / 2), edgecolors="grey", zorder=3); ax.text(.09, ys[k], names[k], ha="right", va="center", fontsize=7)
    for lab, a, b in (("cosines", 0, 13), ("sines", 14, 27)):
        ax.text(.0, (ys[a] + ys[b]) / 2, lab, rotation=90, va="center", fontweight="bold")
    yb = np.linspace(.88, .2, 8); yo = {0: .66, 1: .38}; mx = np.abs(contrib[top]).max()
    for r, m in enumerate(top):
        ax.scatter([.36], [yb[r]], s=520, color=plt.cm.viridis(act[m]), edgecolors="k", zorder=4)
        ax.text(.36, yb[r], f"{act[m]:.2f}", ha="center", va="center", fontsize=7, color="w" if act[m] < .5 else "k", fontweight="bold", zorder=5)
        ax.text(.33, yb[r], f"bump {m}: $d/s_c$ = {np.sqrt(((f - L.rbf.C[m]) ** 2).sum()) / L.rbf.sc:.2f}", ha="right", va="center", fontsize=7.5)
        for o in (0, 1):
            ax.plot([.375, .6], [yb[r], yo[o]], color=MAG if contrib[m, o] > 0 else "#4A9FD5", lw=.4 + 3.5 * abs(contrib[m, o]) / mx, zorder=2, alpha=.8)
    ax.add_patch(plt.Rectangle((.31, .06), .1, .06, fill=False, ec="k")); ax.text(.36, .09, "+ 292\nmore", ha="center", va="center", fontsize=7.5)
    for o in (0, 1):
        ax.plot([.41, .6], [.09, yo[o]], ls="--", color=MAG if rest[o] > 0 else "#4A9FD5", lw=.4 + 3.5 * min(abs(rest[o]) / mx, 1.5))
    for o, nm in ((0, "$\\hat y_B$"), (1, "$\\hat z_B$")):
        ax.scatter([.62], [yo[o]], s=1400, color="#FFF3D6", edgecolors="k", zorder=4); ax.text(.62, yo[o], nm, ha="center", va="center", fontsize=12, zorder=5)
        ax.text(.66, yo[o], f"{nm} = {p[o]:+.2f}\n(true {T[o]:+.2f})\n\n8 drawn: {contrib[top, o].sum():+.2f}\n292 others: {rest[o]:+.2f}", va="center", fontsize=8)
    ax.text(.66, .1, f"⇒ az {deg(a_[0]):.0f}°, el {deg(e_[0]):.0f}°\n(true: az {deg(L.c.d['az'][L.c.i]):.0f}°, el {deg(L.c.d['el'][L.c.i]):.0f}°)", fontsize=9, fontweight="bold", bbox=dict(fc="#E8F5E9", ec=GREEN))
    ax.text(.08, 1.0, "input\n28 features f", ha="center", fontweight="bold"); ax.text(.38, 1.0, "hidden layer: 300 Gaussian bumps, the 8 with the largest\ncontribution drawn. activation $\\varphi_m=\\exp(-d^2/2s_c^2)$, $d=\\|f-c_m\\|$", ha="center", fontweight="bold")
    ax.text(.62, 1.0, "output\n$\\hat t=\\varphi^\\top W$", ha="center", fontweight="bold")
    ax.text(.0, -.08, "input colour: value of the feature (−1 blue … +1 red); bump colour and number: activation; line: magenta +, blue −, width proportional to the term $\\varphi_m W_m$; dashed: the sum of the other terms", fontsize=8)
    _save(cfg, fig, "fig19_rbf_graph.png")


def fig20(cfg):
    plt = apply(10); L = Learn(cfg); d = L.c.d
    from scipy.cluster.vq import vq
    lab, _ = vq(L.ftr, L.rbf.C); n = np.bincount(lab, minlength=300); los = d["los"][L.tri]; az, el = deg(d["az"][L.tri]), deg(d["el"][L.tri]); pos = (d["gx"] * 3 + d["gy"])[L.tri]
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.8))
    ax[0].hist(n, bins=np.arange(0, n.max() + 5, 5), color="#455A64"); ax[0].axvline(np.median(n), ls="--", c="k")
    ax[0].text(.95, .95, f"300 clusters, {len(L.tri):,} packets\nmedian {np.median(n):.0f}, range {n.min()}–{n.max()}", transform=ax[0].transAxes, ha="right", va="top", fontsize=8.5, bbox=dict(fc="w", ec="#BBB"))
    ax[0].set_xlabel("training packets in cluster"); ax[0].set_ylabel("number of clusters"); ax[0].grid(alpha=.3); _t(ax[0], "(a) Packets per cluster")
    ok = n > 0; ma = np.array([az[lab == m].mean() if n[m] else np.nan for m in range(300)]); me = np.array([el[lab == m].mean() if n[m] else np.nan for m in range(300)]); sh = np.array([(~los)[lab == m].mean() if n[m] else np.nan for m in range(300)])
    sc = ax[1].scatter(ma[ok], me[ok], s=n[ok] * 1.5, c=sh[ok], cmap="coolwarm", vmin=0, vmax=1, edgecolors="grey", linewidths=.3, alpha=.85); plt.colorbar(sc, ax=ax[1], label="share of NLOS packets in cluster")
    ax[1].text(.03, .03, "marker size = cluster size", transform=ax[1].transAxes, fontsize=8, bbox=dict(fc="w", ec="#BBB"))
    ax[1].set_xlabel("mean true azimuth of cluster (deg)"); ax[1].set_ylabel("mean true elevation (deg)"); ax[1].grid(alpha=.3); _t(ax[1], "(b) Clusters in angle space")
    npos = np.array([len(set(pos[lab == m])) for m in range(300) if n[m]]); sd = np.array([az[lab == m].std() for m in range(300) if n[m]])
    cnt = np.bincount(npos, minlength=9)[1:]; ax[2].bar(range(1, 9), cnt, color=TEAL)
    ax[2].text(.95, .95, f"median {np.median(npos):.0f}; single-position\nclusters: {(npos == 1).sum()} of 300\nmedian within-cluster az std {np.median(sd):.0f}°\n(true angle is fixed per position and anchor)", transform=ax[2].transAxes, ha="right", va="top", fontsize=8, bbox=dict(fc="w", ec="#BBB"))
    ax[2].set_xlabel("number of distinct tag positions in cluster (of 7)"); ax[2].set_ylabel("number of clusters"); ax[2].set_ylim(0, cnt.max() * 1.45); ax[2].grid(axis="y", alpha=.3); _t(ax[2], "(c) Positions per cluster")
    fig.tight_layout(); _save(cfg, fig, "fig20_kmeans.png")


def fig21(cfg):
    from scipy.stats import spearmanr
    plt = apply(10); L = Learn(cfg); d = L.c.d; act = L.rbf.phi(L.fte); p = L.rbf.predict(L.fte)[0]; az, el = cos_to_angles(p[:, 0], p[:, 1])
    e = np.hypot(deg(az - d["az"][L.tei]), deg(el - d["el"][L.tei])); a1 = L.rbf.phi(L.fi)[0]; lo = d["los"][L.tei]
    il = np.where(lo)[0]; j = il[np.argsort(e[il])[len(il) // 2]]; aL = act[j]; ei = float(np.hypot(*(deg(np.array(cos_to_angles(*L.rbf.predict(L.fi)[0][0]))) - np.array(L.c.truth))))
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.8)); r = np.arange(30)
    ax[0].bar(r - .2, np.sort(aL)[::-1][:30], .4, color=TEAL, label=f"median-error LOS packet: max {aL.max():.2f}, 2D error {e[j]:.0f}°")
    ax[0].bar(r + .2, np.sort(a1)[::-1][:30], .4, color="#E65100", label=f"NLOS packet {L.c.i}: max {a1.max():.2f}, 2D error {ei:.0f}°")
    ax[0].set_xlabel("bump rank (30 largest of 300)"); ax[0].set_ylabel("activation $\\varphi_m(f)$"); ax[0].legend(fontsize=8); ax[0].grid(axis="y", alpha=.3); _t(ax[0], "(a) Bump activations of two packets")
    ct = a1 * L.rbf.W[:, 1]; o = np.argsort(-np.abs(ct))[:15]
    ax[1].bar(range(15), ct[o], color=[MAG if v > 0 else BLUE for v in ct[o]]); ax[1].axhline(0, c="k", lw=.8)
    ax[1].text(.97, .04, f"sum of all 300 = $\\hat z_B$ = {ct.sum():.2f}\ntrue $z_B$ = {L.T[L.c.i][1]:.2f}\n(top 15 sum {ct[o].sum():.2f}, rest {ct.sum() - ct[o].sum():.2f})", transform=ax[1].transAxes, ha="right", va="bottom", fontsize=8, bbox=dict(fc="w", ec="#BBB"))
    ax[1].set_xlabel("bump (15 largest |contribution|)"); ax[1].set_ylabel("$\\varphi_m\\cdot W_{m,z}$"); ax[1].grid(axis="y", alpha=.3); _t(ax[1], f"(b) Contributions to $\\hat z_B$ (NLOS packet {L.c.i})")
    mx = act.max(1); rho = spearmanr(mx, e)[0]
    ax[2].scatter(mx[lo], e[lo], s=4, c=TEAL, label="LOS"); ax[2].scatter(mx[~lo], e[~lo], s=4, c="#E65100", label="NLOS")
    ax[2].text(.03, .96, f"Spearman = {rho:.2f}", transform=ax[2].transAxes, va="top", fontweight="bold", fontsize=8.5, bbox=dict(fc="w", ec="#BBB"))
    ax[2].set_xlabel("largest bump activation of the packet"); ax[2].set_ylabel("2D angle error (deg)"); ax[2].legend(fontsize=8); ax[2].grid(alpha=.3); _t(ax[2], "(c) Coverage vs error, held-out position")
    fig.tight_layout(); _save(cfg, fig, "fig21_rbf_data.png")


def fig22(cfg):
    """Kernel check with the RFF of the tutorial (same width s and the same seed): phi(f)^T phi(f') against the Gaussian kernel."""
    plt = apply(11); L = Learn(cfg); f = L.ftr; s = L.rff.s
    I = np.random.default_rng(0).integers(0, len(f), (4000, 2))        # pairs of training packets (seed 0)
    K = np.exp(-((f[I[:, 0]] - f[I[:, 1]]) ** 2).sum(1) / (2 * s ** 2))
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6)); Ds = [50, 100, 200, 500, 1000, 1500, 3000]; rms = []
    for D in Ds:
        m = RFF.from_cfg(cfg, D=D); m.s = s
        kk = (m.phi(f[I[:, 0]]) * m.phi(f[I[:, 1]])).sum(1); rms.append(np.sqrt(np.mean((kk - K) ** 2)))
        if D == 1500:
            ax[0].scatter(K, kk, s=2, color="#1F77B4", alpha=.6); ax[0].plot([0, 1], [0, 1], "k-", lw=.8)
            ax[0].set_xlabel(r"exact kernel $\exp(-\|f-f'\|^2/2s^2)$"); ax[0].set_ylabel(r"$\phi(f)^T\phi(f')$ with $D=1500$")
            ax[0].set_title(f"(a) RFF approximates the Gaussian kernel (rms {rms[-1]:.2f})"); ax[0].grid(alpha=.3)
    ax[1].loglog(Ds, rms, "o-", color="#C2185B"); ax[1].loglog(Ds, rms[0] * np.sqrt(Ds[0] / np.array(Ds)), "k--", lw=1, label=r"$\propto D^{-1/2}$")
    ax[1].legend(); ax[1].set_xlabel("number of features $D$"); ax[1].set_ylabel("rms error of the kernel"); ax[1].set_title(r"(b) error falls as $D^{-1/2}$"); ax[1].grid(alpha=.3, which="both")
    _save(cfg, fig, "fig22_rff_kernel.png")
    return dict(rms=dict(zip(Ds, rms)), kmin=float(K.min()), kmax=float(K.max()), s=float(s))


def fig23(cfg):
    plt = apply(11); L = Learn(cfg); d = L.c.d
    pr, pf = L.rbf.predict(L.fi)[0][0], L.rff.predict(L.fi)[0][0]; ar, er = cos_to_angles(*pr); af, ef = cos_to_angles(*pf)
    fig, ax = plt.subplots(1, 3, figsize=(17, 4.8)); trd = np.unique(np.round(np.stack([deg(d["az"][L.tri]), deg(d["el"][L.tri])], 1), 2), axis=0)
    i = L.c.i; tr_ = np.array(L.c.truth); eR = np.hypot(deg(ar) - deg(d["az"][i]), deg(er) - deg(d["el"][i])); eF = np.hypot(deg(af) - deg(d["az"][i]), deg(ef) - deg(d["el"][i]))
    ax[0].plot(*trd.T, ".", c="lightgrey", label="training directions"); ax[0].plot(*tr_, "ko", mfc="none", ms=14, mew=2.5, label="true direction")
    ax[0].plot(deg(ar), deg(er), "x", c="#2E7D32", ms=14, mew=3, label=f"RBF ({eR:.1f}°)"); ax[0].plot(deg(af), deg(ef), "*", c="#C2185B", ms=16, label=f"RFF ({eF:.1f}°)")
    ax[0].set_xlabel("azimuth (deg)"); ax[0].set_ylabel("elevation (deg)"); ax[0].legend(fontsize=8.5); ax[0].grid(alpha=.3); ax[0].set_title("(a) packet 60, position held out")
    nl = ~d["los"][L.tei]
    for m, c, nm in ((L.rbf, "#2E7D32", "RBF"), (L.rff, "#C2185B", "RFF")):
        p = m.predict(L.fte)[0]; a_, e_ = cos_to_angles(p[:, 0], p[:, 1]); err = np.hypot(deg(a_ - d["az"][L.tei]), deg(e_ - d["el"][L.tei]))[nl]; x = np.sort(err)
        ax[1].plot(x, np.arange(1, len(x) + 1) / len(x), color=c, lw=2.2, label=f"{nm}, median {np.median(err):.1f}°")
    ax[1].legend(loc="lower right"); ax[1].set_xlabel("2D angle error (deg)"); ax[1].set_ylabel("CDF"); ax[1].grid(alpha=.3); ax[1].set_title("(b) NLOS packets of the held-out position")
    lams = 10.0 ** np.arange(-8, 3); med = []; wn = []
    for lam in lams:
        m = RFF.from_cfg(cfg, ridge=lam).fit(L.ftr, L.T[L.tri]); p = m.predict(L.fte)[0]; a_, e_ = cos_to_angles(p[:, 0], p[:, 1]); med.append(np.median(np.hypot(deg(a_ - d["az"][L.tei]), deg(e_ - d["el"][L.tei]))[nl])); wn.append(np.linalg.norm(m.W))
    tm = L.T[L.tri].mean(0); ca, ce = cos_to_angles(np.full(len(L.tei), tm[0]), np.full(len(L.tei), tm[1]))
    const = np.median(np.hypot(deg(ca - d["az"][L.tei]), deg(ce - d["el"][L.tei]))[nl])
    ax[2].semilogx(lams, med, "o-", c="#C2185B"); ax[2].axvline(1e-2, ls="--", c="k", lw=1); ax[2].axhline(const, ls="-.", c="#2E7D32", label=f"constant direction ({const:.1f}°)")
    ax[2].set_ylabel("median NLOS error (deg)"); ax[2].legend(loc="upper right", fontsize=8.5); ax[2].grid(alpha=.3)
    a2 = ax[2].twinx(); a2.loglog(lams, wn, "s-", c="#555555", ms=5); a2.set_ylabel(r"$\|\hat W\|_F$ (grey)")
    ax[2].set_title("(c) RFF: effect of the penalty"); ax[2].set_xlabel(r"ridge penalty $\lambda$")
    _save(cfg, fig, "fig23_learn_stage3.png")


ALL = [fig10, fig11, fig12, fig13, fig14, fig15, fig16, fig17, fig18, fig19, fig20, fig21, fig22, fig23]
