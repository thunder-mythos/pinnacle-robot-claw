# Robotics curves | Achieve_65714X

**The uploaded robot's failure is unresolved.** This run tests the team control flow with synthetic inputs. It cannot establish that an error occurred on the brain. Both profiles need a wheels-up check before driving.

## Step 0 — clean baseline

Cloned main at `d7968f86bee585c08aaca8dd7d5c4a683488066f`. The live packet specifies a local PROS build and a PR, superseding the older cloud-only workflow. Project root from the checkout is `codex/runs/FLM-V2-PROS-EZ-002/output`. No base digest was supplied. The Makefile, project.pros and version.hpp agree on 4.0.0-beta.6. Its EZ-Template.a is byte-identical to the [official release](https://github.com/EZ-Robotics/EZ-Template/releases/tag/v4.0.0-beta.6), SHA-256 `8050b6aad0122bc0db77cd860d72ca1395a2f4a263b2e0a7ef2274956ee2a0ed`. Kernel 4.2.3 and liblvgl 9.2.0 remain in place.

The previous Windows toolchain path was gone. Installed portable [PROS CLI 3.5.6](https://github.com/purduesigbots/pros-cli/releases/tag/3.5.6) and [ARM GCC 14.3.1 with Make 4.4.1](https://github.com/purduesigbots/toolchain/releases/tag/14.3.1) inside ignored .local. Both ZIP hashes matched GitHub release digests. The first build succeeded with Bash warnings about /tmp. Created .local/toolchain/tmp and reran `pros make all` without project changes. [Clean output](step0.txt).

For this PC, from the checkout root in a new PowerShell session

```powershell
$env:PROS_TOOLCHAIN = (Resolve-Path .local/toolchain/usr).Path
$env:Path = "$pwd\.local\cli;$env:PROS_TOOLCHAIN\bin;$env:Path"
Set-Location codex/runs/FLM-V2-PROS-EZ-002/output
pros make all
```

## Step 1 — loss of stick ownership

[Baseline disassembly](step0-arm.txt) shows the linked opcontrol polling the shell, conditionally calling EZ split arcade and delaying 10 ms. The C++ new-press wrapper forwards the kernel result. The kernel's failed port lock can return 0x7fffffff (PROS_ERR). The team shell previously accepted any nonzero result. One such Y read could latch defense, command opposing velocities and skip arcade indefinitely. A real Y press still does this by design. The patch accepts exactly 1 for each team button or edge, including the turn arrows and mechanisms. It leaves EZ's own controller reads unchanged.

### What can block drive, ranked by source evidence

1. Defense is the only persistent team takeover during driver control. A false Y edge is reproducible under fault injection. **It predicts spin**, so it is a poor fit for a completely still robot. A snap or defense return also yields the chassis, but polls EZ exits and has a 1000 ms guard. Mechanisms still poll during both. Heading hold is compiled off.
2. Startup closes the claw, configures mechanisms, waits 500 ms, sets gears, current, PID constants and registers v17. [EZ Drive](https://github.com/EZ-Robotics/EZ-Template/blob/c06f758a60c919b7d3cbfa9bfa023a9924140a7d/src/EZ-Template/drive/drive.cpp#L509-L622) reads the SD curves, polls calibration for 2000–3000 ms of iterations and resets sensors. The team then sets both curves to 2.1, active brake to 2.0 and threshold to 5. [Selector setup](https://github.com/EZ-Robotics/EZ-Template/blob/c06f758a60c919b7d3cbfa9bfa023a9924140a7d/src/EZ-Template/sdcard.cpp#L117-L129) installs callbacks without waiting for a choice. The unbounded lift position wait belongs solely to v17 autonomous. No permanent startup wait was found in the team driver path.
3. On driver entry reset clears turns and defense, stops outputs and selects coast. DISABLE cancels EZ PID. [Stock arcade](https://github.com/EZ-Robotics/EZ-Template/blob/c06f758a60c919b7d3cbfa9bfa023a9924140a7d/src/EZ-Template/drive/user_input.cpp#L289-L389) still writes both sides each pass. Master left Y and right X below 5 in magnitude clip to zero. EZ shapes and mixes, active-brakes at rest, scales by the 10–100% slider and clamps. Practice and slow modes default off. [Output](https://github.com/EZ-Robotics/EZ-Template/blob/c06f758a60c919b7d3cbfa9bfa023a9924140a7d/src/EZ-Template/drive/drive.cpp#L258-L267) skips the first 1500 ms of uptime and PTO motors. Calibration normally outlasts that guard and the team registers no PTO. Nonzero output goes to move_voltage on L 10/9 and reversed R 1/2. No continuous zero writer was found.

### Repeatable test

From the checkout root use Python with unicorn 2.1.4 and pyelftools 0.33 (installed locally in .local/testlib, set PYTHONPATH to that directory). Run `python codex/runs/robotics-curves/tests/controller.py path/to/hot.package.elf`, appending `--baseline` only for the unmodified build. This executes the actual ARM team loop with external calls stubbed and empty motor vectors. It counts calls into EZ, without simulating EZ, RTOS timing, port contention or motor movement.

[Before](step0-input.txt) · [After](step1-input.txt) · [Rebuild](step1.txt)

## Step 2 — runtime comparison on the unverified base

One firmware contains both paths. A starts on program launch. With the sticks centered, hold R2 and tap Up, then release R2. Check the controller's top line for Drive A or Drive B. A switch takes effect on the Up edge in normal driving. The shell ignores the chord while defense or a turn owns the drive. A held R2 keeps B in slow mode. The profile and master survive driver re-entry. The B ramp starts fresh after any handoff. Returning to A restores COAST and re-anchors EZ's active brake at the current position.

- A uses the original EZ split arcade call. X/A adjust both curves live in A only. Restart to restore the baseline.
- B uses left Y and right X divided by 127. The Python input was a percentage divided by 100. Each axis gets a strict deadband and a cube. Each ramp compares target and current magnitudes, including on reversal. Mix speed + turn on the left and speed − turn on the right. Apply Python's ±100 mix guard, individual factors, slow factor and team master, then limit each motor independently to ±12 V and round to mV. No vector rescaling. Full move plus full turn can request 18.5 V on one side before limiting.
- B uses BRAKE and direct voltage commands. Invalid axes or a failed connection check stop B and clear the ramp. The mechanism shell continues every 10 ms. Python advances by 0.01 per iteration but sleeps 20 ms. B preserves that nominal pairing. Scheduler and screen overhead, actual timing, braking, controller quantization and physical feel remain unmeasured.
- [Device comparison](devices.txt) matches all 11 v17 devices including the removed spinner still declared at port 21. Caden's older gearsets, opposite reversals, lift and claw bindings were excluded. Current stays at 2500 mA. No vendor changes, new PID, snap changes, heading implementation or Zach auton.

### Build and test proof

Two clean `pros make all` runs compiled the same runtime-selectable sources. Each replay covers both profiles. [Build A](step2-a.txt) · [Replay A](step2-a-profiles.txt) · [Build B](step2-b.txt) · [Replay B](step2-b-profiles.txt).

Run `python codex/runs/robotics-curves/tests/profiles.py path/to/hot.package.elf path/to/caden-curves.py` with the Step 1 dependencies. The test checks the reference hash and loads only the Python constants and drive functions. It runs team ARM code with mocked motor vectors, clock, EZ, controller and rounding calls. It compares four mV commands for each of 500 inputs using identical normalized axes, including mixed saturation, slow mode, release, reversal and seeded random commands. It also checks switching, slider, failed reads and ramp restart. The test's vector offsets are specific to the pinned ARM build. The packet's Python is required for replay and is not bundled here.

From the checkout, inspect just the robot project changes with `git diff d7968f8 2e1b788 -- codex/runs/FLM-V2-PROS-EZ-002/output` for Step 1 and `git diff 2e1b788 HEAD -- codex/runs/FLM-V2-PROS-EZ-002/output` for Step 2.

### Drive tuning

All values below are **UNTESTED** on this robot. Lowering each reverses the stated effect. Change one at a time. The fixed axis ranges, mix guard and V5 voltage bounds are interface limits.

| Profile | UNTESTED starting value | Effect of increasing it and dependencies |
|---|---|---|
| A | Curve 2.1 on each axis | Gentler around center, dependent on stick travel and EZ curve settings |
| A | Active brake kP 2.0 | Stronger correction at rest, possible oscillation with load or encoder noise |
| A | Threshold 5 counts | Rejects more center drift and requires more initial travel |
| Both | Master 100%, range 10–100%, step 10 | Higher selection or limits raise available output. A larger step makes coarser adjustments. Depends on battery and grip |
| B | Deadband 0.05, cubic exponent 3 | Larger deadband rejects more drift. Higher odd power softens mid-stick response |
| B | Move maximum 10 V, turn maximum 8.5 V | More straight speed or turning authority, reaches mixed saturation sooner. Depends on gearing, load and grip |
| B | Move accel 100, friction 50 | Faster buildup or faster release respectively, dependent on timing and traction |
| B | Turn accel 250, friction 500 | Sharper turn onset or faster unwind respectively, dependent on timing and inertia |
| B | Step 0.01, period 20 ms | Larger step speeds both ramps. Longer period slows both. Depends on the 10 ms shell |
| B | Normal 1.0, R2 slow 0.4 | More voltage in that mode up to saturation. Depends on master and battery |
| B | L1, L2, R1, R2 factors each 1.0 | Raises only that motor's contribution up to saturation. Depends on wheel drag and gearing |

### Thunder's checks

1. Confirm charged brain and controller, radio or tether, paired master and correct running slot. Confirm driver enabled rather than disabled or autonomous under the competition switch. Wait for calibration and selector setup. Check for a brain exception and the controller profile message.
2. With wheels clear and mechanisms secured, check left Y and right X separately at low master. Verify forward and both side signs against ports 10/9 and 1/2. If the profile changes but wheels do not move, focus on the drive wiring, motor telemetry and actual stick readings. If neither profile nor buttons respond, capture brain state, controller link and driver-mode entry first.
3. Rotate by hand and verify changing IMU heading on port 15. Keep snap, heading and defense-return claims gated on that and wheels-up direction. Check claw, lift and ownership handoffs separately. No spinner movement is expected with its hardware removed.
4. Compare A and B with the same master, battery and load. Start centered, release R2 for normal, check slow separately, then evaluate starts, releases, reversals and both mixed corners. Test reconnection and mode transitions under controlled conditions. Hardware approval, tuning and merge stay with Thunder.
