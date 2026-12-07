# Packet FLM-V2-PROS-EZ-002: Use EZ-Template as-is; remove the team driver loop; EZ PID only; EZ slew on the lift

- **Status:** run 1 fired Dec 7, 2026, 14:08 CST, thread mcp:d58e10bd-9349-4bf8-b2bb-84ecf92646ae completed 14:09 CST BLOCKED at base confirmation (staged base was hand-written files only, no zip, no EZ headers, no toolchain on PATH). Run 2 restage re-fire Dec 7, 2026, 14:26 CST, thread mcp:03eafff1-f91a-4770-ab03-714fda4b4c45 completed 14:35 CST BLOCKED at the packet's compatibility stop. Base verified (358 files, sole change defense return 40), device map all 11 PASS. EZ 3.2.2 ships curves 0,0 and active brake 0 with no driver-input slew, lift slew is ramp-up only, no PROS toolchain on the PC. Four questions answered by Thunder Dec 7, 2026, 15:00-15:14 CST: EZ version 4.0.0-beta.6 (see section 1), recommended values for curve/brake/lift slew, toolchain install authorized. Run 3 is a RESUME of the run 2 thread mcp:03eafff1-f91a-4770-ab03-714fda4b4c45 (same session, not a new thread), pending Thunder's PC restart finishing (PC restarting Dec 7, 2026, 15:14 CST). T3 project 4943f1c8-0728-402a-a72d-99249f4b0e19.
- **Loop:** CX-13 (EZ-Template conversion track).
- **Model and effort:** GPT-6.1 Sol, High. Never Low. The 5-hour window never goes over 90%. Per-turn model and effort switching applies: this packet runs on Sol High; a different model or effort needs a new thread, never a mid-thread switch.
- **Route:** T3 Code on Thunder's PC, Codex engine, working directory C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002. This packet is executed by Codex through T3, not through the Codex CLI and not through the cloud web-app route. The kit is staged in the working directory before the thread starts; use its files. Do not use the CLI dispatch route.

## Direction (Thunder's Dec 7 correction, read first)

The EZ-001 handback got the split wrong, and this packet corrects it. The whole reason for PROS is its movement profile: sophisticated, advanced, battle-tested, better than anything the team could code from scratch. The from-scratch curves and damping never came together; each component was its own unoptimized thing. The Python-era movement and drive rules (no curves on the joystick, and the rest) existed to protect from-scratch code and do not carry into PROS.

The rule for this packet, in Thunder's words as restated: use what EZ-Template gives and trust it, because other teams use it and it works. The pattern he wants: take the open source thing, clone it into your own build, port it to your own environment, and use that version to create a deeply opinionated version of it for your own purposes. EZ stays pristine underneath; the opinionated layer sits on top. EZ's own code is never edited without Thunder's explicit approval first.

What that means in practice: the driver drives through EZ's own opcontrol and EZ's own PID motions. There is no parallel team driver loop and no team motion profile anywhere in this port. The only team code that touches motion is the thin shell around EZ: button polling for mechanisms and features, one master speed slider, and the lift slew, which reuses EZ's own slew class.

## Objective

Rework the EZ-001 handback (the parity port of claw_v17) to the direction above and migrate it to EZ-Template 4.0.0-beta.6. Remove the team driver loop. Drive through EZ stock opcontrol. Use EZ PID for every closed-loop motion. Put EZ's own slew class on the lift so the lift is not jerky and the pins do not fall out. Keep all team features (snap turns, defense, heading hold, mechanisms) under the new shape. Base is the EZ-001 handback, not a fresh template.

## Base (confirm before touching a file)

- **Source code:** the EZ-001 handback project, provided as the original archive `FLM-V2-PROS-EZ-001-full-project.zip` in this working directory. Step 0: remove the old hand-written-only contents of `input/base/` entirely (including `STAGED-NOTE.md`), extract the archive into `input/base/`, then apply the single authorized line change in `include/config.hpp` (`DEFENSE_RETURN_VEL_PCT` 60.0 to 40.0, the v18 line). Then confirm the staged tree matches the archive's project tree except for that one line; a mismatch is a stop. Copy it into `work/` and rework there. Do not edit the `input/` copy in place.
- **Reference, not base:** `input/harness/` (AGENTS.md, CONTEXT.md, HARNESS.md, PROCEDURE.md, OPEN_LOOPS.md, FEATURE-COMPARISON.md).
- **Startup ritual:** read `input/harness/AGENTS.md`, `input/harness/CONTEXT.md`, `input/harness/HARNESS.md`, `input/harness/PROCEDURE.md`, `input/harness/OPEN_LOOPS.md` in that order, then this packet in full.

## Change spec

### 1. Driving: EZ stock opcontrol, team loop removed

`opcontrol()` calls EZ's built-in drive scheme every cycle. `team_opcontrol_loop()` and its driving role are removed from the build. The team code that remains in `opcontrol()` is a thin button-polling shell around the EZ drive call (mechanisms and features below). The shell must not re-implement driving: no team deadband, no team turn cap, no team smoothing, no team per-side scales, no team heading correction in the drive path.

EZ version: migrate the base from EZ-Template 3.2.2 to **4.0.0-beta.6** (Thunder's call, Dec 7, 2026, 15:14 CST). Follow the official 3.2 to 4.0 migration guide (ez-robotics.github.io/EZ-Template, migration/3.2-4.0) step by step: apply the latest kernel and liblvgl, uninstall okapilib, delete `using namespace okapi::literals;` from main.h, delete the old `src/EZ-Template/` and `include/EZ-Template/`, fetch and apply EZ-Template@4.0.0-beta.6. The Drive constructor changes: the ratio argument is removed and the constructor takes the wheel RPM directly. Migrate it per the guide, verifying the ratio convention from the staged main.cpp, and report the before and after constructor call in the validation report. Every other breaking change the guide lists (IMU scaler rename, `using namespace ez;` no longer applied, EZ-Units replacing OkapiLib) is applied the same way. Do not edit EZ's own code; the migration is a library swap plus the team-side call changes the guide requires.

Driver slew is DROPPED. No EZ version has driver-input slew in stock opcontrol, not 3.2.2 and not 4.0.0-beta.6. The driver path has curves, active brake, deadband, and speed max. The smooth drive comes from those, not from a driver slew that does not exist. Do not write a team driver slew.

EZ's driver settings are set to the recommended values (all UNTESTED, all tuning items for the robot test): joystick curve defaults 2.1 (EZ's docs example value; the old no-curve rule is retired by this packet, do NOT force 0,0 linear), active brake kP 2.0 (EZ recommends about 2; 0 disables), joystick threshold 5 (EZ's recommended deadband; ignore tiny stick values so the robot does not creep). Enable the curve buttons (`opcontrol_curve_buttons_toggle(true)`) so Thunder can tune the curve live on the controller; the defaults above are the starting values. Report the values in effect in the validation report.

### 2. Modes 30/70 retired; one master slider instead

The two modes and their per-mode adjustment are gone. In their place is one master slider: a single speed value that scales the whole drive up and down.

- The slider is one scalar applied to the stick values before they reach EZ's drive scheme. It is the only team scaling in the drive path. If EZ offers a native maximum-speed mechanism, use that instead and report it.
- Range 10 to 100, steps of 10, starting value 100 (what EZ would set without this code: full drive), persists through the match, resets on restart. Tuning: higher is faster overall drive, lower is slower. If the bot is too twitchy or fast to control, turn the slider down; if it feels sluggish, turn it up.
- Adjusted by plain Up and Down arrows. The Function button stays as the modifier for snap turns (Fn plus Left or Right). Fn plus Up or Down does nothing (reserved).
- The slider value is a tune variable, labeled UNTESTED. Thunder sets the final values.

### 3. Right-side 80s dropped

No per-side scales anywhere in the port. Both drive sides are equal. EZ's driving handles straight. Delete the per-side scale code with the team loop. Do not reintroduce it anywhere.

### 4. Heading hold: kept in place, disabled by a switch

The heading-hold code stays in the tree but is switched off by default through a config flag (`HEADING_HOLD_ENABLED`, default false). It is not re-implemented and not deleted. The old team P-correction goes away with the team loop; when the switch is ever turned on, the hold must be re-expressed through EZ, and that is a later packet, not this one. No heading claim until the by-hand IMU check (CX-08) and the wheels-up test (CX-09) pass.

### 5. Snap turns: keep, EZ PID

Fn plus Left or Right turns 90 degrees via `pid_turn_set` at 60 percent, as in EZ-001. The 1 second elapsed-time cap stays as a safety guard only, not as the motion's end condition; the turn ends on EZ's exit conditions. No snap claim until CX-08 and CX-09 pass.

### 6. Defense mode: keep, EZ PID for the return

Y toggles defense. Toggle on captures the heading from the chassis IMU and spins in place at 90 percent; toggle off returns to the captured heading via `pid_turn_set` at 40 (the v18 line, carried from the base). Lift and spinner stay live while it spins.

The spin itself is the single named exception to "use EZ for motion": EZ has no continuous-spin call, so the spin drives the sides opposite through the chassis motor groups at the configured spin velocity, the same as EZ-001. Flag it as the exception in the report. Do not invent any other exception.

### 7. Mechanisms: keep as team code, unchanged

Claw on B through one toggle function, startup closes it first. Lift on L1 and L2 at 50 percent velocity, holding at rest. Spinner on R1 held, reverse at 100 percent. These are mechanisms, not motion profiles. No change except the lift slew in section 8.

### 8. Lift slew: reuse EZ's own slew class

The lift must not jerk when it starts and stops, or the pins fall out. The fix is EZ's own `ez::slew` class (`EZ-Template/slew.hpp`, already included through `api.hpp`), laid on top of the lift. Do NOT write a new ramp function.

- Instantiate one `ez::slew` for the lift. Use its interface as shipped: `constants_set(distance, minimum_speed)`, `initialize(enabled, maximum_speed, target, current)`, `iterate(current)` returning the ramped speed.
- Distance is expressed in lift motor degrees. Current is the lift's current motor position. Maximum speed is the lift's commanded speed (50 percent, carried from v17).
- Applies to driver lift and to `lift_inches` (auton), both. For driver lift, initialize on button press with the current position as the start; for `lift_inches`, initialize per move with the move's target.
- Starting constants, all UNTESTED and Thunder's to set: ramp distance 64.0 motor degrees (one inch of lift travel, from the 64 deg/in geometry; the derivation is MATH-VERIFIED, the tune is UNTESTED), minimum speed 25 (percent). The old minimum speed 0 is retired: run 2 proved it gives zero output at an unchanged start, so the lift may not move on first press. 25 is derived from EZ's example slew min/max ratio (drive examples use min 70-80 against max 127), applied to the lift's 50 max; it is a starting value, not a recommended one, and it is a tuning item. Tuning: these will not be right the first time; they need tuning on the robot. Longer ramp distance is a gentler start and slower to reach full lift speed; shorter is a harsher start and reaches full speed sooner. If the lift still jerks or the pins still shift, increase the distance; if the lift feels sluggish getting going, decrease it. Higher minimum speed means the lift starts moving sooner and faster (more initial jerk); lower is a gentler start. If the lift does not move on the first press, raise the minimum speed slightly.
- 4.0.0 slew semantics: in 4.0.0, `distance` means the distance to ramp up to full speed (127), and a movement with a lower max speed stops ramping when it reaches that speed. The lift's max is 50, so it reaches 50 sooner than the 64 degree distance. Apply the 4.0.0 meaning, not the 3.2.2 meaning. Report the interpretation in the validation report.
- Run 2 confirmed `iterate` ramps up only; there is no ramp down near the target or on release. That is accepted: the lift slew is acceleration-only. Do not write a team ramp-down.
- Verify from the staged EZ library source on this PC (`input/base/include/EZ-Template/slew.hpp`, part of the extracted archive) whether `iterate` ramps down near the target as well as up, and report the finding in the validation report. If the class cannot be used for the lift as-is (wrong units, drive-only assumptions in the implementation), stop and write the question instead of writing a team ramp.
- The v37 lift staging constants (slow zone in the last 20 degrees at 25 percent) are NOT carried. Slew replaces them. Do not resurrect them.

### 9. EZ PID only

Every closed-loop motion in the port comes from EZ: `pid_drive_set`, `pid_turn_set`, `pid_swing_set` where used, and EZ's internal PID. No hand-rolled P, PD, or PID anywhere in team code. The old team heading-hold correction is deleted with the team loop. `lift_inches` keeps its position wait (it uses the motors' own internal positioning through the PROS motor API, not a team PID).

### 10. Auton: parity auton only

Close the claw, wait 500 ms, lift 1 inch with the lift slew, stop. Registered with the AutonSelector. The extended auton (v24 legs: drive 24, turn 90, drive 12, turn back, drive 12, lift down, claw open) is NOT in this packet. It is a later packet, once this direction lands.

### 11. Config

All ports and tune values live in `include/config.hpp`, as in EZ-001. Defense return stays 40.0 (carried from the base). The master slider and the lift slew constants are added there, labeled UNTESTED. Wheel RPM 450 (600 times 0.75) and track width 11.5 inches (placeholder, measure me) carry over unchanged. EZ-Template version is 4.0.0-beta.6 after the migration in section 1; the project.pros and Makefile record it.

## Acceptance proof (named up front, pass or fail)

- Install the PROS toolchain on this PC first (Thunder authorized Dec 7, 2026, 15:00 CST). Use the standard PROS install for Windows (PROS CLI plus the ARM GCC toolchain and make, or the VS Code PROS extension, whichever installs cleanly on this machine). The reworked project then builds against the real PROS kernel using that toolchain. The raw build log is kept in the report. If the toolchain cannot be installed, do not fake a build: report it as the blocker and hand back the unbuilt tree.
- Device map diffed port by port against v17: all 11 devices present with the same ports and reversals.
- The team driver loop is gone: the report shows `opcontrol()` calling EZ's drive scheme, and a grep of the drive path shows no team deadband, turn cap, per-side scale, or smoothing code.
- EZ PID only: a grep of team code shows no hand-rolled P, PD, or PID. All motions go through EZ Drive calls.
- EZ version and driver settings: the report lists the EZ-Template version (4.0.0-beta.6) and each migration step taken, plus the curve (2.1), active brake (2.0), and joystick threshold (5) values actually in effect. Driver slew is dropped; the report states that no EZ version has it.
- Master slider present as specified: one value, steps of 10, range 10 to 100, persists through the match. Proven by code inspection, not hardware.
- Lift slew uses `ez::slew`: the report shows the class instantiation and the call sites for driver lift and `lift_inches`, plus the finding on whether `iterate` ramps down near the target.
- Heading hold present but disabled by the config switch (default false).
- Every new or changed tune variable is listed as UNTESTED or MATH-VERIFIED with its dependencies named. Unlabeled values fail the run.
- No hardware claim anywhere in the report. A clean build is not robot validation.
- Hardware test is Thunder's step and is owed after this build: the report must list the tuning test as owed, with the tuning directions from sections 1, 2, and 8, so he is reminded to test and tune on the robot. The tuning items are the master slider, the joystick curve, the active brake, and the lift slew distance and minimum speed. The report must say plainly that these will not be correct the first time and require tuning, and which side of each value pushes which way (slider up is faster, down is slower; curve up is gentler near center, down is more direct; brake up holds harder, down holds less; lift distance up is a gentler start, down is harsher; lift minimum speed up starts sooner and harder, down is gentler).
- The run log is complete per PROCEDURE.md, frontmatter status done, no gaps.
- Handback: the reworked project tree in `output/`, plus `report/validation.md` (build log, device map diff, loop-removal grep proof, EZ PID grep proof, slider and slew evidence, label list, open questions) and `LOG.md`. Then copy the finished tree into the repo checkout at `C:\Users\viraa\Viraaj\Corvin\pinnacle-robot-claw` and create branch `codex/flm-v2-pros-ez-002-use-ez-as-is` with PR titled `[FLM-V2-PROS-EZ-002] Use EZ as-is, drop the team driver loop`. Merge is Thunder's gate. If the branch or push fails, hand back the project tree as files in the working directory and report the failure plainly instead of failing silently.

## Boundaries

- Work only inside this working directory (`C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002`) on Thunder's PC, except for the handback copy into the repo checkout named above. The base copy you rework is `work/`; the kit's `input/` files are not the working surface.
- No Drive. No contacting any person. No touching `docs/`. No touching the Python claw series (v17, v18, Drive).
- No editing anything under `include/EZ-Template/` or the EZ library. A need to edit EZ itself is a stop and a question.
- No extended auton in this packet. No LemLib work in this packet; the same use-what-the-library-gives rule applies there by a separate packet, not this one.
- No cross-merging with the LemLib track. If the two tracks disagree on a shared question, write it in your report; do not resolve it by editing the other track.
- No drive, snap, or heading claim stands until the by-hand IMU check (CX-08) and the wheels-up test (CX-09) pass; rework the code, claim nothing about the robot.
- Stop and write the question if the spec is ambiguous, the base does not match, a value nobody gave is needed, or the work would reach outside this envelope.

## Run directory

`C:\Users\viraa\Viraaj\Projects\FLM-V2-PROS-EZ-002` on Thunder's PC: `input/` (staged base + harness), `work/` (the rework in progress), `output/` (the finished project tree), `report/` (validation.md with raw outputs). `LOG.md` at the run root per PROCEDURE.md.
