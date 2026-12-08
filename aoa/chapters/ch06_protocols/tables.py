"""Chapter 6: Table 12 (median / 90th percentile per protocol) and Table 14 (LOPO error per held-out position and anchor)."""
import csv
import numpy as np
from aoa.common.metrics import angle_error_deg
from aoa.preprocess.geometry import direction_cosines

METHODS = ["rbf", "rff", "music", "pdda"]   # the rows of Table 12 in the PDF, in its order
EXTRA = ["ols"]                              # computed too, written to table12_extra_ols.csv (not in the PDF table)


def load_est(cfg, cache):
    E = {p: cache.load_npz(cfg, f"est_{p}.npz") for p in cfg["protocols"]}
    return E


def get(E, proto, m):
    src = E[proto] if f"{m}_az" in E[proto].files else E["lopo"]      # physics estimators: LOPO only
    return src[f"{m}_az"], src[f"{m}_el"]


def table12(d, E, methods=METHODS, ublox=True):
    rows = []
    for sub, msk in (("LOS", d["los"]), ("NLOS", ~d["los"])):
        for m in methods:
            r = [sub, m.upper()]
            for proto in ("rand5", "time5", "lopo"):
                az, el = get(E, proto, m)
                e = angle_error_deg(az, el, d["az"], d["el"])[2][msk]
                r += [round(float(np.median(e)), 1), round(float(np.quantile(e, .9)), 1)]
            rows.append(r)
        if not ublox:
            continue
        e = np.hypot(d["est"][:, 0] - np.degrees(d["az"]), d["est"][:, 1] - np.degrees(d["el"]))[msk]   # filtered u-blox angle, no training
        rows.append([sub, "UBLOX_EST"] + [round(float(np.median(e)), 1), round(float(np.quantile(e, .9)), 1)] * 3)
    return rows


def table14(d, E):
    """One row per (tag position, anchor) pair: true angles, distance to the nearest training angle, RBF/RFF median LOS/NLOS."""
    pair = d["gx"] * 30 + d["gy"] * 10 + d["anc"]
    ta, te = np.degrees(d["az"]), np.degrees(d["el"])
    out = []
    for g in sorted(set(pair)):
        m = pair == g
        tr = (d["gx"] * 3 + d["gy"]) != (d["gx"][m][0] * 3 + d["gy"][m][0])
        ang = np.unique(np.round(np.stack([ta[tr], te[tr]], 1), 3), axis=0)
        near = np.hypot(ang[:, 0] - ta[m][0], ang[:, 1] - te[m][0]).min()
        row = dict(gx=int(d["gx"][m][0]), gy=int(d["gy"][m][0]), anc=int(d["anc"][m][0]), tx=float(d["tx"][m][0]), ty=float(d["ty"][m][0]),
                   az=float(ta[m][0]), el=float(te[m][0]), nearest=float(near))
        for mdl in ("rbf", "rff"):
            az, el = E["lopo"][f"{mdl}_az"], E["lopo"][f"{mdl}_el"]
            e = angle_error_deg(az, el, d["az"], d["el"])[2]
            for sub, sm in (("LOS", d["los"]), ("NLOS", ~d["los"])):
                k = m & sm
                row[f"{mdl}_{sub}"] = float(np.median(e[k])) if k.sum() else None
        out.append(row)
    return out


def write(cfg, d, E):
    out = cfg.path("results") / "tables"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "table12_protocols.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["subset", "method", "rand5_median", "rand5_p90", "time5_median", "time5_p90", "lopo_median", "lopo_p90"])
        w.writerows(table12(d, E))
    with open(out / "table12_extra_ols.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["subset", "method", "rand5_median", "rand5_p90", "time5_median", "time5_p90", "lopo_median", "lopo_p90"])
        w.writerows(table12(d, E, EXTRA, ublox=False))
    rows = table14(d, E)
    with open(out / "table14_pairs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return rows
