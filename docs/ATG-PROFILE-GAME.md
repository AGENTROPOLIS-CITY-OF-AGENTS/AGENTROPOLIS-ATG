# ATG:GAME — proposed domain profile v0.1

Extends ATG CORE; does not replace ATRALITH. Gaming District owns authoritative game rules; CREATOR owns portable media assets. This profile expresses design candidates, never live state or execution authority.

## Vocabulary
GAME:DESIGN, GAME:ENTITY, GAME:RULE, GAME:QUEST, GAME:WORLD, GAME:TEST, GAME:RECEIPT are proposed semantic tokens; no native glyph assignment or core envelope change is implied. P0 executable subset: GAME:DESIGN with integer state variables, guarded transitions and test vectors. Additional tokens are reserved design vocabulary, not implemented.

## QRAG / QRAR / STEM54 / EVOLVE54
Retrieve scoped, approved, versioned examples by task, ruleset, relevance and coverage. Exclude held-out benchmark inputs and production secrets. Zero-shot is the baseline; compare one-shot and few-shot on identical held-out inputs, model/config and budget. QRAG supplies evidence/example candidates; QRAR FIND → CALCULATE → ADJUST → RECORD is a proposed consumer mapping pending canonical QUANTUM54 reconciliation. Record example IDs, prompt version, model/config if available, test outcomes, cost/latency if measured, stop reason. Bound re-query to one; do not change authority or acceptance criteria during optimization. No quantum or quantization performance claim.

## P0 machine-readable design
```json
{"op":"GAME:DESIGN","id":"training","initial":{"score":0},"transitions":[{"id":"collect","guard":{"var":"score","eq":0},"effect":{"var":"score","add":1}}],"tests":[{"events":["collect"],"expect":{"score":1}}]}
```
Run the local reference validator with Python 3: `python -m unittest discover -s tests -p test_game_profile54.py`. It simulates a tiny integer-state subset, rejecting unknown fields, duplicate transitions, unknown variables, guard failures and failed test vectors. This is a candidate-only interpreter, not a game engine, ATG wire envelope, or authority verifier. Engine adapters, full grammar, registry integration and independently verified benchmark results are future work.

## Acceptance and authority
Mandatory deterministic tests, held-out evaluation and game-specific review precede promotion. APEX54/54-T/VERITY gate consequential actions. Never let generated examples mutate wallets, rank, live economy, production state or progression. No paid calls, deployment or publication from this profile.
