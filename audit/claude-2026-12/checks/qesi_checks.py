#!/usr/bin/env python3
"""Reproducible checks behind the December 2026 QESI audit (Claude).

    pip install numpy sympy
    python qesi_checks.py            # prints results, writes results.json

These are checks of arithmetic, algebra and numerical method. None of them is
evidence that QESI, or any part of it, describes nature.

Inputs: exact SI c and h; CODATA 2022 G and its uncertainty; astronomical
constants quoted inline. The random seed is fixed.
"""
import json
import math
import pathlib

import numpy as np
import sympy as sp

R = {}
c = 299792458.0                 # m/s, exact
h = 6.62607015e-34              # J s, exact
hbar = h / (2 * math.pi)
G, uG = 6.67430e-11, 0.00015e-11  # m^3 kg^-1 s^-2, CODATA 2022
tP = math.sqrt(hbar * G / c**5)
EP = math.sqrt(hbar * c**5 / G)
rng = np.random.default_rng(20261223)


# C1. Planck normalisation: where do 1.229e10 J and 1.956e9 J come from? -------
def c1():
    chi_h = math.sqrt(h * G / c**5)          # the closure that uses h throughout
    G_num = lambda chi: G * h / (c**5 * chi**2)   # G in units (chi, c chi, h/chi)
    return {
        "tP_s": tP, "EP_J": EP,
        "h_over_tP_J": h / tP, "hbar_over_tP_J": hbar / tP,
        "ratio": (h / tP) / (hbar / tP),
        "h_over_EP_div_tP": (h / EP) / tP,
        "h_closure_chi_s": chi_h, "h_closure_eps_J": h / chi_h,
        "G_numeric_mixed_chi_eq_tP": G_num(tP),
        "G_numeric_h_closure": G_num(chi_h),
        "G_numeric_hbar_closure": G * hbar / (c**5 * tP**2),
    }


# C2. Are chi, lambda, eps independent? ---------------------------------------
def c2():
    # rows: exponents of (M, L, T)
    units = sp.Matrix([[0, 0, 1], [0, 1, 0], [1, 2, -2]])     # s, m, J
    # log chi, log lambda, log eps as functions of log f (c and h fixed)
    dlog_df = sp.Matrix([-1, -1, 1])
    return {"dimensional_rank": int(units.rank()),
            "free_parameters_once_c_h_fixed": int(dlog_df.rank())}


# C3. Dimensionless results do not depend on the reference frequency ----------
def c3():
    e, eps0, me = 1.602176634e-19, 8.8541878188e-12, 9.1093837139e-31
    GM, r = 3.986004418e14, 26561.75e3

    def observables(chi):
        T, L, E = chi, c * chi, h / chi
        M = E * T**2 / L**2
        c_, h_ = c * T / L, h / (E * T)
        # e^2/(4 pi eps0) has dimension energy*length
        ke2 = e**2 / (4 * math.pi * eps0) / (E * L)
        alpha = ke2 * 2 * math.pi / (h_ * c_)
        redshift = (GM / (L**3 / T**2)) / ((r / L) * c_**2)
        rydberg_over_mc2 = ((me / M) * ke2**2 * (2 * math.pi)**2 / (2 * h_**2)
                            ) / ((me / M) * c_**2)
        return np.array([alpha, redshift, rydberg_over_mc2])

    ref = observables(1.0)
    chis = 10.0 ** rng.uniform(-40, 10, 2000)
    worst = max(np.max(np.abs(observables(x) / ref - 1)) for x in chis)
    return {"alpha": ref[0], "GM_over_rc2_GPS": ref[1],
            "Rydberg_over_mc2": ref[2],
            "worst_relative_change_over_2000_references": worst}


# C4. chi' = chi*sqrt(1-v^2/c^2) as a frame transformation --------------------
def c4():
    g = lambda b: 1 / math.sqrt(1 - b * b)
    b1 = b2 = 0.6
    w = (b1 + b2) / (1 + b1 * b2)
    b, th = 0.6, None
    return {
        "beta_composed": w,
        "rule_applied_twice": 1 / (g(b1) * g(b2)),
        "rule_applied_once_to_composed_boost": 1 / g(w),
        "boost_then_inverse_returns_factor": 1 / g(b1)**2,
        "photon_rule_eps_ratio_beta0.6": g(b),
        "photon_SR_head_on": g(b) * (1 + b),
        "photon_SR_transverse": g(b),
        "photon_SR_receding": g(b) * (1 - b),
    }


# C5. Gravitational and combined clock factors --------------------------------
def c5():
    GM = 3.986004418e14
    day = 86400.0
    r_s, r_g, w_g = 26561.75e3, 6378136.6, 7.292115e-5
    J2 = 1.0826e-3
    phi = lambda r, j2=0.0: GM / (r * c**2) * (1 + j2 / 2)
    v2_s = GM / r_s / c**2
    v2_g = (w_g * r_g / c)**2
    sat = math.sqrt(1 - 2 * phi(r_s) - v2_s)
    gnd = math.sqrt(1 - 2 * phi(r_g, J2) - v2_g)
    x = sp.symbols("x", positive=True)      # x = GM/(r c^2), circular orbit
    exact = sp.sqrt(1 - 3 * x)
    local_v = sp.sqrt(1 - 2 * x) * sp.sqrt(1 - x / (1 - 2 * x))
    coord_v = sp.sqrt(1 - 2 * x) * sp.sqrt(1 - x)
    err = lambda val: float((coord_v / exact - 1).subs(x, val))
    lead = sp.series(coord_v / exact - 1, x, 0, 3).removeO()
    return {
        "GPS_net_us_per_day": (sat / gnd - 1) * day * 1e6,
        "GPS_potential_only_us_per_day":
            (math.sqrt(1 - 2 * phi(r_s)) / math.sqrt(1 - 2 * phi(r_g, J2)) - 1) * day * 1e6,
        "product_with_locally_measured_speed_is_exact":
            sp.simplify(local_v**2 - exact**2) == 0,
        "product_with_coordinate_speed_leading_error": str(lead),
        "that_error_at_GPS": float(lead.subs(x, phi(r_s))),
        "that_error_at_r_equals_10GM_c2": err(0.1),
    }


# C6. Components and wrong-sign kinetic terms for naive (d X)^2 kinetic terms --
def c6():
    from itertools import combinations, combinations_with_replacement, product
    neg = lambda idxs: sum(1 for i in idxs if sum(k == 0 for k in i) % 2)
    gen = lambda n: list(product(range(4), repeat=n))
    sym2 = list(combinations_with_replacement(range(4), 2))
    asym2 = list(combinations(range(4), 2))
    t = {"scalar": gen(0), "vector": gen(1), "symmetric rank 2": sym2,
         "antisymmetric rank 2": asym2, "general rank 2": gen(2),
         "general rank 3": gen(3), "general rank 4": gen(4)}
    table = {k: {"components": len(v), "wrong_sign": neg(v)} for k, v in t.items()}
    core = 1 + 10 + 1 + 64
    dyn = 1 + 1 + 4 + 1 + 10 + 6
    scal = 8                       # theta xi zeta tau phi delta mu beta, if scalars
    upper = core + dyn + scal + 3 * 16 + 256
    lower = 1 + 10 + 1 + 4 + dyn + scal + 3 * 10 + 20
    n = 13                         # scalars: chi eps Psi eta rho + the eight above
    couplings = {k: math.comb(n + k - 1, k) for k in (2, 3, 4)}
    return {"by_type": table, "core": core, "dynamic": dyn,
            "total_components_no_symmetry": upper,
            "total_components_max_symmetry_assumed": lower,
            "scalar_couplings_quadratic_cubic_quartic": couplings,
            "scalar_couplings_total": sum(couplings.values())}


# C7. A cubic lattice with cell lambda = c*chi and time step chi ---------------
def c7(n=24, steps=20):
    def run(dim, s):
        shape = (n,) * dim
        u0 = 1e-12 * rng.standard_normal(shape)
        u1 = u0.copy()
        amp = []
        for _ in range(steps):
            lap = sum(np.roll(u1, 1, a) + np.roll(u1, -1, a) for a in range(dim)) - 2 * dim * u1
            u0, u1 = u1, 2 * u1 - u0 + s * s * lap
            amp.append(np.abs(u1).max())
        return amp[-1] / amp[-2], amp[-1] / 1e-12
    out = {}
    for d in (1, 2, 3):
        g, tot = run(d, 1.0)
        out[f"{d}D_lambda_eq_c_chi"] = {
            "theory_growth_per_step": math.exp(2 * math.acosh(math.sqrt(d))),
            "measured_growth_last_step": g, "amplification_after_steps": tot}
    g, tot = run(3, 0.99 / math.sqrt(3))
    out["3D_chi_reduced_to_0.99_lambda_over_c_sqrt3"] = {
        "measured_growth_last_step": g, "amplification_after_steps": tot}
    return out


# C8. Conditioning of a mixed-unit least-squares problem -----------------------
def c8():
    A = rng.standard_normal((40, 3))
    scale = np.array([1e-9, 1e-15, 1e-19])            # nm, fs, 1e-19 J
    cond = lambda units: float(np.linalg.cond(A * (scale / units)))
    q = lambda chi: np.array([c * chi, chi, h / chi])
    J = A * scale
    return {"SI": cond(np.ones(3)),
            "QESI_chi_eq_Planck_time": cond(q(tP)),
            "QESI_chi_eq_1fs": cond(q(1e-15)),
            "ordinary_column_scaling": float(np.linalg.cond(J / np.linalg.norm(J, axis=0))),
            "tP_in_float32_is_subnormal": bool(tP < np.finfo(np.float32).tiny),
            "one_second_in_tP_overflows_float32": bool(1 / tP > float(np.finfo(np.float32).max))}


# C9. Uncertainty cost of a Planck-scale reference ------------------------------
def c9():
    u = 0.5 * uG / G
    return {"u_rel_tP": u, "ratio_to_1e-18_clock": u / 1e-18,
            "seconds_per_day_equivalent": u * 86400,
            "rule_of_three_10000_trials": 3 / 10000}


# C10. Minimal scalar model: identity and dimensions ----------------------------
def c10():
    t, r, th, ph, M, K = sp.symbols("t r theta phi M K", positive=True)
    X = [t, r, th, ph]
    f = 1 - 2 * M / r
    g = sp.diag(-f, 1 / f, r**2, r**2 * sp.sin(th)**2)
    gi = g.inv()
    s = sp.Function("s")(t, r)
    V = sp.Function("V")
    sq = r**2 * sp.sin(th)
    Gam = [[[sum(gi[a, d] * (sp.diff(g[d, b], X[e]) + sp.diff(g[d, e], X[b])
                             - sp.diff(g[b, e], X[d])) for d in range(4)) / 2
             for e in range(4)] for b in range(4)] for a in range(4)]
    ds = [sp.diff(s, x) for x in X]
    dsq = sum(gi[a, a] * ds[a]**2 for a in range(4))
    T = sp.Matrix(4, 4, lambda a, b: K * ds[a] * ds[b] - g[a, b] * (K * dsq / 2 + V(s)))
    Tm = gi * T                                         # T^a_b
    box = sum(sp.diff(sq * gi[a, a] * ds[a], X[a]) for a in range(4)) / sq
    y = sp.symbols("y")
    dV = sp.diff(V(y), y).subs(y, s)
    ok = []
    for b in range(4):
        div = sum(sp.diff(sq * Tm[a, b], X[a]) for a in range(4)) / sq \
            - sum(Gam[a][e][b] * Tm[e, a] for a in range(4) for e in range(4))
        ok.append(sp.simplify((div - (K * box - dV) * ds[b]).doit()) == 0)
    return {"div_T_equals_EOM_times_grad_phi_on_Schwarzschild": all(ok),
            "K_units_for_dimensionless_field": "J/m",
            "K_units_for_chi_field_in_seconds": "J m^-1 s^-2"}


# C11. Coherence in an uncertainty budget (Ramsey, product states) --------------
def c11():
    Gam, N, tau = 2.0, 1.0, 1.0
    T = np.linspace(0.01, 3, 300000)
    var = np.exp(2 * Gam * T) / (N * T * tau)
    i = int(np.argmin(var))
    # Monte Carlo of the phase estimator at contrast C, mid-fringe, 1e4 atoms
    C, n, reps = 0.6, 10000, 20000
    k = rng.binomial(n, 0.5, reps)
    sigma = np.std((k / n - 0.5) * 2 / C)
    return {"best_T_numeric": float(T[i]), "best_T_theory": 1 / (2 * Gam),
            "var_min_numeric": float(var[i]), "var_min_theory": 2 * Gam * math.e,
            "phase_sigma_MC_C0.6": float(sigma), "phase_sigma_theory": 1 / (C * math.sqrt(n))}


# C12. Sizes used in the predictions list ----------------------------------------
def c12():
    GMs, au, ecc = 1.32712440018e20, 1.495978707e11, 0.0167086
    amp = GMs * ecc / (au * c**2)
    gm1_low = 2.1e-5 - 2 * 2.3e-5                 # Cassini, lower 2-sigma edge
    a0sq = -gm1_low / (2 + gm1_low)
    w = 2 * math.pi * 429.228004229873e12         # Sr clock transition
    gacc, dh, T = 9.81, 1.0, 1.0
    dtau = gacc * dh * T / c**2
    return {"annual_solar_potential_amplitude": amp,
            "delta_kappa_reach_for_1e-18_ratio": 1e-18 / amp,
            "alpha0_squared_max_Cassini_2sigma": a0sq, "alpha0_max": math.sqrt(a0sq),
            "redshift_per_metre": gacc / c**2,
            "Sr_visibility_1m_1s": abs(math.cos(w * dtau / 2)),
            "Sr_phase_rad_1m_1s": w * dtau,
            "metre_seconds_to_first_visibility_zero": math.pi * c**2 / (w * gacc),
            "kappa_C_reach_1e-18_contrast_swing_0.5": 1e-18 / 0.5}


if __name__ == "__main__":
    for i, fn in enumerate([c1, c2, c3, c4, c5, c6, c7, c8, c9, c10, c11, c12], 1):
        R[f"C{i}"] = fn()
    enc = lambda o: o.item() if hasattr(o, "item") else str(o)
    text = json.dumps(R, indent=2, default=enc)
    print(text)
    pathlib.Path(__file__).with_name("results.json").write_text(text + "\n")
