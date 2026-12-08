"""The LaTeX tutorial prints exactly what this code computes (one RFF, seed 0, for Chapters 5-10).

Every table of Chapters 4-9 that depends on the estimators is rebuilt from results/cache and compared, row by row,
with tutorial/chapters/*.tex; a few numbers quoted in the text are checked against tools/tutorial_numbers.py.
Needs the cache of `python main.py all` (skipped otherwise)."""
import csv
import json
from pathlib import Path
import numpy as np
import pytest
from aoa import config
from aoa.common import cache

ROOT = Path(__file__).resolve().parents[1]
TEX = {p.stem: p.read_text() for p in (ROOT / "tutorial" / "chapters").glob("ch*.tex")}
cfg = config.load()
TAB = cfg.path("results") / "tables"


def _csv(name):
    f = TAB / name
    if not f.exists():
        pytest.skip(f"{name} missing: run `python main.py all` first")
    return list(csv.DictReader(open(f)))


def _in(ch, line):
    assert line in TEX[ch], f"{ch}.tex lacks: {line}"


def test_config_has_one_rff_seed():
    assert cfg["rff"]["seed"] == 0 and "protocol_bandwidth_multiplier" not in cfg["rff"]


def test_table5():
    for r in _csv("table05_calibration_effect.csv"):
        v = list(r.values())
        _in("ch04", f"{v[0]} & {v[1]} & {v[2]} & {v[3]} & {v[4]} & {v[5]} & {v[6]} & {v[7]} & {v[8]}\\\\")


def test_table12():
    for r in _csv("table12_protocols.csv"):
        if r["method"] in ("RBF", "RFF"):
            _in("ch06", f"& {r['method']} & {r['rand5_median']} / {r['rand5_p90']} & {r['time5_median']} / {r['time5_p90']} & {r['lopo_median']} / {r['lopo_p90']}\\\\")


def test_table13():
    for r in _csv("table13_verdict.csv"):
        ev = r["Evidence in the data"].replace("°", "^\\circ$").replace("–", "$--$")
        words = [w for w in ev.replace("$", " ").split() if any(c.isdigit() for c in w)]
        row = next(l for l in TEX["ch06"].splitlines() if l.startswith(r["Situation"]))
        for w in words:
            assert w.strip("(),;") in row, (r["Situation"], w)


def test_table14_rff_columns():
    fmt = lambda v: "--" if v == "" else f"{float(v):.1f}"
    lines = [l for l in TEX["ch06"].splitlines() if l[:3].strip().rstrip("&").strip().isdigit() and "$(" in l]
    for n, r in enumerate(_csv("table14_pairs.csv"), 1):
        p = [x.strip() for x in lines[n - 1].replace("\\bottomrule", "").rstrip("\\").split("&")]
        assert p[6:10] == [fmt(r["rbf_LOS"]), fmt(r["rbf_NLOS"]), fmt(r["rff_LOS"]), fmt(r["rff_NLOS"])], n


def test_table16():
    S = {r["quantity"]: r for r in _csv("table16_calibration.csv")}
    f1 = lambda k, m: f"{float(S[k][m]):.1f}"
    f2 = lambda k, m: f"{float(S[k][m]):.2f}"
    _in("ch07", " & ".join(f"{f1('med_los', m)} / {f1('med_nlos', m)}" for m in ("raw", "A", "B")))
    _in("ch07", " & ".join(f"{f2('c_los', m)} / {f2('c_nlos', m)} / {f2('c_all', m)}" for m in ("raw", "A", "B")))
    _in("ch07", " & ".join(f"{f2('std_az', m)}, {f2('std_el', m)}" for m in ("raw", "A", "B")))


@pytest.mark.parametrize("ch, name", [("ch08", "table18_wae_k10.csv"), ("ch09", "table21_position_k10.csv")])
def test_tables_18_21(ch, name):
    lab = {"equal": "equal", "RFF-A": "RFF-A", "RFF-B": "RFF-B", "own": "own $\\sigma$"}
    for r in _csv(name):
        _in(ch, f"& {lab[r['weights']]} & {r['LOS']} & {r['NLOS']} & {r['mixed']}\\\\")


def test_tables_20_22():
    for r in _csv("table22_best.csv"):
        m, p = (x.replace(" + own:", " + own $\\sigma$:") for x in (r["best_median"], r["best_p95"]))
        _in("ch09", f"{r['scenario']} & {r['K']} & {m} & {p}\\\\")


def test_text_numbers():
    f = TAB / "tutorial_numbers.json"
    if not f.exists():
        pytest.skip("run `python tools/tutorial_numbers.py` first")
    N = json.loads(f.read_text())
    c5, c7 = N["ch5"], N["ch7"]
    _in("ch05", f"RBF is ${c5['packet60_rbf']}^\\circ$ and RFF ${c5['packet60_rff']}^\\circ$ from the truth")
    _in("ch05", f"is {c5['eff_params_0.01']} of 1\\,500 at $\\lambda=10^{{-2}}$")
    _in("ch05", f"falls from ${c5['pos_nlos_median_rff']}^\\circ$ at $\\lambda=10^{{-2}}$ to ${c5['pos_nlos_median_rff_lambda100']}^\\circ$")
    _in("ch07", f"are ${c7['lopo_median_los']}^\\circ$ and ${c7['lopo_median_nlos']}^\\circ$")
    _in("ch07", f"3.3--3.6 in every fold") if (c7["eta_min"], c7["eta_max"]) == (3.3, 3.6) else pytest.fail("eta range changed")
    _in("ch07", f"from ${c7['riskcov_median_1']}^\\circ$ (all packets) to ${c7['riskcov_median_0.8']}^\\circ$")


def test_chapter10_tables():
    P = {"rand5": "Random", "time5": "Time-block", "lopo": "LOPO"}
    for r in _csv("table25_thresholds.csv"):
        name = {"rand5": "Random 5-fold", "time5": "Time-block 5-fold", "lopo": "LOPO"}[r["protocol"]]
        _in("ch10", f"& {name} & {r['folds']} & {r['tau_q_dm']} & {r['t_star_A']} & {r['t_star_B']} \\\\")
    for r in _csv("table30_gated.csv"):
        _in("ch10", f"& {r['valid']} & {r['yield_pct']} & {r['qhat_dm']} & {r['coverage_pct']} & {r['precision_pct']} & {r['median_all_valid_dm']} & {r['p95_all_valid_dm']} & {r['feasible_folds']} \\\\")
    for r in _csv("table26_trust.csv"):
        _in("ch10", f"& {r['method']} & {r['t_star']} &")
        _in("ch10", f"& {r['precision']} & {r['recall']} & {r['AUROC']} &")


FIGS = {2: "fig02_worked_example", 3: "fig03_room_frame", 4: "fig04_board_frame", 5: "fig05_ublox_error", 6: "fig06_ublox_vs_geometry", 7: "fig07_cfo",
        8: "fig08_packet_phasors", 9: "fig09_calibration", 10: "fig10_bartlett", 11: "fig11_music_covariance", 12: "fig12_music_eigen",
        13: "fig13_music_cost", 14: "fig14_pdda_ratios", 15: "fig15_pdda_votes", 16: "fig16_pdda_sum", 17: "fig17_compare",
        18: "fig18_learn_stage1", 19: "fig19_rbf_graph", 20: "fig20_kmeans", 21: "fig21_rbf_data", 22: "fig22_rff_kernel",
        23: "fig23_learn_stage3", 24: "fig24_protocols", 25: "fig25_cdf_protocols", 27: "fig27_calibration_lopo", 28: "fig28_wae_bars",
        29: "fig29_wae_p95", 31: "fig31_position_bars", 32: "fig32_position_cdf"}


def test_tutorial_figures_are_code_output():
    out = cfg.path("results") / "figures"
    if not (out / "fig10_bartlett.png").exists():
        pytest.skip("run `python main.py all` first")
    tut = ROOT / "tutorial" / "figures"
    pairs = [(f"fig{n}.png", f"{name}.png") for n, name in FIGS.items()] + [(f"{t}.png", f"{c}.png") for t, c in (
        ("fig_opt_los", "fig_trust_los"), ("fig_opt_nlos", "fig_trust_nlos"), ("fig_opt_mixed", "fig_trust_mixed"), ("fig_AB_cv2", "fig_calibration_ab"),
        ("fig37_map", "fig_map"), ("fig_sigma_ec", "fig_sigma_ec"), ("fig_gated_flow", "fig_gated_flow"), ("fig_gated_main", "fig_gated_main"),
        ("fig_gated_combinations", "fig_gated_combinations"), ("fig_gated_cdf", "fig_gated_cdf"))]
    for t, c in pairs:
        assert (tut / t).read_bytes() == (out / c).read_bytes(), f"tutorial {t} differs from results/figures/{c}"
