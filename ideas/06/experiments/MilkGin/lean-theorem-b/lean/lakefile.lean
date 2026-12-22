import Lake
open Lake DSL
package «lean-theorem-b»

@[default_target]
lean_lib TheoremB where
  roots := #[`Core, `Upper, `Lower, `Main]

require mathlib from git
  "https://github.com/leanprover-community/mathlib4.git" @ "v4.8.0"
