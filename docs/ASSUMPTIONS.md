# V5 theorem dependency audit

| Result | Assumptions and proof dependency |
| --- | --- |
| Theorem 1 | E.1 supplies the post-acquisition state continuation kernel and E.2 supplies the measurable, path-independent recency probability. With neutral sampling, finite expected counts, no counted pre-entry infections and zero FRR past the finite window, integrate acquisition flow by duration to obtain the recent-count expectation. The negative-count expectation uses the survey-time observable susceptible count. |
| Theorem 2 | Uses Theorem 1, positive locally constant observable incidence, positive historical observable susceptible counts almost everywhere, positive finite calibration, and convergence of both scaled counts to normalized expectations with positive limiting negatives. E.3 is unnecessary because the count identity can use a distinct post-acquisition generator. A.2/B.2 are not premises. |
| Corollary 1 | A single living observable state and absent transitions give unit movement weight. Constant observable incidence and demographic equilibrium give a constant incident flow and unit full weight. In Gao–Bannick's separate sufficient route, C equates restricted incidence and prevalence to their corresponding calendar-time values and D holds those values constant. C alone does not say that susceptible counts are stationary. |
| Corollary 2 | Retains the assay, neutral sampling, count and local incidence conditions. Replaces CTMC continuation by the full susceptible history law. The five conditions give reference equilibrium, demographic stationarity, state-average acquisition plus zero covariance, equality of the incident and reference observability kernels, and no absorbing loss. |
| Corollary 2a | With the common CTMC generator and an invariant susceptible state law, the kernel depends only on current state. Equal state-average hazards eliminate the covariance because the conditional intensity mean is constant across states. |
| Corollary 3 | Uses Corollary 2 within each stratum, common inclusion probabilities and recency calibration, and a positive pooled denominator. Pooled weights are living susceptible stratum shares multiplied by the stratum's observable fraction. The relevant denominator is the sum of observable susceptible counts. No pooled state-average equality or pooled zero covariance is required. |

## Direct ratio and cancellation checks

Theorem 1 gives the recent-count expectation as the integral of actual
time-indexed incidence flow times the common sampling probability and
duration-specific assay response. Factoring locally constant observable
incidence and the survey negative-count scale gives the integral of
phi times the historical weight divided by the calibration. This uses
variation in the historical flow. Positive historical counts are needed
for the factorized representation. Positivity of the limiting survey
negative count licenses division in the probability limit. Under an
independent fixed-probability survey model the requisite count convergence
follows from the law of large numbers. The theorem also allows other
designs with the stated convergence.

For the non-Markov proof, integrate acquisition intensity times
continuation probability over the susceptible history law. Under the
auxiliary equilibrium, rate and continuation conditions the existing
weight is one plus the covariance divided by observable incidence times
observable susceptible fraction. This makes zero covariance necessary and
sufficient for pointwise cancellation under those conditions. The constant
observable incident flow implies uniform infection time conditional on
lying in the recency window. The assay restriction applies to recency
probabilities and is separate from this derived density.

The CTMC numerical scenarios use positive state occupancy, constant
observable incidence and finite calibration. The nonzero-FRR sensitivity
uses the separate S7 centered-response result. It does not require a
zero-FRR theorem to cover positive FRR. The screening factorization and
the full-history balance identity are unchanged. No new numerical
hypothesis requires reparameterization.
