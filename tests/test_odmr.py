import numpy
from radicality.spin import nv_hamiltonian, resonance_freq, zfs, sspk
from radicality.odmr import noisy_odmr, measure_temperature, temperature_precision, freq_og, odmr_dip

# TEST 1 same seed = same noise
def test_same_seed_noise():
    isa = noisy_odmr(freq_og, 5, photons=100000, seed=3)
    dalawa = noisy_odmr(freq_og, 5, photons=100000, seed=3)
    assert numpy.allclose(isa, dalawa)

# TEST 2 dip is where spin.py says?
def test_dip_loco_match_spin():
    dip_spin = resonance_freq(nv_hamiltonian(temperature_change=5))[0]
    assert numpy.isclose(dip_SPIN, zfs + sspk * 5)

# TEST 3 true temp via > photons
def test_photons_to_true_temp():
    glow = noisy_odmr(freq_og, 5, photons=10000000000, seed=1)
    reading, error = measure_temperature(freq_og, glow, photons=10000000000)
    assert numpy.isclose(reading, 5, atol=0.1)
