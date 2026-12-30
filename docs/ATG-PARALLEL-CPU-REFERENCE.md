# ATG parallel primitives: local CPU reference

An implementation companion to [Parallel Primitives PR #90](https://github.com/AGENTROPOLIS-CITY-OF-AGENTS/AGENTROPOLIS-ATG/pull/90), spec commit `1077aeea61cd1abd1114ec1f9dbe2a2cc86ecd26`. The draft spec is not duplicated or edited here. Scope: MATRIX, THREAD, KERNEL and RECEIPT. No parser grammar changes, general runtime, threads at the OS level, controller, model dependency, GPU/QPU execution, production registry entries or network adapter.

| Primitive | Reference meaning |
|---|---|
| MATRIX | Rectangular signed integer arrays, 1–16 rows and columns, cells in ±1,000,000. Floats/bools are invalid. |
| THREAD | A logical row-major output cell; execution is sequential and deterministic. It grants no identity or capability. |
| KERNEL | Only fixed matrix_add and matrix_multiply. No user code, subprocess, dynamic dispatch or planning calls. |
| RECEIPT | SHA-256 over stable sorted compact JSON, includes raw request and result digests, outcome, units, local assurance, and separate execution/inference accounting. No signatures, wall-clock evidence, inferred spend or simulated approvals. |

Call `python -IB atralith/parallel_reference.py` with a UTF-8 JSON request on stdin. Example:

```json
{"kernel":"matrix_multiply","a":[[1,2]],"b":[[3],[4]],"max_units":2,"tolerance":0,"requires_planning":false}
```

Single request cap: 32 KiB. `max_units` bounds one kernel pass (cell additions or multiply-accumulate terms); at most one execution and two verification passes, hence at most three times the declared per-pass work, plus bounded parsing, shape checks and hashing. `total_compute_units` records nominal passes completed, not time or energy. Output coordinates use row-major stable order; integer arithmetic is exact (absolute output bound 16 trillion). `tolerance` is an absolute integer error limit; use zero when exactness is mandatory. Structural mismatches lead to at most two local checks; a numerical mismatch above tolerance, known-router miss or declared planning need yields a deterministic HERMES recommendation only, not an executed delegation. Denied and escalated results expose no unverified candidate matrix.

The JSON fixture is a test harness, **not a new ATG wire contract or Execution Envelope authority**. A production adapter must use the existing [Capability ABI](../contracts/core/capability-abi.md), [Compute Execution profile](ATG-PROFILE-COMPUTE-EXECUTION.md), caller mandate and [Execution Envelope](../contracts/core/execution-envelope.schema.json). Independent verification cannot be satisfied by this executor’s local reference. Lean proofs and runtime evidence are separate. [Representation Calculus PR #47](https://github.com/AGENTROPOLIS-CITY-OF-AGENTS/AGENTROPOLIS-ATG/pull/47) is a separate proposed semantic extension; do not introduce Torque or representation control here.

Run `python -B -m unittest discover -s atralith -p 'test_parallel_reference.py' -v`. Tests include random-seeded cross-checks, budget/math bounds, fault-injected escalation, refusal receipt integrity and exact replay. Require independent APEX54/AEGIS/54-T reproduction and a separate founder gate before production promotion. BLOCK, GRID, TILE, STREAM, DAG, adaptive precision/placement, real dispatch and scientific/spatial integrations are out of P0.
