#include "odometry.h"
#include "robot_config.h"
#include <Arduino.h>
#include <math.h>

Odometry::Odometry() {}

void Odometry::init() {
  reset_position();
  last_left_count = 0;
  last_right_count = 0;
  last_time = millis();
}

void Odometry::update(long left_count, long right_count) {
  unsigned long current_time = millis();
  double dt = (current_time - last_time) / 1000.0;
  if (dt <= 0.001)
    return; // Prevent division by zero or tiny dt

  long delta_left = left_count - last_left_count;
  long delta_right = right_count - last_right_count;

  // Use calibrated METERS_PER_TICK for accurate distance
  double dist_left = delta_left * METERS_PER_TICK;
  double dist_right = delta_right * METERS_PER_TICK;

  double delta_dist = (dist_left + dist_right) / 2.0;
  double delta_theta = (dist_right - dist_left) / WHEEL_BASE;

  current_pos.x += delta_dist * cos(current_pos.theta + delta_theta / 2.0);
  current_pos.y += delta_dist * sin(current_pos.theta + delta_theta / 2.0);
  current_pos.theta += delta_theta;

  // Normalize theta to [-PI, PI]
  if (current_pos.theta > M_PI) {
    current_pos.theta -= 2 * M_PI;
  } else if (current_pos.theta < -M_PI) {
    current_pos.theta += 2 * M_PI;
  }

  // Calculate robot velocities
  current_vel.linear = delta_dist / dt;
  current_vel.angular = delta_theta / dt;

  // Calculate individual wheel speeds (for PID feedback)
  current_vel.left_wheel_speed = dist_left / dt;
  current_vel.right_wheel_speed = dist_right / dt;

  last_left_count = left_count;
  last_right_count = right_count;
  last_time = current_time;
}

Position Odometry::get_position() { return current_pos; }

Velocity Odometry::get_velocity() { return current_vel; }

void Odometry::reset_position() {
  current_pos = {0.0, 0.0, 0.0};
  current_vel = {0.0, 0.0, 0.0, 0.0};
}
