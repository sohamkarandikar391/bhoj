import math


def inverse_kinematics(x, y, z, phi, psi):
    l1 = 108.45/1000
    l2 = 108.45/1000
    l3 = 183.82/1000
    alpha = math.atan2(15.88, 183.13)
    dx = 54.05/1000
    dy = 46/1000
    dz = 56.92/1000
    d1 = 41.63/1000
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