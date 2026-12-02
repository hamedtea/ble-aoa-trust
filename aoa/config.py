"""Configuration: YAML file -> attribute dictionary, plus path helpers."""
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]


class Cfg(dict):
    """dict with attribute access (cfg.rff.ridge)."""
    def __getattr__(self, k):
        try:
            v = self[k]
        except KeyError as e:
            raise AttributeError(k) from e
        return Cfg(v) if isinstance(v, dict) else v

    def path(self, key, *parts):
        p = ROOT / self["paths"][key]
        p.mkdir(parents=True, exist_ok=True) if key != "raw" else None
        return p.joinpath(*parts)


def _merge(a, b):
    for k, v in b.items():
        a[k] = _merge(a.get(k, {}), v) if isinstance(v, dict) and isinstance(a.get(k), dict) else v
    return a


def load(name="default.yaml"):
    f = Path(name)
    if not f.is_absolute() and not f.exists():
        f = ROOT / "configs" / name
    d = yaml.safe_load(f.read_text())
    base = d.pop("extends", None)
    if base:
        d = _merge(load(base), d)
    return Cfg(d)
