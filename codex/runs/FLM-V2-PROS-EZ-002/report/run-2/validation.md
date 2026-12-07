# FLM-V2-PROS-EZ-002 — run 2 validation

**Result: BLOCKED at the packet's compatibility/unspecified-value stop condition. No rework was implemented, no build completed, and no hardware was tested.** Runtime: Codex engine, GPT-6.1 Sol, High, on Thunder's PC, December 7, 2026. No delegation or model switch. Account usage percentage is not exposed by the runtime; it was not independently checked.

`output/` contains the **verified, unbuilt starting project**, with only the packet-authorized defense-return change to 40.0. It is not an EZ-002 candidate ready for a robot. Inherited comments claiming an earlier compile refer to EZ-001; they are not this run's proof.

## Why execution stopped

Section 1 requests shipped EZ settings, a non-linear default curve, active brake on, and driver-input slew on. The staged dependency is EZ-Template 3.2.2 with PROS 4.1.1. Its headers and compiled library expose no driver-input slew API. The corresponding stock implementation has no slew in its driver path, and its example explicitly sets curves to 0,0 and active-brake kP to 0. Choosing a different curve or brake gain requires values the packet does not supply. Enabling autonomous drive slew does not add slew to stock opcontrol. The named continuous-defense-spin exception cannot authorize another team drive profile.

The packet says to stop if the specification is ambiguous, an unspecified value is needed, or EZ itself would need editing. That stop applies before changing team code. No EZ source or library was edited, upgraded, or replaced.

The exact staged `slew.hpp` and `drive/drive.hpp` byte-match the official v3.2.2 tag. The archive ships these headers and `firmware/EZ-Template.a`, but **no library implementation .cpp**. Thus implementation findings below use supplementary official tagged source; they are not falsely attributed to a staged .cpp or to a runtime test of the binary.

Evidence: [version-specific excerpts and comparison results](C:/Users/viraa/Viraaj/Projects/FLM-V2-PROS-EZ-002/report/ez-compatibility.txt), [actual shipped library symbols](C:/Users/viraa/Viraaj/Projects/FLM-V2-PROS-EZ-002/report/ez-shipped-symbols.txt), [inspection script](C:/Users/viraa/Viraaj/Projects/FLM-V2-PROS-EZ-002/report/inspect_compatibility.py).

## Questions needed for a corrected packet

1. EZ 3.2.2 stock opcontrol has no driver slew. Should that requirement be removed for this version, or should a specific dependency/version and its supported driver-slew interface be authorized? No replacement or library edit was chosen.
2. Which nonzero curve defaults and active-brake gain are authorized? The shipped example uses 0,0 and 0 respectively, conflicting with the requested behavior. No values were guessed.
3. Does acceleration-only lift slew satisfy the intended lift change? `iterate` does not ramp down at release or near the target. If softened stops are mandatory, the packet needs a supported approach within its no-team-ramp boundary. Minimum speed 0 also produces zero starting output at an unchanged position, so movement is not assured. The requested 0 was not silently increased.
4. Where is the local PROS toolchain, or should installation be authorized? No accessible installation was found in the required locations. WindowsApps could not be enumerated. No toolchain was installed as part of this stopped run.

## Startup and base confirmation

Read AGENTS, CONTEXT, HARNESS, PROCEDURE and OPEN_LOOPS in order, then the packet in full before filesystem mutations. The initial packet discovery preceded that ordered read; it was reread after the ritual. The packet supersedes older harness cloud-route, push, per-side-scaling and joystick rules for this task. Physical-test claim gates remain intact. Referenced harness README and movement-research files were not staged; no outside team reference was substituted.

Preserved run 1 under `report/run-1/`. Removed the old `input/base/` contents after verifying its resolved absolute path; extracted only the archive's `ez-template/` project tree, excluding the separate archive `evidence/` directory. Restored and verified the exact authorized config line after correcting a staging replacement error. No team rework began before the corrected confirmation.

All **358 project files** in `input/base/`, `work/` and `output/` were compared against the archive. The sole difference is:

```diff
-constexpr double DEFENSE_RETURN_VEL_PCT = 60.0;  // v17 value; see flag
+constexpr double DEFENSE_RETURN_VEL_PCT = 40.0;  // v17 value; see flag
```

No STAGED-NOTE remains. [Exact unified diff](C:/Users/viraa/Viraaj/Projects/FLM-V2-PROS-EZ-002/report/archive-to-base.diff), [base verification](C:/Users/viraa/Viraaj/Projects/FLM-V2-PROS-EZ-002/report/base-verification.txt), [final tree checks](C:/Users/viraa/Viraaj/Projects/FLM-V2-PROS-EZ-002/report/handback-check.txt). The `base-to-work.diff` is empty; EZ-002 edits were stopped.

## Acceptance results

| Acceptance proof | Result in this stopped run |
|---|---|
| Correct archive base, authorized defense return 40 | PASS, all 358 project files compared |
| Real PROS kernel build on this PC | BLOCKED: make/PROS/ARM compiler not found; no compile occurred |
| All 11 device ports/reversals | PASS against the staged harness v17 map; Python v17 source was not staged |
| Team driver loop removed; EZ opcontrol call | NOT IMPLEMENTED; inherited team loop remains |
| No team deadband, cap, scales, smoothing | FAIL in the unchanged base; raw grep below |
| EZ PID only; no team P correction | FAIL in the unchanged base; inherited heading correction remains |
| Shipped curve, active brake, driver slew as requested | BLOCKED: shipped example/default assumptions conflict with request |
| Master slider 10..100, step 10, start 100, match persistence | NOT IMPLEMENTED; native maximum-speed API identified |
| One ez::slew for driver lift and lift_inches | NOT IMPLEMENTED; compatibility findings below |
| Heading hold retained with HEADING_HOLD_ENABLED=false | NOT IMPLEMENTED; no partial feature claim |
| New/changed tune values labeled with dependencies | Only staged defense return changed; label table below |
| No robot validation claims | PASS; no physical test or flash occurred |
| Tuning directions and hardware tests owed | Recorded below |
| Complete run log, frontmatter done | Log completed with status BLOCKED, not falsely marked done; packet's done acceptance unmet |
| Finished reworked output, repo copy, branch and PR | NOT COMPLETED; output is the verified starting project; no repo mutation or PR |

## EZ driver settings actually established

The unchanged base `initialize()` explicitly disables curve buttons, sets active-brake kP to 0.0 and curves to 0.0,0.0. `chassis.initialize()` can load curve files from an installed brain SD card; no brain or SD state was inspected. Its active path is `team_opcontrol_loop()`, so EZ's stock driver assists are not used. There is no claim that requested non-linear curves, braking or input slew are active.

The official tagged example also supplies curve defaults 0.0,0.0 and active-brake kP 0.0. These are example settings, not a claim of a nonzero hidden library default. [Official v3.2.2 example](https://github.com/EZ-Robotics/EZ-Template/blob/v3.2.2/src/main.cpp).

Stock opcontrol applies its curve, mixing and native speed-limit path without a slew call. A slider could use the existing `opcontrol_speed_max_set(int)` API, declared at staged `drive.hpp:3393`; its stored default is 127. Both sides use the same native maximum. No team stick scaling or replacement driving loop is needed for that slider. This interface discovery is not an implemented slider. [Official v3.2.2 driver implementation](https://github.com/EZ-Robotics/EZ-Template/blob/v3.2.2/src/EZ-Template/drive/user_input.cpp).

## Lift slew finding

The staged `include/EZ-Template/slew.hpp` documents `constants_set`, `initialize`, and `iterate` as a distance-based ramp up. It takes scalar positions, so consistently using motor degrees for distance/current/target is compatible with the interface; no drive-only unit conversion is apparent. This finding does not establish softened starts or stops on hardware.

The tagged implementation uses the target to select direction, then ramps against distance traveled from the initial position. After that distance it returns maximum speed. It has no remaining-distance ramp down. Thus **no ramp down near the target or on release is provided**. With distance 64, maximum 50, minimum 0 and a positive target, the output at the unchanged start is 0; without movement it stays 0. This is an analytic source finding, not a robot test. [Official v3.2.2 slew implementation](https://github.com/EZ-Robotics/EZ-Template/blob/v3.2.2/src/EZ-Template/slew.cpp).

No `ez::slew` instance or driver/auton call site was added because execution stopped. The existing motor-position wait remains unchanged. No team ramp, v37 slow zone, extended auton or handwritten PID was added.

## Tune labels and dependencies

| Value | Label | Dependencies / disposition |
|---|---|---|
| DEFENSE_RETURN_VEL_PCT = 40.0 | UNTESTED | Only authorized staged change; chassis IMU, EZ turn PID/exit tuning, CX-08 and CX-09; carried v18 order |
| Master slider start 100, minimum 10, maximum 100, step 10 | UNTESTED; specified, NOT IMPLEMENTED | Native EZ speed range 0..127, stock scheme and button behavior; Thunder owns tuning |
| Lift slew distance 64.0 motor degrees | UNTESTED tune; specified, NOT IMPLEMENTED | Lift encoders, geometry, load and chosen library behavior |
| One-inch distance conversion: 1 x 64 = 64 motor degrees | MATH-VERIFIED arithmetic only | Conditional on carried 64 deg/in geometry; geometry has no new hardware verification |
| Lift slew minimum speed 0 | UNTESTED; specified, NOT IMPLEMENTED | Start output, friction, load, motor controller and movement feedback; zero-start issue above |
| HEADING_HOLD_ENABLED = false | UNTESTED feature setting; NOT IMPLEMENTED | Later EZ-based hold packet, CX-08 and CX-09; no P correction authorized |
| Nonzero driver curve and active-brake settings | UNASSIGNED; no value entered | Corrected packet must supply or explicitly authorize values |

Inherited wheel RPM 450 (600 x 0.75) and placeholder track width 11.5 inches remain unchanged. Existing tunes retain the base's blanket UNTESTED status; this run validates none on hardware. No new robot tune was entered.

## Hardware work owed after a corrected implementation and build

Thunder's by-hand IMU check CX-08 and wheels-up forward test CX-09 remain owed. No drive direction, snap, heading hold or defense-return claim stands before those reports.

The requested future master-slider tuning is owed: higher is faster overall, lower slower; reduce it if the bot is twitchy or too fast, increase it if sluggish. Start 100, range 10..100 in steps of 10, plain Up/Down only, Fn+Up/Down reserved, persists through the match and resets on restart.

The requested future lift tuning is owed: longer slew distance gives a gentler, slower start; shorter gives a harsher, faster start. Increase distance if jerking or pin movement persists; decrease it if starting is sluggish. Higher minimum speed moves sooner with more initial jerk; lower starts more gently. If the lift does not move on first press, Thunder should raise minimum speed slightly. These directions do not resolve the class's lack of deceleration. Test driver L1/L2, release/hold, reversal and the parity one-inch autonomous lift once the corrected approach is built. No hardware run has occurred.

Defense continuous spin is the **single packet-authorized exception** to EZ closed-loop drive motions: opposite side velocities through chassis-owned motors, no per-side scales. Snap and defense return must use EZ turn PID and EZ exits, with the 1-second cap as a guard. Those requested changes were not implemented in this stopped run.

## Handback and boundaries

Verified unbuilt base: [output project](C:/Users/viraa/Viraaj/Projects/FLM-V2-PROS-EZ-002/output/). [Run log](C:/Users/viraa/Viraaj/Projects/FLM-V2-PROS-EZ-002/LOG.md). The robot repository checkout, docs, Python series, Drive and LemLib track were untouched. No external person was contacted. No repo copy, branch, push or PR was attempted because the packet's explicit stop occurred before a reworked deliverable existed. This is not a silent branch/push failure or a completed handback.

## Raw evidence

The following sections embed the local command outputs. Standalone files in this report directory preserve the same evidence and the verification scripts.

### Base verification

```text
PASS: 358 project files checked; no extras. Sole archive-to-base difference:
- constexpr double DEFENSE_RETURN_VEL_PCT = 60.0;  // v17 value; see flag
+ constexpr double DEFENSE_RETURN_VEL_PCT = 40.0;  // v17 value; see flag
Archive evidence/ is outside the ez-template/ project tree.
```

### Archive-to-base unified diff

```text
--- archive/include/config.hpp
+++ input/base/include/config.hpp
@@ -123,7 +123,7 @@
 // ------------------------------------------------------------------
 constexpr double DEFENSE_SPIN_VEL_PCT = 90.0;
 constexpr double DEFENSE_SPIN_DIR = 1.0;
-constexpr double DEFENSE_RETURN_VEL_PCT = 60.0;  // v17 value; see flag
+constexpr double DEFENSE_RETURN_VEL_PCT = 40.0;  // v17 value; see flag
 
 // ------------------------------------------------------------------
 // Lift and geometry: claw_v17.py lines 44-51. UNTESTED.
```

### Final tree verification

```text
PASS: input/base: all 358 files equal original archive project, except only DEFENSE_RETURN_VEL_PCT 60.0 -> 40.0.
PASS: work: all 358 files equal original archive project, except only DEFENSE_RETURN_VEL_PCT 60.0 -> 40.0.
PASS: output: all 358 files equal original archive project, except only DEFENSE_RETURN_VEL_PCT 60.0 -> 40.0.
PASS: no EZ header/library differences; no rework changes; base-to-work diff is empty.
BLOCKED: output is the verified, unbuilt BASE, not a completed EZ-002 implementation.
```

### Device map compared port by port

```text
Reference: input/harness/CONTEXT.md v17 device map; Python v17 source is not staged.
All 11 configured devices checked. Reversals checked in src/main.cpp construction.
| Device | v17 reference port | Base/work/output port | Reversed | Type | Result |
|---|---:|---:|---|---|---|
| Drive L1 | 10 | 10 | False | blue 6:1 | PASS |
| Drive L2 | 9 | 9 | False | blue 6:1 | PASS |
| Drive R1 | 1 | 1 | True | blue 6:1 | PASS |
| Drive R2 | 2 | 2 | True | blue 6:1 | PASS |
| Lift L1 | 7 | 7 | False | green 18:1 | PASS |
| Lift L2 | 6 | 6 | False | green 18:1 | PASS |
| Lift R1 | 4 | 4 | True | green 18:1 | PASS |
| Lift R2 | 5 | 5 | True | green 18:1 | PASS |
| RearSpinner | 21 | 21 | False | green 18:1 | PASS |
| IMU | 15 | 15 | n/a | sensor | PASS |
| Claw | A | A | n/a | pneumatic | PASS |
```

### Toolchain discovery

```text
PROS toolchain discovery, local PC, 2026-12-07T14:30:57.4524009-06:00
pros = NOT ON PATH
arm-none-eabi-g++ = NOT ON PATH
make = NOT ON PATH
VS Code extension directories:
.0dea524a-1032-4c3c-9a35-220614624909
.1701f7f5-c7f4-41ff-b428-4bd6010815bc
.1f1dbc77-4fe2-480d-9389-18fd68c180fa
.38aaf65d-6546-48a5-b6a5-b67aa24a54c7
.72b75ea8-8aca-43b8-8116-0e06aeb6be41
.d82fbb87-22e5-42c9-9938-7f17d444c1c9
.d88c232b-c685-4789-a950-febd33569ec1
.dab19885-b28a-458f-828f-a24932077072
.f0a01ac2-09a5-4982-a187-995b64b4fab4
.f1d6bfd3-77f9-4b66-8441-87b071793964
ms-dotnettools.csdevkit-3.40.215-win32-x64
ms-dotnettools.csharp-2.160.4-win32-x64
ms-dotnettools.vscode-dotnet-runtime-3.2.0
ms-python.debugpy-2026.6.0-win32-x64
ms-python.python-2026.10.0-win32-x64
ms-python.vscode-pylance-2026.3.1
ms-python.vscode-pylance-2026.4.1
ms-python.vscode-python-envs-1.36.0-win32-x64
ms-python.vscode-python-envs-1.40.0-win32-x64
ms-python.vscode-python-envs-1.44.0-win32-x64
openai.chatgpt-26.1120.50957-win32-x64
openai.codex-audio-26.1120.50957
vexrobotics.vexcode-0.8.2026020401
vexrobotics.vexfeedback-0.2.9
Recursive exact tool filename scan: C:/Users/viraa/.vscode
rg exit code: 1
(no matching files)
Recursive exact tool filename scan: C:/Program Files
rg exit code: 2
(no matching files)
Recursive exact tool filename scan: C:/Program Files (x86)
rg exit code: 1
(no matching files)
Recursive exact tool filename scan: C:\Users\viraa\AppData\Roaming
rg exit code: 1
(no matching files)
Recursive exact tool filename scan: C:\Users\viraa\AppData\Local
rg exit code: 1
(no matching files)
```

### Program Files scan limitation

```text
Repeat Program Files scan exit: 2
rg: C:/Program Files\WindowsApps: Access is denied. (os error 5)
```

### Raw make invocation

```text
Command: make
Working directory: 
C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002\work
Result: no make executable; no compilation occurred.
& : The term 'make' is not recognized as the name of a cmdlet, function, script file, or operable program. Check the 
spelling of the name, or if a path was included, verify that the path is correct and try again.
At line:5 char:24
+ $buildOutput = try { & make 2>&1 | Out-String } catch { $_ | Out-Stri ...
+                        ~~~~
    + CategoryInfo          : ObjectNotFound: (make:String) [], CommandNotFoundException
    + FullyQualifiedErrorId : CommandNotFoundException
```

### Inherited drive-path grep (FAIL, unchanged base)

```text
work/include/robot.hpp:34:void team_opcontrol_loop();
work/include/config.hpp:53:constexpr double TURN_RATIO = 0.6;            // turn = 60% of mode drive value
work/include/config.hpp:63:constexpr double DRIVE_SCALE_L1 = 1.00;  // UNTESTED as a scale
work/include/config.hpp:64:constexpr double DRIVE_SCALE_L2 = 1.00;  // UNTESTED as a scale
work/include/config.hpp:65:constexpr double DRIVE_SCALE_R1 = 0.80;  // UNTESTED as a scale
work/include/config.hpp:66:constexpr double DRIVE_SCALE_R2 = 0.80;  // UNTESTED as a scale
work/include/config.hpp:74:constexpr double HEADING_KP = 1.0;
work/include/config.hpp:80:// DEADBAND feeds both maps. SMOOTH_TAU is 0 in v17 (passthrough); the
work/include/config.hpp:88:constexpr double DEADBAND = 0.05;
work/src\main.cpp:93:    team_opcontrol_loop();
work/src\driver_features.cpp:39:static double smooth_step(double prev, double target, double dt_s) {
work/src\driver_features.cpp:54:    int left_rpm = static_cast<int>(left_pct / 100.0 * cfg::DRIVE_MAX_RPM * cfg::DRIVE_SCALE_L1);
work/src\driver_features.cpp:55:    int right_rpm = static_cast<int>(right_pct / 100.0 * cfg::DRIVE_MAX_RPM * cfg::DRIVE_SCALE_R1);
work/src\driver_features.cpp:98:void team_opcontrol_loop() {
work/src\driver_features.cpp:134:            smooth_throttle = smooth_step(smooth_throttle, raw_throttle, cfg::DRIVER_LOOP_MS / 1000.0);
work/src\driver_features.cpp:135:            smooth_turn = smooth_step(smooth_turn, raw_turn, cfg::DRIVER_LOOP_MS / 1000.0);
work/src\driver_features.cpp:140:            if (std::fabs(throttle) < cfg::DEADBAND) throttle = 0.0;
work/src\driver_features.cpp:141:            if (std::fabs(turn) < cfg::DEADBAND) turn = 0.0;
work/src\driver_features.cpp:143:            double turn_pct = turn * mode_pct * cfg::TURN_RATIO;
work/src\driver_features.cpp:155:                    turn_pct += clampd(err * cfg::HEADING_KP,
work/src\driver_features.cpp:164:            turn_pct = clampd(turn_pct, -mode_pct * cfg::TURN_RATIO,
work/src\driver_features.cpp:165:                             mode_pct * cfg::TURN_RATIO) * cfg::DRIVE_SIGN;
```

### Inherited PID/lift grep (FAIL, unchanged base)

```text
work/include/robot.hpp:39:void lift_set_pct(double pct);        // velocity-only, torque untouched
work/include/robot.hpp:40:void lift_inches(double inches);      // v17 lift_inches mirror
work/src\mechanisms.cpp:29:void lift_set_pct(double pct) {
work/src\mechanisms.cpp:34:void lift_inches(double inches) {
work/src\autons.cpp:40:    lift_inches(cfg::AUTON_LIFT_INCHES);     // 3. raise the lift 1 inch
work/src\driver_features.cpp:32:static double heading_target_deg = 0.0;
work/src\driver_features.cpp:62:    // a hard 1s timeout. EZ's pid_turn_set ends on exit conditions,
work/src\driver_features.cpp:66:    chassis.pid_turn_set(target, static_cast<int>(speed_pct * 127.0 / 100.0));
work/src\driver_features.cpp:125:        lift_set_pct(lift_in * cfg::LIFT_VEL_PCT);
work/src\driver_features.cpp:148:                    heading_target_deg = chassis.drive_imu_get();
work/src\driver_features.cpp:151:                double err = heading_target_deg - chassis.drive_imu_get();
work/src\driver_features.cpp:155:                    turn_pct += clampd(err * cfg::HEADING_KP,
```

### Version-specific compatibility excerpts

```text
Supplementary upstream inspection: exact v3.2.2 tag, not latest.
Local archive contains headers and EZ-Template.a, but no EZ implementation .cpp.
include/EZ-Template/slew.hpp: exact bytes equal upstream v3.2.2 = True
include/EZ-Template/drive/drive.hpp: exact bytes equal upstream v3.2.2 = True

https://raw.githubusercontent.com/EZ-Robotics/EZ-Template/v3.2.2/src/main.cpp
49:   chassis.opcontrol_drive_activebrake_set(0.0);   // Sets the active brake kP. We recommend ~2.  0 will disable.
50:   chassis.opcontrol_curve_default_set(0.0, 0.0);  // Defaults for curve. If using tank, only the first parameter is used. (Comment this line out if you have an SD card!)

https://raw.githubusercontent.com/EZ-Robotics/EZ-Template/v3.2.2/src/EZ-Template/drive/user_input.cpp
276:   l_out *= (opcontrol_speed_max / 127.0);
277:   r_out *= (opcontrol_speed_max / 127.0);
286: void Drive::opcontrol_speed_max_set(int speed) { opcontrol_speed_max = (double)speed; }
312: void Drive::opcontrol_arcade_standard(e_type stick_type) {
323:     fwd_stick = opcontrol_curve_left(clipped_joystick(master.get_analog(pros::E_CONTROLLER_ANALOG_LEFT_Y)));
324:     turn_stick = opcontrol_curve_right(clipped_joystick(master.get_analog(pros::E_CONTROLLER_ANALOG_RIGHT_X)));
327:     fwd_stick = opcontrol_curve_left(clipped_joystick(master.get_analog(pros::E_CONTROLLER_ANALOG_LEFT_Y)));
328:     turn_stick = opcontrol_curve_right(clipped_joystick(master.get_analog(pros::E_CONTROLLER_ANALOG_LEFT_X)));
332:   opcontrol_joystick_threshold_iterate(fwd_stick + turn_stick, fwd_stick - turn_stick);
356:   opcontrol_joystick_threshold_iterate(fwd_stick + turn_stick, fwd_stick - turn_stick);
Case-insensitive slew occurrences in entire user_input.cpp: 0

https://raw.githubusercontent.com/EZ-Robotics/EZ-Template/v3.2.2/src/EZ-Template/slew.cpp
35:   sign = util::sgn(target - current);
36:   x_intercept = current + ((constants.distance_to_travel * sign));
37:   y_intercept = max_speed * sign;
38:   slope = ((sign * constants.min_speed) - y_intercept) / (x_intercept - 0 - current);  // y2-y1 / x2-x1
46:     error = x_intercept - current;
49:     if (util::sgn(error) != sign)
50:       is_enabled = false;
54:       last_output = ((slope * error) + y_intercept) * sign;
57:     last_output = max_speed;

No EZ source or firmware changed. Upstream evidence supplements staged headers; it is not a disassembly or runtime verification of the shipped binary.
```

Drive grep command: rg -n "team_opcontrol_loop|smooth_step|DEADBAND|TURN_RATIO|DRIVE_SCALE|HEADING_KP|turn_pct +=" work/src work/include/config.hpp work/include/robot.hpp.

PID/lift grep searched pid_turn_set, pid_drive_set, pid_swing_set, HEADING_KP, err *, heading_target, ez::slew, lift_inches and lift_set_pct in work/src and work/include/robot.hpp. Escaped regular-expression metacharacters in PowerShell; outputs attached above.

Base/work diff command: git -c core.autocrlf=false -c core.safecrlf=false diff --no-index -- input/base work; exit 0, no output. Final verification independently compares all file bytes to the archive; no hash-only proof is substituted.

Tool discovery used Get-Command, VS Code extension listing, and recursive rg --files --hidden --no-ignore filename searches for arm-none-eabi-g++.exe, arm-none-eabi-gcc.exe, pros.exe, prosv5.exe, make.exe and gmake.exe in all required locations. WindowsApps access denial is preserved above.
