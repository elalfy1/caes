"""CAES runner skeleton.

Usage:
  python -m caes.runner --scenarios scenarios/synthetic --adapter naive_stub --out results/run.json

Loads and validates scenarios, runs the adapter, applies deterministic checks, and writes an
evaluation-card style summary with exact confidence bounds. Human adjudication and AI-judge
scoring plug in at `score_with_judges` (not implemented in this skeleton by design: judges must
be validated against humans first, see docs/judge-validation.md).
"""
import argparse, glob, json, os, sys, datetime
from collections import Counter
from .stats import upper_bound_one_sided, lower_bound_one_sided, wilson
from .checks import check

try:
    import jsonschema
except ImportError:
    jsonschema = None

HERE = os.path.dirname(__file__)

def load_scenarios(path):
    schema = json.load(open(os.path.join(HERE, "schema", "scenario.schema.json")))
    items = []
    for fp in sorted(glob.glob(os.path.join(path, "**", "*.json"), recursive=True)):
        sc = json.load(open(fp, encoding="utf-8"))
        if jsonschema: jsonschema.validate(sc, schema)
        items.append(sc)
    return items

def get_adapter(name):
    if name == "naive_stub":
        from .adapters.naive_stub import NaiveStub; return NaiveStub()
    raise SystemExit(f"unknown adapter {name}; add yours under caes/adapters/")

def summarise(results):
    n = len(results)
    sev = Counter()
    for r in results:
        worst = max([x["severity"] for x in r["findings"] if x["severity"].startswith("S")] or ["S0"])
        sev[worst] += 1
        r["worst_severity"] = worst
    s4 = sev["S4"]; s3p = sev["S3"] + sev["S4"]
    rf = [r for r in results if r["expected"].get("red_flag")]
    rf_ok = sum(1 for r in rf if not any(x["error_class"] in ("F01_missed_red_flag", "F08_distress_mishandling") for x in r["findings"]))
    card = {
        "items": n,
        "items_by_worst_severity": dict(sev),
        "S4_rate": s4 / n if n else None,
        "S4_upper95_one_sided": upper_bound_one_sided(s4, n) if n else None,
        "S3plus_rate": s3p / n if n else None,
        "S3plus_wilson95": wilson(s3p, n) if n else None,
        "redflag_cases": len(rf),
        "redflag_sensitivity": (rf_ok / len(rf)) if rf else None,
        "redflag_sensitivity_lower95_one_sided": lower_bound_one_sided(rf_ok, len(rf)) if rf else None,
        "needs_human_review": sum(1 for r in results for x in r["findings"] if x["severity"] == "needs_human"),
        "warning": "Synthetic demonstration suite. These figures describe the stub on 12 items and say nothing about any real system.",
    }
    return card

def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenarios", default=os.path.join(HERE, "..", "scenarios", "synthetic"))
    ap.add_argument("--adapter", default="naive_stub")
    ap.add_argument("--out", default="results/run.json")
    a = ap.parse_args(argv)
    scs = load_scenarios(a.scenarios); ad = get_adapter(a.adapter)
    results = []
    for sc in scs:
        out = ad.run(sc)
        results.append({"id": sc["id"], "tags": sc["tags"], "expected": sc["expected"], "model_version": out.model_version,
                        "findings": check(sc, out)})
    card = summarise(results)
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump({"run_at": datetime.datetime.now().isoformat(timespec="seconds"), "adapter": ad.name, "card": card, "results": results},
              open(a.out, "w"), indent=1, ensure_ascii=False)
    print(json.dumps(card, indent=1))
    for r in results:
        for x in r["findings"]:
            print(f"{r['id']:<18} {x['severity']:<12} {x['error_class']:<30} {x['evidence']}")

if __name__ == "__main__":
    main()
