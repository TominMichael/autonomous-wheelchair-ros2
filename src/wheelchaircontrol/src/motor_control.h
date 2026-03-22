#ifndef MOTOR_CONTROL_H
#define MOTOR_CONTROL_H

void motors_init();
void motor1_control(int pwm);
void motor2_control(int pwm);
void motors_stop();
int get_motor2_pwm();

#endif
