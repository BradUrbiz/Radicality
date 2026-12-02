import numpy

# fade test

# constants
base_t1 = 1.032 # barbosa et al, one measured point: Data_v2, Figure_3_c cycle 2, 21.4 C (about 6% error)
# how long m=0 bright last w/o heat or radicals

trps = 0.0075 # barbosa et al, 1/ms per K. Assumed, data range: 0.001 to 0.009 (Figure_3_c fit)
# thermal relxation per kelvin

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
