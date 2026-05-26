#!/usr/bin/env python3
"""Rule-based communication layer between the drone and SpotMicro.

This node keeps the early phase of the project simple:
- the drone publishes its pose;
- the coordinator emits global waypoints and robot-position topics;
- the SpotMicro side gets a basic status/local-obstacle stream;
- both sides share the same topic contract for later AI modules.
"""

import math

import rclpy
from geometry_msgs.msg import PoseStamped, Quaternion
from rclpy.node import Node
from std_msgs.msg import Bool, String


class CovisionCoordinator(Node):
    def __init__(self):
        super().__init__("covision_coordinator")

        self.declare_parameter("target_period_sec", 6.0)
        self.declare_parameter("spot_step_m", 0.06)
        self.declare_parameter("obstacle_x", 1.3)
        self.declare_parameter("obstacle_y", 0.6)
        self.declare_parameter("obstacle_radius", 0.45)

        self.target_period_sec = float(self.get_parameter("target_period_sec").value)
        self.spot_step_m = float(self.get_parameter("spot_step_m").value)
        self.obstacle_x = float(self.get_parameter("obstacle_x").value)
        self.obstacle_y = float(self.get_parameter("obstacle_y").value)
        self.obstacle_radius = float(self.get_parameter("obstacle_radius").value)

        self.drone_pose = self._make_pose("map", 0.0, 0.0, 0.0)
        self.spot_pose = self._make_pose("map", 1.4, -0.6, 0.26)
        self.waypoints = [
            (0.0, 0.0, 3.0),
            (2.0, 0.0, 3.0),
            (2.0, 2.0, 3.0),
            (0.0, 2.0, 3.0),
        ]
        self.waypoint_index = 0
        self.last_switch_time = self.get_clock().now()

        self.drone_pose_sub = self.create_subscription(
            PoseStamped, "/drone/pose", self._on_drone_pose, 10
        )

        self.drone_global_target_pub = self.create_publisher(PoseStamped, "/drone/global_target", 10)
        self.drone_robot_position_pub = self.create_publisher(PoseStamped, "/drone/robot_position", 10)
        self.drone_obstacle_alert_pub = self.create_publisher(Bool, "/drone/obstacle_alert", 10)
        self.spot_status_pub = self.create_publisher(String, "/spot/status", 10)
        self.spot_current_pose_pub = self.create_publisher(PoseStamped, "/spot/current_pose", 10)
        self.spot_local_obstacle_pub = self.create_publisher(Bool, "/spot/local_obstacle", 10)

        self.timer = self.create_timer(0.2, self._tick)

        self.get_logger().info("Covision coordinator ready: /drone/* and /spot/* topics are active.")

    def _on_drone_pose(self, msg: PoseStamped) -> None:
        self.drone_pose = msg

    def _tick(self) -> None:
        now = self.get_clock().now()
        if (now - self.last_switch_time).nanoseconds / 1e9 >= self.target_period_sec:
            self.waypoint_index = (self.waypoint_index + 1) % len(self.waypoints)
            self.last_switch_time = now

        target_x, target_y, target_z = self.waypoints[self.waypoint_index]
        target_msg = self._make_pose("map", target_x, target_y, target_z)
        self.drone_global_target_pub.publish(target_msg)
        self.drone_robot_position_pub.publish(self.drone_pose)

        obstacle_distance = math.hypot(self.spot_pose.pose.position.x - self.obstacle_x,
                                       self.spot_pose.pose.position.y - self.obstacle_y)
        local_obstacle = obstacle_distance < self.obstacle_radius
        self.spot_local_obstacle_pub.publish(Bool(data=local_obstacle))
        self.drone_obstacle_alert_pub.publish(Bool(data=local_obstacle))

        desired_x, desired_y = target_x, target_y
        if local_obstacle:
            desired_y += 0.8

        self._move_spot_toward(desired_x, desired_y, 0.26)
        self.spot_current_pose_pub.publish(self.spot_pose)

        status = String()
        status.data = "avoidance" if local_obstacle else "tracking"
        self.spot_status_pub.publish(status)

    def _move_spot_toward(self, goal_x: float, goal_y: float, goal_z: float) -> None:
        current_x = self.spot_pose.pose.position.x
        current_y = self.spot_pose.pose.position.y
        delta_x = goal_x - current_x
        delta_y = goal_y - current_y
        distance = math.hypot(delta_x, delta_y)

        if distance > self.spot_step_m:
            scale = self.spot_step_m / distance
            current_x += delta_x * scale
            current_y += delta_y * scale
        else:
            current_x = goal_x
            current_y = goal_y

        self.spot_pose.pose.position.x = current_x
        self.spot_pose.pose.position.y = current_y
        self.spot_pose.pose.position.z = goal_z

    def _make_pose(self, frame_id: str, x: float, y: float, z: float) -> PoseStamped:
        pose = PoseStamped()
        pose.header.frame_id = frame_id
        pose.header.stamp = self.get_clock().now().to_msg()
        pose.pose.position.x = x
        pose.pose.position.y = y
        pose.pose.position.z = z
        pose.pose.orientation = Quaternion(x=0.0, y=0.0, z=0.0, w=1.0)
        return pose


def main() -> None:
    rclpy.init()
    node = CovisionCoordinator()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()