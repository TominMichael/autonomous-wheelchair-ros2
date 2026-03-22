#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import math
import time

class Rotate360(Node):
    def __init__(self):
        super().__init__('rotate_360')
        
        # --- CONFIGURATION ---
        self.odom_topic = '/odom/unfiltered'
        self.cmd_vel_topic = '/cmd_vel'
        self.rotation_speed = 1.0  # rad/s
        self.target_rotation = 2.0 * math.pi # 360 degrees in radians
        self.publish_rate = 0.05  # 20Hz
        # ---------------------

        # Publisher
        self.publisher_ = self.create_publisher(Twist, self.cmd_vel_topic, 10)
        
        # QoS Profile (Best Effort for Odom)
        odom_qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10
        )
        
        # Subscriber
        self.subscription = self.create_subscription(
            Odometry,
            self.odom_topic,
            self.odom_callback,
            odom_qos)
            
        # State Variables
        self.current_yaw = 0.0
        self.previous_yaw = 0.0
        self.total_yaw_rotated = 0.0
        self.first_odom_received = False
        
        # Timer
        self.timer = self.create_timer(self.publish_rate, self.control_loop)
        
        self.get_logger().info('--- ROTATION CALIBRATION STARTED ---')
        self.get_logger().info(f'Target Rotation: {math.degrees(self.target_rotation):.2f} degrees')
        self.get_logger().info('Press Ctrl+C to stop.')

    def euler_from_quaternion(self, x, y, z, w):
        """
        Convert a quaternion into euler angles (roll, pitch, yaw)
        roll is rotation around x in radians (counterclockwise)
        pitch is rotation around y in radians (counterclockwise)
        yaw is rotation around z in radians (counterclockwise)
        """
        t0 = +2.0 * (w * x + y * z)
        t1 = +1.0 - 2.0 * (x * x + y * y)
        roll_x = math.atan2(t0, t1)
     
        t2 = +2.0 * (w * y - z * x)
        t2 = +1.0 if t2 > +1.0 else t2
        t2 = -1.0 if t2 < -1.0 else t2
        pitch_y = math.asin(t2)
     
        t3 = +2.0 * (w * z + x * y)
        t4 = +1.0 - 2.0 * (y * y + z * z)
        yaw_z = math.atan2(t3, t4)
     
        return roll_x, pitch_y, yaw_z # in radians

    def odom_callback(self, msg):
        orientation_q = msg.pose.pose.orientation
        _, _, yaw = self.euler_from_quaternion(
            orientation_q.x,
            orientation_q.y,
            orientation_q.z,
            orientation_q.w)

        if not self.first_odom_received:
            self.previous_yaw = yaw
            self.current_yaw = yaw
            self.first_odom_received = True
            return

        self.current_yaw = yaw
        
        # Calculate delta yaw
        delta_yaw = self.current_yaw - self.previous_yaw
        
        # Handle wrapping (-PI to PI)
        if delta_yaw < -math.pi:
            delta_yaw += 2 * math.pi
        elif delta_yaw > math.pi:
            delta_yaw -= 2 * math.pi
            
        self.total_yaw_rotated += delta_yaw
        self.previous_yaw = self.current_yaw

    def control_loop(self):
        # 1. Wait for Odom
        if not self.first_odom_received:
            self.get_logger().info('Waiting for Odom...', throttle_duration_sec=1.0)
            return

        # 2. Check if rotation complete
        # Use abs() to handle potential negative rotation if speed was negative (though we use positive here)
        current_rotated = abs(self.total_yaw_rotated)
        
        if current_rotated < self.target_rotation:
            msg = Twist()
            msg.linear.x = 0.0
            msg.angular.z = self.rotation_speed
            self.publisher_.publish(msg)
            
            # Log progress
            degrees = math.degrees(current_rotated)
            self.get_logger().info(f'Rotated: {degrees:.2f} / 360.0 degrees', throttle_duration_sec=0.5)
        else:
            # STOP & EXIT
            self.stop_robot()
            self.get_logger().info(f'DONE! Final Rotation: {math.degrees(self.total_yaw_rotated):.2f} degrees')
            raise SystemExit

    def stop_robot(self):
        msg = Twist()
        msg.linear.x = 0.0
        msg.angular.z = 0.0
        # Publish stop multiple times to ensure it registers
        for _ in range(5):
            self.publisher_.publish(msg)
            time.sleep(0.05)
        self.get_logger().info('Robot Stopped.')

def main(args=None):
    rclpy.init(args=args)
    node = Rotate360()
    
    try:
        rclpy.spin(node)
    except SystemExit:
        pass
    except KeyboardInterrupt:
        node.get_logger().info('Stopping...')
        node.stop_robot()
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
