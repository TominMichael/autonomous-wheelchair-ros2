#ifndef PID_CONTROLLER_H
#define PID_CONTROLLER_H

#include <Arduino.h>

class PIDController {
private:
  double kp, ki, kd; // Tuning parameters
  double integral;   // Accumulated error (for Ki)
  double prev_error; // Previous error (for Kd)
  double max_output; // Max PWM limit (e.g., 255)
  double min_output; // Min PWM limit (e.g., -255)
  unsigned long last_time;

public:
  PIDController(double p, double i, double d, double limit) {
    kp = p;
    ki = i;
    kd = d;
    max_output = limit;
    min_output = -limit;
    integral = 0;
    prev_error = 0;
    last_time = millis();
  }

  // This function calculates the PWM required to reach 'setpoint'
  double compute(double setpoint, double measured_value) {
    unsigned long now = millis();
    double dt = (now - last_time) / 1000.0; // Time difference in seconds

    if (dt == 0)
      return 0; // Prevent divide by zero if called too fast

    // 1. Calculate Error
    double error = setpoint - measured_value;

    // 2. Proportional Term (Push harder if far away)
    double P = kp * error;

    // 3. Integral Term (Push harder if we are stuck)
    integral += error * dt;
    double I = ki * integral;

    // 4. Derivative Term (Slow down if we are approaching too fast)
    double derivative = (error - prev_error) / dt;
    double D = kd * derivative;

    // 5. Total Output
    double output = P + I + D;

    // 6. Clamp output to PWM limits
    if (output > max_output)
      output = max_output;
    if (output < min_output)
      output = min_output;

    // Save for next loop
    prev_error = error;
    last_time = now;

    return output;
  }

  // Reset internal memory (call this when robot stops)
  void reset() {
    integral = 0;
    prev_error = 0;
  }
};

#endif
