from skfem import *
from skfem.models.poisson import laplace
import numpy as np
import meshio

mesh = MeshTri.load("heatsink.msh")

element = ElementTriP1()
basis = Basis(mesh, element)

# --- Define Physics ---
k = 205.0       # Thermal conductivity of Aluminum (W/m*K)
h = 150.0       # Convection coefficient (W/m^2*K)
q_in = 100000.0   # Heat flux in (W/m^2)
base_height = 0.01

# --- Assemble System Matrices ---
K = asm(laplace, basis)

@BilinearForm
def convection(u, v, w):
    return h * u * v

cooling_basis = basis.boundary(lambda p: p[1] >= base_height)
M = asm(convection, cooling_basis)

@LinearForm
def heat_load(v, w):
    return q_in * v

heating_basis = basis.boundary(lambda p: p[1] < 1e-6)
f = asm(heat_load, heating_basis)

# --- Solve ---
A = k * K + M
T = solve(A, f)

max_temp = np.max(T)
print(f"Maximum Temperature: {max_temp:.2f} K")
