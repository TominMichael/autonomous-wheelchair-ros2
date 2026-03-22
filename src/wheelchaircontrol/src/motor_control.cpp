#include "motor_control.h"
#include "robot_config.h"
#include <Arduino.h>

// Global variable to store current Motor 2 PWM for Virtual Encoder
int current_motor2_pwm = 0;

void motors_init() {
  pinMode(MOTOR1_LPWM, OUTPUT);
  pinMode(MOTOR1_RPWM, OUTPUT);

  pinMode(MOTOR2_LPWM, OUTPUT);
  pinMode(MOTOR2_RPWM, OUTPUT);

  motors_stop();
}

void motor1_control(int pwm) {
  int final_pwm = MOTOR1_INVERT ? -pwm : pwm;
  if (final_pwm > 0) {
    analogWrite(MOTOR1_LPWM, constrain(final_pwm, 0, MAX_PWM));
    analogWrite(MOTOR1_RPWM, 0);
  } else {
    analogWrite(MOTOR1_LPWM, 0);
    analogWrite(MOTOR1_RPWM, constrain(-final_pwm, 0, MAX_PWM));
  }
}

void motor2_control(int pwm) {
  current_motor2_pwm = pwm; // Store for virtual encoder
  int final_pwm = MOTOR2_INVERT ? -pwm : pwm;
  if (final_pwm > 0) {
    analogWrite(MOTOR2_LPWM, constrain(final_pwm, 0, MAX_PWM));
    analogWrite(MOTOR2_RPWM, 0);
  } else {
    analogWrite(MOTOR2_LPWM, 0);
    analogWrite(MOTOR2_RPWM, constrain(-final_pwm, 0, MAX_PWM));
  }
}

void motors_stop() {
  motor1_control(0);
  motor2_control(0);
}

int get_motor2_pwm() { return current_motor2_pwm; }
