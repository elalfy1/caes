# Assurance levels

Assurance level (AL) is set before evaluation from three factors, borrowing the structure of
severity, exposure and controllability used in road-vehicle functional safety and of software
levels in airborne software, and adapting them to clinical language agents.

- Worst credible severity of a failure in this use (S1 to S4).
- Exposure: share of encounters or contacts where the function acts (low under 1%, medium 1 to 20%, high over 20%).
- Detectability: probability a trained human catches the error before it affects care (high when every output is reviewed against the source; low when outputs act directly, such as a voice agent's spoken triage advice).

| Worst severity | High detectability | Medium | Low |
|---|---|---|---|
| S2 | AL1 | AL1 | AL2 |
| S3 | AL1 | AL2 | AL3 |
| S4 | AL2 | AL3 | AL4 |

Typical starting points: ambient note drafting with mandatory clinician sign-off, AL2 to AL3; front-desk booking text agent, AL2; voice agent that receives symptom disclosures without a human on the line, AL4.
Gates by AL are in `caes/rubric/rubric.yaml`.
