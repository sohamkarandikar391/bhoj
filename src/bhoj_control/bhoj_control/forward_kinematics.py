import math
import numpy as np
alpha = math.atan2(15.88, 183.13) 
def inverse_kinematics(x, y, z, phi, psi):
    l1 = 108.45
    l2 = 108.45
    l3 = 183.82                           # CHANGED from 188
    alpha = math.atan2(15.88, 183.13)     # NEW: wrist offset angle
    dx = 54.05
    dy = 46
    dz = 56.92
    d1 = 41.63

    phi = math.radians(phi)
    psi = math.radians(psi)
    x = x - dx
    y = y - dy
    z = z - dz

    theta0 = math.atan2(y, x)

    m = math.sqrt(x**2 + y**2)
    n = z - d1

    p = m - l3 * math.cos(phi)
    q = n - l3 * math.sin(phi)

    cos_t2 = (p**2 + q**2 - l1**2 - l2**2) / (2 * l1 * l2)
    if abs(cos_t2) > 1:
        return []

    limit = math.pi / 2
    solutions = []

    for sign in [-1, +1]:
        sin_t2 = sign * math.sqrt(1 - cos_t2**2)
        theta2 = math.atan2(sin_t2, cos_t2)
        if abs(theta2) > limit:
            continue

        k1 = l1 + l2 * cos_t2
        k2 = l2 * sin_t2
        cos_t1 = (p * k1 + q * k2) / (k1**2 + k2**2)
        sin_t1 = (q * k1 - p * k2) / (k1**2 + k2**2)
        theta1 = math.atan2(sin_t1, cos_t1)

        theta3 = (phi - alpha) - theta1 - theta2    
        theta4 = psi

        solutions.append([theta0, theta1, theta2, theta3, theta4])

    return solutions


import numpy as np
import math


def forward_kinematics(solutions):
    for i, solution in enumerate(solutions):
        theta0, theta1, theta2, theta3, theta4 = solution
        theta1 = theta1 - math.pi/2
        H0 = np.array([
            [math.cos(theta0), -math.sin(theta0), 0, 54.05],
            [math.sin(theta0),  math.cos(theta0), 0, 46],
            [0,                 0,                1, 56.92],
            [0,                 0,                0, 1]
        ])
        H1 = np.array([
            [math.cos(theta1), 0, -math.sin(theta1), 0],
            [0,                1,  0,                0],
            [math.sin(theta1), 0,  math.cos(theta1), 41.63],
            [0,                0,  0,                1]
        ])
        H2 = np.array([
            [math.cos(theta2), 0, -math.sin(theta2), 0],
            [0,                1,  0,                0],
            [math.sin(theta2), 0,  math.cos(theta2), 108.45],
            [0,                0,  0,                1]
        ])
        H3 = np.array([
            [math.cos(theta3), 0, -math.sin(theta3), 0],
            [0,                1,  0,                0],
            [math.sin(theta3), 0,  math.cos(theta3), 108.45],
            [0,                0,  0,                1]
        ])
        H4 = np.array([
            [math.cos(theta4), -math.sin(theta4), 0, -12.18],
            [math.sin(theta4),  math.cos(theta4), 0, 0],
            [0,                 0,                1, 68.96],
            [0,                 0,                0, 1]
        ])
        H5 = np.array([
            [1, 0, 0, -3.7],
            [0, 1, 0, 0],
            [0, 0, 1, 114.17],
            [0, 0, 0, 1]
        ])

        x = np.array([0, 0, 0, 1])
        position = H0 @ H1 @ H2 @ H3 @ H4 @ H5 @ x
        print(f"Solution {i}: ({position[0]:.2f}, {position[1]:.2f}, {position[2]:.2f})")

result = inverse_kinematics(315.17, 46, 29.23, -61.0, 0)
print(result)
import math
#degree angles

theta0 = math.radians(14)
theta1 = math.radians(-15) + math.pi/2
theta2 = math.radians(-33)
theta3 = math.radians(-42)
theta4 = math.radians(0)



# URDF angles from /joint_states
# theta0 = 0.1370
# theta1 = 0.4738 + math.pi/2  # convert URDF → IK
# theta2 = -1.3415
# theta3 = -0.7819
# theta4 = 0.0002


forward_kinematics([(theta0, theta1, theta2, theta3, theta4)])

phi = -15 + (-33) + (-42) + math.degrees(alpha)
print(f"phi = {phi:.1f} degrees")