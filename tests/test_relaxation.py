import numpy 
from radicality.relaxation import (t1, fade_curve, radical_rater, base_t1, trps)
# in order of imported: a, b, and c = being tested
# d = 1.032 t1 constant
# e = 0.0075 trps constant

# TEST 1 w/o heat or radicals
# environment no change, t1 stay at base
def test_wo_heat_or_radicals_t1_still():
    assert numpy.isclose(t1(), base_t1)

# TEST 2 heat
# warmth shortens
def test_warmth_shortens_t1():
    warm_t1 = t1(temperature_change=1)
    expected = 1 / ((1 / base_t1) + trps)
    assert numpy.isclose(warm_t1, expected)

# TEST 3 radicals
# radicals shorten
def test_radicals_shortens_t1():
    toxic_t1 = t1(radical_rate=0.2)
    expected = 1 / ((1 / base_t1) + 0.2)
    assert numpy.isclose(toxic_t1, expected)

# TEST 4 fade curve
# tau 0 = max glow; tau at t1 drops to 0.3 * e^-1 + 0.7
def test_fade_curve():
    glow = fade_curve([0, 1], t1_time=1)
    expected_at_t1 = 0.3 * numpy.exp(-1) + 0.7
    assert numpy.allclose(glow, [1, expected_at_t1])

# TEST 5 no thermal drift
# warmed but no radicals = 0 radical rate
def test_no_thermal_drift():
    warm_t1 = t1(temperature_change=1, radical_rate=0)
    have = radical_rater(measured_t1=warm_t1, guessed_temp_change=1)
    assert numpy.isclose(have, 0)