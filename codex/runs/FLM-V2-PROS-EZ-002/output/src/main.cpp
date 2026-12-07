// EZ-Template 4.0.0-beta.6, migrated from EZ-001. UNTESTED on hardware.
#include "main.h"

// The base already supplied ground wheel RPM (450), without a ratio argument.
// Keep that five-argument shape; folding 0.75 in again would count it twice.
ez::Drive chassis({cfg::DRIVE_L1_PORT, cfg::DRIVE_L2_PORT},
                  {-cfg::DRIVE_R1_PORT, -cfg::DRIVE_R2_PORT},
                  cfg::IMU_PORT, cfg::WHEEL_DIAMETER_IN, cfg::DRIVE_WHEEL_RPM);

pros::Controller controller(pros::E_CONTROLLER_MASTER);
pros::MotorGroup liftMotors({cfg::LIFT_L1_PORT, cfg::LIFT_L2_PORT,
                            -cfg::LIFT_R1_PORT, -cfg::LIFT_R2_PORT},
                           pros::MotorGearset::green);
pros::Motor spinner(cfg::SPINNER_PORT, pros::MotorGearset::green);
pros::adi::DigitalOut claw(cfg::CLAW_ADI_PORT);

void initialize() {
    claw_set(true);  // startup closes the claw FIRST
    mechanisms_initialize();
    ez::ez_template_print();
    pros::delay(cfg::EZ_STARTUP_DELAY_MS);

    for (auto& motor : chassis.left_motors) motor.set_gearing(pros::E_MOTOR_GEAR_BLUE);
    for (auto& motor : chassis.right_motors) motor.set_gearing(pros::E_MOTOR_GEAR_BLUE);
    chassis.drive_current_limit_set(cfg::MOTOR_CURRENT_LIMIT_MA);
    default_constants();
    chassis.drive_brake_set(pros::E_MOTOR_BRAKE_COAST);
    ez::as::auton_selector.autons_add({{"v17 parity", auton_v17_parity}});
    chassis.initialize();
    // Set starting curves AFTER SD initialization to establish actual 2.1.
    // EZ's buttons still tune them live afterward.
    chassis.opcontrol_curve_default_set(cfg::DRIVER_CURVE, cfg::DRIVER_CURVE);
    chassis.opcontrol_drive_activebrake_set(cfg::DRIVER_ACTIVE_BRAKE_KP);
    chassis.opcontrol_joystick_threshold_set(cfg::DRIVER_JOYSTICK_THRESHOLD);
    chassis.opcontrol_curve_buttons_left_set(cfg::CURVE_DECREASE_BUTTON, cfg::CURVE_INCREASE_BUTTON);
    chassis.opcontrol_curve_buttons_right_set(cfg::CURVE_DECREASE_BUTTON, cfg::CURVE_INCREASE_BUTTON);
    chassis.opcontrol_curve_buttons_toggle(true);
    ez::as::initialize();
}

void disabled() { driver_features_reset(); }
void competition_initialize() {}

void autonomous() {
    driver_features_reset();
    chassis.drive_sensor_reset();
    chassis.drive_brake_set(pros::E_MOTOR_BRAKE_HOLD);
    ez::as::auton_selector.selected_auton_call();
}

void opcontrol() {
    driver_features_reset();  // master slider deliberately survives re-entry
    chassis.drive_brake_set(pros::E_MOTOR_BRAKE_COAST);
    while (true) {
        // Only EZ reads/mixes/shapes the driving sticks. Yield chassis
        // ownership to an EZ turn or the named continuous-spin exception.
        if (driver_features_poll()) chassis.opcontrol_arcade_standard(ez::SPLIT);
        pros::delay(ez::util::DELAY_TIME);
    }
}
