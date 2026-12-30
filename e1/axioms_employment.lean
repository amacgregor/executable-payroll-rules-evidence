import Lean
import Employment
open Lean Elab Command

/-! E1: list every axiom that any theorem in the `Employment` library depends on.
Run from the repo root with `lake env lean <this file>`. -/

run_cmd do
  let env ← getEnv
  let thms : Array Name := env.constants.fold (init := #[]) fun acc c info =>
    match info with
    | ConstantInfo.thmInfo _ =>
      match env.getModuleIdxFor? c with
      | some i =>
        if (env.header.moduleNames[i.toNat]!).getRoot == `Employment then acc.push c else acc
      | none => acc
    | _ => acc
  let mut used : NameSet := {}
  for c in thms do
    for a in (← liftCoreM (collectAxioms c)) do
      used := used.insert a
  logInfo m!"theorems checked: {thms.size}; axioms used: {used.toList}"
