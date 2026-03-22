#ifndef ODOMETRY_H
#define ODOMETRY_H

struct Position {
  double x;
  double y;
  double theta;
};

struct Velocity {
  double linear;
  double angular;
  double left_wheel_speed;  // Speed of left wheel (m/s) - for PID
  double right_wheel_speed; // Speed of right wheel (m/s) - for PID
};

class Odometry {
public:
  Odometry();
  void init();
  void update(long left_count, long right_count);
  Position get_position();
  Velocity get_velocity();
  void reset_position();

private:
  Position current_pos;
  Velocity current_vel;
  long last_left_count;
  long last_right_count;
  unsigned long last_time;
};

#endif
