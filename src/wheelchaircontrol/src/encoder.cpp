#include "encoder.h"

Encoder::Encoder(pcnt_unit_t unit, int pinA, int pinB, bool invert) {
  _unit = unit;
  _pinA = pinA;
  _pinB = pinB;
  _invert = invert;
  _accumulated_count = 0;
  _last_hw_count = 0;
}

void Encoder::init() {
  pcnt_config_t pcnt_config = {
      .pulse_gpio_num = _pinA,
      .ctrl_gpio_num = _pinB,
      .lctrl_mode = PCNT_MODE_REVERSE,
      .hctrl_mode = PCNT_MODE_KEEP,
      .pos_mode = PCNT_COUNT_DEC,
      .neg_mode = PCNT_COUNT_INC,
      .counter_h_lim = 32767,
      .counter_l_lim = -32768,
      .unit = _unit,
      .channel = PCNT_CHANNEL_0,
  };
  pcnt_unit_config(&pcnt_config);

  // Filter out glitches
  pcnt_set_filter_value(_unit, 100);
  pcnt_filter_enable(_unit);

  pcnt_counter_pause(_unit);
  pcnt_counter_clear(_unit);
  pcnt_counter_resume(_unit);

  _last_hw_count = 0;
  _accumulated_count = 0;
}

void Encoder::reset_count() {
  pcnt_counter_pause(_unit);
  pcnt_counter_clear(_unit);
  _accumulated_count = 0;
  _last_hw_count = 0;
  pcnt_counter_resume(_unit);
}

long Encoder::get_count() {
  int16_t current_hw_count = 0;
  pcnt_get_counter_value(_unit, &current_hw_count);

  // Calculate delta using 16-bit arithmetic to handle overflow automatically
  int16_t delta = current_hw_count - _last_hw_count;

  if (_invert) {
    _accumulated_count -= delta;
  } else {
    _accumulated_count += delta;
  }

  _last_hw_count = current_hw_count;

  return _accumulated_count;
}
