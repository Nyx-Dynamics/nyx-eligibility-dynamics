# Exploratory extended eligibility chain

`python experiments/extended_chain.py` runs the archived extended-state example. It splits the observable state by time since release and evaluates state-specific acquisition and re-entry rates. The example solves for living-state occupancy with mortality disabled and then applies a generator with absorbing loss. Applying those weights to a stationary susceptible population requires a separate demographic justification.

The verified V5 fixed-spell example and Table S5 use [analysis/postrelease_sensitivity.py](../analysis/postrelease_sensitivity.py). The production test and figure targets do not invoke the exploratory chain.
