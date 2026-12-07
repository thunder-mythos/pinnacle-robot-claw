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
