from qutip import jmat # matrices

# thermometer for sensor

# constants
zfs = 2.87 # zero field splitting, doherty et al
# GHz baseline energy gap m=0 and m=+-1 room temp doherty

sspk = -74.2e-6 # splitting shift per kelvin, acosta et al
# GHz how much gap shrinks per 1 K of warmth

gr = 28 # gyromagnetic ratio, doherty et al
# GHz/T how strongly magnetic field splits +1 and -1 states apart

# matrices for electron spin
spin_x = jmat(1, 'x') # x axis 
spin_y = jmat(1, 'y') # y axis
spin_z = jmat(1, 'z') # diagonal for spin along diamond's NV axis

# ground state energy table (heat, strain, field)
def nv_hamiltonian(temperature_change=0, strain=0, magnetic_field=0):

    # calculate new height of each step after warming up
    splitting = (zfs + sspk * temperature_change)

    gap_term = splitting * spin_z * spin_z

    # lattice imperfections split m+1 and m-1 apart
    strain_term = strain * (spin_x * spin_x - spin_y * spin_y)

    # zeeman effect, m+1 up, m-1 down
    field_term = gr * magnetic_field * spin_z

    return gap_term + strain_term + field_term


# two freq where red glow show ODMR dip
def resonance_freq(hamiltonian):
    energies = hamiltonian.eigenenergies()

    # ground state to lower excited
    lower_dip = energies[1] - energies[0]

    # ground state to upper excited
    upper_dip = energies[2] - energies[0]

    # microwave dip freq
    return [lower_dip, upper_dip]