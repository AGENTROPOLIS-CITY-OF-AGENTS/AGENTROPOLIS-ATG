# ATG Profile: Parallel Primitives (P0 draft)

Status: PROPOSED. No parser or runtime changes.
Extends: capability-abi.md, kernel-spec-v0.1.md, ATG-PROFILE-COMPUTE-EXECUTION.md

## 1. Data primitives
| Primitive | Function | Status |
|---|---|---|
| MATRIX | 2D numerical data | proposed (P0 reference) |
| TENSOR | N-dimensional numerical data | proposed |
| TILE | Partition of a MATRIX/TENSOR workload | proposed |

## 2. Execution primitives
| Primitive | Function | Status |
|---|---|---|
| THREAD | Independent work item | proposed (P0 reference) |
| BLOCK | Group of THREADs | proposed |
| GRID | Hierarchy of BLOCKs | proposed |
| KERNEL | Bounded executable operation | proposed (P0 reference) |
| STREAM | Ordered execution queue | proposed |
| DAG | Dependency graph of KERNELs | proposed |
| CIRCUIT | Quantum operation set (simulator-first) | proposed (P5) |

## 3. Control and governance primitives
| Primitive | Function | Status |
|---|---|---|
| DELEGATE | Scoped agent assignment | proposed |
| QUANTIZE | Precision transformation | proposed |
| TORQUE | Adaptive resource optimization | proposed |
| VERIFY | Evidence validation | proposed |
| RECEIPT | Execution record | proposed (P0 reference) |

## 4. P0 CPU reference scope
MATRIX + THREAD + KERNEL + RECEIPT only. CPU-only. No GPU, QPU, or remote execution.

## 5. Deterministic escalation predicate (DELEGATE)
Escalate to HERMES only if any of:
- VERIFY fails N times (default N=2) on the same KERNEL
- Numerical diff vs reference kernel > declared tolerance
- No registered KERNEL matches the request (router miss)
- Task declares `requires_planning = true`

The predicate is evaluated by code, never by an LLM call.
On escalation, a failed-VERIFY receipt is returned to HERMES.

## 5a. Lean scope
Lean 4 proofs cover properties of the kernel spec only. They do not
establish that a given device or tool executed correctly. Runtime
RECEIPTs remain required.

## 6. Cost accounting (separate lines)
| Line | P0 target |
|---|---|
| Execution compute (CPU/WASM) | $0 additional |
| Inference (planning, verification, DELEGATE) | tracked, not assumed $0 |

## 7. Out of scope
Parser changes, new runtime, GPU/QPU adapters, measured savings claims.
