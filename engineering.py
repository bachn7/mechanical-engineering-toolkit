"""Small-strain, linear-elastic engineering models in SI units."""
import math


def positive(**values):
    for name, value in values.items():
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f'{name} must be finite and positive')


def finite(*values):
    if not all(math.isfinite(v) for v in values):
        raise ValueError('Inputs must be finite')


def axial(force, area, modulus, length):
    positive(area=area, modulus=modulus, length=length)
    finite(force)
    stress = force / area
    return stress, stress / modulus, stress / modulus * length


def beam(load, length, modulus, inertia, outer_distance, support='simple'):
    """Point load at midspan (simple) or free tip (cantilever)."""
    positive(length=length, modulus=modulus, inertia=inertia, outer_distance=outer_distance)
    finite(load)
    if support == 'simple':
        moment, deflection = load * length / 4, load * length**3 / (48 * modulus * inertia)
    elif support == 'cantilever':
        moment, deflection = load * length, load * length**3 / (3 * modulus * inertia)
    else:
        raise ValueError('Unknown support')
    return moment, moment * outer_distance / inertia, deflection


def mohr(sx, sy, txy):
    finite(sx, sy, txy)
    center = (sx + sy) / 2
    radius = math.hypot((sx - sy) / 2, txy)
    return center + radius, center - radius, radius, center, math.sqrt(sx*sx - sx*sy + sy*sy + 3*txy*txy)


def spring(force, wire, diameter, turns, shear_modulus):
    positive(wire=wire, diameter=diameter, turns=turns, shear_modulus=shear_modulus)
    finite(force)
    if force < 0 or diameter / wire <= 1:
        raise ValueError('Use nonnegative compression force and spring index > 1')
    c = diameter / wire
    k = shear_modulus * wire**4 / (8 * diameter**3 * turns)
    wahl = (4*c-1)/(4*c-4) + 0.615/c
    return k, force/k, wahl*8*force*diameter/(math.pi*wire**3)


def ideal_gas(mass, gas_constant, temperature, volume):
    positive(mass=mass, gas_constant=gas_constant, temperature=temperature, volume=volume)
    return mass * gas_constant * temperature / volume


def sensible_heat(mass, cp, delta_t):
    positive(mass=mass, cp=cp)
    finite(delta_t)
    return mass*cp*delta_t


def bar_fem(force, length, area, modulus, elements):
    """Uniform 1D axial bar, fixed at x=0, loaded at x=L. Thomas solver."""
    positive(length=length, area=area, modulus=modulus)
    finite(force)
    if not isinstance(elements, int) or not 1 <= elements <= 1000:
        raise ValueError('Elements must be an integer from 1 to 1000')
    n = elements
    h = length/n
    k = area*modulus/h
    # Reduced stiffness matrix after eliminating fixed displacement u0.
    diag = [2*k]*(n-1)+[k]
    rhs = [0.0]*(n-1)+[force]
    for i in range(1,n):
        factor = -k/diag[i-1]
        diag[i] -= factor*(-k)
        rhs[i] -= factor*rhs[i-1]
    u = [0.0]*n
    u[-1] = rhs[-1]/diag[-1]
    for i in range(n-2,-1,-1):
        u[i] = (rhs[i]+k*u[i+1])/diag[i]
    u = [0.0]+u
    return [i*h for i in range(n+1)], u, [modulus*(u[i+1]-u[i])/h for i in range(n)]
