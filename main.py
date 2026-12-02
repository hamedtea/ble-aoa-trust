#!/usr/bin/env python3
"""Entry point of the BLE AoA trust pipeline.

  python main.py list                                   chapter groups and their requires
  python main.py preprocess                             raw data -> data/interim/pk.npz
  python main.py run     [--chapters ch07_uncertainty ch10_trust ...]   computation (prerequisite chapters run first)
  python main.py figures [--chapters ...]               figures and tables from the cache
  python main.py all                                    preprocess, run and figures for every chapter

Options: --config configs/default.yaml  --results DIR  --protocols rand5 time5 lopo  --force (recompute even if cached)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from aoa import config                      # noqa: E402
from aoa.common import registry             # noqa: E402

# a chapter counts as done when this cache file exists
DONE = {"ch07_uncertainty": "pred_lopo.npz", "ch10_trust": "gated_lopo.json"}


def preprocess(cfg):
    from aoa.preprocess.build import build
    raw = Path(cfg["paths"]["raw"])
    raw = raw if raw.is_absolute() else config.ROOT / raw
    if not raw.exists():
        sys.exit(f"raw data not found: {raw}\nPut the data set there (data/raw is not tracked) or set paths.raw in the config.")
    out = cfg.path("interim", "pk.npz")
    cfg["paths"]["raw"] = str(raw)
    build(cfg, out)
    print("wrote", out)


def run_chapters(cfg, names, force, what):
    from aoa.common import cache
    if not cfg.path("interim", "pk.npz").exists():
        sys.exit("data/interim/pk.npz not found: run `python main.py preprocess` first (or `python main.py all`).")
    for name in registry.closure(names):
        if registry.CHAPTERS[name]["stub"]:
            print(f"[{name}] stub in V0 (docs/RECOVERY_FROM_PDF.md), skipped")
            continue
        mod = registry.module(name)
        if what == "run":
            marker = DONE.get(name)
            if marker and not force and cache.exists(cfg, marker) and name not in names:
                print(f"[{name}] cached, skipped")
                continue
            print(f"[{name}] run")
            mod.run(cfg)
        else:
            print(f"[{name}] figures")
            mod.figures(cfg)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["list", "preprocess", "run", "figures", "all"])
    ap.add_argument("--chapters", nargs="*", default=None)
    ap.add_argument("--config", default="default.yaml")
    ap.add_argument("--results", default=None)
    ap.add_argument("--protocols", nargs="*", default=None)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args(argv)
    cfg = config.load(a.config)
    if a.results:
        cfg["paths"]["results"] = a.results
    if a.protocols:
        cfg["protocols"] = a.protocols
    names = a.chapters or registry.ORDER
    if a.command == "list":
        for n in registry.ORDER:
            c = registry.CHAPTERS[n]
            print(f"{n:18s} requires {', '.join(c['requires']):55s}{'  [stub]' if c['stub'] else ''}")
    elif a.command == "preprocess":
        preprocess(cfg)
    elif a.command == "run":
        run_chapters(cfg, names, a.force, "run")
    elif a.command == "figures":
        run_chapters(cfg, names, a.force, "figures")
    else:
        preprocess(cfg)
        run_chapters(cfg, names, a.force, "run")
        run_chapters(cfg, names, a.force, "figures")


if __name__ == "__main__":
    main()
