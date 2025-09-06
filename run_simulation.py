import gmsh
import numpy as np
from skfem import *
from skfem.models.poisson import laplace

def run_simulation(params: dict) -> float:
    try:
        base_width = params['base_width']
        base_height = params['base_height']
        fin_height = params['fin_height']
        fin_thickness = params['fin_thickness']
        num_fins = params['num_fins']
        mesh_size = params.get('mesh_size', 0.002)

        fin_spacing = (base_width - (num_fins * fin_thickness)) / (num_fins + 1)

        if fin_spacing <= 0:
            return np.inf

        gmsh.initialize()
        gmsh.model.add("heatsink")

        coords = []
        coords.append([0, 0, 0])
        coords.append([base_width, 0, 0])
        coords.append([base_width, base_height, 0])

        current_x = base_width
        for i in range(num_fins):
            current_x -= fin_spacing
            x_right = current_x
            x_left = current_x - fin_thickness
            coords.append([x_right, base_height, 0])
            coords.append([x_right, base_height + fin_height, 0])
            coords.append([x_left, base_height + fin_height, 0])
            coords.append([x_left, base_height, 0])
            current_x = x_left

        coords.append([0, base_height, 0])

        points = [gmsh.model.geo.addPoint(x, y, z, mesh_size) for x, y, z in coords]

        lines = []
        for i in range(len(points)):
            p1 = points[i]
            p2 = points[(i + 1) % len(points)]
            lines.append(gmsh.model.geo.addLine(p1, p2))

        cl = gmsh.model.geo.addCurveLoop(lines)
        ps = gmsh.model.geo.addPlaneSurface([cl])
        gmsh.model.geo.synchronize()
        gmsh.model.mesh.generate(2)

        node_tags, node_coords, _ = gmsh.model.mesh.getNodes()
        p = node_coords.reshape((-1, 3))[:, :2].T
        
        # This is the corrected line
        _, elem_node_tags = gmsh.model.mesh.getElementsByType(2)
        t = elem_node_tags.reshape((-1, 3)).T - 1

        mesh = MeshTri(p, t)
        gmsh.finalize()

        element = ElementTriP1()
        basis = Basis(mesh, element)

        k = 205.0
        h = 150.0
        q_in = 100000.0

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

        A = k * K + M
        T = solve(A, f)
        
        return np.max(T)

    except Exception as e:
        gmsh.finalize()
        print(f"An error occurred during the simulation: {e}")
        return np.inf

if __name__ == '__main__':
    
    design_params = {
        'base_width': 0.1,
        'base_height': 0.01,
        'fin_height': 0.05,
        'fin_thickness': 0.005,
        'num_fins': 5,
    }

    max_temp = run_simulation(design_params)
    
    if max_temp == np.inf:
        print("Simulation failed for the given parameters.")
    else:
        print(f"Maximum Temperature: {max_temp:.2f} K")
