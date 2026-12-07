// EZ computes every chassis PID. Carried EZ-001 tunes live in config.hpp.
#include "main.h"

void default_constants() {
    const auto& h = cfg::HEADING_PID;
    const auto& d = cfg::DRIVE_PID;
    const auto& t = cfg::TURN_PID;
    const auto& s = cfg::SWING_PID;
    chassis.pid_heading_constants_set(h.kp, h.ki, h.kd, h.start_i);
    chassis.pid_drive_constants_set(d.kp, d.ki, d.kd, d.start_i);
    chassis.pid_turn_constants_set(t.kp, t.ki, t.kd, t.start_i);
    chassis.pid_swing_constants_set(s.kp, s.ki, s.kd, s.start_i);
    const auto& te = cfg::TURN_EXIT;
    const auto& de = cfg::DRIVE_EXIT;
    chassis.pid_turn_exit_condition_set(te.small_ms, te.small_error, te.big_ms, te.big_error,
                                        te.velocity_ms, te.current_ms);
    chassis.pid_drive_exit_condition_set(de.small_ms, de.small_error, de.big_ms, de.big_error,
                                         de.velocity_ms, de.current_ms);
    chassis.pid_turn_chain_constant_set(cfg::TURN_CHAIN_DEG);
    chassis.pid_swing_chain_constant_set(cfg::SWING_CHAIN_DEG);
    chassis.pid_drive_chain_constant_set(cfg::DRIVE_CHAIN_IN);
}

void auton_v17_parity() {
    claw_set(true);
    pros::delay(cfg::AUTON_CLAW_SETTLE_MS);
    lift_inches(cfg::AUTON_LIFT_INCHES);
    chassis.drive_set(0, 0);
}

