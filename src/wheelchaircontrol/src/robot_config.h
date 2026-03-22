#ifndef ROBOT_CONFIG_H
#define ROBOT_CONFIG_H

#include <math.h>

// --- PINOUT CONFIGURATION ---

// =========================================================
// >>> USER TUNING: SPEED & MOVEMENT LIMITS <<<
// =========================================================
// 1. MAXIMUM SPEED (m/s)
//    - Decrease this to make the robot slower/safer.
//    - Increase to go faster (Physical limit depends on motor voltage).
#define MAX_SPEED 1.0

// 1.1 MOTOR BALANCING (Trim)
//    - If robot drifts RIGHT, decrease LEFT_SCALE.
//    - If robot drifts LEFT, decrease RIGHT_SCALE.
//    - Start with 1.0 (No change). Try 0.95 or 0.90 if needed.
#define MOTOR_LEFT_SCALE 1.0
#define MOTOR_RIGHT_SCALE 0.85 // Reduced by 15% to fix severe Left Drift

// 2. TURNING SPEED (rad/s)
//    - Controls how fast the robot spins in place.
//    - Increased from 1.0 to 2.0 for faster turning response
#define MAX_TURN_SPEED 1.0

// 3. MINIMUM POWER (PWM 0-255)
//    - If robot hums but doesn't move at low speeds, INCREASE this.
//    - This is the "Minimum" force applied when moving.
#define MIN_PWM 100

// 4. MAX POWER (PWM 0-255)
//    - Usually 255. Lower it to cap the electrical power globally.
#define MAX_PWM 255
// =========================================================

// --- WIFI CONFIGURATION (For Wireless Mode) ---
#define WIFI_SSID "SAINTGITS"
#define WIFI_PASS "saintgitswifi"
#define AGENT_IP "10.10.174.176" // <--- UPDATE THIS TO YOUR PC IP
#define AGENT_PORT 8888

// Motor 1 (Left Motor) - SWAPPED
#define MOTOR1_LPWM 33
#define MOTOR1_RPWM 25

// Motor 2 (Right Motor) - SWAPPED
#define MOTOR2_LPWM 26
#define MOTOR2_RPWM 27

// Encoder Pins - SWAPPED
#define ENC1_A 23
#define ENC1_B 19
#define ENC2_A 18
#define ENC2_B 4

// Status LED
#define STATUS_LED 2

// IMU Config
#define IMU_SDA 21
#define IMU_SCL 22

// --- PHYSICAL MEASUREMENTS (MEASURED VALUES) ---
#define LARGE_WHEEL_DIAMETER 0.56 // 28cm Radius = 56cm Diameter
#define SMALL_WHEEL_DIAMETER 0.10 // 10 cm - drive wheel
#define GEAR_RATIO 5.6            // Ratio: 0.56 / 0.10 = 5.6

// ENCODER CONFIGURATION (OE-37 Motor)
// Specs: 7 PPR (Pulse Per Rev) on Rear Shaft, 90:1 Gearbox.
// Resolution Method: The ESP32 code uses PCNT with 1 channel (x2 mode).
// Calculation: 7 (PPR) * 2 (Edges) * 90 (Gear Ratio) = 1260 Counts Per Output
// Rev. NOTE: If using x4 mode (Interrupts on both pins), this would be 2520.
#define ENCODER_CPR 1260

#define WHEEL_BASE 0.60 // 64cm Separation (Calibrated via 360° rotation test)

// --- CALCULATED VALUES ---
#define PI 3.141592653589793
#define LARGE_WHEEL_CIRCUMFERENCE (PI * LARGE_WHEEL_DIAMETER) // 1.915 m
#define SMALL_WHEEL_CIRCUMFERENCE (PI * SMALL_WHEEL_DIAMETER) // 0.314 m

// CRITICAL CALCULATION: Distance per encoder tick
// Since small wheel contacts large wheel via friction, they move same LINEAR
// distance/home/tomin/Videos/Screencasts/Screencast from 01-11-2026 07:40:26
// PM.webm
// Correction Factor: Actual (3.03m reported) / Measured (3.0m) = 1.01 * 1.111
// = 1.115
#define ODOM_CORRECTION_FACTOR 1.113
#define METERS_PER_TICK                                                        \
  ((SMALL_WHEEL_CIRCUMFERENCE / ENCODER_CPR) * ODOM_CORRECTION_FACTOR)

// --- VERIFICATION VALUES ---
// For 1 complete LARGE wheel rotation:
// - Large wheel moves: 1.915 meters
// - Small wheel rotates: 5.5 times (Ratio 5.5)
// - Encoder counts: 5.5 * 1260 = 6930 ticks
// - Calculated distance: 6930 * 0.000249 = ~1.72 m (Check slip)

// --- CONTROL PARAMETERS ---
#define CMD_TIMEOUT 3000 // Safety timeout (ms)
#define ODOM_PUBLISH_FREQUENCY                                                 \
  20 // Reduced from 50Hz to prevent serial buffer overflow

// --- INVERSION FLAGS ---
// If your motors are mounted opposite to each other (standard 2WD),
// one side MUST be inverted so both turn "Forward" relative to robot.
#define MOTOR1_INVERT true // Changed to TRUE to fix backward motion
#define MOTOR2_INVERT true // Changed to FALSE to fix backward motion

// Encoder Direction (Must match Motor Direction)
// Since Friction Drive inverts rotation (Motor Back -> Wheel Fwd),
// We generally need to Invert the Encoder so "Back" counts as "Positive".
#define ENC1_INVERT false // SWAPPED from ENC2
#define ENC2_INVERT true  // SWAPPED from ENC1

// --- SAFETY LIMITS FOR WHEELCHAIR ---
#define MAX_ACCELERATION 1.0     // m/s² - gentle acceleration
#define MAX_LINEAR_VELOCITY 1.0  // m/s - safe speed
#define MAX_ANGULAR_VELOCITY 1.0 // rad/s - safe turning

#endif
