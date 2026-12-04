import numpy
from radicality.noise import noisy_fade_curve, t1_precise, fit_t1, tau_og

# TEST 1 same seed same noise
def test_same_seed_same_noise():

    isa = noisy_fade_curve(tau_og, 2.8, photons=1000, seed=1)
    dalawa = noisy_fade_curve(tau_og, 2.8, photons=1000, seed=1)
    assert numpy.allclose(isa, dalawa)

# TEST 2 avg noisy glow matches perfect curve
def test_avg_noise_to_perfect_curve():
    runs = [noisy_fade_curve([0], 2.8, photons=1000, seed=s)[0] for s in range(2000)]
    assert numpy.isclose(numpy.mean(runs), 1.0, atol=0.005)   # tau = 0 glow is 1

# TEST 3 find true t1 via > photons
def test_photons_for_true_t1():
    glow = noisy_fade_curve(tau_og, 2.8, photons=1_000_000, seed=2)
    fitted, error = fit_t1(tau_og, glow, photons=1_000_000)
    assert numpy.isclose(fitted, 2.8, rtol=0.01)

# TEST 4 less photons more scatter
def test_less_photons_less_precise():
    noisy = t1_precise(2.8, photons=200, trials=100)
    clean = t1_precise(2.8, photons=20000, trials=100)
    assert noisy > 3 * clean