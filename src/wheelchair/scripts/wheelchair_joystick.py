#!/usr/bin/env python3
"""
Wheelchair Joystick Teleop Controller
Publish cmd_vel messages using gamepad/joystick input
Supports Xbox, PlayStation, and generic USB controllers
"""

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from sensor_msgs.msg import Joy


class JoystickTeleop(Node):
    def __init__(self):
        super().__init__('wheelchair_joystick')
        
        # Declare parameters with defaults
        self.declare_parameter('linear_axis', 1)      # Left stick Y-axis (forward/back)
        self.declare_parameter('angular_axis', 0)     # Left stick X-axis (turn left/right)
        self.declare_parameter('deadman_button', -1)  # -1 = always enabled (no button required)
        self.declare_parameter('turbo_button', 5)     # RB button (speed boost)
        self.declare_parameter('stop_button', 0)      # A button (emergency stop)
        
        self.declare_parameter('linear_scale', 0.5)   # Normal linear speed
        self.declare_parameter('angular_scale', 1.0)  # Normal angular speed
        self.declare_parameter('turbo_scale', 2.0)    # Turbo multiplier
        
        # Get parameters
        self.linear_axis = self.get_parameter('linear_axis').value
        self.angular_axis = self.get_parameter('angular_axis').value
        self.deadman_button = self.get_parameter('deadman_button').value
        self.turbo_button = self.get_parameter('turbo_button').value
        self.stop_button = self.get_parameter('stop_button').value
        
        self.linear_scale = self.get_parameter('linear_scale').value
        self.angular_scale = self.get_parameter('angular_scale').value
        self.turbo_scale = self.get_parameter('turbo_scale').value
        
        # Publishers and subscribers
        self.cmd_vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.joy_sub = self.create_subscription(Joy, 'joy', self.joy_callback, 10)
        
        self.get_logger().info('Joystick teleop started')
        self.get_logger().info('Controls:')
        self.get_logger().info('  LEFT STICK Y: Forward/Backward')
        self.get_logger().info('  LEFT STICK X: Turn Left/Right')
        self.get_logger().info('  RB: Turbo mode (2x speed)')
        self.get_logger().info('  A: Emergency stop')
        
    def joy_callback(self, joy_msg):
        """Process joystick input and publish cmd_vel"""
        twist = Twist()
        
        # Check if deadman button is pressed (or always enabled if -1)
        deadman_pressed = (self.deadman_button == -1)  # Always enabled if -1
        turbo_pressed = False
        stop_pressed = False
        
        if len(joy_msg.buttons) > max(self.turbo_button, self.stop_button):
            if self.deadman_button >= 0 and self.deadman_button < len(joy_msg.buttons):
                deadman_pressed = joy_msg.buttons[self.deadman_button] == 1
            turbo_pressed = joy_msg.buttons[self.turbo_button] == 1
            stop_pressed = joy_msg.buttons[self.stop_button] == 1
        
        # Emergency stop overrides everything
        if stop_pressed:
            twist.linear.x = 0.0
            twist.angular.z = 0.0
            self.cmd_vel_pub.publish(twist)
            self.get_logger().info('EMERGENCY STOP!')
            return
        
        # Only move if deadman button is pressed
        if deadman_pressed and len(joy_msg.axes) > max(self.linear_axis, self.angular_axis):
            # Get axis values
            linear_raw = joy_msg.axes[self.linear_axis]
            angular_raw = joy_msg.axes[self.angular_axis]
            
            # Apply deadzone
            deadzone = 0.1
            if abs(linear_raw) < deadzone:
                linear_raw = 0.0
            if abs(angular_raw) < deadzone:
                angular_raw = 0.0
            
            # Calculate speed with turbo
            linear_scale = self.linear_scale * (self.turbo_scale if turbo_pressed else 1.0)
            angular_scale = self.angular_scale * (self.turbo_scale if turbo_pressed else 1.0)
            
            twist.linear.x = linear_raw * linear_scale
            twist.angular.z = angular_raw * angular_scale
            
        else:
            # No deadman = stop
            twist.linear.x = 0.0
            twist.angular.z = 0.0
        
        self.cmd_vel_pub.publish(twist)


def main(args=None):
    rclpy.init(args=args)
    node = JoystickTeleop()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Send stop command
        twist = Twist()
        node.cmd_vel_pub.publish(twist)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
