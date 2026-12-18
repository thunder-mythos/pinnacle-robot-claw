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
