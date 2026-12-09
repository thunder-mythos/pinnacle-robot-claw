/**
 * \file main.h
 *
 * Standard PROS project header for the EZ-Template variant.
 * Scaffold for 65714X, v17 feature map placed per claw_v17.py.
 */
#ifndef _PROS_MAIN_H_
#define _PROS_MAIN_H_

#define PROS_USE_SIMPLE_NAMES
#define PROS_USE_LITERALS

#include "api.h"

#ifdef __cplusplus
extern "C" {
#endif

void autonomous(void);
void initialize(void);
void disabled(void);
void competition_initialize(void);
void opcontrol(void);

#ifdef __cplusplus
}
#endif

#ifdef __cplusplus
#include "EZ-Template/api.hpp"
using namespace ez;  // EZ 4 no longer imports this namespace for team code.
#include "config.hpp"
#include "robot.hpp"
#include "autons.hpp"
#endif

#endif  // _PROS_MAIN_H_
