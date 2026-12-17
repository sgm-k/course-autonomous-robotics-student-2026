"""
Relay MVSim LaserScan messages from /laser1 to /scan with the node's clock.

course.launch.py runs this node with use_sim_time:=true, so the stamp is the MVSim
clock (/clock), the same clock as MVSim's TF. Do not stamp scans with wall time:
the MVSim clock falls slowly behind wall time, and TF lookups then fail.
"""

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan


class ScanRelay(Node):
    """Publish time-aligned scans for SLAM and Nav2 consumers."""

    def __init__(self) -> None:
        super().__init__('scan_relay')
        self.publisher = self.create_publisher(
            LaserScan, '/scan', qos_profile_sensor_data)
        self.subscription = self.create_subscription(
            LaserScan, '/laser1', self.relay, qos_profile_sensor_data)

    def relay(self, message: LaserScan) -> None:
        """Replace the simulator stamp and republish the scan."""
        now = self.get_clock().now()
        if now.nanoseconds == 0:
            return  # /clock has not arrived yet
        message.header.stamp = now.to_msg()
        self.publisher.publish(message)


def main(args=None) -> None:
    """Run the scan relay until interrupted."""
    rclpy.init(args=args)
    node = ScanRelay()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
