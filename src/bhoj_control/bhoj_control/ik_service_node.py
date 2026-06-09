import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
from bhoj_interfaces.srv import ComputeIK
from bhoj_control.ik_solver import inverse_kinematics

JOINT_NAMES = [
    'joint_0',
    'joint_1',
    'joint_2',
    'joint_3',
    'joint_4',
    'left_endeff_joint'
]

URFD_OFFSETS = [0.0, 1.5708, 0.0, 0.0, 0.0]

class IKServiceNode(Node):
    def __init__(self):
        super().__init__('ik_service_node')
        self.srv = self.create_service(
            ComputeIK, 'compute_ik', self.handle_compute_ik
        )
        self.joint_pub = self.create_publisher(JointState, 'joint_states', 10)
        self.get_logger().info('IK Service ready on /compute_ik')
        self.publish_joint_state([0.0, 0.0, 0.0, 0.0, 0.0])

    def publish_joint_state(self, angles):
        joint_state = JointState()
        joint_state.header.stamp = self.get_clock().now().to_msg()
        joint_state.name = JOINT_NAMES
        joint_state.position = list(angles) + [0.0]
        self.joint_pub.publish(joint_state)

    def handle_compute_ik(self, request, response):
        solutions = inverse_kinematics(
            request.x, request.y, request.z, request.phi, request.psi
        )

        if not solutions:
            response.success = False
            response.joint_angles = []

            response.message = (
                f'Target({request.x:.3f}, {request.y:.3f}, {request.z:.3f}) '
                f'with phi={request.phi}, psi={request.psi} is unreachable'
            )
            self.get_logger().warn(response.message)
            return response

        angles = solutions[0]
        urdf_angles = [a - o for a, o in zip(angles, URFD_OFFSETS)]
        self.publish_joint_state(urdf_angles)

        response.success = True
        response.joint_angles = angles
        response.message = f'Solved, picked first of {len(solutions)} solutions'

        return response
    

def main(args=None):
    rclpy.init(args=args)
    node = IKServiceNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()