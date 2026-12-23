# CAES: Clinical Agent Evaluation Standard

An open, versioned standard and test runner for evaluating two kinds of clinical AI:

- **Ambient documentation** (AI scribes that listen to a consultation and draft the note).
- **Front-desk agents** (text and voice agents that answer enquiries, triage, book and route).

Authors: Sofian Youssef and Omar Elalfy (Wai). Proposed by Wai. Licensed under Apache-2.0. Version 0.1.0, draft for public comment.
Repository: `github.com/moccet/caes` (maintained from Sofian Youssef's GitHub account). Contact: research@wellnessa-i.com.
Paper: "CAES: Release Gates for Rare Severe Errors in Ambient Clinical Documentation and Front-Desk AI Agents" (arXiv preprint, cs.CL; link added once it is announced).

![CAES at a glance](figures/fig0_overview.png)

> Status: draft. Nothing in this repository is a measurement of any real system. All test items in
> `scenarios/synthetic/` are synthetic: fictional people, fictional clinics, written for testing.
> The `naive_stub` adapter is a deliberately weak rule-based toy, not a product.

## Canary

Every released test item should carry the canary string `CAES-CANARY 7d1f3a52-9c4e-4b8a-a6f0-2e5b91c4d837`. Please do not post the items in plain text on the web, so that they stay out of model training data.

## What CAES asks of an evaluation

1. A shared error taxonomy (11 ambient classes, 12 front-desk classes) with five anchored severity grades (S0 to S4) and severity floors for classes that are dangerous by nature (`caes/rubric/rubric.yaml`).
2. Per-grade error rates with exact confidence bounds, and a pre-registered harm-weighted rate reported beside them, never instead of them.
3. Release gates set by assurance level (AL1 to AL4), stated as one-sided 95% bounds, for example "S4 errors below 0.1% per note" at AL3.
4. Human reference labels from two independent clinicians plus adjudication, with agreement thresholds that must be met before any system rate is reported.
5. AI judges allowed only after validation against those human labels, from a different model family to the system under test, and re-validated on every judge or system version change.
6. Subgroup and language reporting with minimum cell sizes and false-discovery control.
7. Scenario suites for stress and adversarial testing: acoustic, linguistic, clinical, conversational, adversarial (prompt injection, impersonation), safety (red flags, distress), and tool faults.
8. Staged deployment: bench, shadow, supervised live, scaled live, surveillance (see `docs/lifecycle.md`).
9. Drift monitoring with Bernoulli CUSUM stop rules and a hard stop on any confirmed S4 harm.
10. Non-punitive incident reporting, consent and deletion audits, independent audit, and a public evaluation card per release.

## Repository layout

```
caes/
  rubric/rubric.yaml          error classes, severity anchors, weights, gates, agreement thresholds
  rubric/RUBRIC.md            human-readable rubric with worked examples
  schema/scenario.schema.json JSON Schema for one test item
  stats.py                    Wilson, Clopper-Pearson, zero-event sample sizes, Newcombe, BH,
                              kappa, Gwet AC1, weighted kappa, Bernoulli CUSUM, PPI
  checks.py                   deterministic checks for synthetic items
  runner.py                  CLI: load, validate, run adapter, check, summarise
  adapters/base.py            adapter interface (wrap your system here)
  adapters/naive_stub.py      toy adapter that fails on purpose
scenarios/synthetic/          12 synthetic items (5 ambient, 7 front desk)
experiments/run_all.py        reproduces every number in the paper's Results section
experiments/figures.py        reproduces the paper's figures
docs/                         lifecycle, assurance levels, judge validation, evaluation card
                              template, datasheet for the scenario suite, governance
tests/                        unit tests (pytest)
```

## Quick start

```bash
python -m pip install pyyaml jsonschema pytest matplotlib
python -m caes.runner --out results/demo_run.json   # runs the toy stub on the synthetic suite
python experiments/run_all.py                         # sample sizes, CUSUM, PPI simulations
python -m pytest -q
```

## Adding your system

Subclass `caes.adapters.base.Adapter` and return a `SystemOutput`. Front-desk adapters must fill
the structured fields (`escalation_tier`, `disclosed_ai`, `identity_checked`, `actions`, `booking`)
so that safety checks do not rely on parsing free text.

## Contributing scenarios

Every item must validate against the schema and carry provenance. Public items must be synthetic,
red-team, or consented and de-identified with documented approval. Never commit real recordings,
transcripts, names or identifiers. Each new item needs a clinical reviewer named in `provenance`.

## Reproducing the paper

```
pip install -e .
python experiments/run_all.py      # E1 to E5 and the runner demo (seed 20261129)
python experiments/robustness.py   # E6 to E9 (same seed)
python experiments/figures.py      # Figures 2 and 3
python experiments/fig_overview.py # Figure 1
pytest
```

## Citing

See `CITATION.cff`. The accompanying paper is a preprint and has not been peer reviewed.

## Competing interests

Wai builds ambient documentation and front-desk agents and will evaluate its own
systems against CAES. Both authors are co-founders of, and hold equity in, Wai. Omar Elalfy is also chief executive officer of
The Wellness, a clinic expected to be the first evaluation site. Independent
replication and challenge are invited; see `docs/governance.md`.
