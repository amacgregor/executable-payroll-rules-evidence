# E4c follow-up 3: the ten undetermined formula changes, settled

2026-12-30. Asked for by the author. Added after the run; not in the frozen plan.

Ten changed formulas passed every CI step and changed no answer in 78,227 generated requests. The agent read each formula and its callers in `lean-payroll-ca@9b64a2f`, wrote requests aimed at the one place where each change can show (`../settle_undetermined.py`, 3,582 requests accepted), built each changed oracle (one build at a time, none killed) and compared. For the two that no request can reach, the changed definition was evaluated in Lean (`method2.lean`, output in `method2.out`).

| Seed | Change | Reading | Evidence |
|---|---|---|---|
| HM14 | `lumpSum1` (Quebec lump sum, method 1): total `≤` basic amount to `<` | **Answers change under the published rules**, only when the year's pay and lump sums are exactly the basic amount ($19,549.00 in 2027): flat 7% ($528.43) becomes $0 | 3 requests, published; the same 3 with `rules: pdoc` |
| HM17 | `Retro.isFlat`: `A1 ≤ $5,000` to `<` | **Answers change under `rules: pdoc`** (the formula runs only with `retroSpread`), only when `A1` is exactly $5,000: $90.00 becomes $0 | 3 requests with `pdoc`, 3 with `retroSpread` alone |
| FM09 | `provIncome1`: `R / N` rounded half up, to rounded down | **Answers change under `rules: pdoc`** (Yukon, `retroYukon`): provincial tax on the increase moves 1 cent | 33 of 3,432 requests whose `R / N` ends in half a cent |
| HM13 | `Webras.lumpSum`: total `≤` basic amount to `<` | Answers change only with `webrasRounding` on and `noFlatLump` off. `rules: webras` turns both on, so the changed test never runs; `published` and `pdoc` use `lumpSum1` | 3 requests with `rules: ["webrasRounding"]`; none under the three named rule sets |
| HM48 | `Webras.lumpSum`: `+ B1` to `- B1` in the same test | as HM13 | 4 requests, same mix only |
| HM51 | `Webras.lumpSum`: `B` to `F4` in the same test | as HM13 | 11 requests, same mix only |
| HM27 | `stepRegularEi`: `+ last` dropped | Answers change only with `bonusStepCredit` on and `LASTI` given. `rules: pdoc` refuses `LASTI` ("LASTI is not in either calculator"), and the published rules do not use this formula. 1 cent | 2 requests with `rules: ["bonusStepCredit"]` (Quebec, 2026-01 and 2026-07); 8 `pdoc` requests refused; none under `published` |
| HM42 | `lump2Income` (method 2): `B1 - F4` to `B1 + F4` | The value changes, and no request can show it: nothing in `Payroll.lean` or `Oracle.lean` calls method 2. Its only uses are a theorem (never negative) and eight examples, none with `F4` | Lean: income $53,952.30 to $59,952.30; tax on the lump sum $554.48 to $752.50. Control run: 0 of 3,582 |
| HM53 | `lumpSum2` (method 2): `B1` to `F3` in the test for the flat 7% | as HM42 | Lean: $138.80 to $70.00. Control run: 0 of 3,582 |
| HM11 | `rising`: `0 ≤` first rate, to `0 <` | No effect on any answer. `rising` is a property that proofs use (`Verified.lean` lines 25 and 33, `QuebecTax.lean` line 443), not a formula; the change makes it stricter, and every table still has it | reading; control run: 0 of 3,582 |

## The 19 that pass every CI step, after this

| Reading | Seeds | Which |
|---|---|---|
| Answers change under the published rules | 4 | HM14, HM26, HM45, HM52 |
| Answers change under a calculator's rules | 5 | FM09, HM12, HM17, HM19 (`pdoc`); HM21 (`webras`) |
| Answers change only under a mix of departures that no named rule set uses | 4 | HM13, HM27, HM48, HM51 |
| Changes a value that the oracle never prints or calls | 3 | HM25, HM42, HM53 |
| No effect on any answer | 3 | HM11, HM16, HM18 |

## Limits

- The requests were written by someone who had read the changed line. They show that a change can alter an answer; they say nothing about how often it would in real payroll.
- "No effect" for HM11, HM16 and HM18, and "no request can show it" for HM42 and HM53, rest on reading the callers (a search of every `.lean` file), not on a proof.
- "A mix that no named rule set uses" is about `published`, `pdoc` and `webras`. The oracle accepts any list of departures, so these four are reachable by a request; a library that follows the reference could be asked for them.
- HM14 and HM17 show only at one exact amount each. A request that lands there by chance is unlikely; a payroll for a low-income employee with a lump sum could.
