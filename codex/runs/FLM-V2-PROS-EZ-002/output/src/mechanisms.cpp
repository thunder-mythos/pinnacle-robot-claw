// v17 mechanisms with the packet's EZ acceleration-only lift slew. UNTESTED.
#include "main.h"

#include <cmath>

static bool claw_state = false;
static ez::slew lift_slew;  // ONE shared class instance, driver and autonomous
static double driver_lift_pct = 0;

void mechanisms_initialize() {
    liftMotors.set_current_limit_all(cfg::MOTOR_CURRENT_LIMIT_MA);
    spinner.set_current_limit(cfg::MOTOR_CURRENT_LIMIT_MA);
    liftMotors.set_brake_mode_all(pros::E_MOTOR_BRAKE_HOLD);
    liftMotors.set_encoder_units_all(pros::E_MOTOR_ENCODER_DEGREES);
    lift_slew.constants_set(cfg::LIFT_SLEW_DISTANCE_DEG, cfg::LIFT_SLEW_MIN_PCT);
}

void claw_set(bool closed) {
    claw_state = closed;
    claw.set_value(closed ? 1 : 0);
}

void claw_toggle() { claw_set(!claw_state); }

static int lift_rpm(double pct) {
    return static_cast<int>(std::lround(pct / 100.0 * cfg::LIFT_MAX_RPM));
}

void lift_set_pct(double pct) {
    if (pct == 0) {
        driver_lift_pct = 0;
        liftMotors.brake();  // HOLD; acceleration-only slew does not soften release
        return;
    }
    const double current = liftMotors.get_position();  // motor degrees
    if (!std::isfinite(current)) {
        driver_lift_pct = 0;
        liftMotors.brake();
        return;
    }
    if (pct != driver_lift_pct) {
        const double direction = pct > 0 ? 1.0 : -1.0;
        // Target provides direction; driver lift has no finite position goal.
        lift_slew.initialize(true, std::fabs(pct),
                             current + direction * cfg::LIFT_SLEW_DISTANCE_DEG, current);
        driver_lift_pct = pct;
    }
    const double speed = lift_slew.iterate(current);
    liftMotors.move_velocity(lift_rpm(pct > 0 ? speed : -speed));
}

void lift_inches(double inches) {
    const double degrees = inches * cfg::LIFT_DEG_PER_INCH;
    const auto start = liftMotors.get_position_all();
    if (start.size() != cfg::LIFT_MOTOR_COUNT) return;
    for (double position : start) {
        if (!std::isfinite(position)) return;
    }
    driver_lift_pct = 0;
    lift_slew.initialize(true, cfg::LIFT_VEL_PCT, start[0] + degrees, start[0]);
    // Positioning remains the motors' own controller; EZ slew only sets its
    // velocity ceiling. No team PID and no reissuing relative targets in a loop.
    liftMotors.move_relative(degrees, lift_rpm(lift_slew.iterate(start[0])));
    while (true) {
        const auto position = liftMotors.get_position_all();
        if (position.size() != start.size()) {
            liftMotors.brake();
            return;
        }
        bool complete = true;
        for (std::size_t i = 0; i < start.size(); ++i) {
            if (!std::isfinite(position[i])) {
                liftMotors.brake();
                return;
            }
            if (std::fabs(position[i] - (start[i] + degrees)) > cfg::LIFT_POSITION_TOLERANCE_DEG)
                complete = false;
        }
        if (complete) break;
        liftMotors.modify_profiled_velocity(lift_rpm(lift_slew.iterate(position[0])));
        pros::delay(ez::util::DELAY_TIME);
    }
    liftMotors.brake();
}

void spinner_set_pct(double pct) { spinner.move_velocity(lift_rpm(pct)); }
