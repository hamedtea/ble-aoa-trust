"""Figure: flow chart of the gated best-case scenario (an idea diagram, nothing is computed) -> fig_gated_flow.png."""
from aoa.viz import style, flow
from matplotlib.patches import FancyBboxPatch


def make(cfg):
    plt = style.apply(11.5)
    B, O, G, GR = "#0072B2", "#D55E00", "#009E73", "#6b6b6b"
    fig, ax = plt.subplots(figsize=(11.5, 6.4)); ax.set_xlim(-1.5, 101.5); ax.set_ylim(0, 60); ax.axis("off")
    ax.text(0, 58.3, "Training phase  (training positions only, inner folds)", fontsize=12.5, fontweight="bold", color=B)
    ax.text(0, 38.7, "Test phase  (every tag–anchor packet, nothing about the true error is used)", fontsize=12.5, fontweight="bold", color=B)
    flow.box(ax, 0, 48, 30, 8, "1  Fit estimator, σ scale (A),\ntrust model with t*, κ of σ-EC", "#e8f1f8", B)
    flow.box(ax, 35, 48, 30, 8, "2  Conformal bound q̂ (90%)\nof the errors of the gated\ninner packets", "#e8f1f8", B)
    flow.box(ax, 69.5, 48, 30, 8, "3  Check q̂ ≤ τ_req\n(acceptable error); if not,\ntighten the gates", "#e8f1f8", B)
    flow.arrow(ax, 30.4, 52, 34.6, 52); flow.arrow(ax, 65.4, 52, 69.6, 52)
    y, h = 27, 8.6
    flow.box(ax, 0, y, 13, h, "Packet\n(tag–anchor)", "white", GR); flow.box(ax, 17, y, 15, h, "Estimate p̂\nand bound b", "white", GR)
    for x, t in zip((37, 58, 79), ("Gate 1\nbound b ≤ τ_req ?", "Gate 2\ntrusted, P ≥ t* ?", "Gate 3\nσ-EC: not\noverconfident ?")):
        flow.box(ax, x, y, 17, h, t, "#e8f1f8", B)
    for a, b in ((13.4, 16.6), (32.4, 36.6), (54.4, 57.6), (75.4, 78.6)):
        flow.arrow(ax, a, y + h / 2, b, y + h / 2)
    ax.text(55.9, y + h / 2 + 1.4, "yes", fontsize=10, color=G, ha="center"); ax.text(76.9, y + h / 2 + 1.4, "yes", fontsize=10, color=G, ha="center")
    flow.box(ax, 84, 10.5, 15.5, 8.6, "VALID position\nwith its bound", "#e3f4ee", G, bold=True, fs=11)
    flow.arrow(ax, 91.5, y - 0.2, 91.5, 19.4, c=G); ax.text(92.6, 22.6, "yes", fontsize=10, color=G, ha="left")
    ax.plot([81.5, 81.5], [y - 0.2, 14.8], color=O, lw=1.6); flow.arrow(ax, 81.5, 14.8, 78.6, 14.8, c=O); ax.text(82.6, 22.6, "no", fontsize=10, color=O, ha="left")
    flow.box(ax, 34, 10.5, 44, 8.6, "No valid position, with a reason code:\nbound too large · not trusted · overconfident", "#fbe9dd", O)
    for x in (45.5, 66.5):
        flow.arrow(ax, x, y - 0.2, x, 19.4, c=O); ax.text(x + 1, 22.6, "no", fontsize=10, color=O, ha="left")
    flow.arrow(ax, 45.5, y - 0.2, 45.5, 19.4, c=O)
    ax.add_patch(FancyBboxPatch((0, 0.8), 99.5, 6.6, boxstyle="round,pad=0.25,rounding_size=1.2", fc="#f4f4f4", ec=GR, lw=1.3, linestyle="--"))
    ax.text(50, 4.1, "Evaluation only (outer fold, true error known):  yield · precision of the valid set vs 0.90 · coverage per tag position ·\nmedian and 95th-percentile error · gate combinations (each alone, pairs, all three)",
            ha="center", va="center", fontsize=11, color="#222", linespacing=1.3)
    fig.savefig(style.outdir(cfg) / "fig_gated_flow.png", dpi=150, bbox_inches="tight", pad_inches=0.05)
