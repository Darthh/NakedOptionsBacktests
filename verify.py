"""Stress and luck tests for the top 5 strategies; writes results/verify.json (entries are replaced by key, so
`python verify.py N03` updates one). Run after run.py; with no keys, the top 5 in results.json.

  stress  : costs, volatility level, the smile and each wing, opening volatility, the strike, exit time
  luck    : 200 random-direction controls on the same entries, a weekly block bootstrap of the expectancy,
            the deflated Sharpe ratio (Bailey & Lopez de Prado) counting every variant tried: round 1's 20,
            round 2's searched variants (search.py) and round 3's strategies
"""
from __future__ import annotations

import json
import math
import sys
from contextlib import contextmanager
from dataclasses import replace
from statistics import NormalDist

import numpy as np
import pandas as pd

import engine as E
from run import FULL, OUT as RESULTS, YEAR1
from strategies import STRATEGIES

OUT = E.ROOT / "results" / "verify.json"
YEARS = (2024, 2025, 2026)
N_RANDOM = 200


@contextmanager
def model(**over):
    """Temporarily replace calibrated engine constants (SMILE_PUT, SMILE_CALL, ATM_M)."""
    old = {k: getattr(E, k) for k in over}
    for k, v in over.items():
        setattr(E, k, v)
    try:
        yield
    finally:
        for k, v in old.items():
            setattr(E, k, v)


def stress_rows(s) -> list[tuple[str, str, dict, dict]]:
    """(family, label, spec overrides, engine-constant overrides)"""
    sp = s.spec
    dear_open = dict(sorted({575: E.ATM_M[600] * 1.2, **E.ATM_M}.items()))
    return [
        ("costs", "$0.01 half spread, $0.40 fee per contract (base)", {}, {}),
        ("costs", "$0.02 half spread and $0.65 fee", dict(half_spread=0.02, fee=0.65), {}),
        ("costs", "$0.05 half spread and $0.65 fee (a fast market)", dict(half_spread=0.05, fee=0.65), {}),
        ("costs", "$0.005 half spread, $0.10 fee (low-cost broker)", dict(half_spread=0.005, fee=0.10), {}),
        ("volatility", "x 0.9", dict(iv_mult=0.9), {}),
        ("volatility", "x 1.1 (2024 one-day options sat 6% above 2026's)", dict(iv_mult=1.1), {}),
        ("volatility", "x 1.2", dict(iv_mult=1.2), {}),
        ("opening", "09:35 volatility 20% above the 10:00 level (no quotes before 10:00)", {}, dict(ATM_M=dear_open)),
        ("smile", "flat across strikes", dict(smile=0.0), {}),
        ("smile", "1.5 x the calibrated smile", dict(smile=1.5), {}),
        ("put wing", "c = 0.06, as 1-day options at the close", {}, dict(SMILE_PUT=0.06)),
        ("call wing", "c = 0 (flat)", {}, dict(SMILE_CALL=0.0)),
        ("strike", f"{sp.offset - 0.25:+g} expected moves", dict(offset=sp.offset - 0.25), {}),
        ("strike", f"{sp.offset:+g} (base)", {}, {}),
        ("strike", f"{sp.offset + 0.25:+g}", dict(offset=sp.offset + 0.25), {}),
        ("exit", f"{sp.exit_time} (base)", {}, {}),
        *[("exit", t, dict(exit_time=t), {}) for t in ("15:00", "15:30", "15:55") if t != sp.exit_time],
    ]


def summary(res: dict) -> dict:
    full = E.stats(res, *FULL)
    out = dict(net_r=round(full["net_r"], 2), trades=full["trades"], pf=round(full["pf"] or 0, 3),
               max_dd=round(full["max_dd"], 2), max_open=full.get("max_open"))
    for y in YEARS:
        out[str(y)] = round(E.stats(res, f"{y}-01-01", f"{y}-12-31")["net_r"], 2)
    return out


def weekly_bootstrap(df: pd.DataFrame, n: int = 10_000, seed: int = 7) -> dict:
    wk = df.groupby(df["entry_t"].dt.to_period("W-FRI"))["r"].agg(["sum", "count"])
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(wk), size=(n, len(wk)))
    exp = wk["sum"].values[idx].sum(1) / wk["count"].values[idx].sum(1)
    return dict(lo=round(float(np.percentile(exp, 2.5)), 4), hi=round(float(np.percentile(exp, 97.5)), 4),
                weeks=int(len(wk)))


def deflated_sharpe(r: np.ndarray, sr_all: np.ndarray, trials: int) -> float:
    """Bailey & Lopez de Prado (2014): probability the true Sharpe is above the best of `trials` lucky ones."""
    nd, g = NormalDist(), 0.5772156649
    sr = r.mean() / r.std()
    z = pd.Series(r)
    skew, kurt = float(z.skew()), float(z.kurt()) + 3.0
    sr0 = math.sqrt(sr_all.var()) * ((1 - g) * nd.inv_cdf(1 - 1 / trials) + g * nd.inv_cdf(1 - 1 / (trials * math.e)))
    return nd.cdf((sr - sr0) * math.sqrt(len(r) - 1) / math.sqrt(1 - skew * sr + (kurt - 1) / 4 * sr ** 2))


def session_r(res: dict, start: str, end: str) -> np.ndarray:
    s = E.daily_r(res)
    return s[(s.index >= start) & (s.index <= end)].values


def verify(s, sr_all: np.ndarray, n_tried: int) -> dict:
    res = E.run(s, start=FULL[0], end=FULL[1])
    df = E.to_frame(res)
    df["year"], df["kind"] = df["entry_t"].dt.year, np.where(df["side"] > 0, "calls", "puts")
    out = dict(key=s.key, base=summary(res),
               by_side={k: {str(y): round(v, 2) for y, v in g.groupby("year")["r"].sum().items()}
                        for k, g in df.groupby("kind")},
               without_top5=round(float(df["r"].sum() - df["r"].nlargest(5).sum()), 2),
               without_top20=round(float(df["r"].sum() - df["r"].nlargest(20).sum()), 2))
    rows = []
    for fam, label, over, const in stress_rows(s):
        with model(**const):
            rows.append(dict(family=fam, label=label, **summary(E.run(s, replace(s.spec, **over), *FULL, keep_paths=False))))
    out["stress"] = rows
    rand = np.array([E.stats(E.run(s, replace(s.spec, random_seed=i), *FULL, keep_paths=False))["net_r"]
                     for i in range(N_RANDOM)])
    out["random"] = dict(n=N_RANDOM, at_or_above=int((rand >= out["base"]["net_r"]).sum()),
                         median=round(float(np.median(rand)), 2), p5=round(float(np.percentile(rand, 5)), 2),
                         p95=round(float(np.percentile(rand, 95)), 2), values=[round(float(x), 2) for x in rand])
    out["bootstrap"] = dict(full=weekly_bootstrap(df), out_of_sample=weekly_bootstrap(df[df["year"] >= 2025]))
    r_full = session_r(res, *FULL)
    out["deflated_sharpe"] = {str(n): round(deflated_sharpe(r_full, sr_all, n), 3) for n in (n_tried, 200)}
    out["sharpe_per_session"] = round(float(r_full.mean() / r_full.std()), 4)
    return out


def main(keys: list[str]) -> None:
    keys = keys or json.loads(RESULTS.read_text())["meta"]["top"]
    # trial Sharpes: every strategy kept, on the one year all of them saw (the searched variants' spread is taken
    # to be the same: shortcut, re-run the search log's variants here if the deflated Sharpe ever decides a pick)
    sr_all = np.array([(lambda x: x.mean() / x.std())(session_r(E.run(t, start=YEAR1[0], end=YEAR1[1],
                                                                       keep_paths=False), *YEAR1)) for t in STRATEGIES])
    done = {o["key"]: o for o in json.loads(OUT.read_text())} if OUT.exists() else {}
    for s in (t for t in STRATEGIES if t.key in keys):
        meta = json.loads(RESULTS.read_text())["meta"]
        o = done[s.key] = verify(s, sr_all, meta["trials"])
        print(json.dumps({k: v for k, v in o.items() if k not in ("stress", "random")} | dict(
            random={k: v for k, v in o["random"].items() if k != "values"}), indent=1))
        for r in o["stress"]:
            print(f"  {r['family']:10s} {r['label']:66s} {r['net_r']:+7.1f}R  2024 {r['2024']:+6.1f}  "
                  f"2025 {r['2025']:+6.1f}  2026 {r['2026']:+6.1f}  PF {r['pf']:.2f}", flush=True)
    top = json.loads(RESULTS.read_text())["meta"]["top"]
    OUT.write_text(json.dumps([done[k] for k in top if k in done], indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
