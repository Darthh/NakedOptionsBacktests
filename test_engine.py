"""Self-checks for the option model and the trade loop. python test_engine.py"""
import numpy as np

import engine as E

YEAR_MIN = 390 * 252  # tests price on a flat clock: tau in years of session minutes


def test_pricing():
    rng = np.random.default_rng(0)
    S = rng.uniform(400, 700, 2000)
    K = np.round(S + rng.uniform(-15, 15, 2000))
    tau, vol = rng.uniform(0, 390, 2000) / YEAR_MIN, rng.uniform(0.1, 0.6, 2000)
    c, p = E.option(1, S, K, tau, vol), E.option(-1, S, K, tau, vol)
    assert np.all(c >= np.maximum(S - K, 0) - 1e-9) and np.all(p >= np.maximum(K - S, 0) - 1e-9), "above intrinsic"
    assert np.allclose(c - p, S - K), "put-call parity at zero rates"
    assert np.isclose(E.option(1, 101.0, 100.0, 0.0, 0.2), 1.0) and np.isclose(E.option(-1, 101.0, 100.0, 0.0, 0.2), 0.0)
    t = 120 / YEAR_MIN
    # no strike arbitrage with the calibrated smile: calls cheapen as the strike rises, puts as it falls
    for tt in (10 / YEAR_MIN, t, 380 / YEAR_MIN):
        Ks = np.linspace(440, 560, 2401)
        assert np.all(np.diff(E.option(1, 500.0, Ks, tt, 0.25)) <= 1e-9)
        assert np.all(np.diff(E.option(-1, 500.0, Ks, tt, 0.25)) >= -1e-9)
    assert np.isclose(E.side_cost(E.Spec()), 0.014)
    assert E.legs_for(1, E.Spec()) == (1,) and E.legs_for(-1, E.Spec()) == (-1,)
    assert E.legs_for(1, E.Spec(sell=True)) == (-1,) and E.legs_for(-1, E.Spec(sell=True, pair=True)) == (1, -1)


def test_trades():
    from strategies import STRATEGIES
    by = {s.key: s for s in STRATEGIES}
    # bought: R never below -1, one position at a time, flat by the exit time, same day
    df = E.to_frame(E.run(by["N01"], start="2024-01-01", end="2024-12-31"))
    assert len(df) > 200 and (df["r"] >= -1 - 1e-12).all(), "a bought option loses at most 1R"
    assert np.allclose(df["risk"], df["value"] + E.side_cost(E.Spec()))
    x = df["exit_t"].dt.hour * 60 + df["exit_t"].dt.minute
    assert (x <= 15 * 60 + 55).all() and (df["exit_t"].dt.date == df["entry_t"].dt.date).all()
    assert (df["exit_t"].values[:-1] <= df["entry_t"].values[1:]).all(), "one position at a time"
    # bought with a bracket: exits at the levels or worse on a gap
    df = E.to_frame(E.run(by["N13"], start="2024-01-01", end="2024-06-30"))
    st = df[df["reason"] == "option stop"]
    assert len(st) and (st["exit_value"] <= 0.5 * st["value"] + 1e-9).all()
    tg = df[df["reason"] == "target"]
    assert len(tg) and (tg["exit_value"] >= 2 * tg["value"] - 1e-9).all()
    # sold: a stop exit loses at least 1R (exactly 1R unless it gapped), a win at most the credit
    for k in ("N15", "N17"):
        df = E.to_frame(E.run(by[k], start="2024-01-01", end="2024-12-31"))
        sp = by[k].spec
        cost = len(E.legs_for(1, sp)) * E.side_cost(sp)
        assert np.allclose(df["risk"], (sp.stop - 1) * df["value"] + 2 * cost)
        st = df[df["reason"] == "option stop"]
        assert len(st) and (st["r"] <= -1 + 1e-9).all() and np.isclose(st["r"].max(), -1)
        assert (df["r"] <= (df["value"] - cost) / df["risk"] + 1e-9).all(), "a sold option earns at most its credit"
        x = df["exit_t"].dt.hour * 60 + df["exit_t"].dt.minute
        assert (x <= 16 * 60).all()
    try:
        E.run(by["N15"], E.Spec(sell=True, stop=0.0))
        raise AssertionError("a sold option without a stop must be refused")
    except ValueError:
        pass


if __name__ == "__main__":
    test_pricing()
    print("pricing ok")
    if E.M1_FILE.exists():
        test_trades()
        print("trades ok")
