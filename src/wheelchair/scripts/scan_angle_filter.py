#!/usr/bin/env python3
"""
Simple LaserScan angle filter node
Filters a 360° scan to only include the front 180° (-90° to +90°)
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
import math


class ScanAngleFilter(Node):
    def __init__(self):
        super().__init__('scan_angle_filter')
        
        # Parameters
        self.declare_parameter('lower_angle', -math.pi/2)  # -90 degrees
        self.declare_parameter('upper_angle', math.pi/2)   # +90 degrees
        
        self.lower_angle = self.get_parameter('lower_angle').value
        self.upper_angle = self.get_parameter('upper_angle').value
        
        # Subscribe to raw scan
        self.subscription = self.create_subscription(
            LaserScan,
            'scan_raw',
            self.scan_callback,
            10)
        
        # Publish filtered scan
        self.publisher = self.create_publisher(LaserScan, 'scan', 10)
        
        self.get_logger().info(f'Scan angle filter initialized: {math.degrees(self.lower_angle):.1f}° to {math.degrees(self.upper_angle):.1f}°')

    def scan_callback(self, msg):
        """Filter scan to only include points within specified angle range"""
        
        # Create filtered scan message
        filtered_scan = LaserScan()
        filtered_scan.header = msg.header
        filtered_scan.range_min = msg.range_min
        filtered_scan.range_max = msg.range_max
        filtered_scan.scan_time = msg.scan_time
        
        # Calculate which indices to keep
        num_readings = len(msg.ranges)
        filtered_ranges = []
        filtered_intensities = []
        
        for i in range(num_readings):
            angle = msg.angle_min + i * msg.angle_increment
            
            # Normalize angle to [-pi, pi]
            while angle > math.pi:
                angle -= 2 * math.pi
            while angle < -math.pi:
                angle += 2 * math.pi
            
            # Check if angle is within bounds
            if self.lower_angle <= angle <= self.upper_angle:
                filtered_ranges.append(msg.ranges[i])
                if msg.intensities:
                    filtered_intensities.append(msg.intensities[i])
        
        # Set filtered scan parameters
        if filtered_ranges:
            filtered_scan.angle_min = self.lower_angle
            filtered_scan.angle_max = self.upper_angle
            filtered_scan.angle_increment = (self.upper_angle - self.lower_angle) / (len(filtered_ranges) - 1)
            filtered_scan.time_increment = msg.time_increment
            filtered_scan.ranges = filtered_ranges
            filtered_scan.intensities = filtered_intensities
            
            self.publisher.publish(filtered_scan)


def main(args=None):
    rclpy.init(args=args)
    node = ScanAngleFilter()
    
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        # Only shutdown if context is still valid
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
