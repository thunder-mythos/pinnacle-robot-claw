#pragma once

#include "pros/misc.h"

// FLM-V2-PROS-EZ-002. Every robot tune is UNTESTED, including carried
// EZ-001 values. Thunder owns tuning; a build proves no robot behavior.
namespace cfg {
// v17 device map. Negative port at construction means reversed.
constexpr int DRIVE_L1_PORT = 10;  // blue 6:1, forward
constexpr int DRIVE_L2_PORT = 9;   // blue 6:1, forward
constexpr int DRIVE_R1_PORT = 1;   // blue 6:1, reversed
constexpr int DRIVE_R2_PORT = 2;   // blue 6:1, reversed
constexpr int LIFT_L1_PORT = 7;    // green 18:1, forward
constexpr int LIFT_L2_PORT = 6;    // green 18:1, forward
constexpr int LIFT_R1_PORT = 4;    // green 18:1, reversed
constexpr int LIFT_R2_PORT = 5;    // green 18:1, reversed
constexpr int SPINNER_PORT = 21;  // green 18:1, forward; hardware removed
constexpr int IMU_PORT = 15;
constexpr char CLAW_ADI_PORT = 'A';
constexpr int LIFT_MOTOR_COUNT = 4;  // device count, not a tune

// Cartridge ceilings and full current; never reduced for speed control.
constexpr double DRIVE_MAX_RPM = 600.0;
constexpr double LIFT_MAX_RPM = 200.0;
constexpr int MOTOR_CURRENT_LIMIT_MA = 2500;

// UNTESTED driver tunes: depend on EZ opcontrol, drivetrain/load and driver.
constexpr double DRIVER_CURVE = 2.1;
constexpr double DRIVER_ACTIVE_BRAKE_KP = 2.0;
constexpr int DRIVER_JOYSTICK_THRESHOLD = 5;
constexpr int MASTER_SPEED_START_PCT = 100;
constexpr int SPEED_ADJ_STEP = 10;
constexpr int SPEED_ADJ_MIN = 10;
constexpr int SPEED_ADJ_MAX = 100;
// Free buttons tune BOTH EZ curves live, leaving arrows/Y to team features.
constexpr auto CURVE_DECREASE_BUTTON = pros::E_CONTROLLER_DIGITAL_X;
constexpr auto CURVE_INCREASE_BUTTON = pros::E_CONTROLLER_DIGITAL_A;

// UNTESTED feature switch. Original latching state stays in the tree.
// Enabling needs the later EZ-based hold packet and CX-08/CX-09.
constexpr bool HEADING_HOLD_ENABLED = false;

// UNTESTED snap/defense tunes: depend on IMU, EZ PID/exits, CX-08/CX-09.
constexpr double SNAP_TURN_DEG = 90.0;
constexpr double TURN_MAX_PCT = 60.0;
constexpr int TURN_TIMEOUT_MS = 1000;  // safety guard, not normal completion
constexpr double DEFENSE_SPIN_VEL_PCT = 90.0;
constexpr double DEFENSE_SPIN_DIR = 1.0;
constexpr double DEFENSE_RETURN_VEL_PCT = 40.0;
constexpr double DRIVE_SIGN = -1.0;  // carried sign ONLY for raw defense spin

// UNTESTED mechanisms/geometry: depend on motors, geometry and load.
constexpr double LIFT_VEL_PCT = 50.0;
constexpr double SPINNER_VEL_PCT = -100.0;
constexpr double LIFT_DEG_PER_INCH = 64.0;
constexpr double LIFT_POSITION_TOLERANCE_DEG = 1.0;  // carried position wait
constexpr double WHEEL_DIAMETER_IN = 3.25;
constexpr double DRIVE_GEAR_RATIO = 0.75;  // record only, not passed to Drive
// MATH-VERIFIED arithmetic: 600 * 0.75 = 450. Geometry remains UNTESTED.
constexpr double DRIVE_WHEEL_RPM = 450.0;
constexpr double TRACK_WIDTH_IN = 11.5;  // UNTESTED PLACEHOLDER, MEASURE ME

// UNTESTED acceleration-only lift slew; depends on degree encoders/load.
// 1 inch * 64 deg/in = 64 degrees: MATH-VERIFIED arithmetic only.
// EZ 4 ramps toward 127 over this distance, then caps at commanded 50.
// It reaches 50 BEFORE traveling 64 degrees. No team ramp-down.
constexpr double LIFT_SLEW_DISTANCE_DEG = 64.0;
constexpr int LIFT_SLEW_MIN_PCT = 25;  // packet starting value, must tune

// UNTESTED carried EZ-001 PID/exit/chain tunes. EZ owns computation.
// Depend on chassis, IMU, encoders, load and the new EZ exit semantics.
struct PidTune { double kp, ki, kd, start_i; };
constexpr PidTune HEADING_PID{7, 0, 45, 0};
constexpr PidTune DRIVE_PID{20, 0, 100, 0};
constexpr PidTune TURN_PID{3, 0.05, 20, 15};
constexpr PidTune SWING_PID{6, 0, 65, 0};
struct ExitTune {
    int small_ms;
    double small_error;
    int big_ms;
    double big_error;
    int velocity_ms;
    int current_ms;
};
constexpr ExitTune TURN_EXIT{80, 3, 250, 7, 500, 500};  // degrees
constexpr ExitTune DRIVE_EXIT{80, 1, 250, 3, 500, 500};  // inches
constexpr double TURN_CHAIN_DEG = 3;
constexpr double SWING_CHAIN_DEG = 5;
constexpr double DRIVE_CHAIN_IN = 3;

// UNTESTED carried parity auton and startup timing.
constexpr double AUTON_LIFT_INCHES = 1.0;
constexpr int AUTON_CLAW_SETTLE_MS = 500;
constexpr int EZ_STARTUP_DELAY_MS = 500;
}  // namespace cfg
