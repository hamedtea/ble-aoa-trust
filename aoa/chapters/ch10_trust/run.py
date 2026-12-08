"""Chapter 10 entry: trust flags, sigma-EC and the gated scenario for every protocol (needs chapter 7 predictions)."""
from . import run_trust, run_sigma_ec, run_gated


def run(cfg):
    run_trust.run(cfg)
    run_sigma_ec.run(cfg)
    run_gated.run(cfg)


def figures(cfg):
    from . import fig_trust, fig_map, fig_pairs, fig_sigma_ec, fig_gated_flow, fig_gated
    from . import tables
    tables.make(cfg)
    for m in (fig_trust, fig_map, fig_pairs, fig_sigma_ec, fig_gated_flow, fig_gated):
        m.make(cfg)
    from aoa.viz import diagrams
    diagrams.fig45(cfg)         # Figure 45: repository layout of Section 11.4
