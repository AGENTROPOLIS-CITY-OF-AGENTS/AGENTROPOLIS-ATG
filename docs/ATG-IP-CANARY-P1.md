# ATG IP canary P1 — offline synthetic reference

Status: candidate, review required. Existing ATG IP, SIGNAL and VERIFY profiles govern.
No runtime activation, provider SDK, API key, network request, paid dependency, or execution permission.

## Evidence boundary

- A public artificial control is detected only as an exact UTF-8 byte line (LF delimiter).
- Missing or changed controls yield unknown, never clearance. Invalid inputs fail closed.
- SHA-256 identifies the supplied bytes; the unsigned observation digest supports
  reproducibility. Neither digest establishes authorship, custody, consent, signature,
  training use, or license infringement. A public control is trivially reproducible.
- All observations expressly deny execution authority, signature verification and
  proof of training use. Stronger contradictory evidence is never overridden.
- This is not a statistical watermark detector, a tracker, or a covert payload.
  No production artifacts or production marks are altered or published.
- The interface accepts only the synthetic-local provider. Real providers,
  including Anthropic, Claude, and OpenWork, are intentionally all rejected in
  this offline reference. This does not enforce an organization-wide egress policy.
- No raw payload or control appears in the returned observation. Keep any actual
  production canary selection and authorized evidence custody separately governed.

## Reproduce

From repository root, run:

    python -m unittest discover -s atralith -p 'test_ip_canary.py' -v
    python -O -m unittest discover -s atralith -p 'test_ip_canary.py' -v
    python -m unittest discover -s atralith -p 'test_*.py' -v

The checker is stdlib-only; the broader existing suite may have its own dependencies.

## Integration handoff

Hermes: inventory provider dependencies, SDK imports, locks, CI gates, credentials,
fallback routes, and actual egress endpoints across AGENTROPOLIS and Wire Chaos.
Replace required Anthropic/Claude dependencies with approved OpenWork Labs or
provider-neutral alternatives. Verify identity at the trusted route boundary;
deny unknown and unapproved routes. Do not treat a client-supplied provider label
as enforcement. Preserve original upstream licenses and notice files; no automatic
relicensing or allegation. Use synthetic fixtures and no live calls or spending.

Verity: independently reproduce the tests at the exact reviewed commit. Check
missing, duplicated, modified and adversarial controls; altered evidence,
scope boundaries and provider bypasses. Confirm the authority invariants and
review the existing SIGNAL/VERIFY profiles. For any later production
provenance process, require existing authorized signatures, timestamped
chain-of-custody records, independently reviewed control design and false-positive
assessment. Do not infer training or infringement from a match alone.
