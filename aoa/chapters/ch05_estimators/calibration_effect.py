"""Chapter 4.5: Table 5 (effect of the phase calibration, LOPO) and Table 6 (LOS median of OLS, MUSIC, PDDA: raw, LOPO, in-sample, oracle)."""
import csv
import numpy as np
from aoa.common.metrics import angle_error_deg
from .protocols import run_all


def _err(d, o, k):
    return angle_error_deg(o[k]["az"], o[k]["el"], d["az"], d["el"])[2]


def make(cfg, d, fold):
    modes = {m: run_all(d, fold, cfg, mode=m, which=("ols", "music", "pdda", "rbf", "rff") if m in ("raw", "lopo") else ("ols", "music", "pdda")) for m in ("raw", "lopo", "insample", "oracle")}
    los = d["los"].astype(bool)
    t5, t6 = [], []
    for k in ("ols", "music", "pdda", "rbf", "rff"):
        r = [k.upper()]
        for msk in (los, ~los):
            for stat in (lambda e: np.median(e), lambda e: np.quantile(e, .9)):
                for m in ("raw", "lopo"):
                    r.append(round(float(stat(_err(d, modes[m], k)[msk])), 1))
        t5.append(r)
    for k in ("ols", "music", "pdda"):
        t6.append([k.upper()] + [round(float(np.median(_err(d, modes[m], k)[los])), 1) for m in ("raw", "lopo", "insample", "oracle")])
    out = cfg.path("results") / "tables"; out.mkdir(parents=True, exist_ok=True)
    with open(out / "table05_calibration_effect.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["method", "LOS_med_raw", "LOS_med_cal", "LOS_p90_raw", "LOS_p90_cal"] and ["method", "LOS_median_raw", "LOS_median_cal", "LOS_p90_raw", "LOS_p90_cal", "NLOS_median_raw", "NLOS_median_cal", "NLOS_p90_raw", "NLOS_p90_cal"]); w.writerows(t5)
    with open(out / "table06_calibration_oracle.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["method", "raw", "calibrated_LOPO", "in_sample", "oracle"]); w.writerows(t6)
    return t5, t6
