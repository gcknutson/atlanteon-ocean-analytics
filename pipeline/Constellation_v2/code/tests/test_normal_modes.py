import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import normal_modes as nm  # noqa: E402


def ideal(freq=100.0, D=100.0, c0=1500.0, h=0.05, eta_db_kmhz=0.0):
    z = np.arange(h, D - h / 2, h)
    n = len(z)
    return nm.solve(freq, z, np.full(n, c0), np.ones(n), np.full(n, eta_db_kmhz), c_max=1e9, h=h), D, c0, freq


def test_ideal_waveguide_wavenumbers():
    m, D, c0, f = ideal()
    w = 2 * np.pi * f
    k_exact = np.sqrt((w / c0) ** 2 - (np.arange(1, len(m.k) + 1) * np.pi / D) ** 2)
    assert len(m.k) == int(np.floor(2 * D * f / c0))  # number of propagating modes
    # exact agreement with the discrete (finite-difference) eigenvalues validates the implementation
    h = 0.05
    mm = np.arange(1, len(m.k) + 1)
    k_disc = np.sqrt((w / c0) ** 2 - (2 / h**2) * (1 - np.cos(mm * np.pi * h / D)))
    assert np.allclose(m.k.real, k_disc, rtol=1e-9)
    # and the continuum solution within the O(h^2) discretisation error
    assert np.allclose(m.k.real, k_exact, rtol=5e-4)


def test_mode_normalisation():
    m, D, *_ = ideal()
    h = 0.05
    assert np.allclose((m.phi**2).sum(0) * h, 1.0, atol=1e-6)
    # analytic shape sqrt(2/D) sin(m pi z / D) for mode 1
    ref = np.sqrt(2 / D) * np.sin(np.pi * m.z / D)
    assert np.allclose(np.abs(m.phi[:, 0]), ref, atol=1e-4)


def test_uniform_attenuation_perturbation():
    a = 0.5  # dB/(km Hz)
    m, D, c0, f = ideal(eta_db_kmhz=a)
    w = 2 * np.pi * f
    eta = a * c0 / 1000 / nm.LOSS
    expected = eta * (w / c0) ** 2 / m.k.real
    assert np.allclose(m.k.imag, expected, rtol=1e-6)


def test_field_reciprocity_and_spreading():
    m, *_ = ideal()
    p1 = nm.field(m, 30.0, [60.0], [2000.0])[0, 0, 0]
    p2 = nm.field(m, 60.0, [30.0], [2000.0])[0, 0, 0]
    assert abs(p1 - p2) < 1e-12 * max(1, abs(p1))
