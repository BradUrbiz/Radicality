import numpy
from radicality.noise import noisy_fade_curve, fit_t1, tau_og
from radicality.relaxation import t1, radical_rater, trps
from radicality.odmr import noisy_odmr, freq_og, measure_temp
from radicality.spin import sspk

# sim samples, est radical w/ and w/o thermometer

# sim single sample
def single_sample(radical_rate, temperature_change, photons_t1, photons_odmr, seed,
                  trps_guess=trps, odmr_slope_guess=sspk):
    # true t1
    true_t1 = t1(temperature_change, radical_rate)

    # fade test
    glow = noisy_fade_curve(tau_og, true_t1, photons_t1, seed=2 * seed)
    fitted_t1, _ = fit_t1(tau_og, glow, photons_t1)

    # noisy odmr + temp change (measure_temp gives the reading AND its error, keep the reading)
    scan = noisy_odmr(freq_og, temperature_change, photons_odmr, seed=2 * seed + 1)
    temp_reading, _ = measure_temp(freq_og, scan, photons_odmr, slope=odmr_slope_guess)

    isa = radical_rater(fitted_t1) # no correction
    dalawa = radical_rater(fitted_t1, temp_reading, slope=trps_guess) # w/ correction
    tatlo = radical_rater(fitted_t1, temperature_change) # perfect thermometer
    return isa, dalawa, tatlo

# many samples
def many_samples(radical_rate, temperature_change, trials, photons_t1, photons_odmr, seed0=0, **settings):
    rows = [single_sample(radical_rate, temperature_change, photons_t1, photons_odmr, seed0 + i, **settings) for i in range(trials)]
    return numpy.array(rows) # column isa dalawa at tatlo

# flag threshold per method, healthy no temp change
# flagged abt 5%
def get_thresholds(trials, photons_t1, photons_odmr, seed0=10000000, false_alarm=0.05, **settings):
    healthy = many_samples(0, 0, trials, photons_t1, photons_odmr, seed0, **settings)

    # percentile cutoff, only false alarm fraction of healthy samples exceed
    return numpy.percentile(healthy, 100 * (1 - false_alarm), axis=0)

# fraction of samples flagged as toxic
def flag_rate(estimates, thresholds):
    return numpy.mean(estimates > thresholds, axis=0)

# cut false alarm by?
def cutting(estimates, thresholds):
    # unpacking
    flag_isa, flag_dalawa, _ = flag_rate(estimates, thresholds)

    # fractional false alarm drop of nan if zero samples
    return (flag_isa - flag_dalawa) / flag_isa if flag_isa > 0 else numpy.nan

# 95% confidence, resample sample
def reduction_confidence(estimates, thresholds, resamples=1000, seed=0):
    rng = numpy.random.default_rng(seed)
    item = len(estimates)
    values = [cutting(estimates[rng.integers(0, item, item)], thresholds)
              for _ in range(resamples)]
    return numpy.nanpercentile(values, [2.5, 97.5])

# whole experiment for one setting
def experiment(temperature_change, photons_t1, photons_odmr, trials=500,
    thresholds=None, threshold_trials=1000, seed0=0, **settings):

    # check for custom thresholds, else compute from healthy samples
    if thresholds is None:
        thresholds = get_thresholds(threshold_trials, photons_t1, photons_odmr, **settings)
    healthy = many_samples(0, temperature_change, trials, photons_t1, photons_odmr, seed0, **settings)
    flag_isa, flag_dalawa, flag_tatlo = flag_rate(healthy, thresholds)

    # lower and upper bounds of confidence interval
    low, high = reduction_confidence(healthy, thresholds)

    # false positive rates, reduction, and confidence interval via dictionary
    return {"flag_uncorrected": flag_isa, "flag_corrected": flag_dalawa, "flag_perfect": flag_tatlo, "reduction": cutting(healthy, thresholds), "confidence_interval_low": low, "confidence_interval_high": high}

# how often are truly toxic samples caught?
def detection_rate(radical_rate, temperature_change, photons_t1, photons_odmr,
                   thresholds, trials=500, seed0=20000000, **settings):
    toxic = many_samples(radical_rate, temperature_change, trials, photons_t1,
                       photons_odmr, seed0, **settings)
    return flag_rate(toxic, thresholds)