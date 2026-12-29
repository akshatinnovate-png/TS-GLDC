"""Calculations behind the TS-GLDC paper. Standard library only.

Every calculated number in index.html comes from here, so a reader can change
an assumption and rebuild. These are design estimates, not measurements.
"""
from math import exp, log, pi, sqrt

R = 8.314462          # J/mol/K
P_ATM = 101325.0      # Pa
T = 303.15            # K, a 30 °C kitchen
M_C3, M_C4, M_AIR, M_ETSH = 44.10, 58.12, 28.96, 62.13   # g/mol
X_C3 = 0.40           # assumed propane mole fraction of the leaking gas
LEL, UEL = 1.8, 9.5   # % by volume, refinery data sheet
P_REG = 2942.0        # Pa gauge, 300 mm water, domestic regulator outlet
P_CYL = 600e3         # Pa absolute, assumed cylinder vapour pressure at 30 °C
CD = 0.60             # discharge coefficient, sharp-edged hole
GAMMA = 1.12
ODORANT_PPM_MASS = 20.0   # IS 4576:1999 note 5, minimum at first despatch
K_ETSH, K_LOW, K_HIGH = 0.25, 0.20, 0.35   # vapour/liquid ratio, published range
HOMES = 32.639e7      # active domestic customers, 1 November 2026

M_LPG = X_C3 * M_C3 + (1 - X_C3) * M_C4
RHO = P_ATM * M_LPG / 1000 / (R * T)          # kg/m3 at 30 °C
REL_DENSITY = M_LPG / M_AIR


def area(d_mm):
    return pi * (d_mm / 1000) ** 2 / 4


def leak_low(d_mm, dp=P_REG):
    """Litres per hour of gas from a hole downstream of the regulator."""
    return CD * area(d_mm) * sqrt(2 * dp / RHO) * 3.6e6


def leak_high(d_mm, p0=P_CYL):
    """Litres per hour (at 1 atm, 30 °C) from a hole at cylinder pressure, choked."""
    g = GAMMA
    flux = p0 * sqrt(g * M_LPG / 1000 / (R * T)) * (2 / (g + 1)) ** ((g + 1) / (2 * (g - 1)))
    return CD * area(d_mm) * flux / RHO * 3.6e6


def concentration(q_lph, hours, volume_m3, ach):
    """% by volume in a well-mixed zone, starting from clean air."""
    q, n = q_lph / 1000, ach + q_lph / 1000 / volume_m3
    return 100 * q / (volume_m3 * n) * (1 - exp(-n * hours))


def hours_to(target, q_lph, volume_m3, ach):
    q, n = q_lph / 1000, ach + q_lph / 1000 / volume_m3
    top = 100 * q / (volume_m3 * n)
    return None if top <= target else -log(1 - target / top) / n


def odorant_vapour(fill, k=K_ETSH, ppm_mass=ODORANT_PPM_MASS):
    """ppm by volume of ethyl mercaptan in the vapour, by Rayleigh distillation."""
    return ppm_mass * M_LPG / M_ETSH * k * fill ** (k - 1)


def signal_hours(q_lph, ppm=None, load_nmol=100.0, capture=0.10):
    """Hours for the tape to catch enough odorant to be seen."""
    ppm = odorant_vapour(1.0) if ppm is None else ppm
    nmol_per_h = q_lph * ppm * 1e-6 * P_ATM * 1e-3 / (R * T) * 1e9
    return load_nmol / (nmol_per_h * capture)


def visible_load(absorbance=0.1, epsilon=1e4, area_cm2=10.0):
    """nmol of colour-changed sites needed for a given optical density."""
    return absorbance / (epsilon * 1000) * area_cm2 * 1e9


def ppv(prevalence, sensitivity, fpr):
    hit = prevalence * sensitivity
    return hit / (hit + (1 - prevalence) * fpr)


def upper_bound(n, failures=0, conf=0.95):
    """Exact one-sided upper bound on a failure rate (Clopper-Pearson)."""
    from math import comb
    lo, hi = 0.0, 1.0
    for _ in range(80):
        p = (lo + hi) / 2
        cdf = sum(comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(failures + 1))
        lo, hi = (p, hi) if cdf > 1 - conf else (lo, p)
    return hi


def trials_needed(rate, conf=0.95):
    from math import ceil
    return ceil(log(1 - conf) / log(1 - rate) - 1e-9)


def ageing_factor(ea_kj, t_test, t_use):
    return exp(ea_kj * 1000 / R * (1 / (t_use + 273.15) - 1 / (t_test + 273.15)))


def revenue_crore(adoption, per_year, price=50):
    return HOMES * adoption * per_year * price / 1e7
