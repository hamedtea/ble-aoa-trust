"""Text tables and drawings are produced by the repository, not by the LaTeX sources."""
from pathlib import Path
import yaml
from aoa.chapters.ch03_phasors.table_pattern import rows as pattern_rows
from aoa.common.symbols import TABLES, REPO_LAYOUT
from aoa.viz.diagrams import tree_lines

M = yaml.safe_load((Path(__file__).resolve().parents[1] / "manifest" / "figures.yaml").read_text())


def test_no_item_left_to_latex():
    for kind in ("figures", "tables"):
        for key, e in M[kind].items():
            assert e.get("status") not in ("drawn_in_latex", "not_reproducible", "partial"), (kind, key, e)


def test_table3_matches_the_pdf_pattern():
    r = {a: (b, c) for a, b, c in pattern_rows()}
    assert r["0–7"][0] == "A1 (V)"
    assert r["8–15"] == ("A1, A2, …, A8 (V)", "used") and r["17–24"] == ("A1, A8, A7, …, A2 (V)", "used")
    assert r["26–33"] == ("A1, A2, …, A8 (H)", "used") and r["35–42"] == ("A1, A8, A7, …, A2 (H)", "used")
    assert [a for a, _, c in pattern_rows() if c.startswith("discarded")] == ["16", "25", "34", "43", "52", "61", "70", "79"]
    assert r["80, 81"] == ("A1, A2 (V)", "unused")


def test_symbol_tables_complete():
    assert sorted(TABLES) == [4, 7, 8, 9, 11, 15, 17, 19]
    for n, t in TABLES.items():
        assert t["rows"] and all(len(r) == len(t["header"]) and all(r) for r in t["rows"]), n


def test_repository_tree_is_well_formed():
    lines = tree_lines(REPO_LAYOUT)
    assert lines[0][0] == "ble-aoa-trust/" and lines[-1][0].startswith("`-- docs/")
    assert len(lines) == len(REPO_LAYOUT)
