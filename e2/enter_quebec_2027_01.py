"""E2 part A, step 2, the Quebec amounts: typed by the operator (the agent) from the French guide
TP-1015.F (2027-01), pages 5 to 7 and the health services fund formula, and from T4127 Tables 8.2 to 8.8
for the amounts that T4127 prints for Quebec. Run after enter_2027_01.py.

    python3 enter_quebec_2027_01.py <replay clone>
"""
import json, pathlib, sys

path = pathlib.Path(sys.argv[1]) / "amounts/2027-01.json"
d = json.loads(path.read_text())
by_period = d["quebec"]["tax"]["workersByPeriod"]   # a switch, not an amount
d["quebec"] = {
    "qpp": {"rate": "0.0630", "baseRate": "0.0530", "maxTotal": "4611.60", "maxBase": "3879.60"},
    "ei": {"rate": "0.0129", "maxPremium": "913.32"},
    "qpip": {"maxInsurable": "106000", "rate": "0.00430", "maxPremium": "455.80", "employerRate": "0.00602", "employerMax": "638.12"},
    "hsf": {"upper": "7800000", "general": ["1.2662", "0.3838"], "primary": ["0.8074", "0.4426"], "public": "4.26"},
    "abatement": "0.165",
    "tax": {"source": "Revenu Québec TP-1015.F (2027-01), replayed entry", "A": [0, 56055, 112105, 136410],
            "T": ["0.14", "0.19", "0.24", "0.2575"], "K": [0, 2802, 8408, 10795], "basic": "19549", "workersMax": "1495",
            "workersByPeriod": by_period},
}
path.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
