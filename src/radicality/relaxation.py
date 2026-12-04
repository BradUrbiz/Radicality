import numpy

# fade test

# constants
base_t1 = 2.80   # ms. Bare diamond at 20 C. Barbosa et al. 2024 (arXiv 2411.14454), Figure_S3, linear fit
trps = 0.0041    # 1/ms per K. Same fit, +/- 0.0003. Fig 5b maps suggest up to about 0.0064

# speed of m=0 fade w/ heat and radicals
def t1(temperature_change=0, radical_rate=0, base=base_t1, slope=trps):
    total_rate = 1 / base + slope * temperature_change + radical_rate
    return 1 / total_rate

def radical_rater(measured_t1, guessed_temp_change=0, base=base_t1, slope=trps):
    heat_rate = slope * guessed_temp_change
    return 1 / measured_t1 - (1 / base + heat_rate)

# tau = dark wait time
def fade_curve(tau_time, t1_time, contrast=0.3, offset=0.7): # start 100% bright, decay to 70% 
    tau = numpy.asarray(tau_time, dtype=float)
    return contrast * numpy.exp(-tau / t1_time) + offset # exponential decay formula
