#!/usr/bin/env python3

import os
import selectors
import sys
import termios
import tty
from dataclasses import dataclass

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray


@dataclass
class FlightCommand:
    linear_z: float = 0.0
    roll: float = 0.0
    pitch: float = 0.0
    yaw: float = 0.0


class KeyboardFlight(Node):
    def __init__(self):
        super().__init__('keyboard_flight')

        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.arm_pub = self.create_publisher(Float64MultiArray, '/drone/arm', 10)

        self.hover_throttle = 1.0
        self.throttle_step = 0.05
        self.attitude_step = 0.05
        self.max_attitude = 0.25
        self.active = True
        self.armed = False
        self.current = FlightCommand()
        self.last_arm_publish = 0.0
        self.status_time = 0.0

        self.get_logger().info(self.help_text())
        self.get_logger().info('Press t to arm, space to hover, g to disarm, x or Ctrl-C to exit.')

    def help_text(self):
        return (
            'Keyboard flight controls:\n'
            '  w/s: pitch forward/back\n'
            '  a/d: roll left/right\n'
            '  q/e: yaw left/right\n'
            '  r/f: throttle up/down\n'
            '  space: hover\n'
            '  t: arm\n'
            '  g: disarm\n'
            '  x: exit'
        )

    def publish_arm(self, armed: bool):
        msg = Float64MultiArray()
        msg.data = [1.0 if armed else 0.0]
        self.arm_pub.publish(msg)
        self.armed = armed

        if armed:
            self.current = FlightCommand(linear_z=self.hover_throttle)
            self.publish_command()

    def publish_command(self):
        cmd = Twist()
        cmd.linear.z = self.current.linear_z
        cmd.angular.x = self.current.roll
        cmd.angular.y = self.current.pitch
        cmd.angular.z = self.current.yaw
        self.cmd_pub.publish(cmd)

    def clamp(self, value: float, limit: float) -> float:
        return max(-limit, min(limit, value))

    def handle_key(self, key: str):
        if key == 't':
            self.publish_arm(True)
            self.get_logger().info('Drone armed.')
            return
        if key == 'g':
            self.current = FlightCommand()
            self.publish_command()
            self.publish_arm(False)
            self.get_logger().info('Drone disarmed.')
            return
        if key == 'x':
            self.active = False
            return
        if key == ' ':
            self.current = FlightCommand(linear_z=self.hover_throttle)
            self.publish_command()
            self.get_logger().info('Hover command sent.')
            return
        if key == 'w':
            self.current.pitch = self.clamp(self.current.pitch + self.attitude_step, self.max_attitude)
        elif key == 's':
            self.current.pitch = self.clamp(self.current.pitch - self.attitude_step, self.max_attitude)
        elif key == 'a':
            self.current.roll = self.clamp(self.current.roll + self.attitude_step, self.max_attitude)
        elif key == 'd':
            self.current.roll = self.clamp(self.current.roll - self.attitude_step, self.max_attitude)
        elif key == 'q':
            self.current.yaw = self.clamp(self.current.yaw + self.attitude_step, self.max_attitude)
        elif key == 'e':
            self.current.yaw = self.clamp(self.current.yaw - self.attitude_step, self.max_attitude)
        elif key == 'r':
            self.current.linear_z = self.clamp(self.current.linear_z + self.throttle_step, 1.5)
        elif key == 'f':
            self.current.linear_z = self.clamp(self.current.linear_z - self.throttle_step, 0.0)
        else:
            return

        self.publish_command()
        self.get_logger().info(
            f'cmd_vel: throttle={self.current.linear_z:.2f} roll={self.current.roll:.2f} '
            f'pitch={self.current.pitch:.2f} yaw={self.current.yaw:.2f}'
        )

    def spin(self):
        stdin_fd = sys.stdin.fileno()

        if not sys.stdin.isatty():
            raise RuntimeError('keyboard_flight must be run from an interactive terminal')

        settings = termios.tcgetattr(stdin_fd)
        tty.setraw(stdin_fd)
        selector = selectors.DefaultSelector()
        selector.register(stdin_fd, selectors.EVENT_READ)
        try:
            self.publish_arm(False)
            self.publish_command()
            while rclpy.ok() and self.active:
                rclpy.spin_once(self, timeout_sec=0.0)
                events = selector.select(timeout=0.1)
                if events:
                    key_bytes = os.read(stdin_fd, 1)
                    if not key_bytes:
                        continue
                    key = key_bytes.decode(errors='ignore')
                    if key == '\x03':
                        break
                    self.handle_key(key)
                else:
                    self.publish_command()
        finally:
            selector.close()
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
            self.current = FlightCommand()
            self.publish_command()
            self.publish_arm(False)


def main(args=None):
    rclpy.init(args=args)
    node = KeyboardFlight()
    try:
        node.spin()
    except KeyboardInterrupt:
        pass
    except RuntimeError as exc:
        print(exc)
        return 1
    finally:
        node.destroy_node()
        rclpy.shutdown()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
