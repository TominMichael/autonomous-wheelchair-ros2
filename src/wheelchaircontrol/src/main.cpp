#include <Arduino.h>
#include <geometry_msgs/msg/twist.h>
#include <micro_ros_platformio.h>
#include <nav_msgs/msg/odometry.h>
#include <rcl/rcl.h>
#include <rclc/executor.h>
#include <rclc/rclc.h>
#include <rosidl_runtime_c/string_functions.h>
#include <std_msgs/msg/empty.h>

#include "encoder.h"
#include "imu_handler.h"
#include "motor_control.h"
#include "odometry.h"
#include "pid.h" // PID control enabled
#include "robot_config.h"
#include <sensor_msgs/msg/imu.h>

// --- micro-ROS Variables ---
rclc_executor_t executor;
rclc_support_t support;
rcl_allocator_t allocator;
rcl_node_t node;
rcl_subscription_t cmd_vel_subscriber;
rcl_subscription_t reset_subscriber;
rcl_publisher_t odom_publisher;
rcl_publisher_t imu_publisher;

// --- Messages ---
geometry_msgs__msg__Twist twist_msg;
nav_msgs__msg__Odometry odom_msg;
sensor_msgs__msg__Imu imu_msg;
std_msgs__msg__Empty empty_msg;

// --- Robot Components ---
Encoder encoder1(PCNT_UNIT_0, ENC1_A, ENC1_B, ENC1_INVERT);
Encoder encoder2(PCNT_UNIT_1, ENC2_A, ENC2_B, ENC2_INVERT);
Odometry odometry;
IMUHandler imu;

// --- PID Controllers ---
// Tuning: Kp=150, Ki=50, Kd=0, Max PWM=255
// Initial guess tuning. Adjust if oscillating or slow.
PIDController leftPID(300.0, 80.0, 0.0, 255);
PIDController rightPID(300.0, 80.0, 0.0, 255);

// --- Robot State ---
unsigned long last_cmd_time = 0;
unsigned long last_odom_time = 0;

// --- Target Speeds (What ROS wants) ---
float target_speed_left = 0.0;
float target_speed_right = 0.0;

// --- Error Handling ---
#define RCCHECK(fn)                                                            \
  {                                                                            \
    rcl_ret_t temp_rc = fn;                                                    \
    if ((temp_rc != RCL_RET_OK)) {                                             \
      error_loop();                                                            \
    }                                                                          \
  }
#define RCSOFTCHECK(fn)                                                        \
  {                                                                            \
    rcl_ret_t temp_rc = fn;                                                    \
    if ((temp_rc != RCL_RET_OK)) {                                             \
    }                                                                          \
  }
void error_loop() {
  while (1) {
    digitalWrite(STATUS_LED, !digitalRead(STATUS_LED));
    motors_stop();
    delay(100);
  }
}

// --- micro-ROS Callbacks ---
void cmd_vel_callback(const void *msgin) {
  const geometry_msgs__msg__Twist *msg =
      (const geometry_msgs__msg__Twist *)msgin;

  // Calculate target speed in m/s using differential drive math
  float linear = msg->linear.x;
  float angular = msg->angular.z;

  // Differential Drive: v_left = v - (omega * wheelbase / 2)
  target_speed_left = linear - (angular * WHEEL_BASE / 2.0);
  target_speed_right = linear + (angular * WHEEL_BASE / 2.0);

  last_cmd_time = millis();
}

void reset_callback(const void *msgin) {
  (void)msgin;
  // Serial.println("Odometry reset command received!");
  odometry.reset_position();
  encoder1.reset_count();
  encoder2.reset_count();
}

// --- Odometry Publisher ---
void publish_odometry() {

  long left_count = encoder1.get_count();
  long right_count = encoder2.get_count();

  odometry.update(left_count, right_count);

  Position pos = odometry.get_position();
  Velocity vel = odometry.get_velocity();

  unsigned long current_time = millis();
  odom_msg.header.stamp.sec = current_time / 1000;
  odom_msg.header.stamp.nanosec = (current_time % 1000) * 1000000;

  odom_msg.pose.pose.position.x = pos.x;
  odom_msg.pose.pose.position.y = pos.y;

  odom_msg.pose.pose.orientation.w = cos(pos.theta / 2.0);
  odom_msg.pose.pose.orientation.z = sin(pos.theta / 2.0);

  odom_msg.twist.twist.linear.x = vel.linear;
  odom_msg.twist.twist.angular.z = vel.angular;

  // --- Add Covariance ---
  // Pose Covariance (x, y, z, roll, pitch, yaw)
  // We trust Encoder X, Y (0.01) but Yaw much less (5.0) so IMU dominates
  // rotation
  odom_msg.pose.covariance[0] = 0.01; // X
  odom_msg.pose.covariance[7] = 0.01; // Y
  odom_msg.pose.covariance[14] = 1e9; // Z (Cannot move up/down)
  odom_msg.pose.covariance[21] = 1e9; // Roll
  odom_msg.pose.covariance[28] = 1e9; // Pitch
  odom_msg.pose.covariance[35] = 5.0; // Yaw - HIGH: Let IMU control rotation

  // Twist Covariance
  odom_msg.twist.covariance[0] = 0.01; // vX
  odom_msg.twist.covariance[7] =
      1e9; // vY - FIXED: High covariance (Non-holonomic)
  odom_msg.twist.covariance[14] = 1e9;  // vZ
  odom_msg.twist.covariance[21] = 1e9;  // vRoll
  odom_msg.twist.covariance[28] = 1e9;  // vPitch
  odom_msg.twist.covariance[35] = 0.01; // vYaw

  RCSOFTCHECK(rcl_publish(&odom_publisher, &odom_msg, NULL));
}

void publish_imu() {
  if (!imu.isReady())
    return;

  IMUData data = imu.read();

  // Fill timestamp
  unsigned long current_time = millis();
  imu_msg.header.stamp.sec = current_time / 1000;
  imu_msg.header.stamp.nanosec = (current_time % 1000) * 1000000;

  // Fill data
  imu_msg.linear_acceleration.x = data.ax;
  imu_msg.linear_acceleration.y = data.ay;
  imu_msg.linear_acceleration.z = data.az;

  imu_msg.angular_velocity.x = data.gx;
  imu_msg.angular_velocity.y = data.gy;
  imu_msg.angular_velocity.z = data.gz;

  // 3. QUATERNION FIX
  // If your IMUHandler doesn't calculate Quaternions (DMP),
  // you MUST send a valid identity quaternion (0,0,0,1) or the EKF crashes.
  // If you later implement DMP, replace these with data.qx, data.qy, etc.
  imu_msg.orientation.x = 0.0;
  imu_msg.orientation.y = 0.0;
  imu_msg.orientation.z = 0.0;
  imu_msg.orientation.w = 1.0;

  // 4. IMU COVARIANCE FIX
  // Since we are sending a dummy orientation above, we must tell EKF
  // to ignore it via High Covariance if we aren't actually calculating it.
  // HOWEVER, if you followed my previous advice to fuse 'yaw', you need real
  // data here. For now, let's assume you haven't implemented DMP yet:
  imu_msg.orientation_covariance[0] = 1e9; // Unknown
  imu_msg.orientation_covariance[4] = 1e9; // Unknown
  imu_msg.orientation_covariance[8] = 1e9; // Unknown

  // Trust Gyro and Accel
  imu_msg.angular_velocity_covariance[0] = 0.01;
  imu_msg.angular_velocity_covariance[4] = 0.01;
  imu_msg.angular_velocity_covariance[8] = 0.01;

  imu_msg.linear_acceleration_covariance[0] = 0.01;
  imu_msg.linear_acceleration_covariance[4] = 0.01;
  imu_msg.linear_acceleration_covariance[8] = 0.01;

  // Publish
  RCSOFTCHECK(rcl_publish(&imu_publisher, &imu_msg, NULL));
}

void setup() {
  pinMode(STATUS_LED, OUTPUT);
  motors_init();
  Serial.begin(921600); // Increased from 115200 to handle 50Hz publishing

  encoder1.init();
  encoder2.init();
  odometry.init();
  imu.init();

#if defined(MICRO_ROS_TRANSPORT_ARDUINO_WIFI)
  // Serial.print("Connecting to WiFi: ");  // REMOVED: Would corrupt stream if
  // WiFi enabled Serial.println(WIFI_SSID);
  IPAddress agent_ip;
  agent_ip.fromString(AGENT_IP);
  set_microros_wifi_transports(WIFI_SSID, WIFI_PASS, agent_ip, AGENT_PORT);
#else
  set_microros_serial_transports(Serial);
#endif

  delay(2000);

  allocator = rcl_get_default_allocator();
  RCCHECK(rclc_support_init(&support, 0, NULL, &allocator));
  RCCHECK(rclc_node_init_default(&node, "wheelchair_base_controller", "",
                                 &support));

  RCCHECK(rclc_subscription_init_default(
      &cmd_vel_subscriber, &node,
      ROSIDL_GET_MSG_TYPE_SUPPORT(geometry_msgs, msg, Twist), "cmd_vel"));
  RCCHECK(rclc_subscription_init_default(
      &reset_subscriber, &node,
      ROSIDL_GET_MSG_TYPE_SUPPORT(std_msgs, msg, Empty), "reset_odometry"));
  RCCHECK(rclc_publisher_init_default(
      &odom_publisher, &node,
      ROSIDL_GET_MSG_TYPE_SUPPORT(nav_msgs, msg, Odometry), "odom/unfiltered"));
  RCCHECK(rclc_publisher_init_default(
      &imu_publisher, &node, ROSIDL_GET_MSG_TYPE_SUPPORT(sensor_msgs, msg, Imu),
      "imu"));

  rosidl_runtime_c__String__assign(&odom_msg.header.frame_id, "odom");
  rosidl_runtime_c__String__assign(&odom_msg.child_frame_id, "base_footprint");
  rosidl_runtime_c__String__assign(&imu_msg.header.frame_id, "imu_link");

  RCCHECK(rclc_executor_init(&executor, &support.context, 2, &allocator));
  RCCHECK(rclc_executor_add_subscription(&executor, &cmd_vel_subscriber,
                                         &twist_msg, &cmd_vel_callback,
                                         ON_NEW_DATA));
  RCCHECK(rclc_executor_add_subscription(
      &executor, &reset_subscriber, &empty_msg, &reset_callback, ON_NEW_DATA));

  // Serial.println("--- Wheelchair Firmware Ready ---");  // REMOVED: Corrupts
  // micro-ROS stream
}

void loop() {
  // Sync time with the agent every 10 seconds to ensure timestamps are correct
  // This fixes the "Message Filter dropping message" errors in RViz/EKF
  const int timeout_ms = 1000;
  if (rmw_uros_epoch_millis() == 0) {
    rmw_uros_sync_session(timeout_ms);
  }

  rclc_executor_spin_some(&executor, RCL_MS_TO_NS(10));

  // --- DIRECT CONTROL LOOP (PID DISABLED - Runs at 20Hz = every 50ms) ---
  static unsigned long last_control_time = 0;
  if (millis() - last_control_time > 50) {
    // --- PID CONTROL LOOP (Enabled) ---
    // 1. Get current speeds from Odometry (calculated from encoders)
    Velocity current_vel = odometry.get_velocity();
    double current_speed_left = current_vel.left_wheel_speed;
    double current_speed_right = current_vel.right_wheel_speed;

    // 2. Compute PID Output (PWM)
    // Note: target_speed_left/right are set in cmd_vel_callback
    int left_pwm = (int)leftPID.compute(target_speed_left, current_speed_left);
    int right_pwm =
        (int)rightPID.compute(target_speed_right, current_speed_right);

    // 3. Stop if target is zero (prevent oscillation)
    if (abs(target_speed_left) < 0.01) {
      left_pwm = 0;
      leftPID.reset();
    }
    if (abs(target_speed_right) < 0.01) {
      right_pwm = 0;
      rightPID.reset();
    }

    // 4. Drive Motors
    motor1_control(left_pwm);
    motor2_control(right_pwm);

    last_control_time = millis();
  }

  if (millis() - last_cmd_time > CMD_TIMEOUT) {
    motors_stop();
    leftPID.reset();
    rightPID.reset();
  }

  if (millis() - last_odom_time > (1000 / ODOM_PUBLISH_FREQUENCY)) {
    publish_odometry();
    publish_imu();
    last_odom_time = millis();
  }
}
