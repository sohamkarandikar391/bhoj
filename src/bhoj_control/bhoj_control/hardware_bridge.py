import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import serial
import math
import time

CSV_HOME = [135.0, 90.0, 90.0, 90.0, 90.0, 180.0]

JOINT_NAMES = [
    'joint_0', 'joint_1', 'joint_2',
    'joint_3', 'joint_4', 'left_endeff_joint'
]

DIRECTION = [1.0, 1.0, 1.0, 1.0, 1.0, 1.0]

class HardwareBridge(Node):
    def __init__(self):
        super().__init__('hardware_bridge')

        self.ser = serial.Serial('/dev/ttyACM0', 115200, timeout=1)
        self.get_logger().info('Waiting for Pico..')
        time.sleep(2)
        self.ser.reset_input_buffer()
        self.get_logger().info('Pico connected, subscribing to /joint_states')
        
        self.subscription = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10
        )

        self.gripper_sub = self.create_subscription(
            JointState,
            '/gripper_command',
            self.gripper_callback,
            10
        )

        self.last_gripper = 180.0
        self.last_sent = None
        

    def gripper_callback(self, msg):
        if 'left_endeff_joint' in msg.name:
            idx = msg.name.index('left_endeff_joint')
            rad = msg.position[idx]
            self.last_gripper = CSV_HOME[5] + DIRECTION[5] * math.degrees(rad)
            self.get_logger().info(f'Gripper set to: {self.last_gripper}')

    def joint_state_callback(self, msg):
        joint_map = dict(zip(msg.name, msg.position))
        angles = []
        for i, name in enumerate(JOINT_NAMES):
            if name == 'left_endeff_joint':
                angles.append(self.last_gripper)
                continue
            if name not in joint_map:
                angles.append(CSV_HOME[i])
                continue
            rad = joint_map[name]
            deg = CSV_HOME[i] + DIRECTION[i] * math.degrees(rad)
            angles.append(round(deg, 1))
                
        if angles == self.last_sent:
            return
        self.last_sent = angles
        
        csv_line = ','.join(str(a) for a in angles)
        try:
            self.ser.reset_input_buffer()
            self.ser.write((csv_line + '\n').encode())
        except Exception as e:
            self.get_logger().warn(f'Serial error: {e}')

def main(args=None):
    rclpy.init(args=args)
    node = HardwareBridge()
    rclpy.spin(node)
    node.ser.close()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()