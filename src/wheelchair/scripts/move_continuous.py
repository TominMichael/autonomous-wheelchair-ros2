#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import math
import time

class MoveContinuous(Node):
    def __init__(self):
        super().__init__('move_continuous')
        
        # --- CONFIGURATION ---
        self.odom_topic = '/odom/unfiltered'  # CHANGE THIS if needed
        self.cmd_vel_topic = '/cmd_vel'
        self.speed = 0.4  # m/s
        self.target_distance = 3.0 # Meters
        self.publish_rate = 0.05  # 20Hz
        # ---------------------

        # Publisher
        self.publisher_ = self.create_publisher(Twist, self.cmd_vel_topic, 10)
        
        # QoS Profile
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
        self.start_x = None
        self.start_y = None
        self.current_x = 0.0
        self.current_y = 0.0
        self.distance_moved = 0.0
        self.first_odom_received = False
        
        # Timer
        self.timer = self.create_timer(self.publish_rate, self.control_loop)
        
        self.get_logger().info('--- CONTINUOUS MOVEMENT STARTED ---')
        self.get_logger().info('Press Ctrl+C to stop.')

    def odom_callback(self, msg):
        self.current_x = msg.pose.pose.position.x
        self.current_y = msg.pose.pose.position.y
        
        # Initialize start position on first data
        if not self.first_odom_received:
            self.start_x = self.current_x
            self.start_y = self.current_y
            self.first_odom_received = True
            self.get_logger().info(f'Start Point Set: X={self.start_x:.2f}, Y={self.start_y:.2f}')

    def get_distance(self):
        if not self.first_odom_received:
            return 0.0
        dx = self.current_x - self.start_x
        dy = self.current_y - self.start_y
        return math.sqrt(dx**2 + dy**2)

    def control_loop(self):
        # 1. Wait for Odom
        if not self.first_odom_received:
            self.get_logger().info('Waiting for Odom...', throttle_duration_sec=1.0)
            return

        # 2. Calculate Distance
        self.distance_moved = self.get_distance()
        
        # 3. Drive if under distance
        if self.distance_moved < self.target_distance:
            msg = Twist()
            msg.linear.x = self.speed
            msg.angular.z = 0.0
            self.publisher_.publish(msg)
            
            # Log distance
            self.get_logger().info(f'Distance Moved: {self.distance_moved:.2f}m', throttle_duration_sec=1.0)
        else:
            # STOP & EXIT
            self.stop_robot()
            self.get_logger().info(f'DONE! Final Odom: {self.distance_moved:.4f} m')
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
    node = MoveContinuous()
    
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
