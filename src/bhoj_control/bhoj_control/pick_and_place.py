#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from bhoj_interfaces.srv import ComputeIK
import time

class PickAndPlace(Node):
    def __init__(self):
        super().__init__('pick_and_place')
        self.ik_client = self.create_client(ComputeIK, '/compute_ik')
        self.ik_client.wait_for_service()
        self.gripper_pub = self.create_publisher(JointState, '/gripper_command', 10)
        self.get_logger().info('Pick and Place ready')

    

    def set_gripper(self, position):
        msg = JointState()
        msg.name = ['left_endeff_joint']
        msg.position = [position]
        self.gripper_pub.publish(msg)
        self.get_logger().info(f'Gripper: {"open" if position < 0.1 else "closed"}')
        time.sleep(1.5)

    def move_to(self, x, y, z, phi=0.0, psi=0.0):
        req = ComputeIK.Request()
        req.x, req.y, req.z = x, y, z
        req.phi = phi
        req.psi = psi
        future = self.ik_client.call_async(req)
        rclpy.spin_until_future_complete(self, future)
        result = future.result()
        if not result.success:
            self.get_logger().error(f'IK failed: {result.message}')
            return False
        self.get_logger().info(f'Move to ({x}, {y}, {z})')
        time.sleep(10.0)
        return True
        
    def run(self):
        self.get_logger().info('Starting pick and place')

        # 1. Open gripper at home
        self.set_gripper(-0.0)

        # 2. Move to pick
        self.move_to(0.315, 0.046, 0.029, phi=-61.0)

        # 3. Close gripper
        self.set_gripper(-0.8)

        # 4. Move to intermediate
        self.move_to(0.337, 0.116, 0.291, phi=10.0)

        # 5. Move to place
        self.move_to(0.258, 0.251, 0.045, phi=-45.0)

        # 6. Open gripper
        self.set_gripper(0.0)

        # 7. Back to intermediate
        self.move_to(0.337, 0.116, 0.291, phi=10.0)

        self.get_logger().info('Pick and place complete')


def main(args=None):
    rclpy.init(args=args)
    node = PickAndPlace()
    node.run()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()