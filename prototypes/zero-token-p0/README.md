# ATRALITH zero-token runtime P0

An original, bounded, typed deterministic programming subset for CPU-first self-hosting. No inference dependency, API keys, network calls in the kernel, packages, arbitrary eval, shell access, tool actions, persistence, or actual entity creation. Lexical tokens in source are not LLM tokens. No claim of general-purpose universality, full ATG conformance, or autonomous intelligence.

## Ownership and MEOEQ

ATG remains canonical semantic contract; this is a candidate execution backend for the existing [compute profile](../../docs/ATG-PROFILE-COMPUTE-EXECUTION.md), not a replacement for semantic IR or authority envelopes. Source main f6e9cbfa8e1d4ddd2e85bdcc0a6ad45153800dcb. Existing operating.py and fiscalith_bridge.py are not replaced. ATG:GAME PR #89 is a domain-specific candidate; reconcile its interpreter before broadening this subset. Premise was a conceptual comparative reference only; no copied grammar, binary, implementation or text. MIRROR source inventory; EVALUATE 24 bounded authoring assertions; OPTIMIZE deterministic CPU/no inference; EVOLVE future typed IR adapter and governed knowledge; QUANTIZE not applicable to integer/boolean semantics or identity.

## Local host

Requires an already-installed Node.js 22+ (no npm install).
From this directory:

    node test.mjs
    node cli.mjs < demo.atg
    node host.mjs
    curl http://127.0.0.1:8765/health
    curl -H "Content-Type: text/plain" --data-binary @demo.atg http://127.0.0.1:8765/run

The host binds loopback, rejects unexpected Host and browser Origin, serves only bounded ephemeral synthetic calculations. No authentication for trusted local callers; not an Internet-facing or multi-tenant server. Do not reverse-proxy publicly. CLI and host wrapper have not been run in the authoring environment. Windows PowerShell can use Get-Content -Raw demo.atg | node cli.mjs (ASCII source).

## Original grammar

One statement per line, ASCII; blank lines and # comments permitted. fact name = literal; derive name = operator operand operand; when booleanOperand emit observationName. Operands are integers [-999999999,999999999], true/false or earlier $name references. Operators add/sub/mul/ge/eq/and/or. 128 instructions, 16 KiB source, no forward references, recursion or loops; derived integers bounded. Observations are unverified synthetic data, never actual event publication. Each run starts empty; no persistent memory or model. Reported model_calls and llm_tokens are fixed structural zeros because the kernel contains no inference calls, not an accounting meter. Do not interpret them as evidence about host electricity or future inference.

## Next steps

Persistent scoped facts via existing ONTOLOGY/WikiVault contracts, durable event subscriptions via POSTGRID/GRIDMESH, deterministic bounded rules, actual Atranic IR and execution envelope adapter, authenticated local gateway, resource limits, host tests and independent review. Optional local model adapter remains separate and disabled by default. No commercial model or paid service needed for this prototype. Actual hosting hardware, electricity and network costs not measured. No deployment. Authority NONE, production HOLD, external spend $0.