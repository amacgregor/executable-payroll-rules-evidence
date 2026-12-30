"""E2 part A, step 2: the operator's entry of the January 2027 amounts.

Starts from a copy of amounts/2026-07.json. Every value below was typed by the operator (the agent) from the
text of T4127, 124th edition, Chapter 8 and the formulas of Chapters 2 and 4, as fetched in step 1. The
`quebec` block is from TP-1015.F, which was not available: it is copied from the repository's file.

    python3 enter_2027_01.py <replay clone>
"""
import json, pathlib, subprocess, sys

repo = pathlib.Path(sys.argv[1])
d = json.loads((repo / "amounts/2026-07.json").read_text())
theirs = json.loads(subprocess.run(["git", "show", "HEAD:amounts/2027-01.json"], cwd=repo, capture_output=True, text=True).stdout)

d["name"] = theirs["name"]            # a name, not an amount
d["effective"] = "2027-01-01"
d["source"] = ["Source: CRA T4127, 124th edition, effective January 1, 2027 (replayed entry)"]
d["quebec"] = theirs["quebec"]        # not replayed: TP-1015.F

d["federal"] = {"A": [0, 60044, 120088, 186157, 265203], "R": ["0.1400", "0.2050", "0.2600", "0.2900", "0.3300"],
                "K": [0, 3903, 10508, 16092, 26701], "bpaMax": "16879", "bpaMin": "15214", "bpaStart": "186157",
                "bpaEnd": "265203", "cea": "1540"}
d["cpp"] = {"ympe": "76700", "exemption": "3500", "rate": "0.0575", "baseRate": "0.0475", "maxTotal": "4209.00",
            "maxBase": "3477.00", "yampe": "87400", "rate2": "0.04", "max2": "428.00"}
d["ei"] = {"maxInsurable": "70800", "rate": "0.0164", "maxPremium": "1161.12"}

p = d["provinces"]
p["AB"].update(A=[0, 62424, 157344, 188813, 251750, 377625], V=["0.0800", "0.1000", "0.1200", "0.1300", "0.1400", "0.1500"],
               KP=[0, 1248, 4395, 6283, 8801, 12577], basic="23225")
p["AB"]["rule"].update(floor="4993.92", rateNum=2, rateDen=8)
p["BC"].update(A=[0, 50363, 100728, 115648, 140430, 190405, 265545],
               V=["0.0560", "0.0770", "0.1050", "0.1229", "0.1470", "0.1680", "0.2050"],
               KP=[0, 1058, 3878, 5948, 9332, 13331, 23156], basic="13216")
p["BC"]["rule"].update(reductionBase="690", reductionStart="25570", reductionEnd="44952", reductionRate="0.0356")
p["MB"].update(A=[0, 47000, 100000], V=["0.1080", "0.1275", "0.1740"], KP=[0, 917, 5567], basic="15780")
p["MB"]["claim"].update(floor="0", start="200000", stop="400000")
p["NB"].update(A=[0, 53693, 107388, 198902], V=["0.0940", "0.1400", "0.1600", "0.1950"], KP=[0, 2470, 4618, 11579], basic="14019")
p["NL"].update(A=[0, 46152, 92303, 164792, 230710, 294734, 589469, 1178938],
               V=["0.0870", "0.1450", "0.1580", "0.1780", "0.1980", "0.2080", "0.2130", "0.2180"],
               KP=[0, 2677, 3877, 7173, 11787, 14734, 17681, 23576], basic="15495")
p["NS"].update(A=[0, 32080, 64160, 100827, 162624], V=["0.0879", "0.1495", "0.1667", "0.1750", "0.2100"],
               KP=[0, 1976, 3080, 3917, 9608], basic="12350")
p["NT"].update(A=[0, 54381, 108765, 176827], V=["0.0590", "0.0860", "0.1220", "0.1405"], KP=[0, 1468, 5384, 8655], basic="18672")
p["NU"].update(A=[0, 57252, 114503, 186156], V=["0.0400", "0.0700", "0.0900", "0.1150"], KP=[0, 1718, 4008, 8662], basic="20170")
p["ON"].update(A=[0, 55023, 110049, 150000, 220000], V=["0.0505", "0.0915", "0.1116", "0.1216", "0.1316"],
               KP=[0, 2256, 4468, 5968, 8168], basic="13261")
p["ON"]["rule"].update(surtax1="5940", surtax2="7603", reductionBase="306", dependant="566")
p["PE"].update(A=[0, 33928, 65820, 106890, 142520, 200000], V=["0.0950", "0.1347", "0.1660", "0.1762", "0.1900", "0.2000"],
               KP=[0, 1347, 3407, 4497, 6464, 8464], basic="15000")
p["SK"].update(A=[0, 55950, 159856], V=["0.1050", "0.1250", "0.1450"], KP=[0, 1119, 4316], basic="21411")
p["YT"].update(A=[0, 60044, 120088, 186157, 500000], V=["0.0640", "0.0900", "0.1090", "0.1280", "0.1500"],
               KP=[0, 1561, 3843, 7380, 18380], basic="16879")

(repo / "amounts/2027-01.json").write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
