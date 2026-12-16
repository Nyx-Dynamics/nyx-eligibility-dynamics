"""Extended eligibility chain: E_R (recently released), E_S (settled), O (custody), X.

Computes plim lambda_hat / lambda_E (Theorem 2, census sampling) on the extended
chain for a grid of post-release excess eta_R, custody hazard eta_O and the
early/late re-entry ratio k = q_R / q_S.  Stationary occupancy of the living
states is solved from the generator; eta_E_S = 1 is the baseline.
"""
import numpy as np
from scipy import linalg, integrate, stats

DAYS = 365.25
T = 2.0


def phi(u, window=163, shadow=260):
    a = window / (2 * shadow - window)
    b = a / (window / DAYS)
    return stats.gamma.sf(u, a=a, scale=1 / b)


OMEGA = integrate.quad(phi, 0, T)[0]


def chain(q_target, k, tau, beta=DAYS / 32, mu=0.04, muO=0.002):
    """Return generator Q (states R, S, O, X) and living-state stationary pi
    with total custody occupancy q_target, E_R mean sojourn tau (exponential),
    q_R = k * q_S."""
    r = 1 / tau

    def build(qS):
        qR = k * qS
        Q = np.array([[-(r + qR), r, qR, 0.0],
                      [0.0, -qS, qS, 0.0],
                      [beta, 0.0, -beta, 0.0],
                      [0.0, 0.0, 0.0, 0.0]])
        return Q

    def occ(qS):
        Q = build(qS)[:3, :3]
        # stationary law of the living chain (no mortality): pi Q = 0
        A = np.vstack([Q.T, np.ones(3)])
        pi = np.linalg.lstsq(A, np.array([0, 0, 0, 1.0]), rcond=None)[0]
        return pi

    lo, hi = 1e-4, 50.0
    for _ in range(200):
        mid = np.sqrt(lo * hi)
        if occ(mid)[2] < q_target:
            lo = mid
        else:
            hi = mid
    qS = np.sqrt(lo * hi)
    pi = occ(qS)
    Q = build(qS)
    Q[0, 3] = Q[1, 3] = mu
    Q[2, 3] = muO
    np.fill_diagonal(Q, 0.0)
    np.fill_diagonal(Q, -Q.sum(axis=1))
    return Q, pi, qS


def ratio(eta_R, eta_O, k, q=0.08, tau=0.5, eta_S=1.0, mu=0.04, muO=0.002):
    Q, pi, qS = chain(q, k, tau, mu=mu, muO=muO)
    eta = np.array([eta_R, eta_S, eta_O])
    piE = pi[0] + pi[1]
    # lambda_E is incidence per observable susceptible person-time: (pi_R eta_R + pi_S eta_S)/piE
    lamE = (pi[0] * eta_R + pi[1] * eta_S) / piE

    def s(u):
        P = linalg.expm(Q * u)
        return (pi * eta) @ (P[:3, 0] + P[:3, 1]) / piE / lamE

    num = integrate.quad(lambda u: phi(u) * s(u), 0, T, limit=200)[0]
    return num / OMEGA, pi, qS


if __name__ == "__main__":
    print("q=8%, jail sojourn 32 d, tau=6 mo, mu_E=0.04, mu'=0.002")
    print(f"{'eta_R':>6} {'eta_O':>6} {'k=qR/qS':>8} {'pi_R':>7} {'pi_S':>7} {'pi_O':>7} {'ratio':>8}")
    for eta_R in (1.0, 1.8, 2.3):
        for eta_O in (1.0, 0.2, 0.0):
            for k in (1, 3, 10):
                r, pi, qS = ratio(eta_R, eta_O, k)
                print(f"{eta_R:6.1f} {eta_O:6.1f} {k:8d} {pi[0]:7.3f} {pi[1]:7.3f} {pi[2]:7.3f} {r:8.4f}")
    print("\nno mortality, eta_O = 1: pure post-release structure")
    for eta_R in (1.0, 1.8, 5.0):
        for k in (1, 3, 10):
            r, pi, qS = ratio(eta_R, 1.0, k, mu=0.0, muO=0.0)
            print(f"eta_R={eta_R:4.1f} k={k:3d}  ratio={r:.4f}")
