import numpy
from radicality.noise import noisy_fade_curve, fit_t1, tau_og
from radicality.relaxation import t1, radical_rater, trps
from radicality.odmr import noisy_odmr, freq_og, measure_temp

# sim samples, est radical w/ and w/o thermometer

# sim single sample 
def single_sample(radical_rate, temperature_change, photons_t1, photons_odmr, seed):
    # true t1
    true_t1 = t1(temperature_change, radical_rate)

    # fade test
    glow = noisy_fade_curve(tau_og, true_t1, photons_t1, seed=2 * seed)
    fitted_t1, _ = fit_t1(tau_og, glow, photons_t1)

    # noisy odmr + temp change
    scan = noisy_odmr(freq_og, temperature_change, photons_odmr, seed=2 * seed + 1)
    temp_reading = measure_temp(freq_og, scan, photons_odmr)

    isa = radical_rater(fitted_t1) # no correction
    dalawa = radical_rater(fitted_t1, temp_reading) # w/ correction
    tatlo = radical_rater(fitted_t1, temperature_change) # perfect thermometer
    return isa, dalawa, tatlo
