#pragma once
/**
 * autons.hpp: EZ-Template convention: every autonomous routine is
 * declared here, default_constants() sets the chassis PID constants
 * from autons.cpp, and routines are registered with the auton
 * selector in main.cpp. All routines and constants UNTESTED.
 */

// EZ-Template convention: called from initialize() so the chassis
// runs team constants instead of library defaults.
void default_constants();

// v17 parity routine: claw close, 500 ms settle, lift 1 inch, stop.
// (claw_v17.py run_autonomous, lines 318-322.)
void auton_v17_parity();

