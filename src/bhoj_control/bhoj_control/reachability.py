import math

# paste your inverse_kinematics function here, or:
from forward_kinematics import inverse_kinematics

# Sweep parameters (all in mm)
x_range = range(50, 400, 25)
z_range = range(-50, 400, 25)
phi_options = [-90, -60, -45, -30, 0, 30, 45, 60]  # degrees
y_fixed = 80  # sweep in one y-plane first

print(f"Sweeping reachability at y={y_fixed}mm")
print(f"{'x':>6} {'z':>6} {'phi':>6} | result")
print("-" * 40)

reachable = []
for x in x_range:
    for z in z_range:
        found = False
        for phi in phi_options:
            sols = inverse_kinematics(x, y_fixed, z, phi, 0)
            if sols:
                reachable.append((x, z, phi))
                found = True
                break
        if found:
            print(f"{x:>6} {z:>6} {phi:>6} | OK")

print(f"\n{len(reachable)} reachable points out of {len(list(x_range)) * len(list(z_range))}")