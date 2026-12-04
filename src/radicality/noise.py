import numpy
from scipy.optimize import curve_fit
from radicality.relaxation import base_t1, fade_curve

# photon noise make perfect fade curve to measurement w/ counting noise

tau_og = numpy.logspace(numpy.log10(0.0002), numpy.log10(10), 30)

# noisy measure
def noisy_fade_curve(tau_time, t1_time, photons=1000, seed=None):
    # return glow at each dark time
    # avg photons at tau 0 (more photon = less noise)
    # seed = random noise = repeatable
    rng = numpy.random.default_rng(seed)
    perfect = fade_curve(tau_time, t1_time) # noise free
    expected = photons * perfect
    counts = rng.poisson(expected)
    return counts / photons # brightness units

# t1 from noise
def fit_t1(tau_time, measured_glow, photons=1000):
    # fitted t1 and uncertainity
    tau = numpy.asarray(tau_time, dtype=float)

    # each point's noise ~ sqrt of count
    counts = numpy.maximum(measured_glow * photons, 1)
    error = numpy.sqrt(counts) / photons

    # t1 value to match curve to data
    best, covariance = curve_fit(fade_curve, tau, measured_glow, absolute_sigma=True, sigma=error, p0=[base_t1], bounds=(1e-6, numpy.inf))

    return best[0], numpy.sqrt(covariance[0][0])

# precise?
def t1_precise(t1_time, photons, trials=200, seed=0, tau_time=tau_og):
    # repeat noisy measure and fit t1
    rng = numpy.random.default_rng(seed)
    t1s = []
    for i in range(trials):
       glow = noisy_fade_curve(tau_time, t1_time, photons, seed=seed + i)
       fitted_t1, _ = fit_t1(tau_time, glow, photons)
       t1s.append(fitted_t1)
    return numpy.std(t1s) / t1_time