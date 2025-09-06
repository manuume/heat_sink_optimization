import gmsh
import sys

base_width = 0.1
base_height = 0.01
fin_height = 0.05
fin_thickness = 0.005
num_fins = 5
mesh_size = 0.001

fin_spacing = (base_width - (num_fins * fin_thickness)) / (num_fins + 1)

gmsh.initialize()
gmsh.model.add("heatsink")

points = []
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

for x, y, z in coords:
    points.append(gmsh.model.geo.addPoint(x, y, z, mesh_size))

lines = []
for i in range(len(points)):
    p1 = points[i]
    p2 = points[(i + 1) % len(points)]
    lines.append(gmsh.model.geo.addLine(p1, p2))

cl = gmsh.model.geo.addCurveLoop(lines)
ps = gmsh.model.geo.addPlaneSurface([cl])

gmsh.model.geo.synchronize()
gmsh.model.mesh.generate(2)

gmsh.write("heatsink.msh")

if '-nopopup' not in sys.argv:
    gmsh.fltk.run()

gmsh.finalize()
