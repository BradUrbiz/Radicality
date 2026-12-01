import numpy

# fade test

# constants
base_t1 = 1.032 # barbosa et al, fig 3c
# how long m=0 bright last w/o heat or radicals

trps = 0.0075 # barbosa et al, fig 3c
# thermal relxation per kelvin

# speed of m=0 fade w/ heat and radicals
def t1(temperature_change=0, radical_rate=0):

    base_rate =  1 / base_t1 # t1 to decay rate
    total_rate = base_rate + (trps * temperature_change) + radical_rate

    # back to t1
    return 1 / total_rate

# tau = dark wait time
def fade_curve(tau_time, t1_time, contrast=0.3, offset=0.7): # start 100% bright, decay to 70% 
    tau = numpy.asarray(tau_time, dtype=float)
    return contrast * numpy.exp(-tau / t1_time) + offset # exponential decay formula

def radical_rater(measured_t1, guessed_temp_change=0):

    # make into decay rates
    measured_rate = 1 / measured_t1
    base_rate = 1 / base_t1     

    heat_rate = trps * guessed_temp_change # pure warmth

    return measured_rate - (base_rate + heat_rate) # just radicals left
    