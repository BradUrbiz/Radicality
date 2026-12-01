import numpy
from radicality.spin import (nv_hamiltonian, resonance_freq, zfs, spin_x, spin_y, spin_z) 
# in order of imported: a and b = functions being tested
# c = 2.87 constant for temp test
# d, e, and f = spin tables

# TEST 1 no field
# if environment no change, then both dips should be at zfs
def test_no_field_both_dips_at_zfs(): # test___ so pytest knows it, names long for clarity
    assert numpy.allclose(resonance_freq(nv_hamiltonian()), [zfs, zfs]) 

# TEST 2 magnetic field
# if  magnet impact diamond but no heat, temp gauge != warming. Dips evenly at zfs keep avg center = temp same   
def test_magnetic_field_split_dips():
    freqs = resonance_freq(nv_hamiltonian(magnetic_field=1e-3)) # / 0.001. i like using the scientific notation
    assert numpy.allclose(freqs, [2.842, 2.898])
    # 28 x 0.001 = 0.028. = 2.87 +- 0.028. (well with millitesla)

# TEST 3 temp
# 1k warmth = -74.2 change, acosta et al.
def test_warming_one_kelvin_moves_dip_74_2():
    freqs = resonance_freq(nv_hamiltonian(temperature_change=1))
    make_khz = (freqs[0] - zfs) * 1e6 # ghz to khz
    assert numpy.isclose(make_khz, -74.2) 

# TEST 4 strain
# 2.87 +- 0.005
def test_strain_split_dip():
    freqs = resonance_freq(nv_hamiltonian(strain=0.005))
    assert numpy.allclose(freqs, [2.865, 2.875]) # lowest to highest order

# TEST 5 spin rule
# make x, y, and z matrices
def test_spin_matrices_rule():
    left = (spin_x * spin_y - spin_y * spin_x).full()
    assert numpy.allclose(left, (1j * spin_z).full()) 