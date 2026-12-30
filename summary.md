# Seeded errors: what each check catches

Written by `analyze.py` from the run outputs. Each check ran on its own for each seed, so a column counts what that check rejects with no help from the others.

## E4a. Wrong amounts in the reference (`lean-payroll-ca@9b64a2f`, edition 2027-01)

239 of 239 seeds have a result.

| seeded | seeds | documents | generate | proofs | PDOC | WebRAS | rejected by any | by documents alone | by a calculator's results | by none |
|---|---|---|---|---|---|---|---|---|---|---|
| A stale | 129 | 129 | 0 | 95 | 88 | 12 | 129 | 15 | 95 | 0 |
| B digit | 22 | 22 | 5 | 13 | 14 | 1 | 22 | 1 | 15 | 0 |
| B shift | 19 | 19 | 1 | 15 | 14 | 2 | 19 | 2 | 15 | 0 |
| B swap | 19 | 19 | 0 | 16 | 16 | 1 | 19 | 1 | 16 | 0 |
| C between provinces | 20 | 20 | 0 | 20 | 20 | 0 | 20 | 0 | 20 | 0 |
| C neighbouring entries | 20 | 20 | 0 | 19 | 19 | 1 | 20 | 0 | 20 | 0 |
| D amount left out | 10 | 10 | 10 | 0 | 0 | 0 | 10 | 0 | 0 | 0 |
| **all** | 239 | 239 | 16 | 178 | 171 | 17 | 239 | 19 | 181 | 0 |

**Rejected by the document comparison alone: 19.** With that check taken away, these pass the proofs and both calculators' recorded results:

| seed | kind | amount | correct | seeded |
|---|---|---|---|---|
| A018 | stale | `federal.bpaEnd` | 265203 | 258482 |
| A019 | stale | `federal.bpaMax` | 16879 | 16452 |
| A020 | stale | `federal.bpaMin` | 15214 | 14829 |
| A021 | stale | `federal.bpaStart` | 186157 | 181440 |
| A033 | stale | `provinces.AB.basic` | 23225 | 22769 |
| A049 | stale | `provinces.NB.basic` | 14019 | 13664 |
| A064 | stale | `provinces.NL.basic` | 15495 | 15000 |
| A073 | stale | `provinces.NS.basic` | 12350 | 11932 |
| A080 | stale | `provinces.NT.basic` | 18672 | 18198 |
| A087 | stale | `provinces.NU.basic` | 20170 | 19659 |
| A094 | stale | `provinces.ON.basic` | 13261 | 12989 |
| A105 | stale | `provinces.SK.basic` | 21411 | 20381 |
| A117 | stale | `quebec.qpip.maxInsurable` | 106000 | 103000 |
| A123 | stale | `quebec.tax.A[3]` | 136410 | 132245 |
| A127 | stale | `quebec.tax.basic` | 19549 | 18952 |
| B135 | digit | `provinces.NU.basic` | 20170 | 20110 |
| B145 | swap | `provinces.NS.basic` | 12350 | 12305 |
| B152 | shift | `quebec.tax.basic` | 19549 | 195490 |
| B164 | shift | `provinces.BC.basic` | 13216 | 132160 |

16 seeds stop at the generator (the file no longer has a shape it knows), so the proofs and the calculators' results were not built for them.

Seeds that every check passed: 0 

### With the PDOC tests regenerated (use these figures)

The runs above did not run `gen_pdoc_tests.py` on the changed edition, as step 6 of the procedure and CI do. It writes the edition's basic claim amounts into the tests whose recorded case gives none. `e4/amounts_pdoc_regenerated.py` regenerated the tests for the 52 seeds that PDOC results had not rejected and the generator accepts: 7 change a test, and 7 are rejected (A019, A033, A073, A094, A113, B145, B164).

| seeded | seeds | documents | generate | proofs | PDOC | WebRAS | rejected by any | by documents alone | by a calculator's results | by none |
|---|---|---|---|---|---|---|---|---|---|---|
| A stale | 129 | 129 | 0 | 95 | 93 | 12 | 129 | 11 | 100 | 0 |
| B digit | 22 | 22 | 5 | 13 | 14 | 1 | 22 | 1 | 15 | 0 |
| B shift | 19 | 19 | 1 | 15 | 15 | 2 | 19 | 1 | 16 | 0 |
| B swap | 19 | 19 | 0 | 16 | 17 | 1 | 19 | 0 | 17 | 0 |
| C between provinces | 20 | 20 | 0 | 20 | 20 | 0 | 20 | 0 | 20 | 0 |
| C neighbouring entries | 20 | 20 | 0 | 19 | 19 | 1 | 20 | 0 | 20 | 0 |
| D amount left out | 10 | 10 | 10 | 0 | 0 | 0 | 10 | 0 | 0 | 0 |
| **all** | 239 | 239 | 16 | 178 | 178 | 17 | 239 | 13 | 188 | 0 |

Proofs and not a calculator's results: 22. A calculator's results and not proofs: 32. By documents alone: A018, A020, A021, A049, A064, A080, A087, A105, A117, A123, A127, B135, B152.

## E4b. Rule switches and settings in the reference

Builds the kernel killed in the first run, taken from the rerun (`e4/rules-rerun-killed.jsonl`): GR11 (passes).

26 of 26 seeds have a result.

| seeded | seeds | documents | generate | proofs | PDOC | WebRAS | rejected by any | by documents alone | by a calculator's results | by none |
|---|---|---|---|---|---|---|---|---|---|---|
| E new bracket left out | 1 | 1 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 0 |
| E rule change put back | 5 | 0 | 1 | 0 | 1 | 0 | 2 | 0 | 1 | 3 |
| G calculator setting | 6 | 0 | 0 | 0 | 6 | 0 | 6 | 0 | 6 | 0 |
| G calculator setting put back | 6 | 0 | 0 | 0 | 6 | 0 | 6 | 0 | 6 | 0 |
| G province claim rule | 2 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| G province rule | 4 | 0 | 0 | 0 | 4 | 0 | 4 | 0 | 4 | 0 |
| G rule switch | 2 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 | 1 |
| **all** | 26 | 1 | 1 | 0 | 18 | 0 | 20 | 0 | 18 | 6 |

| seed | edition | change | rejected by |
|---|---|---|---|
| ER00 | 2025-01 | `provinces.MB.claim.kind` slide → fixed | **none** |
| ER01 | 2025-01 | `creditFloor` True → False | **none** |
| ER02 | 2025-01 | `quebec.tax.workersByPeriod` True → False | **none** |
| ER03 | 2025-07 | `provinces.AB.rule.kind` alberta → plain | PDOC |
| ER04 | 2025-07 | `provinces.NS.claim.kind` fixed → slide | generate |
| ER05 | 2026-07 | `provinces.PE.A[5]` 200000 → None … | documents, PDOC |
| GR06 | 2027-01 | `provinces.AB.rule.kind` alberta → plain | PDOC |
| GR07 | 2027-01 | `provinces.BC.rule.kind` bc → plain | PDOC |
| GR08 | 2027-01 | `provinces.ON.rule.kind` ontario → plain | PDOC |
| GR09 | 2027-01 | `provinces.YT.rule.kind` yukon → plain | PDOC |
| GR10 | 2027-01 | `provinces.MB.claim.kind` slide → fixed | **none** |
| GR11 | 2027-01 | `provinces.YT.claim.kind` federal → fixed | **none** |
| GR12 | 2027-01 | `creditFloor` True → False | rest |
| GR13 | 2027-01 | `quebec.tax.workersByPeriod` True → False | **none** |
| GR14 | 2027-01 | `calculator.ceilingCredit` True → False | PDOC |
| GR15 | 2027-01 | `calculator.bonusCppFloor` baseShare → ignored | PDOC |
| GR16 | 2027-01 | `calculator.bonusCppFloor` baseShare → whole | PDOC |
| GR17 | 2027-01 | `calculator.bonusInCppCeiling` True → False | PDOC |
| GR18 | 2027-01 | `calculator.bonusEiPerPeriod` False → True | PDOC |
| GR19 | 2027-01 | `calculator.commissionCppFloor` True → False | PDOC |
| GR20 | 2025-01 | `calculator.bonusCppFloor` ignored → whole | PDOC |
| GR21 | 2025-01 | `calculator.ceilingCredit` True → False | PDOC |
| GR22 | 2025-07 | `calculator.bonusInCppCeiling` True → False | PDOC |
| GR23 | 2025-07 | `calculator.commissionCppFloor` True → False | PDOC |
| GR24 | 2026-01 | `calculator.bonusCppFloor` baseShare → ignored | PDOC |
| GR25 | 2026-01 | `calculator.bonusEiPerPeriod` False → True | PDOC |


The seeds that none of those checks rejected, applied again with the vectors regenerated (`e4/survivors_detail.py`, added after the run). The seeded runs did not include the repository's CI step "Vectors are up to date", which fails on any such difference.

| seed | edition | change | vector lines added and removed | fails vector drift |
|---|---|---|---|---|
| ER00 | 2025-01 | `provinces.MB.claim.kind` | `formula-claims.jsonl` +0 −22 | yes |
| ER01 | 2025-01 | `creditFloor` | `2025-01.jsonl` +19 −19; `t4.jsonl` +4 −4; `t4127-only.jsonl` +1 −1 | yes |
| ER02 | 2025-01 | `quebec.tax.workersByPeriod` | `quebec-rules.jsonl` +29 −29; `t4127-only.jsonl` +5 −5 | yes |
| GR10 | 2027-01 | `provinces.MB.claim.kind` | `formula-claims.jsonl` +0 −22 | yes |
| GR11 | 2027-01 | `provinces.YT.claim.kind` | `formula-claims.jsonl` +15 −15 | yes |
| GR13 | 2027-01 | `quebec.tax.workersByPeriod` | `quebec-rules.jsonl` +28 −28; `quebec-webras.jsonl` +5 −5; `t4127-only.jsonl` +6 −6 | yes |

## E4c. Wrong formulas in the reference (`TaxLean/Rules/`)

1480 places where one of the changes applies; 10 drawn of each kind with a fixed random seed.

60 of 60 seeds have a result.

| outcome | F rounding | H boundary | H dropped | H lesser | H operator | H variable | all |
|---|---|---|---|---|---|---|---|
| passes every CI step measured (build, vector drift, exporter, oracle test) | 1 | 8 | 4 | 0 | 3 | 3 | 19 |
| passes the build; changes stored vectors, or the exporter or oracle test fails | 1 | 1 | 3 | 1 | 0 | 3 | 9 |
| rejected by a calculator's results only | 5 | 0 | 2 | 3 | 2 | 1 | 13 |
| rejected by proofs elsewhere and by a calculator's results | 0 | 0 | 0 | 2 | 1 | 0 | 3 |
| rejected by proofs or examples elsewhere only | 1 | 1 | 0 | 2 | 2 | 1 | 7 |
| rejected in its own file (proof or example beside the formula) | 2 | 0 | 1 | 2 | 2 | 2 | 9 |
| **seeds** | 10 | 10 | 10 | 10 | 10 | 10 | 60 |

The first run recorded 11 seeds as failed builds with no module named. Those builds were killed by the kernel (memory limit), and their outcome here is from the rerun, one build at a time: FM00, FM09, HM11, HM14, HM15, HM16, HM17, HM18, HM19, HM21, HM25.

A change rejected in its own file stops the later modules from building, so the run cannot say whether a calculator's results would also have rejected it. A kill in the first run may also have hidden a failing module, so "only" is a lower bound on what rejects a seed.

The seeds that pass the build, with the oracle rebuilt and the vectors regenerated (`e4/formulas_followup.py`). "Requests that differ": of the requests the unchanged oracle accepts, how many the changed oracle answers differently (`e4/formulas_differential.py`, three request sets; run only for seeds that change no vector). None differing is not proof that a change is harmless.

| seed | kind | where | change | vector lines | exporter | oracle test | generated requests that differ | aimed requests that differ | reading |
|---|---|---|---|---|---|---|---|---|---|
| FM09 | F rounding | `Retro.lean` `provIncome1` line 104 | `roundDiv` → `Int.fdiv` | +0 −0 | passes | passes | 0 of 78227 | 33 of 3582 | **missed: answers change under a calculator's rules** (`rules: pdoc` or `webras`): Yukon, a retroactive payment whose share per period ends in half a cent: 1 cent, in 33 of 3,432 aimed requests |
| HM11 | H boundary | `Brackets.lean` `rising` line 68 | `≤` → `<` | +0 −0 | passes | passes | 0 of 78227 | 0 of 3582 | no effect on any answer: `rising` is a property that proofs use, not a formula; the change asks that the first rate be above zero, and every table's is |
| HM12 | H boundary | `Bonus.lean` `cppAtCeiling` line 122 | `≥` → `>` | +0 −0 | passes | passes | 285 of 78227 (calculator rules and exact ceilings set) | not run | **missed: answers change under a calculator's rules** (`rules: pdoc` or `webras`) |
| HM13 | H boundary | `QuebecTax.lean` `lumpSum` line 283 | `≤` → `<` | +0 −0 | passes | passes | 0 of 78227 | 3 of 3582 | answers change only under a mix of departures that no named rule set uses: `webrasRounding` on and `noFlatLump` off; `rules: webras` turns both on, so the test never runs there |
| HM14 | H boundary | `QuebecTax.lean` `lumpSum1` line 149 | `≤` → `<` | +0 −0 | passes | passes | 0 of 78227 | 6 of 3582 | **missed: answers change under the published rules**: only when the year's pay and lump sums are exactly Quebec's basic amount: $528.43 of tax becomes $0 |
| HM16 | H boundary | `Provinces.lean` `healthPremium` line 19 | `≤` → `<` | +0 −0 | passes | passes | 0 of 78227 | not run | no effect on any answer: both branches of Ontario's health premium give 0 at $20,000 |
| HM17 | H boundary | `Retro.lean` `isFlat` line 111 | `≤` → `<` | +0 −0 | passes | passes | 0 of 78227 | 6 of 3582 | **missed: answers change under a calculator's rules** (`rules: pdoc` or `webras`): only when `A1` is exactly $5,000: $90.00 of tax on a $600 retroactive payment becomes $0 |
| HM18 | H boundary | `Provinces.lean` `healthPremium` line 22 | `≤` → `<` | +0 −0 | passes | passes | 0 of 78227 | not run | no effect on any answer: both branches give $600 at $72,000 |
| HM19 | H boundary | `Bonus.lean` `regEiBase` line 142 | `>` → `≥` | +0 −0 | passes | passes | 953 of 78227 (calculator rules and exact ceilings set) | not run | **missed: answers change under a calculator's rules** (`rules: pdoc` or `webras`) |
| HM21 | H dropped | `QuebecTax.lean` `lumpIncome` line 278 | `- y.pay.F` → `(removed)` | +0 −0 | passes | passes | 721 of 78227 (calculator rules and exact ceilings set) | not run | **missed: answers change under a calculator's rules** (`rules: pdoc` or `webras`) |
| HM25 | H dropped | `Deduction.lean` `T` line 403 | `+ x.L` → `(removed)` | +0 −0 | passes | passes | 0 of 78227 | not run | changes a value that the oracle never prints or calls: `T` loses the employee's extra tax `L`; the oracle's `tax` and `netPay` do not use `T` |
| HM26 | H dropped | `Bonus.lean` `stepEiBase` line 198 | `+ y.B` → `(removed)` | +0 −0 | passes | passes | 66 of 78227 (first, targeted, calculator rules and exact ceilings set) | not run | **missed: answers change under the published rules** |
| HM27 | H dropped | `Bonus.lean` `stepRegularEi` line 181 | `+ y.last` → `(removed)` | +0 −0 | passes | passes | 0 of 78227 | 2 of 3582 | answers change only under a mix of departures that no named rule set uses: `bonusStepCredit` with `LASTI`; `rules: pdoc` refuses `LASTI` ("not in either calculator"). 1 cent |
| HM42 | H operator | `QuebecTax.lean` `lump2Income` line 113 | `-` → `+` | +0 −0 | passes | passes | 0 of 78227 | 0 of 3582 | changes a value that the oracle never prints or calls: method 2 for a Quebec lump sum: nothing in `Payroll.lean` or `Oracle.lean` calls it. Evaluated in Lean, the tax on one lump sum goes from $554.48 to $752.50 |
| HM45 | H operator | `Quebec.lean` `bonusStep2` line 126 | `+` → `-` | +0 −0 | passes | passes | 16 of 22716 (first set) | not run | **missed: answers change under the published rules** |
| HM48 | H operator | `QuebecTax.lean` `lumpSum` line 283 | `+` → `-` | +0 −0 | passes | passes | 0 of 78227 | 4 of 3582 | answers change only under a mix of departures that no named rule set uses: as HM13 |
| HM51 | H variable | `QuebecTax.lean` `lumpSum` line 283 | `y.B` → `y.F4` | +0 −0 | passes | passes | 0 of 78227 | 11 of 3582 | answers change only under a mix of departures that no named rule set uses: as HM13 |
| HM52 | H variable | `Quebec.lean` `bonusStep2` line 125 | `y.B` → `y.B1` | +0 −0 | passes | passes | 17 of 22716 (first set) | not run | **missed: answers change under the published rules** |
| HM53 | H variable | `QuebecTax.lean` `lumpSum2` line 119 | `y.B1` → `y.F3` | +0 −0 | passes | passes | 0 of 78227 | 0 of 3582 | changes a value that the oracle never prints or calls: method 2, as HM42: $138.80 becomes $70.00 |
| FM00 | F rounding | `QuebecTax.lean` `H` line 77 | `roundDiv` → `Int.fdiv` | +144 −144 | passes | passes | not run | not run | vector drift or a later CI step rejects it |
| HM15 | H boundary | `Deduction.lean` `cppBaseText` line 287 | `≤` → `<` | +243 −241 | passes | passes | not run | not run | vector drift or a later CI step rejects it |
| HM20 | H dropped | `QuebecTax.lean` `pensionable` line 93 | `+ y.pay.adjPI` → `(removed)` | +22 −22 | passes | passes | not run | not run | vector drift or a later CI step rejects it |
| HM24 | H dropped | `QuebecTax.lean` `lumpSum1` line 152 | `- y.F3` → `(removed)` | +40 −32 | passes | passes | not run | not run | vector drift or a later CI step rejects it |
| HM28 | H dropped | `Quebec.lean` `bonusStep1` line 135 | `+ y.last` → `(removed)` | +26 −26 | passes | fails | not run | not run | vector drift or a later CI step rejects it |
| HM37 | H lesser | `Cumulative.lean` `cppBase` line 90 | `max` → `min` | +354 −354 | fails | fails | not run | not run | vector drift or a later CI step rejects it |
| HM50 | H variable | `QuebecTax.lean` `lump1Income` line 143 | `g.G1` → `g.F1` | +140 −130 | passes | passes | not run | not run | vector drift or a later CI step rejects it |
| HM55 | H variable | `Cumulative.lean` `annualPay` line 85 | `z.n` → `z.total` | +259 −259 | fails | passes | not run | not run | vector drift or a later CI step rejects it |
| HM59 | H variable | `Deduction.lean` `eiCreditBase` line 321 | `x.I` → `x.IEYTD` | +30 −30 | passes | passes | not run | not run | vector drift or a later CI step rejects it |

Of the 19 that pass every step:

| reading | seeds | which |
|---|---|---|
| **missed: answers change under the published rules** | 4 | HM14, HM26, HM45, HM52 |
| **missed: answers change under a calculator's rules** (`rules: pdoc` or `webras`) | 5 | FM09, HM12, HM17, HM19, HM21 |
| answers change only under a mix of departures that no named rule set uses | 4 | HM13, HM27, HM48, HM51 |
| changes a value that the oracle never prints or calls | 3 | HM25, HM42, HM53 |
| no effect on any answer | 3 | HM11, HM16, HM18 |

"Aimed requests" (`e4/settle_undetermined.py`, 3,582 requests) were written by hand after reading each of the ten formulas that the generated requests left undetermined, so they are a search by someone who knew where to look. HM11, HM42 and HM53 were in that run as a control.

Modules that failed in the first run, with the number of seeds: `TaxLean.Editions.Jan2024.Pdoc` 12, `TaxLean.Editions.Jan2025.Pdoc` 12, `TaxLean.Editions.Jan2026.Pdoc` 12, `TaxLean.Editions.Jan2027.Pdoc` 12, `TaxLean.Editions.Jul2025.Pdoc` 12, `TaxLean.Editions.Jul2026.Pdoc` 12, `TaxLean.Rules.QuebecTax` 3, `TaxLean.Editions.QuebecWebras` 3, `TaxLean.Editions.QuebecTax` 3, `TaxLean.Rules.Cumulative` 2, `TaxLean.Editions.Jul2026.Findings` 2, `TaxLean.Editions.Jan2024.Verified` 2, `TaxLean.Editions.Jan2025.Verified` 2, `TaxLean.Editions.Jan2026.Verified` 2, `TaxLean.Editions.Jan2027.Verified` 2, `TaxLean.Editions.Jul2025.Verified` 2, `TaxLean.Editions.Jul2026.Verified` 2, `TaxLean.Editions.Jan2027.Findings` 2, `TaxLean.Rules.Bonus` 1, `TaxLean.Editions.Employer` 1, `TaxLean.RL1` 1, `TaxLean.Rules.WorkersComp` 1, `TaxLean.Rules.Deduction` 1, `TaxLean.Rules.Annual` 1, `TaxLean.Rules.Territorial` 1

## E5. The same classes in a library that follows the reference (`payroll-ca-rs@8267752`)

239 of 239 seeds have a result.

`vectors`: the library's tests that read the reference's conformance vectors. `oracle`: 20,000 random requests compared with the reference's oracle, and the year-end comparisons. `own tests`: the library's unit and doc tests.

| seeded | seeds | does not compile | vectors | oracle | own tests | vectors or oracle | oracle alone | vectors alone | nothing |
|---|---|---|---|---|---|---|---|---|---|
| A stale | 129 | 0 | 114 | 109 | 21 | 121 | 7 | 12 | 8 |
| B digit | 10 | 0 | 9 | 9 | 3 | 9 | 0 | 0 | 1 |
| B shift | 10 | 0 | 9 | 10 | 1 | 10 | 1 | 0 | 0 |
| B swap | 10 | 0 | 9 | 9 | 2 | 9 | 0 | 0 | 1 |
| C neighbours swapped | 20 | 0 | 20 | 20 | 5 | 20 | 0 | 0 | 0 |
| F rounding | 10 | 0 | 9 | 10 | 2 | 10 | 1 | 0 | 0 |
| H boundary | 10 | 0 | 7 | 9 | 0 | 9 | 2 | 0 | 1 |
| H dropped | 10 | 0 | 7 | 10 | 1 | 10 | 3 | 0 | 0 |
| H lesser | 10 | 0 | 10 | 10 | 6 | 10 | 0 | 0 | 0 |
| H operator | 10 | 0 | 7 | 10 | 2 | 10 | 3 | 0 | 0 |
| H variable | 10 | 5 | 4 | 5 | 2 | 5 | 1 | 0 | 0 |
| **all** | 239 | 5 | 205 | 211 | 45 | 223 | 18 | 12 | 11 |

Seeds that every test passed:

| seed | kind | where | change |
|---|---|---|---|
| RA046 | A stale | `amounts.rs` line 1145 | `37_762_500` → `37_022_000` |
| RA062 | A stale | `amounts.rs` line 1183 | `19_890_200` → `19_386_100` |
| RA100 | A stale | `amounts.rs` line 1236 | `18_615_600` → `18_143_900` |
| RA116 | A stale | `amounts.rs` line 1273 | `5_595_000` → `5_453_200` |
| RB156 | B digit | `amounts.rs` line 1273 | `5_595_000` → `5595040` |
| RH194 | H boundary | `provinces.rs` `health_premium` line 25 | `<=` → `<` |
| RA071 | A stale | `amounts.rs` line 1196 | `23_071_000` → `22_334_000` |
| RA075 | A stale | `amounts.rs` line 1198 | `58_946_900` → `57_063_800` |
| RA077 | A stale | `amounts.rs` line 1199 | `117_893_800` → `114_127_500` |
| RA093 | A stale | `amounts.rs` line 1224 | `17_682_700` → `17_234_600` |
| RB133 | B swap | `amounts.rs` line 1159 | `19_040_500` → `19400500` |

