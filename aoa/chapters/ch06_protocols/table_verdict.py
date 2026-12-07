"""Table 13: when is recognising the position good or bad? The verdicts are the tutorial's; every number in the
evidence column is computed from Table 12 (results/cache/est_*.npz), so it follows this repository's results."""
from aoa.viz import text_tables


def _rng(v, nd=1):
    lo, hi = min(v), max(v)
    f = (lambda x: f"{x:.{nd}f}") if nd else (lambda x: f"{x:.0f}")
    return f"{f(lo)}–{f(hi)}"


def rows(t12):
    """t12: {(subset, method): (rand5 med, p90, time5 med, p90, lopo med, p90)} as written by tables.table12."""
    learn = [(s, m) for s in ("LOS", "NLOS") for m in ("RBF", "RFF")]
    r5 = [t12[k][0] for k in learn]; lo = [t12[k][4] for k in learn]
    ratio = [t12[k][4] / t12[k][0] for k in learn]
    nl_p90 = [t12[("NLOS", m)][5] for m in ("RBF", "RFF")]
    phy_p90 = [t12[("NLOS", m)][5] for m in ("MUSIC", "PDDA")]
    ub = t12[("NLOS", "UBLOX_EST")][4]; nl_med = [t12[("NLOS", m)][4] for m in ("RBF", "RFF")]
    return [
        ("Fixed room, tag at positions seen in training (fingerprinting)", "good",
         f"random 5-fold median {_rng(r5)}°; the learned multipath helps where geometry fails"),
        ("Tag at a new position in the same room", "bad",
         f"LOPO median {_rng(lo)}°, {_rng(ratio)} times that of the random split"),
        ("NLOS packets", "mixed",
         f"tail better than MUSIC and PDDA (LOPO 90th percentile {_rng(nl_p90, 0)}° against {_rng(phy_p90, 0)}°), "
         f"median {_rng(nl_med)}° only on par with filtered u-blox ({ub:.1f}°)"),
        ("Reporting accuracy with a random split", "bad",
         "optimistic: the test packets share position, angle and multipath with the training set"),
        ("New room or moved anchors", "bad",
         "features carry room-specific multipath, retraining is needed (not tested here)"),
    ]


def table13(cfg, d, E):
    from .tables import table12
    t12 = {(r[0], r[1]): tuple(r[2:]) for r in table12(d, E)}
    text_tables.write(cfg, "table13_verdict", "Table 13: When is recognising the position good or bad? (numbers from Table 12)",
                      ("Situation", "Verdict", "Evidence in the data"), rows(t12), widths=[0.32, 0.10, 0.58])
