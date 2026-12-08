# Model check: gear play (DEVELOPMENT diagnostic on training motors, simulation only, pre-validation)

48 cases = 24 TRAINING motors (zoo seeds 1000-1023) x inertia ratios 1 and 4; delay and noise as B3. Not pre-specified, not held out: it says whether the model matters, not how well a tuner does.

| method | play deg | play model | encoder on | meets spec | still moving at the end | median final error deg | median overshoot % |
|---|---|---|---|---|---|---|---|
| universal | 0 | kinematic | output | 100 % | 0 % | 0.002 | 0.01 |
| universal | 0 | two_mass | output | 100 % | 0 % | 0.002 | 0.01 |
| universal | 0 | kinematic | motor | 100 % | 0 % | 0.002 | 0.01 |
| universal | 0 | two_mass | motor | 100 % | 0 % | 0.002 | 0.01 |
| universal | 1 | kinematic | output | 100 % | 0 % | 0.002 | 0.00 |
| universal | 1 | two_mass | output | 96 % | 67 % | 0.157 | 0.51 |
| universal | 1 | kinematic | motor | 100 % | 0 % | 0.495 | 0.00 |
| universal | 1 | two_mass | motor | 96 % | 15 % | 0.337 | 0.55 |
| tyreus_luyben | 0 | kinematic | output | 19 % | 6 % | 0.006 | 15.51 |
| tyreus_luyben | 0 | two_mass | output | 19 % | 8 % | 0.006 | 15.48 |
| tyreus_luyben | 0 | kinematic | motor | 19 % | 6 % | 0.006 | 15.51 |
| tyreus_luyben | 0 | two_mass | motor | 19 % | 8 % | 0.006 | 15.57 |
| tyreus_luyben | 1 | kinematic | output | 0 % | 100 % | 0.960 | 15.54 |
| tyreus_luyben | 1 | two_mass | output | 0 % | 100 % | 0.638 | 16.05 |
| tyreus_luyben | 1 | kinematic | motor | 21 % | 0 % | 0.066 | 14.96 |
| tyreus_luyben | 1 | two_mass | motor | 17 % | 56 % | 0.247 | 16.02 |
