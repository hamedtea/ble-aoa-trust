"""Chapter 6: the nested protocol. Every outer fold q is held out; inside the remaining folds every inner fold is held
out in turn, so that anything fitted on inner predictions (scales, trust model, kappa, thresholds) never sees fold q."""
import numpy as np


def run_nested(fold, fit_predict):
    """Yield (q, te_idx, outer_result, [(inner_te_idx, inner_result), ...]).

    fit_predict(train_mask, test_idx) -> dict. The same function serves outer and inner fits."""
    folds = sorted(set(fold))
    for q in folds:
        te = np.where(fold == q)[0]
        trm = fold != q
        outer = fit_predict(trm, te)
        inner = []
        for pi in folds:
            if pi == q:
                continue
            tei = np.where(fold == pi)[0]
            inner.append((tei, fit_predict(trm & (fold != pi), tei)))
        yield q, te, outer, inner
