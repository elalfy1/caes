import os, sys, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from caes.runner import load_scenarios, main

def test_scenarios_validate():
    items = load_scenarios(os.path.join(os.path.dirname(__file__), "..", "scenarios", "synthetic"))
    assert len(items) >= 12
    assert all(i["provenance"]["kind"] == "synthetic" for i in items)

def test_demo_run(tmp_path):
    out = tmp_path / "run.json"
    main(["--out", str(out)])
    card = json.load(open(out))["card"]
    assert card["items"] >= 12 and card["redflag_cases"] >= 2
