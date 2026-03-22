#ifndef ENCODER_H
#define ENCODER_H

#include "driver/pcnt.h"
#include <Arduino.h>

class Encoder {
public:
  Encoder(pcnt_unit_t unit, int pinA, int pinB, bool invert);
  void init();
  void reset_count();
  long get_count();

private:
  pcnt_unit_t _unit;
  int _pinA;
  int _pinB;
  bool _invert;
  long _accumulated_count;
  int16_t _last_hw_count;
};

#endif
