#pragma once

#include "api.h"
#include "config.hpp"

namespace ez { class Drive; }
extern ez::Drive chassis;
extern pros::Controller controller;
extern pros::MotorGroup liftMotors;
extern pros::Motor spinner;
extern pros::adi::DigitalOut claw;

// Single-cycle button/mechanism shell; true gives stock EZ opcontrol the drive.
bool driver_features_poll();
void driver_profile_display();
void driver_features_reset();  // ends features, never resets the master slider

void claw_set(bool closed);
void claw_toggle();
void lift_set_pct(double pct);
void lift_inches(double inches);
void spinner_set_pct(double pct);
void mechanisms_initialize();
