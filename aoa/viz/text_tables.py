"""Write a text table (symbols, parameters, sample pattern, verdicts) as CSV, Markdown and a PNG picture."""
import csv
import textwrap
from .style import apply, outdir


def write(cfg, stem, title, header, rows, widths=None):
    """stem e.g. 'table04_symbols' -> results/tables/<stem>.csv and .md, results/figures/<stem>.png."""
    tdir = cfg.path("results") / "tables"
    tdir.mkdir(parents=True, exist_ok=True)
    with open(tdir / f"{stem}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)
    esc = lambda s: str(s).replace("|", "\\|")
    md = [f"**{title}**", "", "| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    md += ["| " + " | ".join(esc(c) for c in r) + " |" for r in rows]
    (tdir / f"{stem}.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    picture(cfg, stem, title, header, rows, widths)


def picture(cfg, stem, title, header, rows, widths=None):
    plt = apply(10)
    n = len(header)
    widths = widths or ([0.26, 0.74] if n == 2 else [1 / n] * n)
    chars = [max(8, int(w * 110)) for w in widths]
    wrapped = [[textwrap.fill(str(c), ch) for c, ch in zip(r, chars)] for r in rows]
    lines = [max(c.count("\n") + 1 for c in r) for r in wrapped]
    H = 0.6 + 0.22 * (sum(lines) + 1.5)
    fig, ax = plt.subplots(figsize=(10, H)); ax.axis("off")
    tb = ax.table(cellText=wrapped, colLabels=list(header), colWidths=widths, cellLoc="left", colLoc="left", loc="upper center")
    tb.auto_set_font_size(False); tb.set_fontsize(9)
    for (r, c), cell in tb.get_celld().items():
        cell.set_edgecolor("#BBBBBB"); cell.set_linewidth(0.5)
        cell.set_height((lines[r - 1] if r > 0 else 1) * 0.22 / H + 0.012)
        if r == 0:
            cell.set_text_props(fontweight="bold"); cell.set_facecolor("#EEF3F4")
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    fig.savefig(outdir(cfg) / f"{stem}.png", dpi=150, bbox_inches="tight"); plt.close(fig)


def symbol_table(cfg, n, stem):
    from aoa.common.symbols import TABLES
    t = TABLES[n]
    write(cfg, stem, f"Table {n}: {t['title']}.", t["header"], t["rows"])
