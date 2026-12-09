# FLM-V2-PROS-EZ-002 - run 3 validation

**Implementation and local real-kernel build: PASS. Hardware: NOT TESTED.**

Resumed run 2 in the same Codex / GPT-6.1 Sol / High session under the revised
packet. Installed the official Windows PROS toolchain first, migrated the
verified EZ-001 project to EZ-Template 4.0.0-beta.6, and completed the authorized
team-layer rework. No model switch, delegation, CLI dispatch, or robot operation.
Account usage percentage is not exposed by this runtime; no usage verification
is claimed. Previous run evidence and logs remain in report/run-1 and run-2.

## Toolchain and migration

The standard official portable Windows ZIP installation is inside this run's
tools directory. PROS CLI 3.5.6, ARM GNU GCC 14.3.1 and GNU Make 4.4.1 run locally.
User PATH and PROS_TOOLCHAIN are registered, and tools/activate.ps1 activates an
existing shell. No system folder or unrelated installation was removed.
[Official Windows installation](https://pros.cs.purdue.edu/v5/getting-started/windows.html).

Migration followed the official sequence, pinned to the packet's beta.6 rather
than the older beta number displayed by the guide:

| Step | Actual result |
|---|---|
| Apply kernel@latest | 4.2.3; declined replacement of main.cpp/main.h |
| Apply liblvgl@latest | 9.2.0 |
| Uninstall okapilib | 5.0.0 removed, headers and library absent |
| Remove Okapi literal import | Not present in the staged main.h |
| Delete old EZ directories | Removed work/include/EZ-Template; no old src/EZ-Template existed |
| Fetch/apply exact EZ release | Official EZ-Template@4.0.0-beta.6.zip, force-apply |
| Namespace/units | Explicit using namespace ez; EZ-Units replaces OkapiLib |
| Other breaking calls | No old IMU-scaler or auton-mirroring calls in team code |

The changed big-exit and velocity-exit semantics require robot retuning; no old
behavior is promised. Makefile and project.pros record beta.6.
[Official migration guide](https://ez-robotics.github.io/EZ-Template/next/migration/3.2-4.0).

The before and after constructor are deliberately the same five-argument call:

```cpp
// BEFORE: original EZ-001, with EZ 3.2.2
ez::Drive chassis({cfg::DRIVE_L1_PORT, cfg::DRIVE_L2_PORT},
                  {-cfg::DRIVE_R1_PORT, -cfg::DRIVE_R2_PORT},
                  cfg::IMU_PORT, cfg::WHEEL_DIAMETER_IN, cfg::DRIVE_WHEEL_RPM);
// AFTER: EZ 4.0.0-beta.6
ez::Drive chassis({cfg::DRIVE_L1_PORT, cfg::DRIVE_L2_PORT},
                  {-cfg::DRIVE_R1_PORT, -cfg::DRIVE_R2_PORT},
                  cfg::IMU_PORT, cfg::WHEEL_DIAMETER_IN, cfg::DRIVE_WHEEL_RPM);
```

The staged call already passed ground wheel RPM 450, with no sixth ratio.
600 x 0.75 = 450 is conditional arithmetic; geometry remains UNTESTED.
The unused ratio record stays 0.75; folding it in again would count it twice.
Wheel diameter 3.25 and placeholder track width 11.5 remain unchanged.

All 16 installed EZ/EZ-Units headers/library files exactly match the official
beta.6 release bytes. No vendor edit was made. Matching tagged implementation
files were downloaded unchanged into tools/ez-source for inspection, outside the
robot build. The release itself contains headers and a compiled library, not
implementation .cpp. Vendor-manifest.json records each comparison.

## Driver and feature proof

Normal-driving cycles call chassis.opcontrol_arcade_standard(ez::SPLIT) directly
from opcontrol. The single-cycle shell polls buttons and mechanisms, then yields
chassis ownership during an EZ PID turn or defense spin. Calling stock opcontrol
during a PID turn would disable the PID, so those cycles intentionally yield.
There is no parallel team driver loop, stick mixer, deadband, cap, smoothing,
heading correction or per-side scale. Raw removal grep is included below.

Effective startup settings are **curve 2.1 on both axes, active-brake kP 2.0,
EZ joystick threshold 5, curve buttons enabled**. Curves are applied after
chassis.initialize loads SD settings, establishing the specified start value.
X decreases and A increases both curves using EZ's own button implementation;
these free buttons avoid defense Y and snap/slider arrow conflicts. Curve tuning
is live in normal stock opcontrol. These values are all UNTESTED.

Driver slew is dropped as Thunder directed: stock EZ opcontrol has no such
feature in the versions investigated (3.2.2 and beta.6); the packet explicitly
corrects its earlier assumption that any EZ version supplied driver-input slew.
No team driver slew was added.

One file-scope master_speed_pct starts at 100 and is never reset on mode entry,
disable, or feature reset. Plain Up/Down step by 10 and clamp 10..100; Fn+Up/Down
edges are consumed with no action. Restart initializes it again. The sole driver
scale is native opcontrol_speed_max_set, using round(percent x 127 / 100).
Native integer quantization applies. Snap/defense retain their separately ordered
speeds. This persistence and control proof is code inspection, not a robot test.

Fn+Left/Right request current IMU heading -/+90 through pid_turn_set at 60%.
Turn completion invokes EZ turnPID.exit_condition with the same acceleration
sensor and motor pair as the library's pid_wait TURN branch, at EZ's 10 ms cadence.
There is no team angle-tolerance completion test. Normal completion uses EZ's
settle/current/velocity exits; elapsed >=1000 ms is a separate safety guard.
The shared guard also remains on defense return as in EZ-001. After completion,
EZ mode is disabled and normal opcontrol can resume. Rounded native speed is 76
for 60% and 51 for 40%; this is API conversion, not a new tune.

Y enables defense, captures chassis IMU heading, and drives equal opposite side
velocities at 90%. Toggling off uses EZ turn PID at 40% to return. Continuous spin
is the **single named motion exception** because EZ has no continuous-spin call.
Only that function writes drive motor velocity directly. Its carried DRIVE_SIGN
and DEFENSE_SPIN_DIR remain UNTESTED. Lift, spinner and claw polling run before
both defense and turn branches, so they remain serviced during these features.

Heading latch state/code remains in driver_features.cpp with
HEADING_HOLD_ENABLED=false. The original P correction was removed. A static_assert
prevents treating a true flag as a working hold; a later EZ implementation is
required before enabling. No hold or IMU reliability claim is made.

Claw startup closes first; B calls the one claw_toggle function. Lift remains
L1/L2 at maximum 50%, with HOLD on release. Spinner remains R1 held, reverse 100%.
Drive and mechanism current settings are full 2500 mA and never lowered to limit
speed. Drive cartridges are explicitly blue; mechanism cartridges remain green.

## Lift slew and auton

Exactly one ez::slew lift_slew is instantiated. constants_set uses distance 64.0
motor degrees and minimum 25, both UNTESTED. Degree encoder units are explicitly
set for all lift motors. Driver lift initializes on press or direction change
from its current position and calls iterate(current) each cycle; release brakes
in HOLD. There is no invented ramp or slow zone.

lift_inches initializes that same class for the move target. It issues one
move_relative with initial slew speed, then updates the motors' native profiled
velocity ceiling with modify_profiled_velocity(iterate(position)). All four
motors must reach their own target within the carried one-degree tolerance.
Internal motor positioning is retained; this is not a team PID. Invalid sensor
readings stop/hold rather than continuing an unobservable move. No new timeout
was invented for the inherited position wait.

The old input/base slew.hpp describes ramp-up only. The new work header and
matching beta.6 slew.cpp confirm that target supplies direction, traveled
distance sets the ramp, and maximum speed caps output. There is **no ramp-down
near target or on release**, accepted by the updated packet. The scalar class
does no drive-only unit conversion, so consistent motor-degree inputs apply.
[Official beta.6 slew implementation](https://github.com/EZ-Robotics/EZ-Template/blob/v4.0.0-beta.6/src/EZ-Template/slew.cpp).

EZ 4's distance is from minimum output toward full 127, not toward this move's
maximum. Here the API receives numeric minimum 25 and maximum 50 (percent-domain
commands, as ordered), not values converted to the drive's 0..127 speed API.
It caps at 50 after 64 x (50-25)/(127-25) = **15.6863 motor degrees**, about
0.2451 inch conditional on 64 deg/in. This is MATH-VERIFIED arithmetic given the
library formula and geometry, not tested motion or a recommendation. Neither
distance nor minimum was silently changed to reproduce 3.2 behavior.

The sole selector routine is parity auton: close claw, wait 500 ms, lift one
inch using slew, stop. No extended drive/turn legs were added.

## Tune labels and dependencies

All robot values below are **UNTESTED**. Carried PID values were moved from
autons.cpp into config.hpp without retuning. Every new/changed robot tune is
labeled there as well as here. Button assignments are control wiring, not tune
values; ports, cartridge ceilings, device count and full current are carried
hardware declarations.

| Config values | Values | Dependencies |
|---|---|---|
| DRIVER_CURVE | 2.1 both axes | EZ curve, driver, drivetrain |
| DRIVER_ACTIVE_BRAKE_KP | 2.0 | EZ brake PID, encoders, load |
| DRIVER_JOYSTICK_THRESHOLD | 5 | Controller noise, stock EZ threshold |
| MASTER_SPEED_START_PCT; SPEED_ADJ_STEP/MIN/MAX | 100; 10/10/100 | Native EZ max, driver feel |
| HEADING_HOLD_ENABLED | false | Later EZ hold implementation, CX-08/CX-09 |
| SNAP_TURN_DEG; TURN_MAX_PCT; TURN_TIMEOUT_MS | 90; 60; 1000 | IMU, EZ PID/exits, CX-08/CX-09 |
| DEFENSE_SPIN_VEL_PCT/DIR; DRIVE_SIGN; DEFENSE_RETURN_VEL_PCT | 90/1; -1; 40 | Wiring, captured IMU, load, EZ return PID, CX-08/CX-09 |
| LIFT_VEL_PCT; SPINNER_VEL_PCT | 50; -100 | Green cartridges, mechanism load |
| LIFT_DEG_PER_INCH; LIFT_POSITION_TOLERANCE_DEG | 64; 1 | Lift geometry, degree encoders, internal positioning |
| LIFT_SLEW_DISTANCE_DEG; LIFT_SLEW_MIN_PCT | 64; 25 | EZ 4 formula, lift friction/load, encoders |
| WHEEL_DIAMETER_IN; DRIVE_GEAR_RATIO; DRIVE_WHEEL_RPM | 3.25; 0.75; 450 | Mechanical geometry; 600 x .75 arithmetic is MATH-VERIFIED only |
| TRACK_WIDTH_IN | 11.5 placeholder | Must measure; not used by this Drive constructor |
| HEADING_PID | 7/0/45/0 | Chassis/IMU, EZ PID |
| DRIVE_PID | 20/0/100/0 | Chassis/encoders, EZ PID |
| TURN_PID | 3/.05/20/15 | Chassis/IMU, EZ PID |
| SWING_PID | 6/0/65/0 | Chassis/sensors, EZ PID |
| TURN_EXIT | 80ms/3deg; 250ms/7deg; velocity/current 500/500ms | EZ 4 exits, turn tuning, IMU/motors |
| DRIVE_EXIT | 80ms/1in; 250ms/3in; velocity/current 500/500ms | EZ 4 exits, drive tuning, encoders/motors |
| TURN_CHAIN_DEG; SWING_CHAIN_DEG; DRIVE_CHAIN_IN | 3; 5; 3 | EZ motion chaining, sensor tuning |
| AUTON_LIFT_INCHES; AUTON_CLAW_SETTLE_MS; EZ_STARTUP_DELAY_MS | 1; 500; 500 | Mechanisms, geometry and initialization |

MATH-VERIFIED derivations are conditional: 600 x .75 = 450 RPM;
1 inch x 64 deg/in = 64 degrees; and the 15.6863-degree slew cap distance above.
The packet's 25 minimum is a supplied starting value, not an exact ratio-derived
recommendation. EZ's own 10 ms service cadence is used directly, not a team tune.

## Acceptance and hardware work owed

All code/build requirements have PASS evidence below. The staged harness v17 map
and original EZ-001 construction are the device references: the original Python
v17 source is not staged and was not touched. No hardware-validation proof exists.

Thunder owes CX-08 (rotate by hand and observe changing IMU values) and CX-09
(wheels-up forward test), then controlled snap, defense/return, mechanism, and
parity-auton tests. No drive direction, snap, heading or defense-return claim
stands until those gates pass. Lift pin retention and smoothness remain unproven.

**These starting values will not be correct the first time and require tuning
on the robot.** The owed tuning directions are:

| Tune | Increase | Decrease / symptom guidance |
|---|---|---|
| Master slider | Faster overall stock drive | Slower; reduce if twitchy/too fast, increase if sluggish |
| Joystick curve | Gentler near center | More direct; tune live with X/A using EZ |
| Active brake | Holds harder | Holds less; zero disables |
| Lift slew distance | Gentler start, slower to reach speed | Harsher/faster; increase for jerk/pin shift, decrease for sluggish starts |
| Lift minimum speed | Starts sooner/harder, more initial jerk | Gentler; if first press does not move, raise slightly |

Check lift press, release/HOLD, reversal and one-inch auton under controlled load.
Acceleration-only slew does not promise a softened stop. Build success is not
robot validation, and merge remains Thunder's gate.

## Open questions and handback

No unresolved implementation question from the four-question stop remains.
Physical sensor checks, placeholder measurement and final tuning remain owed.
The real build generated bin/cold.package.bin and bin/hot.package.bin. Output
retains the built project and artifacts; only temporary .d cache is excluded.
Generated bin files are ignored by Git; project source and required official
firmware libraries are included in the repository handback.

The named repository had pre-existing Python-series deletions and untracked
codex/claw moves. The handback uses a separate Git index and a new versioned
codex/runs/FLM-V2-PROS-EZ-002 envelope, based on origin/main, preserving the active
branch/index and all unrelated work. No docs, Python claw series, Drive or LemLib
track was edited. No person was contacted. Branch/PR outcome is recorded in
delivery.md after publication. No merge is authorized or attempted.

## Raw proof

### Installed tool versions

```text
pros, version 3.5.6
arm-none-eabi-g++.exe (Arm GNU Toolchain 14.3.Rel1 (Build arm-14.174)) 14.3.1 20250623
Copyright (C) 2024 Free Software Foundation, Inc.
This is free software; see the source for copying conditions.  There is NO
warranty; not even for MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

GNU Make 4.4.1
Built for x86_64-pc-msys
Copyright (C) 1988-2023 Free Software Foundation, Inc.
License GPLv3+: GNU GPL version 3 or later <https://gnu.org/licenses/gpl.html>
This is free software: you are free to change and redistribute it.
There is NO WARRANTY, to the extent permitted by law.
```

### Resumed base verification

```text
PASS: input/base and work each match all 358 archive project files except the authorized defense return line. No restaging needed; resume verified.
```

### Kernel application

```text
Command: C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\tools\cli\pros.exe c apply kernel@latest
Working directory: C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work
Updating pros-mainline... Done
Downloading kernel@4.2.3
Extracting kernel@4.2.3
Fetched kernel@4.2.3 from pros-mainline depot
Adding kernel@4.2.3 to registry...Done
The following user files have been deprecated: {'src\\main.cpp', 'include\\main.h'}. Do you want to update them? [y/N]: WARNING - pros.conductor.project:apply_template - Deprecated user files may cause weird quirks. See migration guidelines from kernel@4.2.3's release notes. - pros-cli version:3.5.6
Applying kernel@4.2.3
Finished applying kernel@4.2.3 to C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work

Exit code: 0
```

### liblvgl application

```text
Command: C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\tools\cli\pros.exe c apply liblvgl@latest
Working directory: C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work
Downloading liblvgl@9.2.0
Extracting liblvgl@9.2.0
Fetched liblvgl@9.2.0 from pros-mainline depot
Adding liblvgl@9.2.0 to registry...Done
Applying liblvgl@9.2.0
Finished applying liblvgl@9.2.0 to C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work

Exit code: 0
```

### Okapi uninstall

```text
Command: C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\tools\cli\pros.exe c uninstall okapilib --no-make-clean
Working directory: C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work
Uninstalling okapilib@5.0.0
Removing okapilib@5.0.0...

Exit code: 0
```

### Exact EZ fetch

```text
Command: C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\tools\cli\pros.exe c fetch ../tools/EZ-Template@4.0.0-beta.6.zip
Working directory: C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work
Extracting ../tools/EZ-Template@4.0.0-beta.6.zip
Fetched EZ-Template@4.0.0-beta.6 from local depot
Adding EZ-Template@4.0.0-beta.6 to registry...Done

Exit code: 0
```

### Exact EZ application

```text
Command: C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\tools\cli\pros.exe c apply EZ-Template@4.0.0-beta.6 --force-apply
Working directory: C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work
Applying EZ-Template@4.0.0-beta.6
Finished applying EZ-Template@4.0.0-beta.6 to C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work

Exit code: 0
```

### Real local build log

```text
Command: C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\tools\cli\pros.exe make
Working directory: C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work
Creating cold package with EZ-Template,libc,liblvgl,libm,libpros [OK]
Stripping cold package  [DONE]
Section sizes:
   text	   data	    bss	  total	    hex	filename
2.25MB  4.84KB  57.25MB  59.50MB 3b7dda8 bin/cold.package.elf
Compiled src/autons.cpp [OK]
Compiled src/driver_features.cpp [OK]
Compiled src/main.cpp [OK]
Compiled src/mechanisms.cpp [OK]
Adding timestamp [OK]
Linking hot project with ./bin/cold.package.elf and EZ-Template,libc,liblvgl,libm,libpros [OK]
Section sizes:
   text	   data	    bss	  total	    hex	filename
 4.53KB  20.00B  46.02MB  46.02MB 2e04f2d bin/hot.package.elf
Creating cold package binary for VEX EDR V5 [DONE]
Creating bin/hot.package.bin for VEX EDR V5 [DONE]

Exit code: 0
```

### Code and artifact acceptance

```text
PASS: input/base still matches all 358 archive project files except defense return 40.0.
PASS: All 16 EZ/EZ-Units release files are byte-identical; no stale EZ headers or OkapiLib.
PASS: project.pros records exact EZ beta.6, kernel 4.2.3 and liblvgl 9.2.0; Makefile records EZ version.
PASS: All 11 devices match the staged v17 map and EZ-001 port/reversal definitions.
PASS: Normal opcontrol calls stock split arcade; no parallel driver loop or retired filter/scale symbols.
PASS: Heading latch retained and gated false; enabling requires later implementation, no P correction.
PASS: One persistent master percentage starts 100, clamps 10..100, steps 10, plain arrows only; native speed max.
PASS: Startup applies curves 2.1/2.1 after SD, active brake 2.0, EZ threshold 5, X/A live curve buttons enabled.
PASS: Snap/return use EZ PID and EZ exits; timeout is a separate guard; mechanisms poll before motion branches.
PASS: One EZ slew instance, constants once, initialization in driver and autonomous, all-four-motor position wait retained.
PASS: Auton is close, wait 500 ms, lift one inch and stop; selector registration retained, no extended legs.
PASS: Team code configures/calls EZ PID; no team PID compute, integral, derivative or P heading correction.
PASS: Real local build compiled all four team files and linked/generated nonempty cold and hot binaries.
HARDWARE: NOT TESTED; CX-08/CX-09 and tuning remain owed.
```

### All 11 devices

```text
Reference: input/harness/CONTEXT.md v17 map; original Python source is not staged.
| Device | v17 port | Candidate port | v17 reversed | Candidate reversed | Result |
|---|---:|---:|---|---|---|
| Drive L1 | 10 | 10 | False | False | PASS |
| Drive L2 | 9 | 9 | False | False | PASS |
| Drive R1 | 1 | 1 | True | True | PASS |
| Drive R2 | 2 | 2 | True | True | PASS |
| Lift L1 | 7 | 7 | False | False | PASS |
| Lift L2 | 6 | 6 | False | False | PASS |
| Lift R1 | 4 | 4 | True | True | PASS |
| Lift R2 | 5 | 5 | True | True | PASS |
| RearSpinner | 21 | 21 | False | False | PASS |
| IMU | 15 | 15 | n/a | n/a | PASS |
| Claw | A | A | n/a | n/a | PASS |
```

### Team-loop removal grep

```text
Command: rg -n \b(team_opcontrol_loop|smooth_step|DEADBAND|TURN_RATIO|DRIVE_SCALE_\w*|SMOOTH_TAU_S|HEADING_KP|reg_adj_pct|fn_adj_pct)\b C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\autons.cpp C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\driver_features.cpp C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\main.cpp C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\mechanisms.cpp C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\include\config.hpp C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\include\robot.hpp C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\include\main.h C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\include\autons.hpp
Exit code: 1 (no legacy team-loop/filter/scale/correction symbols)
```

### EZ PID grep

```text
Search: pid_(turn|drive|swing)_set|exit_condition\(|\.compute\(|HEADING_KP|err \*
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\driver_features.cpp:53:    chassis.pid_turn_set(target, ez_speed_from_pct(speed_pct));
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\driver_features.cpp:65:    const auto exit = chassis.turnPID.exit_condition({chassis.left_motors[0], chassis.right_motors[0]});
```

### Output equality

```text
PASS: output contains 581 files identical to built work tree (only temporary .d dependency cache excluded). All source/headers/firmware and bin build artifacts retained.
```

### Actual opcontrol and lift/speed call sites

```cpp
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

```

```text
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\include\config.hpp:41:constexpr bool HEADING_HOLD_ENABLED = false;
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\mechanisms.cpp:7:static ez::slew lift_slew;  // ONE shared class instance, driver and autonomous
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\mechanisms.cpp:15:    lift_slew.constants_set(cfg::LIFT_SLEW_DISTANCE_DEG, cfg::LIFT_SLEW_MIN_PCT);
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\mechanisms.cpp:44:        lift_slew.initialize(true, std::fabs(pct),
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\mechanisms.cpp:48:    const double speed = lift_slew.iterate(current);
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\mechanisms.cpp:60:    lift_slew.initialize(true, cfg::LIFT_VEL_PCT, start[0] + degrees, start[0]);
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\mechanisms.cpp:63:    liftMotors.move_relative(degrees, lift_rpm(lift_slew.iterate(start[0])));
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\mechanisms.cpp:80:        liftMotors.modify_profiled_velocity(lift_rpm(lift_slew.iterate(position[0])));
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\driver_features.cpp:9:static int master_speed_pct = cfg::MASTER_SPEED_START_PCT;
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\driver_features.cpp:19:static_assert(!cfg::HEADING_HOLD_ENABLED, "Heading hold requires the later EZ implementation and CX-08/CX-09.");
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\driver_features.cpp:22:    if (!cfg::HEADING_HOLD_ENABLED) {
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\driver_features.cpp:96:    // master_speed_pct is deliberately untouched: persists through the match.
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\driver_features.cpp:107:        if (up) master_speed_pct = std::min(master_speed_pct + cfg::SPEED_ADJ_STEP, cfg::SPEED_ADJ_MAX);
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\driver_features.cpp:108:        if (down) master_speed_pct = std::max(master_speed_pct - cfg::SPEED_ADJ_STEP, cfg::SPEED_ADJ_MIN);
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work\src\driver_features.cpp:111:    chassis.opcontrol_speed_max_set(ez_speed_from_pct(master_speed_pct));
```

Exact team unified diff: report/team.diff. Per-file official vendor comparisons: report/vendor-manifest.json.
