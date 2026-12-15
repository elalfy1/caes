# Lifecycle and gates

| Stage | Name | What runs | Who sees output | Exit gate (pre-registered) |
|---|---|---|---|---|
| 0 | Bench | Synthetic, consented and red-team suites; tool-fault injection | Evaluators only | G1: all gates for the target AL met on the bench suite; zero S4 on seeded red-flag items; judge validated |
| 1 | Shadow | Live inputs, consented; output hidden from care | Evaluators only | G2: S3+ and S4 bounds met on a random sample sized from `e1_sample_size.csv`; subgroup cells meet minimum n |
| 2 | Supervised live | 1 to 3 sites; every output reviewed before use; seeded probes | Clinicians and staff, with mandatory review | G3: gates met on adjudicated sample; consent and deletion audit at 100% on sample; no unresolved S4 incident |
| 3 | Scaled live | All sites in scope; stratified audit sampling; validated judge triages for human review | Clinicians and staff | G4: CUSUM in control for the pre-registered window; public evaluation card issued |
| 4 | Surveillance | Ongoing | All | Continuous: stop rules (below) |

## Stop rules
1. Any confirmed S4 error that reached an individual: suspend the affected feature at the affected sites within 24 hours, start root-cause analysis, return to Stage 1 for that feature.
2. Bernoulli CUSUM on audited S3+ indicator crosses h: freeze model and prompt changes, double audit sampling, and revert to last version that passed if not resolved in 10 working days.
3. Any model, prompt, retrieval or tool change outside the documented change protocol: treat as a new system, restart at Stage 1.
4. Consent or deletion audit finds a breach: pause recording at that site until fixed and re-audited.
