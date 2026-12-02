import numpy as np
from aoa.preprocess import cfo, phasors, geometry as G


def test_cfo_recovered_and_phasors_unit_modulus():
    rng = np.random.default_rng(0)
    n = np.arange(82)
    om = rng.uniform(-0.2, -0.1, 50)
    X = np.exp(1j * om[:, None] * n[None, :]) * (1 + 0.01 * rng.standard_normal((50, 82)))
    est = cfo.estimate_omega(X)
    assert np.abs(est - om).max() < 0.01
    Q = phasors.phasors(cfo.derotate(X, est))
    assert np.allclose(np.abs(Q), 1) and np.allclose(Q[:, :, 0], 1)


def test_sample_table_has_four_samples_per_antenna():
    S = phasors.sample_table()
    assert all(len(S[p][k]) == 4 for p in (0, 1) for k in range(8))


def test_true_angles_overhead_tag_is_zero():
    az, el = G.true_angles(np.array([1.0]), np.array([1.0]), np.array([1.0]), np.array([1.0]), 2.6)
    assert abs(az[0]) < 1e-12 and abs(el[0]) < 1e-12


def test_steering_matches_direction_cosines():
    lam = np.array([0.1219])
    a = G.steering(lam, np.array([0.3]), np.array([-0.2]))
    yB, zB = G.direction_cosines(np.array([0.3]), np.array([-0.2]))
    ref = np.exp(1j * 2 * np.pi / lam[0] * (G.ANT_DY * yB[0] + G.ANT_DZ * zB[0]))
    assert np.allclose(a[0], ref)
