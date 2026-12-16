"""Deterministic checks of the full-history examples in Corollary 2."""

from math import cos, pi, sin

import pytest
from scipy.integrate import quad


def observable_rate(lag, density, intensity):
    """Integrate the acquisition flow ending observable at survey.

    Phase runs modulo two, with observable phases in [0, 1). The functions
    for the phase density and acquisition intensity are two-periodic.
    """
    return quad(lambda phase: density(phase) * intensity(phase), -lag, 1 - lag)[0]


def assert_equal_state_means(density, intensity, expected):
    for state_start in (0, 1):
        mass = quad(density, state_start, state_start + 1)[0]
        rate = quad(lambda phase: density(phase) * intensity(phase),
                    state_start, state_start + 1)[0]
        assert mass == pytest.approx(0.5)
        assert rate / mass == pytest.approx(expected)


def test_periodic_history_selection_biases_equal_state_average_hazards():
    epsilon = 0.2

    def density(phase):
        return 0.5

    def intensity(phase):
        return 1 + epsilon * cos(pi * phase)

    assert_equal_state_means(density, intensity, 1)
    lag = 0.5
    reference = observable_rate(lag, density, lambda phase: 1)
    incident = observable_rate(lag, density, intensity)
    assert reference == pytest.approx(0.5)
    assert incident - reference == pytest.approx(epsilon / pi)
    ratio = quad(lambda u: observable_rate(u, density, intensity), 0, 1)[0] / 0.5
    assert ratio == pytest.approx(1 + 4 * epsilon / pi**2)


def test_constant_state_counts_do_not_guarantee_reference_equilibrium():
    delta = 0.2
    acquisition_rate = 2.0

    def density(phase):
        return (1 + delta * cos(pi * phase)) / 2

    def intensity(phase):
        return acquisition_rate

    # With unit phase speed, recruitment density is lambda*f + f';
    # its lower bound is positive, so this cross-section can be maintained.
    assert acquisition_rate * (1 - delta) / 2 > delta * pi / 2
    assert_equal_state_means(density, intensity, acquisition_rate)
    lag = 0.5
    reference = observable_rate(lag, density, lambda phase: 1)
    incident = observable_rate(lag, density, intensity) / acquisition_rate
    assert incident == pytest.approx(reference)
    assert reference == pytest.approx(0.5 + delta / pi)
    ratio = quad(lambda u: observable_rate(u, density, intensity), 0, 1)[0]
    assert ratio / (0.5 * acquisition_rate) == pytest.approx(1 + 4 * delta / pi**2)


def test_history_dependent_acquisition_can_have_zero_observability_covariance():
    def density(phase):
        return 0.5

    def intensity(phase):
        return 1 + 0.2 * sin(2 * pi * phase)

    # Equal current state with different elapsed times implies different
    # continuations. Acquisition is nonconstant across those histories.
    assert (0.25 + 0.5) % 2 < 1 <= (0.75 + 0.5) % 2
    assert intensity(0.25) != intensity(0.75)
    assert_equal_state_means(density, intensity, 1)
    for lag in (0.0, 0.125, 0.5, 0.8, 1.0):
        reference = observable_rate(lag, density, lambda phase: 1)
        assert reference == pytest.approx(0.5)
        assert observable_rate(lag, density, intensity) == pytest.approx(reference)


def test_postrelease_covariance_weight_matches_independent_incident_sampler(monkeypatch):
    from pathlib import Path

    import numpy as np

    monkeypatch.syspath_prepend(str(Path(__file__).resolve().parents[1] / "analysis"))
    from postrelease_sensitivity import (
        CYCLE_DAYS, FREE_DAYS, OBSERVABLE_SHARE, YEAR_DAYS,
        covariance_weight, incident_phase,
    )

    lag_days = 60
    analytic = covariance_weight(lag_days / YEAR_DAYS, early_ratio=2)
    assert analytic > 1.005

    rng = np.random.default_rng(6211)
    phase = incident_phase(rng, 400_000, early_ratio=2)
    expected_observable = OBSERVABLE_SHARE * analytic
    observed = np.mean(np.remainder(phase + lag_days, CYCLE_DAYS) < FREE_DAYS)
    mc_se = np.sqrt(expected_observable * (1 - expected_observable) / len(phase))
    assert observed == pytest.approx(expected_observable, abs=5 * mc_se)
    assert observed > OBSERVABLE_SHARE
