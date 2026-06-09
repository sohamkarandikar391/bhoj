import machine
import time
import sys
import select 



PCA9685_ADDRESS = 0x40
MODE1 = 0x00
PRESCALE = 0xFE
LED0_ON_L = 0x06


SERVO_CONFIG = {
    0: (270, 0, 270, 135),
    1: (180, 0, 180, 90),
    2: (180, 0, 180, 90),
    3: (270, 45, 225, 135),
    4: (180, 0, 180, 90),
    5: (180, 0, 180, 180)
}

MIN_PULSE = 102
MAX_PULSE = 512

def angle_to_pwm(channel, angle):
    full_range, min_a, max_a, _ = SERVO_CONFIG[channel]

    angle = max(min_a, min(max_a, angle))
    pulse = MIN_PULSE + (MAX_PULSE - MIN_PULSE) * angle / full_range

    return int(pulse)

class PCA9685:
    def __init__(self, i2c, address=0x40):
        self.i2c = i2c
        self.address = address
        self.i2c.writeto_mem(self.address, MODE1, bytes([0x00]))

    def set_pwm_freq(self, freq):
        prescale = int(25000000.0 / 4096.0 / float(freq) - 1 + 0.5)
        oldmode = self.i2c.readfrom_mem(self.address, MODE1, 1)[0]
        self.i2c.writeto_mem(self.address, MODE1, bytes([(oldmode & 0x7F) | 0x10]))
        self.i2c.writeto_mem(self.address, PRESCALE, bytes([prescale]))
        self.i2c.writeto_mem(self.address, MODE1, bytes([oldmode]))
        time.sleep_ms(5)
        self.i2c.writeto_mem(self.address, MODE1, bytes([oldmode | 0xA1]))

    def set_pwm(self, channel, on, off):
        base = LED0_ON_L + 4 * channel
        self.i2c.writeto_mem(self.address, base, bytes([on & 0xFF]))
        self.i2c.writeto_mem(self.address, base + 1, bytes([on >> 8]))
        self.i2c.writeto_mem(self.address, base + 2, bytes([off & 0xFF]))
        self.i2c.writeto_mem(self.address, base + 3, bytes([off >> 8]))

i2c = machine.I2C(0, sda=machine.Pin(4), scl=machine.Pin(5), freq=400000)
pca = PCA9685(i2c)
pca.set_pwm_freq(50)

current_angles = {}

def move_servo(ch, target, speed=1):
    global current_angles
    if ch not in current_angles:
        current_angles[ch] = target
        pca.set_pwm(ch, 0, angle_to_pwm(ch, target))
        return
    
    current = current_angles[ch]
    if abs(target - current) < 0.5:
        return
    
    step = speed if target > current else -speed
    angle = current
    while (step > 0 and angle < target) or (step < 0 and angle > target):
        angle += step
        if (step > 0 and angle > target) or (step < 0 and angle < target):
            angle = target
        pca.set_pwm(ch, 0, angle_to_pwm(ch, angle))
        time.sleep_ms(100)
    
    current_angles[ch] = target

print("HOMING")

for ch in range(6):
    _, _, _, home = SERVO_CONFIG[ch]
    move_servo(ch, home)
    time.sleep_ms(200)

print("READY")

while True:
    if sys.stdin in select.select([sys.stdin], [], [], 0)[0]:
        line = sys.stdin.readline().strip()
        if not line:
            continue
        try:
            angles = [float(x) for x in line.split(",")]
            if len(angles) != 6:
                print("ERR:need 6 angles")
                continue
            angles[2] = 180 - angles[2]
            angles[3] = angles[3] + 45
            angles[4] = 180 - angles[4]
            for ch in range(6):
                move_servo(ch, angles[ch])
            print("OK")
        except Exception as e:
            print(f"ERR:{e}")
    time.sleep_ms(10)
