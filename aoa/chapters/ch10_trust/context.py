"""Chapter 10: everything one protocol needs (data, folds, nested predictions, tag-anchor assignment)."""
from dataclasses import dataclass
import numpy as np
from aoa.common import cache
from aoa.common.folds import load_folds

# tag position (gx, gy) -> the anchor whose packets are used there (Table of Section 10.2)
ASSIGN = {(0, 0): 3, (0, 1): 3, (0, 2): 3, (1, 0): 2, (2, 0): 2, (1, 2): 4, (2, 1): 6, (2, 2): 6}


@dataclass
class Ctx:
    cfg: object
    strat: str
    z: dict
    F: np.ndarray
    pn: dict
    INN: dict
    sel: np.ndarray
    h: float

    @property
    def N(self):
        return len(self.F)


def assignment(z, variant):
    sel = np.array([ASSIGN.get((a, b)) == c for a, b, c in zip(z["gx"], z["gy"], z["anc"])])
    if variant == "S2":
        sel = sel | ((z["gx"] == 2) & (z["gy"] == 2) & (z["anc"] == 4))
    elif variant == "S3":
        sel = np.ones(len(sel), bool)
    return sel


def load_ctx(cfg, strat):
    z = dict(np.load(cfg.path("interim", "pk.npz")))
    F = load_folds(cfg)[strat]
    pn = dict(cache.load_npz(cfg, f"pred_{strat}.npz"))
    INN = cache.load_pkl(cfg, f"inner_{strat}.pkl")
    return Ctx(cfg, strat, z, F, pn, INN, assignment(z, cfg["trust"]["assignment"]), cfg["geometry"]["anchor_height_m"])


def subset_mask(ctx, sub):
    los = ctx.z["los"].astype(bool)
    return ctx.sel & los if sub == "los" else (ctx.sel & ~los if sub == "nlos" else ctx.sel)
