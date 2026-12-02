"""Imports inside aoa/chapters never go backward, and agree with the `requires` table (Table 32)."""
import ast
import re
from pathlib import Path
from aoa.common.registry import CHAPTERS, ORDER

ROOT = Path(__file__).resolve().parents[1] / "aoa" / "chapters"


def _imports(path):
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.ImportFrom) and node.module:
            yield node.module
        elif isinstance(node, ast.Import):
            for a in node.names:
                yield a.name


def test_no_backward_import_and_declared_requires():
    for chap in ORDER:
        for f in (ROOT / chap).glob("*.py"):
            for mod in _imports(f):
                m = re.match(r"aoa\.chapters\.(ch\d\d_\w+)", mod)
                if not m or m.group(1) == chap:
                    continue
                other = m.group(1)
                assert ORDER.index(other) < ORDER.index(chap), f"{f} imports later chapter {other}"
                # transitive closure of requires
                seen, todo = set(), list(CHAPTERS[chap]["requires"])
                while todo:
                    r = todo.pop()
                    if r in seen or r == "preprocess":
                        continue
                    seen.add(r)
                    todo += CHAPTERS[r]["requires"]
                assert other in seen, f"{f} imports {other} but it is not in the requires closure of {chap}"


def test_viz_and_common_do_not_import_chapters():
    for sub in ("viz", "common", "preprocess"):
        for f in (ROOT.parent / sub).glob("*.py"):
            for mod in _imports(f):
                assert not mod.startswith("aoa.chapters"), f"{f} imports {mod}"
