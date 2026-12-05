import numpy
from radicality.spin import nv_hamiltonian, resonance_freq, zfs, sspk
from radicality.odmr import noisy_odmr, measure_temp, temperature_precision, freq_og, odmr_dip

# TEST 1 same seed = same noise
def test_same_seed_noise():
    isa = noisy_odmr(freq_og, 5, photons=100000, seed=3)
    dalawa = noisy_odmr(freq_og, 5, photons=100000, seed=3)
    assert numpy.allclose(isa, dalawa)

# TEST 2 dip is where spin.py says?
def test_dip_loco_match_spin():
    dip_spin = resonance_freq(nv_hamiltonian(temperature_change=5))[0]
    assert numpy.isclose(dip_spin, zfs + sspk * 5)

# TEST 3 true temp via > photons
def test_photons_to_true_temp():
    glow = noisy_odmr(freq_og, 5, photons=10000000000, seed=1)
    reading, error = measure_temp(freq_og, glow, photons=10000000000)
    assert numpy.isclose(reading, 5, atol=0.1)

# TEST 4 less photons = more noisy 
def test_less_photons_is_noisy():
    bad = temperature_precision(5, photons=1_000_000, trials=60)
    good = temperature_precision(5, photons=100_000_000, trials=60)
    assert bad > 3 * good

# TEST 5 wrong calibration = wrong temp
# true shift is 74.2. Assume 92: 5 * 74.2 / 92 = 4.03 K
def test_wrong_calibration_wrong_temperature():
    glow = noisy_odmr(freq_og, 5, photons=10_000_000_000, seed=2)
    reading, _ = measure_temp(freq_og, glow, photons=10_000_000_000, slope=-92e-6)
    assert numpy.isclose(reading, 5 * 74.2 / 92, atol=0.1)