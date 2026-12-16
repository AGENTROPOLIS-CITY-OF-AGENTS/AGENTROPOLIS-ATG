# PoAg-54 — P0 integration requirements

Status: proposed integration contract; runtime activation HOLD. Authorized spend USD 0. This document does not implement or enable runtime behavior.

## Repository responsibility
Map PoAg-54 evidence to existing Semantic IR and execution envelopes without replacing ATG semantics. Bind exact action and result digests to the authenticated mission and authorized adapter.

## Cross-repository boundary
Proof of Agency is an evidence protocol, not authority. HERMES orchestrates; ENTITY54 and 54-T enforce scoped authority; ATG binds actions; APEX54 independently verifies; WikiVault preserves provenance. No evidence envelope, benchmark result, or provider assertion grants authority, admission, contribution credit, or settlement by itself.

## Acceptance criteria
- Reconcile existing canonical schemas and authority contracts before implementation.
- Test missing, expired, revoked, substituted and replayed authorization; test tampered evidence, verifier mismatch and crash/restart behavior as applicable.
- Require reviewed, reproducible implementation evidence and independent verification before activation. Offline synthetic fixture tests are not live evidence.
- No provider admission, firmware boot, paid infrastructure, autonomous spending or live settlement in this change.

## Upstream review
Public ontology specification: https://github.com/AGENTROPOLIS-CITY-OF-AGENTS/AGENTROPOLIS-ONTOLOGY/pull/43
