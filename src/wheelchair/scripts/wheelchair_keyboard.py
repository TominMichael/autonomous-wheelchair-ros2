#!/usr/bin/env python3
"""
Wheelchair Keyboard Teleop Controller
Publish cmd_vel messages using keyboard input
"""

import sys
import termios
import tty
import threading
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

msg = """
================================================
    Wheelchair Keyboard Teleop Controller
================================================

Moving keys:
        W
    A   S   D

W/S : Forward/Backward
A/D : Turn Left/Right  
Q/E : Rotate Left/Right (in place)

Space : Stop
+/- : Increase/Decrease speed by 10%
R : Reset speed to default

CTRL-C to quit
================================================
"""

moveBindings = {
    'w': (1, 0),   # Forward
    's': (-1, 0),  # Backward
    'a': (0, 1),   # Turn left while moving
    'd': (0, -1),  # Turn right while moving
    'q': (0, 1),   # Rotate left in place
    'e': (0, -1),  # Rotate right in place
}

speedBindings = {
    '+': (1.1, 1.1),
    '-': (0.9, 0.9),
    '=': (1.1, 1.1),  # Alternative for +
    '_': (0.9, 0.9),  # Alternative for -
}


class KeyboardTeleop(Node):
    def __init__(self):
        super().__init__('wheelchair_keyboard')
        self.publisher = self.create_publisher(Twist, 'cmd_vel', 10)
        
        # Speed settings
        self.linear_speed = 0.5  # m/s
        self.angular_speed = 1.0  # rad/s
        
        self.get_logger().info('Keyboard teleop started')
        self.get_logger().info(f'Linear speed: {self.linear_speed} m/s')
        self.get_logger().info(f'Angular speed: {self.angular_speed} rad/s')
        
    def get_key(self):
        tty.setraw(sys.stdin.fileno())
        key = sys.stdin.read(1)
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return key

    def run(self):
        self.settings = termios.tcgetattr(sys.stdin)
        
        print(msg)
        
        x = 0.0
        th = 0.0
        status = 0
        
        try:
            while True:
                key = self.get_key()
                
                if key in moveBindings.keys():
                    x = moveBindings[key][0]
                    th = moveBindings[key][1]
                elif key in speedBindings.keys():
                    self.linear_speed *= speedBindings[key][0]
                    self.angular_speed *= speedBindings[key][1]
                    
                    self.linear_speed = max(0.1, min(1.0, self.linear_speed))
                    self.angular_speed = max(0.5, min(2.0, self.angular_speed))
                    
                    print(f"Speed: Linear={self.linear_speed:.2f} m/s, Angular={self.angular_speed:.2f} rad/s")
                    
                elif key == 'r':
                    self.linear_speed = 0.5
                    self.angular_speed = 1.0
                    print("Speed reset to default")
                    
                elif key == ' ':
                    x = 0.0
                    th = 0.0
                    print("STOP")
                    
                else:
                    x = 0.0
                    th = 0.0
                    if (key == '\x03'):  # CTRL-C
                        break

                twist = Twist()
                twist.linear.x = x * self.linear_speed
                twist.angular.z = th * self.angular_speed
                self.publisher.publish(twist)

        except Exception as e:
            self.get_logger().error(f'Error: {e}')

        finally:
            twist = Twist()
            twist.linear.x = 0.0
            twist.angular.z = 0.0
            self.publisher.publish(twist)
            
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)


def main(args=None):
    rclpy.init(args=args)
    node = KeyboardTeleop()
    
    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
