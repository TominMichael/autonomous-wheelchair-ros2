#include "imu_handler.h"

void IMUHandler::init() {
  Wire.begin(IMU_SDA, IMU_SCL);

  if (!mpu.begin()) {
    // Serial.println("Failed to find MPU6050 chip");  // REMOVED: Corrupts
    // micro-ROS stream
    initialized = false;
    return;
  }

  // Serial.println("MPU6050 Found!");  // REMOVED: Corrupts micro-ROS stream

  mpu.setAccelerometerRange(MPU6050_RANGE_2_G);
  mpu.setGyroRange(MPU6050_RANGE_250_DEG);
  mpu.setFilterBandwidth(MPU6050_BAND_21_HZ);

  // --- RUN AUTOMATIC CALIBRATION ---
  calibrate();

  initialized = true;
}

// This function runs once at startup to fix the "Drift"
// Note: Offsets are stored for PHYSICAL sensor axes (before remapping)
void IMUHandler::calibrate() {
  // Serial.println("Calibrating IMU... DO NOT MOVE ROBOT!");  // REMOVED:
  // Corrupts micro-ROS stream

  float x_sum = 0, y_sum = 0, z_sum = 0;
  int samples = 500; // Take 500 readings to get average

  for (int i = 0; i < samples; i++) {
    sensors_event_t a, g, temp;
    mpu.getEvent(&a, &g, &temp);

    // Collect bias for all gyro axes
    x_sum += g.gyro.x;
    y_sum += g.gyro.y;
    z_sum += g.gyro.z;
    delay(2); // Small delay between readings
  }

  // Save the average error for each physical axis
  gyro_x_offset = x_sum / samples;
  gyro_y_offset = y_sum / samples;
  gyro_z_offset = z_sum / samples;

  // Serial.print("Calibration Done. Offsets - X: ");
  // Serial.print(gyro_x_offset);
  // Serial.print(" Y: ");
  // Serial.print(gyro_y_offset);
  // Serial.print(" Z: ");
  // Serial.println(gyro_z_offset);
  // All calibration Serial prints removed to prevent micro-ROS stream
  // corruption
}

bool IMUHandler::isReady() { return initialized; }

IMUData IMUHandler::read() {
  sensors_event_t a, g, temp;
  IMUData data = {0};

  if (!initialized)
    return data;

  mpu.getEvent(&a, &g, &temp);

  // ==========================================
  // 1. AXIS MAPPING (Fixing Orientation)
  // ==========================================
  // Your log showed Gravity (-9.9) was on Y.
  // We must move that to Z and invert it (to get +9.9).

  float raw_ax = -a.acceleration.z; // Map Z to Forward
  float raw_ay = -a.acceleration.x; // Map X to Left
  float raw_az = -a.acceleration.y; // Map Y to Up (Fixes Gravity!)

  // ==========================================
  // 2. CALIBRATION (Fixing the Tilt)
  // ==========================================
  // Based on your log:
  // Your X was ~ -0.55  -> We add +0.55 to make it 0.0
  // Your Z (mapped to X) was ~ -0.68 -> We add +0.68 to make it 0.0

  float accel_x_offset = 0.68;
  float accel_y_offset = 0.55;

  data.ax = raw_ax + accel_x_offset;
  data.ay = raw_ay + accel_y_offset;
  data.az = raw_az; // Gravity should now be approx +9.8

  // ==========================================
  // 3. GYRO MAPPING (Must match Accel mapping)
  // ==========================================
  float raw_gx = g.gyro.x - gyro_x_offset;
  float raw_gy = g.gyro.y - gyro_y_offset;
  float raw_gz = g.gyro.z - gyro_z_offset;

  // Swapping exactly like Accel:
  data.gx = -raw_gz;
  data.gy = -raw_gx;
  data.gz = -raw_gy; // Yaw Velocity (Turning Speed)

  return data;
}
