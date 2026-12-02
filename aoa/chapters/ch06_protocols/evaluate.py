"""Chapter 6: summaries of angle predictions under a protocol."""
import numpy as np
from aoa.common.metrics import angle_error_deg


def angle_summary(pred, truth_az, truth_el, mask=None):
    """Median / mean / 95th percentile of the 2D angle error (degrees)."""
    _, _, e = angle_error_deg(pred["az"], pred["el"], truth_az, truth_el)
    if mask is not None:
        e = e[mask]
    return dict(n=int(len(e)), median=float(np.median(e)), mean=float(e.mean()), p95=float(np.quantile(e, 0.95)))
