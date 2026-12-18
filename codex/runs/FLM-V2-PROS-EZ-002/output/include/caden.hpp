#pragma once

#include <algorithm>
#include <cmath>
#include <cstdint>

namespace caden {
// UNTESTED on this drivetrain. Python rates depend on BOTH timing constants.
// Higher period softens all ramps. Higher dt makes all ramps faster.
constexpr std::uint32_t PERIOD_MS = 20;
constexpr double DT = 0.01;
// UNTESTED with this controller. Higher deadband rejects more center movement.
// The fixed cubic softens small inputs and preserves the full-stick endpoints.
constexpr double DEADBAND = 0.05;
// UNTESTED volts and rates. Higher maximum gives more authority on that axis.
// Higher acceleration builds faster. Higher friction sheds speed faster.
// Depend on gearing, grip, load, battery and the update cadence above.
constexpr double MAX_SPEED = 10.0, ACCEL = 100.0, FRICTION = 50.0;
constexpr double MAX_TURN = 8.5, TURN_ACCEL = 250.0, TURN_FRICTION = 500.0;
// UNTESTED output factors. Higher means faster, subject to master and 12 V.
// Individual trims depend on each motor and wheel. Raise the lagging motor.
constexpr double NORMAL = 1.0, SLOW = 0.4;
constexpr double L1_SCALE = 1.0, L2_SCALE = 1.0, R1_SCALE = 1.0, R2_SCALE = 1.0;

inline double cubic(int stick) {
    const double x = stick / 127.0;
    return std::abs(x) < DEADBAND ? 0.0 : x * x * x;
}

inline double approach(double current, double target, double accel, double friction) {
    // Like Python, choose by magnitude even when the requested sign flips.
    const double step = (std::abs(target) > std::abs(current) ? accel : friction) * DT;
    return current + std::clamp(target - current, -step, step);
}

struct Ramp {
    double speed = 0, turn = 0;

    void update(int move, int steer) {
        speed = approach(speed, cubic(move) * MAX_SPEED, ACCEL, FRICTION);
        turn = approach(turn, cubic(steer) * MAX_TURN, TURN_ACCEL, TURN_FRICTION);
    }
};

inline int millivolts(double mixed, double motor_scale, double multiplier) {
    // Python clamps the mix before scaling. PROS accepts +/-12000 mV per motor.
    const double volts = std::clamp(mixed, -100.0, 100.0) * motor_scale * multiplier;
    return static_cast<int>(std::lround(std::clamp(volts, -12.0, 12.0) * 1000.0));
}
}  // namespace caden
