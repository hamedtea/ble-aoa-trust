"""Chapter modules and their dependencies (the `requires` lists of Table 32).

Each chapter group exposes run(cfg) (computation, writes results/cache) and figures(cfg) (writes results/figures).
main.py resolves `requires` and runs the missing prerequisites first. tests/test_imports.py checks that the
imports inside aoa/chapters agree with this table and never go backward.
"""
import importlib

CHAPTERS = {
    "ch02_geometry":    dict(requires=["preprocess"],                            stub=False),
    "ch03_phasors":     dict(requires=["ch02_geometry"],                         stub=False),
    "ch04_model":       dict(requires=["ch03_phasors"],                          stub=False),
    "ch05_estimators":  dict(requires=["ch03_phasors", "ch04_model"],            stub=False),
    "ch06_protocols":   dict(requires=["ch05_estimators"],                       stub=False),
    "ch07_uncertainty": dict(requires=["ch05_estimators", "ch06_protocols"],     stub=False),
    "ch08_weighting":   dict(requires=["ch05_estimators", "ch07_uncertainty"],   stub=False),
    "ch09_position":    dict(requires=["ch07_uncertainty", "ch08_weighting"],    stub=False),
    "ch10_trust":       dict(requires=["ch06_protocols", "ch07_uncertainty", "ch09_position"], stub=False),
}
ORDER = list(CHAPTERS)


def closure(names):
    """Chapters needed to run `names`, in dependency order."""
    need = set()

    def add(n):
        if n in need or n == "preprocess":
            return
        need.add(n)
        for r in CHAPTERS[n]["requires"]:
            add(r)
    for n in names:
        add(n)
    return [c for c in ORDER if c in need]


def module(name):
    return importlib.import_module(f"aoa.chapters.{name}.run")
