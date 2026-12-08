"""Figure 1 (processing chain) and Figure 45 (repository layout), drawn with matplotlib instead of TikZ/LaTeX."""
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from .style import apply, outdir

INK, PANEL, HI = "#222222", "#F2F2F2", "#E6F2F3"


def _box(ax, x, y, w, h, txt, fc="white", fs=9.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.08", fc=fc, ec=INK, lw=1.0))
    ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center", fontsize=fs, linespacing=1.2)


def _arr(ax, p0, p1, conn="arc3"):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="-|>", mutation_scale=11, color=INK, lw=1.1, shrinkA=0, shrinkB=0, connectionstyle=conn, zorder=5))


def fig1(cfg):
    plt = apply(10)
    fig, ax = plt.subplots(figsize=(10, 11.2)); ax.set_xlim(0, 10); ax.set_ylim(0, 11.2); ax.axis("off")
    # (a) the plan at the start
    ax.text(0.05, 10.75, "(a)", fontsize=12, fontweight="bold")
    top = [(0.5, "IQ packets\n(CTE, 8 antennas, V/H)", 2.1), (3.0, "Phasors\nq^c_p,k", 0.9), (4.3, "Estimators\nOLS, MUSIC, PDDA\nRBF, RFF", 1.9),
           (6.6, "(az, el)\nper packet", 1.1)]
    for x, t, w in top:
        _box(ax, x, 10.35, w, 0.75, t)
    for (x0, _, w0), (x1, _, _) in zip(top, top[1:]):
        _arr(ax, (x0 + w0, 10.72), (x1, 10.72))
    mid = [(4.5, "RFF uncertainty\nσ_A, σ_B, σ-EC", 1.6), (6.6, "Plane-constrained\nposition (x, y)", 1.6), (8.7, "Trust and\nσ-EC flags", 1.1)]
    for x, t, w in mid:
        _box(ax, x, 9.25, w, 0.6, t)
    _arr(ax, (5.25, 10.35), (5.25, 9.85)); _arr(ax, (7.15, 10.35), (7.35, 9.85))
    _arr(ax, (6.1, 9.55), (6.6, 9.55)); _arr(ax, (8.2, 9.55), (8.7, 9.55))
    # (b) the chain after the development: four chapter panels
    ax.text(0.05, 8.55, "(b)", fontsize=12, fontweight="bold")
    rows = [
        ("Signal\nCh. 2–4", ["IQ packets\n(82 samples, 8 antennas, V/H)", "CFO removal, one phasor q_p,k\nper antenna and polarization", "plane-wave model,\noptional phase offsets"]),
        ("Angle\nCh. 5–6", ["physics: OLS, MUSIC, PDDA\nor learning: RBF, RFF", "(az, el) per packet", "error against laser\ntruth: LOPO, nested"]),
        ("Position\nCh. 7–9", ["Bayesian RFF variance,\nmethods A, B: σ_az, σ_el", "weights; K packets fused;\nplane-constrained position (x, y)", "position radius r\n(Eq. (66))"]),
        ("Flags\nCh. 10", ["trust flag: score P,\nthreshold t*; σ-EC class", "three gates and\nconformal bound q̂", "valid position with\nerror bound"]),
    ]
    xs, w, h = [1.1, 4.0, 6.95], 2.75, 0.62
    for i, (lab, cells) in enumerate(rows):
        y = 7.75 - i * 1.6
        ax.add_patch(FancyBboxPatch((0.55, y - 0.2), 9.25, h + 0.4, boxstyle="round,pad=0,rounding_size=0.06", fc=PANEL, ec="#BBBBBB", lw=0.8))
        ax.text(0.8, y + h / 2, lab, rotation=90, ha="center", va="center", fontsize=9.5, fontweight="bold")
        for j, (x, t) in enumerate(zip(xs, cells)):
            _box(ax, x, y, w, h, t, fc=HI if (i == 3 and j == 2) else "white", fs=9)
            if j < 2:
                _arr(ax, (x + w, y + h / 2), (xs[j + 1], y + h / 2))
        if i < 3:   # elbow from the last box of a row to the first box of the next
            yb = y - 1.6
            ax.plot([xs[2] + w / 2, xs[2] + w / 2, xs[0] + w / 2], [y, y - 0.4, y - 0.4], color=INK, lw=1.1, zorder=5)
            _arr(ax, (xs[0] + w / 2, y - 0.4), (xs[0] + w / 2, yb + h))
    _box(ax, 0.55, 2.05, 9.25, 0.6, "every fitted part is rebuilt in each outer fold from its inner\nfolds; protocols: random, time-block and leave-one-position-out", fc=HI)
    ax.set_ylim(1.95, 11.2)
    fig.savefig(outdir(cfg) / "fig01_processing_chain.png", dpi=150, bbox_inches="tight"); plt.close(fig)


def tree_lines(layout):
    """REPO_LAYOUT -> lines with |-- connectors; the last child of a node gets '`--'."""
    out = []
    for i, (name, note, dep) in enumerate(layout):
        if dep == 0:
            out.append((name, note)); continue
        nxt = [d for _, _, d in layout[i + 1:]]
        last = not any(d == dep for d in nxt[: next((j for j, d in enumerate(nxt) if d < dep), len(nxt))])
        pre = ""
        for lvl in range(1, dep):
            more = any(d == lvl for d in [d for _, _, d in layout[i + 1:]][: next((j for j, (_, _, d) in enumerate(layout[i + 1:]) if d < lvl), len(layout) - i - 1)])
            pre += "|   " if more else "    "
        out.append((pre + ("`-- " if last else "|-- ") + name, note))
    return out


def fig45(cfg):
    from aoa.common.symbols import REPO_LAYOUT
    lines = tree_lines(REPO_LAYOUT)
    (cfg.path("results") / "tables").mkdir(parents=True, exist_ok=True)
    w = max(len(a) for a, _ in lines) + 2
    (cfg.path("results") / "tables" / "fig45_repository_layout.txt").write_text(
        "\n".join(f"{a:<{w}}{b}" for a, b in lines) + "\n", encoding="utf-8")
    plt = apply(9)
    fig, ax = plt.subplots(figsize=(10.5, 0.2 * len(lines) + 0.4)); ax.axis("off"); ax.set_xlim(0, 1); ax.set_ylim(len(lines), -0.5)
    for i, (a, b) in enumerate(lines):
        ax.text(0.0, i, a, family="monospace", fontsize=8.5, va="center")
        ax.text(1.0, i, b, fontsize=8.5, va="center", ha="right", color="#444444")
    fig.savefig(outdir(cfg) / "fig45_repository_layout.png", dpi=150, bbox_inches="tight"); plt.close(fig)
