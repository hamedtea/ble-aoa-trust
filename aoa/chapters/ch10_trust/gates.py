"""Chapter 10: gates of the gated scenario (Section 10.8.1) and the split-conformal bound."""
import numpy as np


def gate1_bound(log_rA):
    """Claimed 90 % position radius b = 2.146 r_A / sqrt(2) (metres)."""
    from .sigma_ec import C90
    return C90 * np.exp(log_rA) / np.sqrt(2)


def conformal_q(e, alpha):
    """Order statistic ceil((n+1)(1-alpha)) of n errors."""
    n = len(e)
    k = min(1.0, np.ceil((n + 1) * (1 - alpha)) / n)
    return float(np.quantile(e, k, method="higher"))
