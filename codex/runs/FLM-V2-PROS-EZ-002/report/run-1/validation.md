# FLM-V2-PROS-EZ-002 validation

Status: **BLOCKED at the mandatory base confirmation. No implementation or build was performed.**

## Stop and question

The packet requires confirming that `input/base/` matches the EZ-001 ZIP project tree except for the defense-return line. The staged copy contains nine handwritten project files plus `STAGED-NOTE.md`. That note explicitly says firmware and library headers were omitted. There is no ZIP anywhere in the run directory, and the staged base has no Makefile, project.pros, PROS API headers, firmware, or EZ-Template headers/source. The note's provenance statement cannot establish the required comparison.

**Required restaging:** provide the original `FLM-V2-PROS-EZ-001-full-project.zip` inside this run directory, and stage its complete project tree in `input/base/`, retaining only the authorized defense-return change to 40.0. Which staged installed EZ source should establish the driver defaults and `ez::slew` behavior? Section 8 names cloud-installed source, while the execution boundary confines this run to this PC and directory. No cloud access or substitute library version was used.

The packet's explicit stop on an unconfirmed/mismatched base applies before copying or changing code. `work/` and `output/` remain empty. Input files, the repository checkout, Python series, and EZ library were not modified. No branch, commit, push, or PR was created because there is no candidate project to hand back.

## Acceptance results

| Proof | Result |
| --- | --- |
| Startup ritual | Read AGENTS, CONTEXT, HARNESS, PROCEDURE, OPEN_LOOPS in order, then the packet in full. |
| Base matches EZ-001 archive with exactly one authorized line changed | BLOCKED: archive absent; full project not staged. |
| Real PROS build and raw build log | NOT RUN. `pros`, `arm-none-eabi-g++`, and `make` were not found on PATH. This is command-discovery evidence, not an exhaustive claim that no installation exists elsewhere. No build log exists; no syntax check or prior cloud build is presented as this build. |
| All 11 v17 devices, ports and reversals | NOT RUN: no candidate. |
| Team loop removal and drive-path grep | NOT RUN: no candidate or patch. |
| EZ PID-only grep | NOT RUN. |
| Shipped EZ curve, active-brake and driver-slew values | NOT VERIFIED: installed library missing from the staging. No defaults inferred. |
| Master slider behavior | NOT IMPLEMENTED. |
| `ez::slew` instantiation and both call sites | NOT IMPLEMENTED. Target deceleration, unit assumptions and zero-minimum-speed behavior remain unverified. |
| Heading hold present, disabled by default | NOT IMPLEMENTED. |
| Tune-value labels | No tune variable was added or changed. |
| Raw unified implementation diff | No implementation changes; no diff to report. |
| Run log | `LOG.md` records startup, inspection, stop, evidence and handback. Status is blocked, not done. |
| Output tree and repo/PR handback | NOT PRODUCED: mandatory startup stop. |

The requirement for a done log cannot honestly be satisfied while the mandatory base gate is blocked. Nothing here closes CX-13. There is no hardware validation or drive, snap, heading-hold, defense-return, or lift-performance claim.

## Packet precedence and unresolved checks

The packet explicitly supersedes the older harness's per-side/per-motor scaling rules, linear-stick rule, compile location, CLI/cloud dispatch route, and old defense return value. Its requested implementation is authorized despite the older generic stop concerning heading features; hardware claims remain gated. Those older statements were not treated as reasons to seek permission. The staging note also calls PROS undecided; the current packet and CONTEXT say the switch was called. These differences do not establish archive equivalence.

No search outside the permitted envelope, replacement template download, library edit, or guessed API/value was used to bypass the missing inputs. A missing toolchain alone would permit an unbuilt candidate under this packet; the earlier mandatory base-confirmation gate prevents creating that candidate here.

## Hardware tuning still owed after implementation/build

Thunder owes CX-08 (rotate the robot by hand and observe changing IMU values) and CX-09 (wheels-up forward-direction test) before any drive, snap or heading claim.

The requested slider starts at 100, ranges from 10 to 100 in steps of 10, and remains UNTESTED. Higher is faster; lower is slower. Turn it down if the bot is twitchy or too fast, and up if sluggish. Plain Up/Down adjust it; Fn+Up/Down are reserved.

The requested lift ramp distance of 64.0 motor degrees and minimum speed 0 are UNTESTED, dependent on the 64 degrees/inch geometry, the shipped slew implementation, motor position feedback, gearing, load and robot testing. The one-inch arithmetic does not validate the tune or hardware geometry. Longer distance should give a gentler start and take longer to reach full speed; shorter distance should start more harshly and reach full speed sooner, subject to the actual source behavior still to be checked. Increase distance if jerk/pin shifting remains; decrease it if lift startup is sluggish. Higher minimum speed starts sooner/faster with more jerk; lower is gentler. Raise it slightly if the lift does not move on first press. Whether the class also ramps down near the target remains an open source-verification question; no team ramp was written.

The intended defense continuous spin is the packet's sole named direct chassis-motor exception. It has not been changed or validated by this run.

## Raw startup evidence

The following output was captured by `Get-ChildItem`, `Test-Path`, `Get-Command` and `Get-Content` and is also saved in `report/startup-evidence.txt`.

```text
Evidence captured: 2026-12-07 14:08:36 -06:00
Run-root entries:
input
output
report
work
FLM-V2-PROS-EZ-002.md

All staged input files:
input\base\README.md
input\base\STAGED-NOTE.md
input\base\include\autons.hpp
input\base\include\config.hpp
input\base\include\main.h
input\base\include\robot.hpp
input\base\src\autons.cpp
input\base\src\driver_features.cpp
input\base\src\main.cpp
input\base\src\mechanisms.cpp
input\harness\AGENTS.md
input\harness\CONTEXT.md
input\harness\FEATURE-COMPARISON.md
input\harness\HARNESS.md
input\harness\OPEN_LOOPS.md
input\harness\PROCEDURE.md

Required project/archive presence:
input/base/Makefile : False
input/base/project.pros : False
input/base/include/api.h : False
input/base/include/EZ-Template : False
input/base/firmware : False
ZIP archives anywhere in this run directory: 0

Toolchain command discovery (PATH only):
pros : NOT FOUND on PATH
arm-none-eabi-g++ : NOT FOUND on PATH
make : NOT FOUND on PATH

Staging note (verbatim):
# STAGED-NOTE.md (CEB-ROB-001, Nov 23 2026)

This folder is Codex's FLM-V2-PROS-EZ-001 output, extracted from the local zip
`codex/drive-zips/FLM-V2-PROS-EZ-001-full-project.zip`. Hand-written files
only (src, include, README). Firmware blobs and library headers not copied.
Codex's README.md is kept as delivered, untouched.

Change made here, exactly one line:

- `include/config.hpp`: DEFENSE_RETURN_VEL_PCT 60.0 to 40.0 (the v18 line).

Note: Codex's README in this folder is the older template-prep text (it says
nothing here has been compiled and the defense return is still 60). The src
files are the newer Nov 17 port: build passed in the cloud (PROS 4.1.1,
EZ-Template 3.2.2), lift tolerance fix and bounded defense return present.
See `stream6/codex-ez/evidence/validation.md` for that build log, and the
packet SUMMARY.md for the stale-zip warning.

Known limits carried over: per-side scales only (no per-motor path through
the EZ Drive object), TRACK_WIDTH_IN 11.5 is a PLACEHOLDER, MEASURE ME, EZ
drive current behavior is library defined and unverified.

Build state: NOT rebuilt here. No PROS toolchain on this VM. A clean build is
not robot validation. No hardware claim.

The PROS switch is undecided. This is a staged comparison route, not the base.
Current stack stays VEXcode Python (claw_v19/v20/v21 in this folder).


```
