"""Worked census example with deterministic spells and history-dependent acquisition."""

import numpy as np

from _common import ROOT, phi_for
from src.eligibility_dynamics import T_STAR, YEAR_DAYS

CUSTODY_DAYS = 32
CYCLE_DAYS = 400
FREE_DAYS = CYCLE_DAYS - CUSTODY_DAYS
EARLY_DAYS = 30
OBSERVABLE_SHARE = FREE_DAYS / CYCLE_DAYS
INCIDENCE = 0.038
PREVALENCE = 0.121
MAX_DURATION = PREVALENCE / (INCIDENCE * (1 - PREVALENCE))


def acquisition_multiplier(phase, early_ratio):
    """Keep the average hazard at one in each state."""
    late = FREE_DAYS / (FREE_DAYS + (early_ratio - 1) * EARLY_DAYS)
    return np.where(phase < EARLY_DAYS, early_ratio * late,
                    np.where(phase < FREE_DAYS, late, 1.0))


def covariance_weight(duration, early_ratio):
    """Integrate the centered hazard over phases observable at survey."""
    shift = np.remainder(np.asarray(duration) * YEAR_DAYS, CYCLE_DAYS)
    centered_integral = np.zeros_like(shift)
    for start, stop in ((0, EARLY_DAYS), (EARLY_DAYS, FREE_DAYS)):
        centered = acquisition_multiplier(start, early_ratio) - 1
        for period in (0, 1):
            left = period * CYCLE_DAYS - shift
            right = left + FREE_DAYS
            overlap = np.maximum(0, np.minimum(right, stop) - np.maximum(left, start))
            centered_integral += centered * overlap
    return 1 + centered_integral / FREE_DAYS


def incident_phase(rng, count, early_ratio):
    """Draw phases at acquisition by intensity-weighted rejection sampling."""
    phase = rng.uniform(0, CYCLE_DAYS, count)
    rejected = rng.random(count) * early_ratio >= acquisition_multiplier(phase, early_ratio)
    while np.any(rejected):
        proposal = rng.uniform(0, CYCLE_DAYS, rejected.sum())
        accepted = rng.random(len(proposal)) * early_ratio < acquisition_multiplier(
            proposal, early_ratio
        )
        accepted_indices = np.flatnonzero(rejected)[accepted]
        phase[accepted_indices] = proposal[accepted]
        rejected[accepted_indices] = False
    return phase


def finite_samples(phi, early_ratio, beta, sample_size, replicates, rng):
    """Generate separate survey samples and estimate incidence and its SE."""
    positive = rng.random((replicates, sample_size)) < PREVALENCE
    negatives = ((rng.random(positive.shape) < OBSERVABLE_SHARE) & ~positive).sum(axis=1)
    replicate = np.nonzero(positive)[0]
    duration = rng.uniform(0, MAX_DURATION, len(replicate))
    phase = incident_phase(rng, len(replicate), early_ratio)
    eligible = np.remainder(phase + duration * YEAR_DAYS, CYCLE_DAYS) < FREE_DAYS
    probability = np.where(duration <= T_STAR, phi(duration), beta)
    recent = eligible & (rng.random(len(duration)) < probability)
    positives = np.bincount(replicate[eligible], minlength=replicates)
    recents = np.bincount(replicate[recent], minlength=replicates)
    calibration = np.trapezoid(phi.values - beta, phi.grid)
    estimate = (recents - beta * positives) / (calibration * negatives)
    residual_ss = (recents * (1 - beta)**2 + (positives - recents) * beta**2
                   + negatives * (calibration * estimate)**2)
    se = np.sqrt(residual_ss * sample_size / (sample_size - 1)) / (calibration * negatives)
    return estimate, se


def run(label, phi):
    rng = np.random.default_rng(271828)
    for early_ratio in (1, 2):
        weight = covariance_weight(phi.grid, early_ratio)
        direct_phase = incident_phase(rng, 250_000, early_ratio)
        lag = 60 / YEAR_DAYS
        observable = np.remainder(direct_phase + 60, CYCLE_DAYS) < FREE_DAYS
        kept = np.count_nonzero(observable)
        probability = kept / len(observable)
        direct_weight = probability / OBSERVABLE_SHARE
        analytic = float(covariance_weight(lag, early_ratio))
        mc_se = np.sqrt(probability * (1 - probability) / len(observable)) / OBSERVABLE_SHARE
        lower, upper = direct_weight - 1.96 * mc_se, direct_weight + 1.96 * mc_se
        print(f'{label}, multiplier {early_ratio}: 60-day weight '
              f'{analytic:.8f} analytic, {direct_weight:.8f} simulated; '
              f'{kept}/{len(observable)} kept, SE {mc_se:.8f}, '
              f'95% CI [{lower:.8f}, {upper:.8f}], '
              f'difference {(direct_weight - analytic) / mc_se:+.3f} SE; seed 271828')
        for beta in (0, 0.015):
            centered_phi = phi.values - beta
            target = INCIDENCE * np.trapezoid(centered_phi * weight, phi.grid)
            target /= np.trapezoid(centered_phi, phi.grid)
            for size in (1000, 10000):
                estimate, se = finite_samples(phi, early_ratio, beta, size, 1000, rng)
                covered_limit = np.mean(np.abs(estimate - target) <= 1.96 * se)
                covered_incidence = np.mean(np.abs(estimate - INCIDENCE) <= 1.96 * se)
                print(f'{label} {early_ratio} {beta:.3f} {size:5d} '
                      f'{target:.5f} {estimate.mean():.5f} {estimate.std(ddof=1):.5f} '
                      f'{se.mean():.5f} {covered_limit:.3f} {covered_incidence:.3f}')


if __name__ == '__main__':
    print('basis multiplier FRR n limit mean SD mean-SE coverage-limit coverage-incidence')
    run('Pan', phi_for(n=8001))
    from empirical_phi import CANDIDATES, fit, load
    if CANDIDATES:
        curve, participants = fit(load(CANDIDATES[0]))
        print(f'CEPHIA calibration: {participants} participants, MDRI {curve.mdri_days:.1f} d')
        run('CEPHIA', curve)
    else:
        print(f'CEPHIA calibration skipped: obtain the input per {ROOT / "data/README.md"}.')
