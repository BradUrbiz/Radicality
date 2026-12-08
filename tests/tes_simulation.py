import numpy
from radicality.simulation import (single_sample, many_samples, get_thresholds, flag_rate, cutting, reduction_confidence, experiment, detection_rate)

# 10k photons, abt 4% t1 precision
# 100mil ~ 0.2 precision
photons_t1, photons_odmr = 10_000, 100_000_000

# same seed, same result
def test_same_seed_same_sample():
    a = single_sample(0, 5, photons_t1, photons_odmr, seed=7)
    b = single_sample(0, 5, photons_t1, photons_odmr, seed=7)
    assert numpy.allclose(a, b)

#  flag abt 5% of fresh healthy samples at no temperature change
# thresholds come from one batch of healthy samples
# so check them on a different batch (seed0=555) to see if the 5% holds
def test_thresholds_give_about_five_percent_false_alarms():
    thresholds = get_thresholds(600, photons_t1, photons_odmr)
    fresh = many_samples(0, 0, 600, photons_t1, photons_odmr, seed0=555)
    rates = flag_rate(fresh, thresholds)

    # 2% to 10%, 600 samples gives some around 5%
    assert numpy.all((rates > 0.02) & (rates < 0.10))

# big warming
# healthy samples + 10 K 
# correction should remove most false alarms
def test_thermometer_fixes_big_warming():
    thresholds = get_thresholds(600, photons_t1, photons_odmr)
    result = experiment(10, photons_t1, photons_odmr, trials=400, thresholds=thresholds)

    assert result["flag_uncorrected"] > 0.7     # no correction: most healthy samples wrongly flagged
    assert result["flag_corrected"] < 0.2       # with thermometer: few wrongly flagged
    assert result["flag_perfect"] < 0.12        # perfect thermometer: close to the 5% baseline

# wrong thermometer calibration leaves > false alarms
# same experiment twice, second w/ thermometer's slope 24% steep
def test_wrong_calibration_leaves_more_false_alarms():
    good = experiment(10, photons_t1, 1_000_000_000, trials=400, threshold_trials=600)
    bad = experiment(10, photons_t1, 1_000_000_000, trials=400, threshold_trials=600, odmr_slope_guess=-92e-6) # very precise
    
    assert bad["flag_corrected"] > good["flag_corrected"] + 0.05

# confidence interval brackets the reduction
# 95% interval contains best estimate
def test_confidence_interval_contains_the_estimate():
    thresholds = get_thresholds(600, photons_t1, photons_odmr)
    healthy = many_samples(0, 10, 400, photons_t1, photons_odmr, seed0=0)
    low, high = reduction_confidence(healthy, thresholds, resamples=300)
    assert low <= cutting(healthy, thresholds) <= high

# toxic samples  caught
# strong radical rate (0.2) should be flagged by all three methods
def test_toxic_samples_are_detected():
    thresholds = get_thresholds(600, photons_t1, photons_odmr)
    caught = detection_rate(0.2, 0, photons_t1, photons_odmr, thresholds, trials=300)
    assert numpy.all(caught > 0.8)