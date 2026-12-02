from pathlib import Path
import importlib
import yaml

M = yaml.safe_load((Path(__file__).resolve().parents[1] / "manifest" / "figures.yaml").read_text())


def test_implemented_entries_point_to_importable_functions():
    for kind in ("figures", "tables"):
        for key, e in M[kind].items():
            if e.get("status") == "implemented" and "module" in e:
                mod = importlib.import_module(e["module"])
                assert hasattr(mod, e["function"]), (key, e)
