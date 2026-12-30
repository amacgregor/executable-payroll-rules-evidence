import TaxLean.Rules.QuebecTax
import TaxLean.Editions
/-!
E4c follow-up 3: HM42 and HM53 change method 2 for a Quebec lump sum (`lump2Income`, `lumpSum2`).
Nothing in `Payroll.lean` or `Oracle.lean` calls method 2, so no request can show the change.
This file copies the two definitions with the seeded change and evaluates both versions.
Run in a built clone at the pinned commit: `lake env lean method2.lean`.
-/
namespace TaxLean.QuebecTax

/-- HM42: `(y.B1 - y.F4)` changed to `(y.B1 + y.F4)`. -/
def lump2IncomeHM42 (e : Edition) (c : Claims) (y : Bonus.Input) : Int :=
  max 0 (y.pay.P * (y.pay.I - y.pay.F - H e y.pay.P y.pay.I - CSA e y)
    + (y.B1 + y.F4) + (y.B - y.F3) - y.F5BYTD - CSB e y - c.J)

def lumpSum2HM42 (e : Edition) (c : Claims) (y : Bonus.Input) : Int :=
  if y.pay.P * y.pay.I + y.B1 + y.B ≤ e.quebec.basicAmount then flat y
  else max 0 (roundDiv (rateAt e.quebec.brackets (lump2IncomeHM42 e c y) * (y.B - y.F3 - CSB e y)) 10000)

/-- HM53: `y.B1` changed to `y.F3` in the test for the flat 7%. -/
def lumpSum2HM53 (e : Edition) (c : Claims) (y : Bonus.Input) : Int :=
  if y.pay.P * y.pay.I + y.F3 + y.B ≤ e.quebec.basicAmount then flat y
  else max 0 (roundDiv (rateAt e.quebec.brackets (lump2Income e c y) * (y.B - y.F3 - CSB e y)) 10000)

/-- $1,000 a week, a $4,000 lump sum now, $3,000 of earlier lump sums with $3,000 deducted from them. -/
def a : Bonus.Input := { pay := { province := .ON, P := 52, I := 100000, TC := 0, TCP := 0 }, B := 400000, B1 := 300000, F4 := 300000 }
/-- $1,000 a month, a $1,000 lump sum now, $8,000 of earlier lump sums. -/
def b : Bonus.Input := { pay := { province := .ON, P := 12, I := 100000, TC := 0, TCP := 0 }, B := 100000, B1 := 800000 }

#eval ("HM42 income, unchanged then changed", lump2Income jan2027 { E := 2183000 } a, lump2IncomeHM42 jan2027 { E := 2183000 } a)
#eval ("HM42 tax on the lump sum, unchanged then changed", lumpSum2 jan2027 { E := 2183000 } a, lumpSum2HM42 jan2027 { E := 2183000 } a)
#eval ("HM53 tax on the lump sum, unchanged then changed", lumpSum2 jan2027 { E := 2183000 } b, lumpSum2HM53 jan2027 { E := 2183000 } b)

end TaxLean.QuebecTax
