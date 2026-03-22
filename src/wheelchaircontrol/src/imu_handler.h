#ifndef IMU_HANDLER_H
#define IMU_HANDLER_H

#include "robot_config.h"
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <Wire.h>

struct IMUData {
  float ax, ay, az;
  float gx, gy, gz;
};

class IMUHandler {
private:
  Adafruit_MPU6050 mpu;
  bool initialized = false;

  // Variables to store the calculated error
  float gyro_x_offset = 0.0;
  float gyro_y_offset = 0.0;
  float gyro_z_offset = 0.0;

  void calibrate(); // Internal helper function

public:
  void init();
  IMUData read();
  bool isReady();
};

#endif
