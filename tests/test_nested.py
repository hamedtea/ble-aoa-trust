import numpy as np
from aoa.chapters.ch06_protocols.nested import run_nested


def test_inner_never_sees_outer_fold():
    fold = np.repeat(np.arange(4), 5)
    seen = []

    def fp(trm, te):
        seen.append((trm.copy(), te.copy()))
        return {}
    outs = list(run_nested(fold, fp))
    assert len(outs) == 4
    for q, te, _, inner in outs:
        assert set(fold[te]) == {q} and len(inner) == 3
        for tei, _ in inner:
            assert q not in set(fold[tei])
    for trm, te in seen:
        assert not (trm[te]).any()          # test indices are never in the training mask
