# Changed formulas that the build rejects, by kind of evidence

Written by `formulas_split.py`.

| Rejected by | F rounding | H boundary | H dropped | H lesser | H operator | H variable | all |
|---|---|---|---|---|---|---|---|
| calculator | 5 | 0 | 2 | 3 | 2 | 1 | 13 |
| calculator and fixed case | 0 | 0 | 0 | 2 | 1 | 0 | 3 |
| fixed case | 0 | 0 | 0 | 2 | 1 | 0 | 3 |
| fixed case and proof | 0 | 0 | 0 | 1 | 1 | 0 | 2 |
| proof | 3 | 1 | 1 | 1 | 2 | 1 | 9 |
| type checker | 0 | 0 | 0 | 0 | 0 | 2 | 2 |
| **all** | 8 | 1 | 3 | 9 | 7 | 4 | 32 |

- proof: 11
- fixed case: 8
- calculator: 16
- type checker: 2

| Seed | Rejected by |
|---|---|
| FM01 | calculator |
| FM02 | proof |
| FM03 | proof |
| FM04 | calculator |
| FM05 | proof |
| FM06 | calculator |
| FM07 | calculator |
| FM08 | calculator |
| HM10 | proof |
| HM22 | calculator |
| HM23 | proof |
| HM29 | calculator |
| HM30 | calculator, fixed case |
| HM31 | calculator |
| HM32 | fixed case |
| HM33 | calculator |
| HM34 | fixed case, proof |
| HM35 | fixed case |
| HM36 | calculator |
| HM38 | calculator, fixed case |
| HM39 | proof |
| HM40 | fixed case |
| HM41 | calculator, fixed case |
| HM43 | proof |
| HM44 | fixed case, proof |
| HM46 | proof |
| HM47 | calculator |
| HM49 | calculator |
| HM54 | type checker |
| HM56 | type checker |
| HM57 | proof |
| HM58 | calculator |
