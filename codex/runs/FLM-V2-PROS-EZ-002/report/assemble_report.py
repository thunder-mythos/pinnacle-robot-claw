"""Assemble the packet handback with raw evidence, not summary-only claims."""
from pathlib import Path
from datetime import datetime
import subprocess

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / 'report'
fence = chr(96) * 3

core = '''# FLM-V2-PROS-EZ-002 - run 3 validation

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
'''

sections = [
    ('Installed tool versions', 'toolchain-versions.txt'),
    ('Resumed base verification', 'base-resume-verification.txt'),
    ('Kernel application', 'migration-01-kernel.log'),
    ('liblvgl application', 'migration-02-liblvgl.log'),
    ('Okapi uninstall', 'migration-03-uninstall-okapi.log'),
    ('Exact EZ fetch', 'migration-04-fetch-ez.log'),
    ('Exact EZ application', 'migration-05-apply-ez.log'),
    ('Real local build log', 'build-01.log'),
    ('Code and artifact acceptance', 'acceptance.txt'),
    ('All 11 devices', 'device-map.md'),
    ('Team-loop removal grep', 'loop-removal-grep.txt'),
    ('EZ PID grep', 'ez-pid-grep.txt'),
    ('Output equality', 'output-verification.txt'),
]

text = core
for heading, filename in sections:
    raw = (REPORT / filename).read_bytes()
    encoding = 'utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
    value = raw.decode(encoding, errors='replace').replace('\r\r\n', '\n').replace('\r\n', '\n')
    text += '\n### '+heading+'\n\n'+fence+'text\n'+value.strip()+'\n'+fence+'\n'

text += '\n### Actual opcontrol and lift/speed call sites\n\n'
code = (ROOT / 'work/src/main.cpp').read_text().split('void opcontrol()', 1)[1]
text += fence+'cpp\nvoid opcontrol()'+code+'\n'+fence+'\n'
proof = subprocess.run(['rg', '-n', r'ez::slew|lift_slew\.|modify_profiled_velocity|opcontrol_speed_max_set|master_speed_pct|HEADING_HOLD_ENABLED',
                        str(ROOT / 'work/src'), str(ROOT / 'work/include/config.hpp')], capture_output=True, text=True)
assert proof.returncode == 0
text += '\n'+fence+'text\n'+proof.stdout+fence+'\n'
text += '\nExact team unified diff: report/team.diff. Per-file official vendor comparisons: report/vendor-manifest.json.\n'
(REPORT / 'validation.md').write_text(text, encoding='utf-8')
print('Wrote validation.md with 13 raw output sections and source call-site evidence.')
