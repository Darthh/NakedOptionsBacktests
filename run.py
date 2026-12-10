"""Run every strategy under the kill rule and write results/results.json.

  Year 1 (2024): each strategy gets one run. Under KILL_R (+100R; it was +25R until round 2) it is killed on the
                 spot: 2025-2026 are never run for it.
  Survivors    : run on January 2024 to November 2026 (2025 and 2026 are out of sample for N01-N20, not for the
                 round-2 picks N21-N24, which search.py chose on the whole window). The goal, as in
                 OptionsBacktests: at least +160R over the whole period with each of 2024, 2025 and 2026 positive.
                 Round 2's bar, the user's: at least +180R over the whole period with each year positive (first
                 +140R, then +140R every year, then raised to +180R).
  The top 5    : the survivors over the bar with every year positive, by net R, then the rest by net R;
                 verify.py, holdout.py and report.py go deeper on them.

python run.py            all strategies
python run.py N03 N04    only these (results.json keeps the others' last rows)
"""
from __future__ import annotations

import json
import sys
from dataclasses import asdict, fields
from pathlib import Path

import engine as E
from strategies import STRATEGIES

KILL_R, GOAL_R, TARGET_R = 100.0, 160.0, 180.0  # kill line raised from +25R at the user's request
GOAL_YEARS = (2024, 2025, 2026)  # each must end positive
YEAR1 = ("2024-01-01", "2024-12-31")
FULL = ("2024-01-01", "2026-11-30")
TOP = 5
OUT = Path(__file__).parent / "results" / "results.json"


def changed(spec: E.Spec) -> dict:
    """The spec fields that differ from the defaults."""
    base = E.Spec()
    return {f.name: getattr(spec, f.name) for f in fields(spec) if getattr(spec, f.name) != getattr(base, f.name)}


def kind(s) -> str:
    sp = s.spec if not s.members else s.members[0].spec
    return ("sold " if sp.sell else "bought ") + ("pair" if sp.pair else "single")


def evaluate(s) -> dict:
    row = dict(key=s.key, name=s.name, source=s.source, idea=s.idea, rules=s.rules, kind=kind(s),
               spec=changed(s.spec), params=s.params)
    row["year1"] = E.stats(E.run(s, start=YEAR1[0], end=YEAR1[1]))
    if row["year1"]["net_r"] < KILL_R:
        row["status"] = "killed"
        return row
    res = E.run(s, start=FULL[0], end=FULL[1])
    yearly = E.yearly(res)
    net = E.stats(res)["net_r"]
    every = all(yearly.get(y, 0.0) > 0 for y in GOAL_YEARS)
    status = (f"over +{TARGET_R:.0f}R, every year positive" if net >= TARGET_R and every else
              f"over +{TARGET_R:.0f}R" if net >= TARGET_R else "goal met" if net >= GOAL_R and every else
              "survived, short of goal")
    row.update(full=E.stats(res), yearly=yearly, status=status, round=1 if int(s.key[1:]) <= 20 else 2)
    return row


def main(keys: list[str]) -> None:
    old = {r["key"]: r for r in json.loads(OUT.read_text())["strategies"]} if OUT.exists() else {}
    rows = []
    for s in STRATEGIES:
        if keys and s.key not in keys:
            if s.key in old:
                rows.append(old[s.key])
            continue
        r = evaluate(s)
        rows.append(r)
        y = r["year1"]
        line = f"{s.key} {s.name}: 2024 {y['net_r']:+.1f}R over {y['trades']} trades -> {r['status']}"
        if "full" in r:
            line += f"; 2024-Nov 2026 {r['full']['net_r']:+.1f}R " + " ".join(f"{k}:{v:+.1f}" for k, v in r["yearly"].items())
        print(line, flush=True)
    bar = lambda r: r["full"]["net_r"] >= TARGET_R and all(r["yearly"].get(str(y), r["yearly"].get(y, 0)) > 0
                                                           for y in GOAL_YEARS)
    alive = sorted((r for r in rows if "full" in r), key=lambda r: (not bar(r), -r["full"]["net_r"]))
    d = E.load()
    tradable = d["days"][d["tradable"]]
    from search import logged
    meta = dict(kill_r=KILL_R, goal_r=GOAL_R, target_r=TARGET_R, goal_years=GOAL_YEARS, year1=YEAR1, full=FULL,
                tried=len(STRATEGIES), searched=len(logged()), round1=20,
                top=[r["key"] for r in alive[:TOP]], data_from=FULL[0],
                data_to=str(tradable[tradable <= FULL[1]][-1].date()), defaults=asdict(E.Spec()))
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(dict(meta=meta, strategies=rows), indent=1, default=float))
    print("top:", ", ".join(meta["top"]) or "none survived")


if __name__ == "__main__":
    main(sys.argv[1:])
