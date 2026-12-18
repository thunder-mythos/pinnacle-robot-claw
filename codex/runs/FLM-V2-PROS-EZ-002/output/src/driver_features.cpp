// Single-cycle feature shell around stock EZ opcontrol. UNTESTED on hardware.
#include "main.h"
#include "caden.hpp"

#include <algorithm>
#include <cmath>
#include <cstdint>

// The one master value lives for the program lifetime, not an opcontrol entry.
static int master_speed_pct = cfg::MASTER_SPEED_START_PCT;
static bool caden_selected = false;  // A on program start, like the slider this survives re-entry.
static bool ramp_active = false;
static caden::Ramp ramp;
static std::uint32_t last_update_ms = 0;
static bool defense_on = false;
static double defense_heading_deg = 0.0;
static bool turn_active = false;
static std::uint32_t turn_started_ms = 0;

// Retained original heading-latch code/state, with the old P correction removed.
// A later packet must express the hold through EZ before this can be enabled.
static bool heading_latched = false;
static double heading_target_deg = 0.0;
static_assert(!cfg::HEADING_HOLD_ENABLED, "Heading hold requires the later EZ implementation and CX-08/CX-09.");

static void heading_hold_observe() {
    if (!cfg::HEADING_HOLD_ENABLED) {
        heading_latched = false;
        return;
    }
    // Original latching semantics only; no output/correction is implemented.
    const int throttle = controller.get_analog(pros::E_CONTROLLER_ANALOG_LEFT_Y);
    const int turn = controller.get_analog(pros::E_CONTROLLER_ANALOG_RIGHT_X);
    if (turn == 0 && throttle != 0) {
        if (!heading_latched) {
            heading_target_deg = chassis.drive_imu_get();
            heading_latched = true;
        }
    } else {
        heading_latched = false;
    }
}

static int ez_speed_from_pct(double pct) {
    return static_cast<int>(std::lround(pct * 127.0 / 100.0));
}

static void turn_stop() {
    chassis.drive_mode_set(ez::DISABLE);
    chassis.pid_targets_reset();
    chassis.drive_brake_set(pros::E_MOTOR_BRAKE_COAST);
    turn_active = false;
    heading_latched = false;
}

static void turn_to_heading(double target, double speed_pct) {
    chassis.drive_brake_set(pros::E_MOTOR_BRAKE_BRAKE);
    chassis.pid_turn_set(target, ez_speed_from_pct(speed_pct));
    turn_started_ms = pros::millis();
    turn_active = true;
    heading_latched = false;
}

static void turn_poll() {
    const auto elapsed = static_cast<std::uint32_t>(pros::millis()) - turn_started_ms;
    // Let EZ compute once before asking its own exit evaluator. This is the
    // same nonblocking evaluator used inside EZ 4's pid_wait() TURN branch.
    if (elapsed < ez::util::DELAY_TIME) return;
    chassis.turnPID.velocity_sensor_secondary_set(chassis.drive_imu_accel_get());
    const auto exit = chassis.turnPID.exit_condition({chassis.left_motors[0], chassis.right_motors[0]});
    // EZ's settle/velocity/current exits finish normally. Time is only a guard.
    if (exit != ez::RUNNING || elapsed >= cfg::TURN_TIMEOUT_MS ||
        chassis.drive_mode_get() != ez::TURN) turn_stop();
}

static void defense_toggle() {
    if (!defense_on) {
        turn_stop();
        defense_heading_deg = chassis.drive_imu_get();
        defense_on = true;
    } else {
        defense_on = false;
        turn_to_heading(defense_heading_deg, cfg::DEFENSE_RETURN_VEL_PCT);
    }
}

// SINGLE NAMED MOTION EXCEPTION: continuous defense spin has no EZ PID target.
// Equal opposite side velocities, without any side/motor factors.
static void defense_spin() {
    const int rpm = static_cast<int>(cfg::DRIVE_SIGN * cfg::DEFENSE_SPIN_DIR *
                                    cfg::DEFENSE_SPIN_VEL_PCT / 100.0 * cfg::DRIVE_MAX_RPM);
    for (auto& motor : chassis.left_motors) motor.move_velocity(rpm);
    for (auto& motor : chassis.right_motors) motor.move_velocity(-rpm);
}

void driver_profile_display() {
    controller.set_text(0, 0, caden_selected ? "Drive B: Caden" : "Drive A: EZ   ");
}

static void caden_drive(bool slow) {
    const auto now = pros::millis();
    if (ramp_active && now - last_update_ms < caden::PERIOD_MS) return;
    if (!ramp_active) {
        chassis.drive_brake_set(pros::E_MOTOR_BRAKE_BRAKE);
        ramp = {};
    }
    last_update_ms = now;
    const int move = controller.get_analog(pros::E_CONTROLLER_ANALOG_LEFT_Y);
    const int steer = controller.get_analog(pros::E_CONTROLLER_ANALOG_RIGHT_X);
    // A bad axis read must not become full voltage or leave the previous output latched.
    const auto connection = controller.is_connected();
    if (move < -127 || move > 127 || steer < -127 || steer > 127 || connection == 0 || connection == PROS_ERR) {
        chassis.drive_set(0, 0);
        ramp_active = false;
        return;
    }
    ramp_active = true;
    ramp.update(move, steer);
    const double left = ramp.speed + ramp.turn;
    const double right = ramp.speed - ramp.turn;
    const double multiplier = (slow ? caden::SLOW : caden::NORMAL) * master_speed_pct / 100.0;
    chassis.left_motors[0].move_voltage(caden::millivolts(left, caden::L1_SCALE, multiplier));
    chassis.left_motors[1].move_voltage(caden::millivolts(left, caden::L2_SCALE, multiplier));
    chassis.right_motors[0].move_voltage(caden::millivolts(right, caden::R1_SCALE, multiplier));
    chassis.right_motors[1].move_voltage(caden::millivolts(right, caden::R2_SCALE, multiplier));
}

void driver_features_reset() {
    ramp_active = false;
    defense_on = false;
    turn_stop();
    lift_set_pct(0);
    spinner_set_pct(0);
    // master_speed_pct is deliberately untouched: persists through the match.
}

bool driver_features_poll() {
    // Only 1 means pressed. PROS_ERR is nonzero and must never latch defense.
    const bool fn = controller.get_digital(pros::E_CONTROLLER_DIGITAL_R2) == 1;
    // Always consume arrow edges, including reserved Fn+Up/Down.
    const bool up = controller.get_digital_new_press(pros::E_CONTROLLER_DIGITAL_UP) == 1;
    const bool down = controller.get_digital_new_press(pros::E_CONTROLLER_DIGITAL_DOWN) == 1;
    const bool left = controller.get_digital_new_press(pros::E_CONTROLLER_DIGITAL_LEFT) == 1;
    const bool right = controller.get_digital_new_press(pros::E_CONTROLLER_DIGITAL_RIGHT) == 1;
    if (!fn) {
        if (up) master_speed_pct = std::min(master_speed_pct + cfg::SPEED_ADJ_STEP, cfg::SPEED_ADJ_MAX);
        if (down) master_speed_pct = std::max(master_speed_pct - cfg::SPEED_ADJ_STEP, cfg::SPEED_ADJ_MIN);
    }
    // A uses EZ's maximum. B applies the same slider once after mixing.
    chassis.opcontrol_speed_max_set(ez_speed_from_pct(master_speed_pct));

    if (controller.get_digital_new_press(pros::E_CONTROLLER_DIGITAL_Y) == 1) defense_toggle();
    if (fn && !defense_on && !turn_active) {
        if (left) turn_to_heading(chassis.drive_imu_get() - cfg::SNAP_TURN_DEG, cfg::TURN_MAX_PCT);
        else if (right) turn_to_heading(chassis.drive_imu_get() + cfg::SNAP_TURN_DEG, cfg::TURN_MAX_PCT);
    }
    if (controller.get_digital_new_press(pros::E_CONTROLLER_DIGITAL_B) == 1) claw_toggle();

    double lift_pct = 0;
    if (controller.get_digital(pros::E_CONTROLLER_DIGITAL_L1) == 1) lift_pct = cfg::LIFT_VEL_PCT;
    if (controller.get_digital(pros::E_CONTROLLER_DIGITAL_L2) == 1) lift_pct = -cfg::LIFT_VEL_PCT;
    lift_set_pct(lift_pct);
    spinner_set_pct(controller.get_digital(pros::E_CONTROLLER_DIGITAL_R1) == 1 ? cfg::SPINNER_VEL_PCT : 0);

    if (defense_on) {
        ramp_active = false;
        defense_spin();
        return false;
    }
    if (turn_active) {
        ramp_active = false;
        turn_poll();
        if (turn_active) return false;
    }
    heading_hold_observe();
    if (fn && up) {
        caden_selected = !caden_selected;
        ramp_active = false;
        if (!caden_selected) {
            chassis.drive_brake_set(pros::E_MOTOR_BRAKE_COAST);
            // Re-anchor EZ's brake here, never to the position before B drove.
            chassis.opcontrol_drive_activebrake_set(cfg::DRIVER_ACTIVE_BRAKE_KP);
        }
        driver_profile_display();
    }
    if (caden_selected) {
        caden_drive(fn);
        return false;
    }
    return true;
}
