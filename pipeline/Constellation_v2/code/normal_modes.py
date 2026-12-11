"""Range-independent fluid normal-mode model (KRAKEN-style physics, written from first principles).

Solves rho d/dz(1/rho dphi/dz) + (w^2/c^2 - k^2) phi = 0 with a pressure-release surface by a symmetric
finite-difference eigenproblem (density-weighted), normalised so that integral(phi^2/rho dz) = 1.
Attenuation enters perturbatively: Im(k_m) = (w^2/k_m) * integral(eta(z)/c(z)^2 * phi_m^2/rho dz),
with loss tangent eta = alpha_lambda / (40 pi log10 e) and alpha_lambda = alpha[dB/(km Hz)] * c / 1000.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy.linalg import eigh_tridiagonal

LOSS = 40.0 * np.pi * np.log10(np.e)  # 54.575 dB per neper-wavelength factor


@dataclass
class Modes:
    k: np.ndarray  # complex horizontal wavenumbers (M,)
    z: np.ndarray  # grid depths (N,)
    phi: np.ndarray  # mode shapes on grid (N, M)
    rho: np.ndarray  # density on grid (N,)

    def at(self, depths):
        return np.stack([np.interp(depths, self.z, self.phi[:, m]) for m in range(len(self.k))], axis=1)


def solve(freq, z, c, rho, alpha_kmhz, c_max, h):
    """z: grid (uniform, starting at h, surface at 0 with phi=0); arrays on that grid."""
    w = 2 * np.pi * freq
    rho_half = 0.5 * (rho[:-1] + rho[1:])
    rho_up = np.r_[rho[0], rho_half]       # rho_{i-1/2}
    rho_dn = np.r_[rho_half, rho[-1]]      # rho_{i+1/2}; bottom boundary phi=0 beyond last node
    diag = rho * (1.0 / rho_up + 1.0 / rho_dn) / h**2 - (w / c) ** 2
    off = -np.sqrt(rho[:-1] * rho[1:]) / (rho_half * h**2)
    lo = -(w / c.min()) ** 2 - 1e-9
    hi = -(w / c_max) ** 2
    lam, U = eigh_tridiagonal(diag, off, select="v", select_range=(lo, hi))
    order = np.argsort(lam)  # most negative = largest k
    lam, U = lam[order], U[:, order]
    kr = np.sqrt(-lam)
    phi = np.sqrt(rho)[:, None] * U / np.sqrt(h)
    eta = alpha_kmhz * c / 1000.0 / LOSS
    ki = (w**2 / kr) * ((eta / c**2)[:, None] * phi**2 / rho[:, None]).sum(0) * h
    return Modes(k=kr + 1j * ki, z=z, phi=phi, rho=rho)


def field(m: Modes, zs, zr, r):
    """Complex pressure (point source, KRAKEN convention), shape (len(zs), len(r), len(zr))."""
    zs, zr, r = map(np.atleast_1d, (zs, zr, r))
    A = m.at(zs)                      # (S, M)
    B = m.at(zr)                      # (R, M)
    rho_s = np.interp(zs, m.z, m.rho)
    E = np.exp(1j * np.outer(m.k, r)) / np.sqrt(np.outer(m.k, r))  # (M, Nr)
    P = np.einsum("sm,mr,em->sre", A, E, B)
    return P * (1j * np.exp(-1j * np.pi / 4) / (rho_s[:, None, None] * np.sqrt(8 * np.pi)))


def swellex_env(freq, water_c_fn, water_depth=216.5, c_max=1800.0, ppw=20):
    """Grid and properties for the SWellEx-96 seabed (environment page) under a given water profile."""
    h = min(0.25, 1450.0 / freq / ppw)
    zb = water_depth + 23.5 + 800.0
    z = np.arange(h, zb + 1e-9, h)
    c = np.empty_like(z)
    rho = np.empty_like(z)
    a = np.empty_like(z)
    wmask = z <= water_depth
    c[wmask] = water_c_fn(z[wmask])
    rho[wmask], a[wmask] = 1.0, 0.0
    s = (z > water_depth) & (z <= water_depth + 23.5)
    c[s] = 1572.368 + (1593.016 - 1572.368) * (z[s] - water_depth) / 23.5
    rho[s], a[s] = 1.76, 0.2
    mdz = z > water_depth + 23.5
    c[mdz] = 1881.0 + (3245.0 - 1881.0) * (z[mdz] - water_depth - 23.5) / 800.0
    rho[mdz], a[mdz] = 2.06, 0.06
    return solve(freq, z, c, rho, a, c_max, h)
