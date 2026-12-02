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


def fig10(cfg):
    plt = apply(11); c = Ctx(cfg, P_LOS)
    B = ols.bartlett(c.q1, c.A)[0]; g0 = B.argmax()
    az, el, agp, egp = ols.estimate(c.q1, np.array([c.lam]), return_peak=True)
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.8))
    im = ax[0].imshow(c.mapimg(B / B.max()), origin="lower", extent=(-90, 90, -90, 90), cmap="viridis"); plt.colorbar(im, ax=ax[0], label="power / maximum")
    ax[0].plot(*c.truth, "wo", mfc="none", ms=10); ax[0].plot(deg(agp), deg(egp), "kx", ms=9); ax[0].plot(deg(az), deg(el), "r+", ms=11)
    ax[0].set_xlabel("azimuth (deg)"); ax[0].set_ylabel("elevation (deg)"); ax[0].set_title("(a) Bartlett power, Eq. (14)")
    M = c.mapimg(B); ia, ie = np.abs(AX - deg(agp[0])).argmin(), np.abs(AX - deg(egp[0])).argmin()
    ax[1].plot(AX, M[ie], label="along azimuth"); ax[1].plot(AX, M[:, ia], label="along elevation")
    ax[1].axvline(c.truth[0], ls=":", c="C0"); ax[1].axvline(c.truth[1], ls=":", c="C1"); ax[1].set_xlabel("angle (deg)"); ax[1].set_ylabel("power"); ax[1].legend(); ax[1].set_title("(b) cuts through the peak")
    _save(cfg, fig, "fig10_bartlett.png")


def fig11(cfg):
    plt = apply(11); c = Ctx(cfg, P_LOS); q = c.q1[0]
    R = 0.5 * (q[0][:, None] * np.conj(q[0])[None] + q[1][:, None] * np.conj(q[1])[None])
    a = steering(np.array([c.lam]), np.array([c.d["az"][c.i]]), np.array([c.d["el"][c.i]]))[0]
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
    for a_, M, t, cm in ((ax[0], np.abs(R), "(a) |R|", "viridis"), (ax[1], deg(np.angle(R)), "(b) phase of R (deg)", "twilight"), (ax[2], deg(np.angle(a[:, None] * np.conj(a)[None])), "(c) plane wave at the true direction", "twilight")):
        im = a_.imshow(M, cmap=cm); a_.set_xticks(range(8)); a_.set_xticklabels([f"A{k+1}" for k in range(8)]); a_.set_yticks(range(8)); a_.set_yticklabels([f"A{k+1}" for k in range(8)]); a_.set_title(t); plt.colorbar(im, ax=a_)
    _save(cfg, fig, "fig11_music_covariance.png")


def fig12(cfg):
    plt = apply(11); c = Ctx(cfg, P_LOS); q = c.q1
    e1, l1, l2, ac = music.eigvec(q)
    R = 0.5 * sum(q[0, p][:, None] * np.conj(q[0, p])[None] for p in (0, 1)); ev = np.sort(np.linalg.eigvalsh(R))[::-1][:2]
    a = steering(np.array([c.lam]), np.array([c.d["az"][c.i]]), np.array([c.d["el"][c.i]]))[0]
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5))
    ax[0].bar([0, 1], ev * 2 if False else ev, color="C0", label="eigen-solver"); ax[0].plot([0, 1], [l1[0], l2[0]], "k*", ms=12, label="closed form, Eq. (24)")
    ax[0].set_xticks([0, 1]); ax[0].set_xticklabels(["λ1", "λ2"]); ax[0].set_title(f"(a) |c| = {ac[0]:.1f}, λ1/λ2 = {l1[0]/l2[0]:.1f}"); ax[0].legend()
    for lab, v in (("V", q[0, 0]), ("H", q[0, 1]), ("e1", e1[0] * np.conj(e1[0][0]) / abs(e1[0][0])), ("model", a)):
        ax[1].plot(range(1, 9), deg(np.unwrap(np.angle(v / v[0]))), "o-", label=lab)
    ax[1].set_xlabel("antenna"); ax[1].set_ylabel("phase relative to A1 (deg)"); ax[1].legend(); ax[1].set_title("(b) phases")
    _save(cfg, fig, "fig12_music_eigen.png")


def fig13(cfg):
    plt = apply(11); c = Ctx(cfg, P_LOS)
    C = music.cost(music.eigvec(c.q1)[0], c.A)[0]; M = c.mapimg(C); g = C.argmin()
    fig = plt.figure(figsize=(8, 6)); ax = fig.add_subplot(111, projection="3d")
    X, Y = np.meshgrid(AX[::2], AX[::2]); ax.plot_surface(X, Y, M[::2, ::2], cmap="viridis", alpha=.9)
    ax.contourf(X, Y, M[::2, ::2], zdir="z", offset=M.max() * 1.05, cmap="viridis", alpha=.6)
    ax.scatter([deg(AZ_G[g])], [deg(EL_G[g])], [C[g]], c="orange", s=60); ax.set_xlabel("azimuth"); ax.set_ylabel("elevation"); ax.set_zlabel("C_M"); ax.invert_zaxis()
    ax.set_title(f"MUSIC cost, minimum {C[g]:.2f} at ({deg(AZ_G[g]):.1f}°, {deg(EL_G[g]):.1f}°)")
    _save(cfg, fig, "fig13_music_cost.png")


def fig14(cfg):
    plt = apply(11); c = Ctx(cfg, P_LOS); q = c.q1[0]; x = q.mean(0)[1:]
    a = steering(np.array([c.lam]), np.array([c.d["az"][c.i]]), np.array([c.d["el"][c.i]]))[0][1:]
    fig, ax = plt.subplots(1, 2, figsize=(12, 5))
    for k in range(7):
        ax[0].plot([0, q[0, k + 1].real], [0, q[0, k + 1].imag], "C0", lw=.8); ax[0].plot([0, q[1, k + 1].real], [0, q[1, k + 1].imag], "C3", lw=.8)
        ax[0].plot([x[k].real, a[k].real], [x[k].imag, a[k].imag], "k--", lw=.8)
    ax[0].plot(x.real, x.imag, "kD", label="mean x_k"); ax[0].plot(a.real, a.imag, "o", mfc="none", label="model a_k"); ax[0].set_aspect("equal"); ax[0].legend(); ax[0].set_title("(a) V (blue), H (red), mean")
    dk = np.angle(q[0, 1:] * np.conj(q[1, 1:])); ax[1].bar(np.arange(2, 9) - .2, np.abs(x), .4, label="|x_k|"); ax[1].bar(np.arange(2, 9) + .2, np.abs(np.cos(dk / 2)), .4, label="|cos(Δk/2)|"); ax[1].legend(); ax[1].set_xlabel("antenna"); ax[1].set_title("(b) modulus and closed form, Eq. (27)")
    _save(cfg, fig, "fig14_pdda_ratios.png")


def _votes(c, u_az, u_el):
    yB, zB = direction_cosines(np.radians(np.array([u_az])), np.radians(np.array([u_el])))
    a = np.exp(1j * (2 * np.pi / c.lam) * (ANT_DY * yB[0] + ANT_DZ * zB[0]))
    x = c.q1[0].mean(0)
    return np.abs(x[1:]) * np.cos(np.angle(x[1:]) - np.angle(a[1:])), np.abs(x[1:])


def fig15(cfg):
    plt = apply(11); c = Ctx(cfg, P_LOS)
    S = pdda.vote(c.q1, c.A)[0]; g = S.argmax(); win = (deg(AZ_G[g]), deg(EL_G[g]))
    v0, w = _votes(c, *c.truth); v1, _ = _votes(c, *win)
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5)); k = np.arange(2, 9)
    ax[0].bar(k, w, .6, color="lightgrey", label="weight |x_k|"); ax[0].bar(k - .15, v0, .3, color="k", label="true direction"); ax[0].bar(k + .15, v1, .3, color="orange", label="PDDA minimum"); ax[0].legend(); ax[0].set_title(f"(a) votes: S = {v0.sum():.2f} (true), {v1.sum():.2f} (PDDA)")
    x = c.q1[0].mean(0)[1:]
    for lab, (az, el) in (("true", c.truth), ("PDDA", win)):
        yB, zB = direction_cosines(np.radians([az]), np.radians([el])); a = np.exp(1j * (2 * np.pi / c.lam) * (ANT_DY * yB[0] + ANT_DZ * zB[0]))[1:]
        ax[1].plot(k, deg(np.angle(x * np.conj(a))), "o-", label=lab)
    ax[1].set_title("(b) phase errors (deg)"); ax[1].legend()
    _save(cfg, fig, "fig15_pdda_votes.png")


def fig16(cfg):
    plt = apply(11); c = Ctx(cfg, P_LOS)
    S = pdda.vote(c.q1, c.A)[0]; g = S.argmax(); win = (deg(AZ_G[g]), deg(EL_G[g]))
    cands = [("true", *c.truth), ("PDDA", *win), ("az+15", win[0] + 15, win[1]), ("az+30", win[0] + 30, win[1]), ("az-15", win[0] - 15, win[1]), ("el+15", win[0], win[1] + 15)]
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8)); bottom = np.zeros(len(cands)); bp = np.zeros(len(cands))
    V = np.array([_votes(c, a, e)[0] for _, a, e in cands])
    for k in range(7):
        pos = np.where(V[:, k] > 0, V[:, k], 0); neg = np.where(V[:, k] < 0, V[:, k], 0)
        ax[0].bar(range(6), pos, bottom=bp, label=f"A{k+2}"); ax[0].bar(range(6), neg, bottom=bottom); bp += pos; bottom += neg
    ax[0].plot(range(6), V.sum(1), "kD"); ax[0].set_xticks(range(6)); ax[0].set_xticklabels([n for n, _, _ in cands], rotation=30); ax[0].legend(ncol=2, fontsize=7); ax[0].set_title("(a) stacked votes, diamond: sum S")
    im = ax[1].imshow(c.mapimg(S), origin="lower", extent=(-90, 90, -90, 90)); plt.colorbar(im, ax=ax[1], label="S(u)"); ax[1].plot(*win, "r*", ms=12); ax[1].plot(*c.truth, "wo", mfc="none"); ax[1].set_title("(b) total vote S(u)")
    _save(cfg, fig, "fig16_pdda_sum.png")


def fig17(cfg):
    plt = apply(11); c = Ctx(cfg, P_LOS)
    B = ols.bartlett(c.q1, c.A)[0]; CM = 1 - music.cost(music.eigvec(c.q1)[0], c.A)[0]; S = pdda.vote(c.q1, c.A)[0]
    az, el, agp, egp = ols.estimate(c.q1, np.array([c.lam]), return_peak=True)
    ma = music.estimate(c.q1, np.array([c.lam])); pa = pdda.estimate(c.q1, np.array([c.lam]))
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.8))
    for v, col, nm in ((B / B.max(), "C0", "OLS (Bartlett)"), (CM / CM.max(), "C1", "MUSIC (1-C_M)"), (S / S.max(), "C2", "PDDA (S)")):
        ax[0].contour(AX, AX, c.mapimg(v), levels=[.5, .8], colors=col, linestyles=["--", "-"])
    ax[0].plot(deg(az), deg(el), "+", c="C0", ms=11); ax[0].plot(deg(agp), deg(egp), ".", c="C0"); ax[0].plot(deg(ma[0]), deg(ma[1]), "x", c="C1", ms=9); ax[0].plot(deg(pa[0]), deg(pa[1]), "*", c="C2", ms=11); ax[0].plot(*c.truth, "ko", mfc="none", ms=10); ax[0].set_title("(a) estimates and fit regions")
    errs = {"OLS grid": np.hypot(deg(agp[0]) - c.truth[0], deg(egp[0]) - c.truth[1]), "OLS refined": np.hypot(deg(az[0]) - c.truth[0], deg(el[0]) - c.truth[1]), "MUSIC": np.hypot(deg(ma[0][0]) - c.truth[0], deg(ma[1][0]) - c.truth[1]), "PDDA": np.hypot(deg(pa[0][0]) - c.truth[0], deg(pa[1][0]) - c.truth[1])}
    ax[1].bar(list(errs), list(errs.values())); ax[1].set_ylabel("2D error (deg)"); ax[1].set_title("(b) 2D angle error"); ax[1].tick_params(axis="x", rotation=20)
    rat = []
    for v in (B, CM, S):
        g = v.argmax(); far = np.hypot(deg(AZ_G) - deg(AZ_G[g]), deg(EL_G) - deg(EL_G[g])) >= 40; rat.append(v[far].max() / v[g])
    ax[2].bar(["OLS", "MUSIC", "PDDA"], rat); ax[2].set_title("(c) best value ≥ 40° away / winner")
    _save(cfg, fig, "fig17_compare.png")


class Learn:
    """RBF and RFF trained on the other seven positions (the fold of the example packet)."""
    def __init__(self, cfg, i=P_NLOS):
        self.c = Ctx(cfg, i); d = self.c.d
        yB, zB = direction_cosines(d["az"], d["el"]); self.T = np.stack([yB, zB], 1)
        self.tri = np.where(self.c.tr)[0]; self.tei = np.where(~self.c.tr)[0]
        self.ftr = phase_features(d["Q"], d["anc"], self.tri, self.c.O); self.fte = phase_features(d["Q"], d["anc"], self.tei, self.c.O)
        self.rbf = RBF().fit(self.ftr, self.T[self.tri]); self.rff = RFF().fit(self.ftr, self.T[self.tri])
        self.fi = phase_features(d["Q"], d["anc"], np.array([i]), self.c.O)


def fig18(cfg):
    plt = apply(11); L = Learn(cfg); d = L.c.d; i = L.c.i
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
    f = L.fi[0]; ax[0].bar(range(14), f[:14], label="cos"); ax[0].bar(range(14), f[14:], hatch="//", fill=False, label="sin"); ax[0].set_title("(a) the 28 features"); ax[0].legend()
    ax[1].scatter(*L.T[L.tri].T, c="grey", s=4); ax[1].scatter(*L.T[L.tei].T, c="g", s=4); ax[1].plot(*L.T[i], "ko", mfc="none", ms=10); ax[1].set_xlabel("y_B"); ax[1].set_ylabel("z_B"); ax[1].set_title("(b) targets")
    _save(cfg, fig, "fig18_learn_stage1.png")


def fig19(cfg):
    plt = apply(10); L = Learn(cfg); act = L.rbf.phi(L.fi)[0]; contrib = act[:, None] * L.rbf.W; top = np.argsort(-np.abs(contrib).max(1))[:8]
    fig, ax = plt.subplots(figsize=(11, 6)); ax.axis("off")
    for k in range(28):
        ax.scatter([0.05], [0.97 - k * .033], s=60, color=plt.cm.coolwarm((L.fi[0][k] + 1) / 2))
    for r, m in enumerate(top):
        y = .9 - r * .1; ax.scatter([.45], [y], s=300, color=plt.cm.viridis(act[m]), zorder=3); ax.text(.3, y, f"#{m}: act {act[m]:.2f}, d={np.sqrt(((L.fi[0] - L.rbf.C[m]) ** 2).sum()) / L.rbf.sc:.2f} sc", fontsize=8, ha="right")
        for o, yy in ((0, .65), (1, .35)):
            ax.plot([.45, .9], [y, yy], color="r" if contrib[m, o] > 0 else "b", lw=abs(contrib[m, o]) * 3 + .3, zorder=1)
    p = L.rbf.predict(L.fi)[0][0]; ax.text(.92, .65, f"ŷB={p[0]:.2f}\n(true {L.T[L.c.i][0]:.2f})"); ax.text(.92, .35, f"ẑB={p[1]:.2f}\n(true {L.T[L.c.i][1]:.2f})")
    ax.text(.3, .02, "292 other bumps collapsed", fontsize=8); ax.set_xlim(0, 1.1); ax.set_ylim(0, 1)
    _save(cfg, fig, "fig19_rbf_graph.png")


def fig20(cfg):
    plt = apply(11); L = Learn(cfg); d = L.c.d
    from scipy.cluster.vq import vq
    lab, _ = vq(L.ftr, L.rbf.C); n = np.bincount(lab, minlength=300); los = d["los"][L.tri]; az, el = deg(d["az"][L.tri]), deg(d["el"][L.tri]); pos = (d["gx"] * 3 + d["gy"])[L.tri]
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.6)); ax[0].bar(range(300), np.sort(n)[::-1]); ax[0].axhline(np.median(n), ls="--", c="k"); ax[0].set_title("(a) packets per cluster")
    ma = [az[lab == m].mean() if n[m] else np.nan for m in range(300)]; me = [el[lab == m].mean() if n[m] else np.nan for m in range(300)]; sh = [(~los)[lab == m].mean() if n[m] else np.nan for m in range(300)]
    sc = ax[1].scatter(ma, me, s=n * 2, c=sh, cmap="coolwarm", alpha=.7); plt.colorbar(sc, ax=ax[1], label="share NLOS"); ax[1].set_xlabel("mean true azimuth"); ax[1].set_ylabel("mean true elevation"); ax[1].set_title("(b) clusters")
    ax[2].hist([len(set(pos[lab == m])) for m in range(300) if n[m]], bins=range(1, 9)); ax[2].set_title("(c) tag positions per cluster")
    _save(cfg, fig, "fig20_kmeans.png")


def fig21(cfg):
    plt = apply(11); L = Learn(cfg); d = L.c.d; act = L.rbf.phi(L.fte); p = L.rbf.predict(L.fte)[0]; az, el = cos_to_angles(p[:, 0], p[:, 1])
    e = np.hypot(deg(az - d["az"][L.tei]), deg(el - d["el"][L.tei])); a1 = L.rbf.phi(L.fi)[0]
    fig, ax = plt.subplots(1, 3, figsize=(16, 4.6)); ax[0].plot(np.sort(a1)[::-1][:30], "o-", label="packet 60"); ax[0].set_title("(a) 30 largest activations"); ax[0].legend()
    ct = a1 * L.rbf.W[:, 1]; o = np.argsort(-np.abs(ct))[:15]; ax[1].bar(range(15), ct[o]); ax[1].set_title(f"(b) contributions to ẑB (sum over 300 = {ct.sum():.2f})")
    ax[2].scatter(act.max(1), e, s=3, c=d["los"][L.tei], cmap="coolwarm_r"); ax[2].set_xlabel("largest bump activation"); ax[2].set_ylabel("2D error (deg)"); ax[2].set_title("(c) activation against error")
    _save(cfg, fig, "fig21_rbf_data.png")


def fig22(cfg):
    plt = apply(11); L = Learn(cfg); rng = np.random.default_rng(0); f = L.ftr
    sub = rng.choice(len(f), 600, replace=False); dd = cdist(f[sub], f[sub], "sqeuclidean"); s2 = np.median(dd[dd > 0]) / 2
    I = rng.integers(0, len(f), (4000, 2)); K = np.exp(-((f[I[:, 0]] - f[I[:, 1]]) ** 2).sum(1) / (2 * s2))
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6)); Ds = [50, 100, 200, 500, 1000, 1500, 3000]; rms = []
    for D in Ds:
        W = rng.standard_normal((D, 28)) / np.sqrt(s2); b = rng.uniform(0, 2 * np.pi, D); ph = lambda x: np.sqrt(2 / D) * np.cos(x @ W.T + b)
        kk = (ph(f[I[:, 0]]) * ph(f[I[:, 1]])).sum(1); rms.append(np.sqrt(np.mean((kk - K) ** 2)))
        if D == 1500: ax[0].scatter(K, kk, s=2); ax[0].plot([0, 1], [0, 1], "k-", lw=.8); ax[0].set_title(f"(a) D = 1500, rms {rms[-1]:.3f}")
    ax[1].loglog(Ds, rms, "o-"); ax[1].loglog(Ds, rms[0] * np.sqrt(Ds[0] / np.array(Ds)), "k--", label="D^-1/2"); ax[1].legend(); ax[1].set_xlabel("D"); ax[1].set_title("(b) rms error against D")
    _save(cfg, fig, "fig22_rff_kernel.png")


def fig23(cfg):
    plt = apply(11); L = Learn(cfg); d = L.c.d
    pr, pf = L.rbf.predict(L.fi)[0][0], L.rff.predict(L.fi)[0][0]; ar, er = cos_to_angles(*pr); af, ef = cos_to_angles(*pf)
    fig, ax = plt.subplots(1, 3, figsize=(17, 4.8)); trd = np.unique(np.round(np.stack([deg(d["az"][L.tri]), deg(d["el"][L.tri])], 1), 2), axis=0)
    ax[0].plot(*trd.T, ".", c="lightgrey"); ax[0].plot(*L.c.truth, "ko", mfc="none", ms=12); ax[0].plot(deg(ar), deg(er), "gx", ms=10); ax[0].plot(deg(af), deg(ef), "*", c="C3", ms=12); ax[0].set_title("(a) packet 60, position held out")
    nl = ~d["los"][L.tei]
    for m, c, nm in ((L.rbf, "g", "RBF"), (L.rff, "C3", "RFF")):
        p = m.predict(L.fte)[0]; a_, e_ = cos_to_angles(p[:, 0], p[:, 1]); err = np.hypot(deg(a_ - d["az"][L.tei]), deg(e_ - d["el"][L.tei]))[nl]; x = np.sort(err)
        ax[1].plot(x, np.arange(1, len(x) + 1) / len(x), c, label=f"{nm}, median {np.median(err):.1f}°")
    ax[1].legend(); ax[1].set_title("(b) NLOS packets of the held-out position")
    lams = 10.0 ** np.arange(-8, 3); med = []; wn = []
    for lam in lams:
        m = RFF(ridge=lam).fit(L.ftr, L.T[L.tri]); p = m.predict(L.fte)[0]; a_, e_ = cos_to_angles(p[:, 0], p[:, 1]); med.append(np.median(np.hypot(deg(a_ - d["az"][L.tei]), deg(e_ - d["el"][L.tei]))[nl])); wn.append(np.linalg.norm(m.W))
    ax[2].semilogx(lams, med, "o-", c="C3"); ax[2].axvline(1e-2, ls="--", c="k"); a2 = ax[2].twinx(); a2.loglog(lams, wn, "s-", c="grey"); ax[2].set_title("(c) RFF: effect of the penalty"); ax[2].set_xlabel("ridge penalty")
    _save(cfg, fig, "fig23_learn_stage3.png")


ALL = [fig10, fig11, fig12, fig13, fig14, fig15, fig16, fig17, fig18, fig19, fig20, fig21, fig22, fig23]
