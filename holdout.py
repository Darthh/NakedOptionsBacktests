"""The hold-out: the top 5 on January 2020 - December 2023, sessions no test or search looked at before they were
picked. Writes results/holdout.json. Run after run.py:  python holdout.py

Same engine, rules and option model. The model's level was fitted on 2025-2026 quotes; earlier years get it
through VXN, so a year whose options sat dearer or cheaper against VXN is mispriced by that much.
"""
from __future__ import annotations

import json

import engine as E
from run import OUT as RESULTS
from strategies import STRATEGIES

HOLD = ("2020-01-01", "2023-12-31")  # 2019 dropped in round 7, at the user's request
OUT = E.ROOT / "results" / "holdout.json"


def main() -> None:
    top = json.loads(RESULTS.read_text())["meta"]["top"]
    d = E.load()
    days = d["days"][d["tradable"]]
    rows = []
    for s in (t for t in STRATEGIES if t.key in top):
        res = E.run(s, start=HOLD[0], end=HOLD[1], keep_paths=True)
        st = E.stats(res)
        row = dict(key=s.key, net_r=round(st["net_r"], 2), trades=st["trades"], pf=st["pf"] and round(st["pf"], 3),
                   max_dd=round(st["max_dd"], 2), yearly={str(y): round(v, 2) for y, v in E.yearly(res).items()})
        rows.append(row)
        print(f"{s.key} 2020-2023 {row['net_r']:+.1f}R over {row['trades']} trades, PF {row['pf']}, "
              f"max DD {row['max_dd']:.1f}R  " + " ".join(f"{y}:{v:+.1f}" for y, v in row["yearly"].items()))
    sessions = int(((days >= HOLD[0]) & (days <= HOLD[1])).sum())
    OUT.write_text(json.dumps(dict(period=HOLD, sessions=sessions, strategies=rows), indent=1))


if __name__ == "__main__":
    main()
