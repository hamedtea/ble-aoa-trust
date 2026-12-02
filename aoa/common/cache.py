"""Tiny cache for npz / pickle / json results (results/cache)."""
import json
import pickle
from pathlib import Path
import numpy as np


def path(cfg, name):
    p = Path(cfg.path("results")) / "cache"
    p.mkdir(parents=True, exist_ok=True)
    return p / name


def save_npz(cfg, name, **arrays):
    np.savez(path(cfg, name), **arrays)


def load_npz(cfg, name):
    return np.load(path(cfg, name), allow_pickle=True)


def save_pkl(cfg, name, obj):
    with open(path(cfg, name), "wb") as f:
        pickle.dump(obj, f)


def load_pkl(cfg, name):
    with open(path(cfg, name), "rb") as f:
        return pickle.load(f)


def save_json(cfg, name, obj):
    path(cfg, name).write_text(json.dumps(obj, indent=1))


def load_json(cfg, name):
    return json.loads(path(cfg, name).read_text())


def exists(cfg, name):
    return path(cfg, name).exists()
