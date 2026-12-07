# FLM-V2-PROS-EZ-002: EZ as-is candidate

EZ-Template 4.0.0-beta.6 / PROS kernel 4.2.3 / liblvgl 9.2.0.
Migrated from the full EZ-001 handback; library files are official and unchanged.
This candidate has compiled locally. Nothing here has been validated on a robot.

Stock EZ split arcade owns normal driving (left Y forward, right X turn).
The team shell polls buttons and yields the chassis to EZ turn PID or the
single raw continuous-defense-spin exception. There is no team stick profile,
per-side factor, or driver slew. Drive current stays at the full setting.

| Control | Behavior |
|---|---|
| Up / Down | Master speed, 10..100%, step 10; starts 100 |
| R2 (Fn) + Up / Down | Reserved; no action |
| R2 + Left / Right | EZ PID turn -90 / +90 degrees, 60% |
| Y | Defense toggle: capture heading/spin 90%, then EZ return at 40% |
| B | Toggle claw; initialize closes it first |
| L1 / L2 | Lift up/down, maximum 50%, EZ acceleration slew; HOLD on release |
| R1 held | Spinner reverse 100% |
| X / A | Decrease/increase both EZ curves live |

Master speed uses EZ's native opcontrol maximum, persists across competition
mode transitions, and resets only on program restart. It scales stock driving;
snap and defense keep their independently specified speeds. The shell uses the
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

All robot tunes and ports are in include/config.hpp. Every tune is UNTESTED.
450 wheel RPM and placeholder 11.5-inch track width are carried unchanged.
The old constructor already passed 450 with no ratio argument, so the migration
keeps the same five arguments. Do not fold the 0.75 ratio in a second time.

Build with the standard Windows PROS CLI plus ARM toolchain: run pros make from
this project. The packet's PC installation is in its run directory tools/;
tools/activate.ps1 there activates PROS in an existing PowerShell. New terminals
also receive the registered user PATH and PROS_TOOLCHAIN. Build products are
under bin/ and are ignored by Git.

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
