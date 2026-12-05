import numpy
from scipy.optimize import curve_fit
from radicality.spin import sspk, zfs

# find temp from where microwave dip is

# scan freqs, 61 poitns from 2.84 to 2.90 GHz
freq_og = numpy.linspace(2.84, 2.90, 61)

dip_width = 0.010 # half_width of dip 10 MHz
dip_depth = 0.03 # 3% glow drop at center

def odmr_dip(freq, center):
    return 1 - dip_depth / (1 + ((freq - center) / dip_width) ** 2)

# noisy microwave scan
def noisy_odmr(freq, temperature_change, photons=1000000, seed=None):
    # photon = avg at freq point
    rng = numpy.random.default_rng(seed)
    center = zfs + sspk * temperature_change
    expected = photons * odmr_dip(freq, center)
    counts = rng.poisson(expected)

    return counts / photons

# read temp change
def measure_temp(freq, measured_glow, photons=1000000, slope=sspk):
    # pass wrong to test bad fit
    counts = numpy.maximum(measured_glow * photons, 1)
    error = numpy.sqrt(counts) / photons

    # make dip match data
    best, covariance = curve_fit(odmr_dip, freq, measured_glow, p0=[zfs], sigma=error, absolute_sigma=True)
    
    center = best[0]

    temperature_change = (center - zfs) / slope # GHz shift to kelvin
    return temperature_change, abs(numpy.sqrt(covariance[0][0]) / slope)


# precision
def temperature_precision(temperature_change, photons, trials=200, seed=0, freq=freq_og):
    readings = []
    for i in range(trials):
        glow = noisy_odmr(freq, temperature_change, photons, seed=seed + i)
        reading, _ = measure_temp(freq, glow, photons)
        readings.append(reading)
    return numpy.std(readings)    # kelvin
