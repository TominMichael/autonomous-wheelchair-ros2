#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import time
import math
import sys

class MotorTest(Node):
    def __init__(self):
        super().__init__('motor_test')
        self.cmd_vel_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.odom_sub = self.create_subscription(Odometry, '/odom/unfiltered', self.odom_callback, 10)
        
        self.current_x = 0.0
        self.current_y = 0.0
        self.current_yaw = 0.0
        self.linear_vel = 0.0
        self.angular_vel = 0.0
        
        self.running = True
        self.start_time = time.time()
        
        # Timer
        self.create_timer(0.1, self.control_loop)
        
        print("--- MOTOR DIAGNOSTIC TEST ---")
        print("Commanding: STRAIGHT 0.5 m/s")
        print("Duration:   5.0 seconds")
        print("\nLOG FORMAT:")
        print("Time(s) |   X(m)   |   Y(m)   | Yaw(Deg) | Lin Vel | Ang Vel")
        print("-" * 65)

    def odom_callback(self, msg):
        self.current_x = msg.pose.pose.position.x
        self.current_y = msg.pose.pose.position.y
        
        q = msg.pose.pose.orientation
        siny_cosp = 2 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1 - 2 * (q.y * q.y + q.z * q.z)
        self.current_yaw = math.atan2(siny_cosp, cosy_cosp)
        
        self.linear_vel = msg.twist.twist.linear.x
        self.angular_vel = msg.twist.twist.angular.z

    def control_loop(self):
        if not self.running: return

        elapsed = time.time() - self.start_time
        
        if elapsed > 5.0:
            self.stop_robot()
            self.running = False
            print("\nTest Complete.")
            sys.exit(0)

        cmd = Twist()
        cmd.linear.x = 0.5  # Increased to 0.5 m/s
        cmd.angular.z = 0.0
        self.cmd_vel_pub.publish(cmd)
        
        yaw_deg = math.degrees(self.current_yaw)
        print(f"{elapsed:7.2f} | {self.current_x:8.3f} | {self.current_y:8.3f} | {yaw_deg:8.1f} | {self.linear_vel:7.3f} | {self.angular_vel:7.3f}")

    def stop_robot(self):
        self.cmd_vel_pub.publish(Twist())

def main(args=None):
    rclpy.init(args=args)
    node = MotorTest()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.stop_robot()
    finally:
        node.destroy_node()
        if rclpy.ok(): rclpy.shutdown()

if __name__ == '__main__':
    main()
