import numpy
from radicality.spin import sspk
from radicality.odmr import noisy_odmr, measure_temp, freq_og
from radicality.noise import noisy_fade_curve, fit_t1, tau_og
from radicality.relaxation import t1, radical_rater, trps

# sim samples, est radical w/ and w/o thermometer

# sim single sample 
def single_sample(radical_rate, temperature_change, photons_t1, photons_odmr, seed):
    # true t1
    true_t1 = t1(temperature_change, radical_rate)

    # fade test
    glow = noisy_fade_curve(tau_og, true_t1, photons_t1, seed=2 * seed)
    fitted_t1, _ = fit_t1(tau_og, glow, photons_t1)