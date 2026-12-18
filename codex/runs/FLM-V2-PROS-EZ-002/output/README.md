# FLM-V2-PROS-EZ-002 drive comparison

EZ-Template 4.0.0-beta.6 / PROS kernel 4.2.3 / liblvgl 9.2.0.
Migrated from the full EZ-001 handback; library files are official and unchanged.
This candidate has compiled locally. Nothing here has been validated on a robot.

**A starts on program launch. Hold R2 and tap Up to switch A/B.** Center
the sticks for comparison and release R2 for normal speed. The controller
top line identifies the profile. Both use left Y for move and right X for turn.
A calls stock EZ split arcade. B uses Caden's cubic voltage ramps.
The selection survives competition mode transitions. Both yield to EZ turns
and defense spin. Switching during either is ignored. Drive current stays full.

| Control | Behavior |
|---|---|
| Up / Down | Master speed, 10..100%, step 10; starts 100 |
| R2 (Fn) + Up | Toggle A/B once per Up press |
| R2 held | B slow mode at 0.4 times output. R2 + Down stays reserved |
| R2 + Left / Right | EZ PID turn -90 / +90 degrees, 60% |
| Y | Defense toggle: capture heading/spin 90%, then EZ return at 40% |
| B | Toggle claw; initialize closes it first |
| L1 / L2 | Lift up/down, maximum 50%, EZ acceleration slew; HOLD on release |
| R1 held | Spinner reverse 100% |
| X / A | Decrease/increase both EZ curves live in profile A only |

Master speed uses EZ's native maximum in A and scales the mixed output in B.
It persists across competition mode transitions and resets on program restart.
Snap and defense keep their independently specified speeds. The shell uses the
same 10 ms cadence as EZ's exit timers. Lift, spinner and claw polling stay live
through defense and PID turns. PID turns end on EZ's exits; 1 second is only a
safety guard (also retained for defense return).

Starting driver tunes are curve 2.1, active-brake kP 2.0 and EZ threshold 5.
Curves are applied after SD initialization so 2.1 is established on startup;
X/A tuning then uses EZ's own curve-button implementation. Heading-latch code
is retained behind HEADING_HOLD_ENABLED=false. Setting it true intentionally
requires a later EZ-based implementation; the old P correction is gone.

One ez::slew instance serves both driver lift and lift_inches. Positions are
motor degrees. Distance is 64.0; minimum output 25%; maximum output 50%.
EZ 4 defines distance relative to full output 127, so this combination reaches
50 after about 15.69 motor degrees, before 64. This arithmetic depends on the
library semantics; the robot behavior is UNTESTED. Slew only accelerates.
Release holds immediately; no team ramp-down or staged slow zone is added.
Autonomous is only close claw, wait 500 ms, raise one inch, stop.
The motors' internal position controller and all-four-motor position wait remain.

Ports and shared tunes are in include/config.hpp. B tunes are in include/caden.hpp.
Every tune is UNTESTED. See the [tuning table and hardware checklist](../../robotics-curves/report/validation.md).
450 wheel RPM and placeholder 11.5-inch track width are carried unchanged.
The old constructor already passed 450 with no ratio argument, so the migration
keeps the same five arguments. Do not fold the 0.75 ratio in a second time.

Run `pros make all` here with the Windows PROS CLI and ARM toolchain.
The linked report includes PowerShell setup for the portable installation.
Build products are under bin/ and are ignored by Git.

Hardware work is owed to Thunder: CX-08 by-hand IMU and CX-09 wheels-up forward
checks, then controlled mechanism/turn/defense/auton tests and tuning. These
starting values will not be correct the first time and require robot tuning:

- Slider up is faster; down is slower. Reduce twitchiness with a lower value;
  raise it if overall driving feels sluggish.
- Curve up is gentler near stick center; down is more direct (EZ range 0..20).
- Active brake up holds harder; down holds less (0 disables it).
- Lift slew distance up is gentler/slower to reach speed; down is harsher/faster.
  Increase it for jerking or shifting pins; decrease it for sluggish starts.
- Lift minimum up starts sooner/harder; down is gentler. If the first press
  does not move the lift, raise it slightly.

A compile is not robot validation. No drive, snap, heading or defense-return
claim stands before the physical tests. Merge and robot operation are Thunder's gates.
