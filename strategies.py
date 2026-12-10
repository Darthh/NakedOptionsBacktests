"""Every strategy kept, in the order it was written, killed ones included.

Round 1 (N01-N20): written down, with their rules, parameters and option structure, before the first one ran. Each
gets one run on 2024; under the kill line (+25R then, +100R since round 2) it is killed and never run on
2025-2026, and no parameter is tuned to rescue it.

Round 2 (N21-N27): picked from a logged search of 77 variants (search.py, results/search.jsonl). N21-N24 are the
best of four families over +140R. Asked next for +140R with every year positive, two near misses were modified
(14 more variants) into N25-N26; N23's and N24's 2019-2023 results had been seen by then, but the change was chosen
on 2024-2026 alone. The bar then rose to +180R; N27 is the searched variant (ZP4) that clears it with every year
positive and shares no playbook with N21 or N25. No new variant was run for it. The search looked at January 2024 - November 2026, so 2025-2026 are not out of sample for round
2; holdout.py runs 2019-2023 on the picks once.

The signal families come from OptionsBacktests (github.com/Darthh/OptionsBacktests) and NasdaqBacktests
(github.com/Darthh/NasdaqBacktests); what changes here is the trade: one option bought or sold naked, not a spread.
"""
from __future__ import annotations

import warnings
from dataclasses import dataclass, field
from functools import lru_cache
from typing import Callable

import numpy as np
import pandas as pd

import engine as E
from engine import Spec


@dataclass(frozen=True)
class Strategy:
    key: str
    name: str
    idea: str        # why it might work
    rules: str       # what it does, exactly
    fn: Callable
    spec: Spec
    params: dict = field(default_factory=dict)
    members: tuple = ()  # a portfolio: these strategies trade side by side
    source: str = ""     # where the signal comes from

    def signals(self, d: dict, spec: Spec) -> dict:
        return self.fn(d, spec, **self.params)


# ---------------------------------------------------------------- signal families

@lru_cache(maxsize=8)
def _noise(lookback: int) -> np.ndarray:
    return E.noise_m(E.load(), lookback)


def _band(d, lookback=14, mult=1.0):
    """NasdaqBacktests' noise band: upper = max(O, P) x (1 + m), lower = min(O, P) x (1 - m)."""
    m = _noise(lookback) * mult
    return np.fmax(d["O"], d["P"])[:, None] * (1 + m), np.fmin(d["O"], d["P"])[:, None] * (1 - m)


def _empty(d):
    return np.zeros((len(d["days"]), E.SLOTS), bool)


def _slot(hhmm: str) -> int:
    return (E._minute(hhmm) - E.FIRST_SLOT) // 5


def noise_breakout(d, spec, ema=16, ema_slope_bars=3, breakout=8, er_period=20, er_min=0.40, lookback=14,
                   ema_exit=False):
    """NasdaqBacktests' entry, rule for rule: trend (EMA), breakout, efficiency ratio and the noise band. With
    ema_exit, an M5 close back through the EMA closes the trade."""
    c = pd.Series(d["c5"])
    ema_s = c.ewm(span=ema, adjust=False).mean().values
    ema_prev = np.r_[np.full(ema_slope_bars, np.nan), ema_s[:-ema_slope_bars]]
    er = np.abs(c.diff(er_period)).values / np.abs(c.diff()).rolling(er_period).sum().values
    hh = pd.Series(d["h5"]).rolling(breakout).max().shift(1).values
    ll = pd.Series(d["l5"]).rolling(breakout).min().shift(1).values
    g = lambda a: E.on_grid(d, a)
    close, J = d["C"], d["J"]
    upper, lower = _band(d, lookback)
    atr = g(d["atr5"])
    with np.errstate(invalid="ignore"):
        ok = (J >= 0) & (d["n5"][J.clip(min=0)] == 5) & E.in_window(spec)[None, :] & (atr > 0) & (g(er) > er_min)
        long = ok & (close > upper) & (close > g(hh)) & (close > g(ema_s)) & (g(ema_s) > g(ema_prev))
        short = ok & (close < lower) & (close < g(ll)) & (close < g(ema_s)) & (g(ema_s) < g(ema_prev))
        inside = (J >= 0) & (close >= lower) & (close <= upper)
        out = dict(long=long, short=short, inside=inside, atr=atr)
        if ema_exit:
            out.update(exit_long=(J >= 0) & (close < g(ema_s)), exit_short=(J >= 0) & (close > g(ema_s)))
    return out


HALF_HOURS = (E.FIRST_SLOT + 5 * np.arange(E.SLOTS)) % 30 == 0


def half_hour_noise(d, spec, lookback=14, band_exit=True):
    """Zarattini, Aziz & Barbon (2024), 'Beat the Market': at each half-hour mark, long above the noise area and
    short below it; out when a half-hour mark closes back inside it."""
    close, J = d["C"], d["J"]
    upper, lower = _band(d, lookback)
    half = HALF_HOURS[None, :] & (J >= 0)
    with np.errstate(invalid="ignore"):
        ok = half & E.in_window(spec)[None, :]
        out = dict(long=ok & (close > upper), short=ok & (close < lower), inside=half, atr=E.on_grid(d, d["atr5"]))
        if band_exit:
            out.update(exit_long=half & (close <= upper), exit_short=half & (close >= lower))
    return out


def opening_range(d, spec):
    """Zarattini & Aziz (2023), 'Can Day Trading Really Be Profitable?': trade the direction of the first 5-minute
    candle at 09:35, stop at the other end of that candle's range."""
    J = d["J"]
    first = (J[:, 0] >= 0) & (d["n5"][J[:, 0].clip(min=0)] == 5)
    o, c = d["O"], d["C"][:, 0]
    hi, lo = E.on_grid(d, d["h5"])[:, 0], E.on_grid(d, d["l5"])[:, 0]
    long, short = _empty(d), _empty(d)
    with np.errstate(invalid="ignore"):
        long[:, 0], short[:, 0] = first & (c > o), first & (c < o)  # a doji (close = open) is not traded
    stop = np.full(long.shape, np.nan)
    stop[:, 0] = np.where(long[:, 0], lo, hi)
    return dict(long=long, short=short, inside=_empty(d), atr=E.on_grid(d, d["atr5"]), stop=stop)


def close_momentum(d, spec, at="14:30", min_move=0.5):
    """Baltussen, Da, Lammers & Martens (2021): the day's move so far tends to continue into the close as dealers
    and leveraged ETFs hedge. Trade its direction at `at` when the move from the prior close exceeds `min_move`
    implied daily standard deviations (VXN / sqrt 252)."""
    k = _slot(at)
    move = d["C"][:, k] / d["P"] - 1
    sd = d["vol"] / np.sqrt(252)
    long, short = _empty(d), _empty(d)
    with np.errstate(invalid="ignore"):
        ok = (d["J"][:, k] >= 0) & np.isfinite(move) & np.isfinite(sd)
        long[:, k], short[:, k] = ok & (move > min_move * sd), ok & (move < -min_move * sd)
    return dict(long=long, short=short, inside=_empty(d), atr=E.on_grid(d, d["atr5"]))


def first_half_hour(d, spec):
    """Gao, Han, Li & Zhou (2018), 'Market intraday momentum': the first half hour's direction (09:30 open to the
    10:00 close) tends to carry through the session. Decided at 10:00."""
    k = _slot("10:00")
    c, o = d["C"][:, k], d["O"]
    long, short = _empty(d), _empty(d)
    with np.errstate(invalid="ignore"):
        ok = d["J"][:, k] >= 0
        long[:, k], short[:, k] = ok & (c > o), ok & (c < o)
    return dict(long=long, short=short, inside=_empty(d), atr=E.on_grid(d, d["atr5"]))


def reverse_general(d, spec, every=30, lookback=14, band_mult=1.0, morning="10:00", first="10:30", last="15:00",
                    anchor="open"):
    """OptionsBacktests' stop-and-reverse: at `morning`, the first half hour's direction; at marks `every` minutes
    apart from `first` to `last`, a close outside the noise band (`lookback` sessions, x band_mult) against the
    open trade closes it, and 5 minutes later a position opens that way (or opens one when flat). anchor="close"
    measures the morning from the prior session's close instead of the 09:30 open (Gao et al.'s definition)."""
    J, close = d["J"], d["C"]
    km = _slot(morning)
    upper, lower = _band(d, lookback, band_mult)
    slot_min = E.FIRST_SLOT + 5 * np.arange(E.SLOTS)
    marks = ((slot_min - 570) % every == 0) & (slot_min >= E._minute(first)) & (slot_min <= E._minute(last))
    long, short = _empty(d), _empty(d)
    with np.errstate(invalid="ignore"):
        up = (J >= 0) & marks[None, :] & (close > upper)
        down = (J >= 0) & marks[None, :] & (close < lower)
        go = (J[:, km] >= 0) & np.isfinite(close[:, km])
        drift = close[:, km] / (d["O"] if anchor == "open" else d["P"]) - 1
        long[:, km], short[:, km] = go & (drift > 0), go & (drift < 0)
        long[:, 1:] |= up[:, :-1]  # 5 minutes after the break
        short[:, 1:] |= down[:, :-1]
    return dict(long=long & ~short, short=short & ~long, inside=_empty(d), atr=E.on_grid(d, d["atr5"]),
                exit_long=down, exit_short=up)


def trend_sign(d, sma=20) -> np.ndarray:
    """+1 / -1 per session: prior close above / below the mean of the `sma` closes before it."""
    closes = pd.Series(d["C"][:, -1])
    return np.sign(d["P"] - closes.rolling(sma).mean().shift(1).values)


def morning_sign(d) -> np.ndarray:
    """+1 / -1 per session: the 10:00 close above / below the 09:30 open (known from 10:00 on)."""
    return np.sign(d["C"][:, _slot("10:00")] / d["O"] - 1)


def first_only(long, short):
    """Keep each session's first signal: one trade a day, decided by the first setup that qualifies."""
    first = np.argmax(long | short, axis=1)
    any_ = (long | short).any(axis=1)
    keep = np.zeros_like(long)
    keep[np.flatnonzero(any_), first[any_]] = True
    return long & keep, short & keep


def gap_and_go(d, spec, min_gap=0.5):
    """A gap of at least min_gap implied daily moves that the first half hour extends, in the daily trend's
    direction; decided at 10:00."""
    k = _slot("10:00")
    gap = (d["O"] / d["P"] - 1) / (d["vol"] / np.sqrt(252))
    m, t = morning_sign(d), trend_sign(d)
    long, short = _empty(d), _empty(d)
    with np.errstate(invalid="ignore"):
        ok = d["J"][:, k] >= 0
        long[:, k] = ok & (gap > min_gap) & (m > 0) & (t > 0)
        short[:, k] = ok & (gap < -min_gap) & (m < 0) & (t < 0)
    return dict(long=long, short=short, inside=_empty(d), atr=E.on_grid(d, d["atr5"]))


def held_trend(d, spec, marks=("11:30", "12:30", "13:30"), er_min=0.40, er_period=20):
    """Outside the noise band on the same side at three hourly marks, with ER20 above er_min at the last one:
    an established trend day, bought for its last two and a half hours."""
    upper, lower = _band(d)
    ks = [_slot(x) for x in marks]
    c = pd.Series(d["c5"])
    er = E.on_grid(d, (np.abs(c.diff(er_period)) / np.abs(c.diff()).rolling(er_period).sum()).values)
    long, short = _empty(d), _empty(d)
    with np.errstate(invalid="ignore"):
        last = ks[-1]
        long[:, last] = np.all([d["C"][:, k] > upper[:, k] for k in ks], axis=0) & (er[:, last] > er_min)
        short[:, last] = np.all([d["C"][:, k] < lower[:, k] for k in ks], axis=0) & (er[:, last] > er_min)
    return dict(long=long, short=short, inside=_empty(d), atr=E.on_grid(d, d["atr5"]))


def vol_expansion(d, spec, q_min=1.0, ema=16, slope=3):
    """A half-hour close beyond the noise band on a session that has already realised at least q_min times the
    variance VXN priced in by then, with EMA16 sloping the same way; first setup of the day."""
    hb = half_hour_noise(d, spec, band_exit=False)
    q = d["rv_q"][:, E.FIRST_SLOT + 5 * np.arange(E.SLOTS) - 570]
    e = pd.Series(d["c5"]).ewm(span=ema, adjust=False).mean().values
    up = E.on_grid(d, e) > E.on_grid(d, np.r_[np.full(slope, np.nan), e[:-slope]])
    down = E.on_grid(d, e) < E.on_grid(d, np.r_[np.full(slope, np.nan), e[:-slope]])
    with np.errstate(invalid="ignore"):
        long, short = first_only(hb["long"] & (q >= q_min) & up, hb["short"] & (q >= q_min) & down)
    return dict(long=long, short=short, inside=_empty(d), atr=hb["atr"])


def timed_entry(d, spec, at="10:00", inside_band=False, calm_days=0, q_min=0.0, q_max=np.inf):
    """One entry a session at `at`, for a call-and-put pair (the direction is ignored). Optional filters: the close
    is inside the noise band; VXN is below its median of the previous `calm_days` sessions; the variance realised
    since 09:30 is between q_min and q_max times what VXN's clock expected by then."""
    k = _slot(at)
    ok = (d["J"][:, k] >= 0) & np.isfinite(d["C"][:, k])
    with np.errstate(invalid="ignore"):
        if inside_band:
            upper, lower = _band(d)
            ok &= (d["C"][:, k] <= upper[:, k]) & (d["C"][:, k] >= lower[:, k])
        if calm_days:
            v = pd.Series(d["vol"])
            ok &= (v < v.rolling(calm_days).median().shift(1)).values
        q = d["rv_q"][:, E._minute(at) - 570]  # through the minute before `at`
        ok &= (q >= q_min) & (q <= q_max)
    long = _empty(d)
    long[:, k] = ok
    return dict(long=long, short=_empty(d), inside=_empty(d), atr=E.on_grid(d, d["atr5"]))


# ---------------------------------------------------------------- signal families added in the second round

SLOT_MIN = E.FIRST_SLOT + 5 * np.arange(E.SLOTS)  # minute of day at each slot's close


def _marks(every=30, first="10:00", last="15:00"):
    return ((SLOT_MIN - 570) % every == 0) & (SLOT_MIN >= E._minute(first)) & (SLOT_MIN <= E._minute(last))


def z_move(d) -> np.ndarray:
    """Standardised move since the open: ln(close / 09:30 open) over VXN's expected move to that time on the
    business variance clock. |z| = 1 is a one-standard-deviation morning by the options' own pricing."""
    elapsed = d["tau"][0] - d["tau"][SLOT_MIN - 570]
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.log(d["C"] / d["O"][:, None]) / (d["vol"][:, None] * np.sqrt(elapsed)[None, :])


def session_er(d) -> np.ndarray:
    """Kaufman's efficiency ratio of the session so far: |close - 09:30 open| over the path length of the M5
    closes since the open (1 = a straight line, 0 = back where it started)."""
    C = d["C"]
    path = pd.DataFrame(np.column_stack([d["O"], C])).ffill(axis=1).values  # a missing candle adds no step
    steps = np.abs(np.diff(path, axis=1))
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.abs(C - d["O"][:, None]) / np.nancumsum(steps, axis=1)


def zscore_momentum(d, spec, every=30, z_in=1.0, z_out=0.0, first="10:00", last="15:00", er_min=0.0):
    """Long when the standardised move since the open is above z_in at a mark (every `every` minutes), short below
    -z_in; out when it falls back through z_out. Optional: the session's efficiency ratio above er_min."""
    z, J = z_move(d), d["J"]
    mk = _marks(every, first, last)[None, :] & (J >= 0)
    er = session_er(d) if er_min else np.ones_like(z)
    with np.errstate(invalid="ignore"):
        long, short = mk & (z > z_in) & (er > er_min), mk & (z < -z_in) & (er > er_min)
        return dict(long=long, short=short, inside=mk & (np.abs(z) <= z_in), atr=E.on_grid(d, d["atr5"]),
                    exit_long=mk & (z < z_out), exit_short=mk & (z > -z_out))


def initial_balance(d, spec, ib="10:30", stop="mid", every=5):
    """Initial-balance breakout (Market Profile): the high and low of the M5 candles from 09:30 to `ib`; after it,
    a close above the high (below the low) at a mark `every` minutes apart is a long (short). The QQQ stop sits at
    the balance's midpoint (stop="mid"), its other end ("far") or nowhere ("none"). Re-arms back inside it."""
    k = _slot(ib)
    with warnings.catch_warnings():  # a session with no candles before `ib` gets NaN levels and no trades
        warnings.simplefilter("ignore", RuntimeWarning)
        H = np.nanmax(E.on_grid(d, d["h5"])[:, :k + 1], axis=1)[:, None]
        L = np.nanmin(E.on_grid(d, d["l5"])[:, :k + 1], axis=1)[:, None]
    J, C = d["J"], d["C"]
    mk = ((SLOT_MIN - 570) % every == 0)[None, :] & (np.arange(E.SLOTS) > k)[None, :] & (J >= 0) &         E.in_window(spec)[None, :]
    with np.errstate(invalid="ignore"):
        long, short = mk & (C > H), mk & (C < L)
        out = dict(long=long, short=short, inside=(J >= 0) & (C <= H) & (C >= L), atr=E.on_grid(d, d["atr5"]))
    if stop != "none":
        mid = (H + L) / 2
        lvl_long, lvl_short = (mid, mid) if stop == "mid" else (L, H)
        out["stop"] = np.where(long, lvl_long, np.where(short, lvl_short, np.nan))
    return out


def supertrend(d, spec, period=10, mult=3.0, open_entry=True):
    """Supertrend on M5 candles (overnight included): a band mult x ATR(period) around the candle's midpoint that
    only tightens, flipping the trend when a close crosses it. Each flip inside the window opens the new side and
    closes the old one; with open_entry, the trend at the window's first slot opens a trade too."""
    h, l, c = d["h5"], d["l5"], d["c5"]
    a = E.atr(d, period)
    mid = (h + l) / 2
    up_b, dn_b = mid - mult * a, mid + mult * a
    trend = np.ones(len(c), np.int8)
    lo_band, hi_band = up_b.copy(), dn_b.copy()
    for i in range(1, len(c)):  # shortcut: a plain loop over ~150k candles, well under a second
        if not np.isfinite(a[i]):
            continue
        lo_band[i] = max(up_b[i], lo_band[i - 1]) if c[i - 1] > lo_band[i - 1] else up_b[i]
        hi_band[i] = min(dn_b[i], hi_band[i - 1]) if c[i - 1] < hi_band[i - 1] else dn_b[i]
        t = trend[i - 1]
        trend[i] = 1 if (t == -1 and c[i] > hi_band[i - 1]) else -1 if (t == 1 and c[i] < lo_band[i - 1]) else t
    T = E.on_grid(d, trend.astype(float))
    prev = E.on_grid(d, np.r_[np.nan, trend[:-1]])  # the candle before each slot's
    win = E.in_window(spec)[None, :]
    first = np.zeros_like(win)
    first[0, np.argmax(win[0])] = open_entry
    with np.errstate(invalid="ignore"):
        flip_up, flip_dn = (T == 1) & (prev == -1), (T == -1) & (prev == 1)
        long = win & (flip_up | (first & (T == 1)))
        short = win & (flip_dn | (first & (T == -1)))
    return dict(long=long, short=short, inside=_empty(d), atr=E.on_grid(d, d["atr5"]),
                exit_long=flip_dn, exit_short=flip_up)


def trend_er_break(d, spec, every=30, er_min=0.3, lookback=14, band_mult=1.0, band_exit=False):
    """A half-hour close outside the noise band on a session whose efficiency ratio so far is above er_min: a
    trend day by both distance and straightness."""
    hb = half_hour_noise(d, spec, lookback=lookback, band_exit=band_exit)
    upper, lower = _band(d, lookback, band_mult)
    er = session_er(d)
    mk = _marks(every, "10:00", "15:00")[None, :] & (d["J"] >= 0)
    with np.errstate(invalid="ignore"):
        hb["long"] = mk & (d["C"] > upper) & (er > er_min) & E.in_window(spec)[None, :]
        hb["short"] = mk & (d["C"] < lower) & (er > er_min) & E.in_window(spec)[None, :]
    return hb


def last_half_hour(d, spec, at="15:30", need_first=True):
    """Gao, Han, Li & Zhou (2018): the first half hour's return (prior close to 10:00) and the 15:00-15:30 return
    both predict the last half hour. Trade at `at` when they agree (or the 15:00-15:30 sign alone)."""
    k, k0, kf = _slot(at), _slot("15:00"), _slot("10:00")
    a = np.sign(d["C"][:, kf] / d["P"] - 1)
    b = np.sign(d["C"][:, k] / d["C"][:, k0] - 1)
    long, short = _empty(d), _empty(d)
    with np.errstate(invalid="ignore"):
        ok = d["J"][:, k] >= 0
        long[:, k] = ok & (b > 0) & ((a > 0) | (not need_first))
        short[:, k] = ok & (b < 0) & ((a < 0) | (not need_first))
    return dict(long=long, short=short, inside=_empty(d), atr=E.on_grid(d, d["atr5"]))


def prior_day_break(d, spec, every=5):
    """A close above the previous full session's high (below its low) at a mark `every` minutes apart; re-arms
    after a close back inside the previous day's range."""
    hi, lo = E.on_grid(d, d["h5"]), E.on_grid(d, d["l5"])
    with np.errstate(invalid="ignore"):
        H = np.r_[np.nan, np.nanmax(hi, axis=1)[:-1]][:, None]
        L = np.r_[np.nan, np.nanmin(lo, axis=1)[:-1]][:, None]
    J, C = d["J"], d["C"]
    mk = ((SLOT_MIN - 570) % every == 0)[None, :] & (J >= 0) & E.in_window(spec)[None, :]
    with np.errstate(invalid="ignore"):
        return dict(long=mk & (C > H), short=mk & (C < L), inside=(J >= 0) & (C <= H) & (C >= L),
                    atr=E.on_grid(d, d["atr5"]))


def keltner(d, spec, ema=20, mult=2.0, mid_exit=True):
    """Keltner channel on M5 candles: EMA(ema) +- mult x ATR14. A close above the upper line is a long (below the
    lower a short); with mid_exit, a close back through the EMA closes it. Re-arms inside the channel."""
    c = pd.Series(d["c5"])
    e = c.ewm(span=ema, adjust=False).mean().values
    g = lambda a: E.on_grid(d, a)
    up, dn, mid = g(e + mult * d["atr5"]), g(e - mult * d["atr5"]), g(e)
    C, J = d["C"], d["J"]
    with np.errstate(invalid="ignore"):
        win = (J >= 0) & E.in_window(spec)[None, :]
        out = dict(long=win & (C > up), short=win & (C < dn), inside=(J >= 0) & (C <= up) & (C >= dn),
                   atr=g(d["atr5"]))
        if mid_exit:
            out.update(exit_long=(J >= 0) & (C < mid), exit_short=(J >= 0) & (C > mid))
    return out


def ema_cross(d, spec, fast=9, slow=21, every=5):
    """EMA(fast) crossing EMA(slow) on M5 candles, checked at marks `every` minutes apart: a cross up opens a
    long and closes a short, and the reverse. The first mark in the window opens the side the EMAs are on."""
    c = pd.Series(d["c5"])
    diff = E.on_grid(d, (c.ewm(span=fast, adjust=False).mean() - c.ewm(span=slow, adjust=False).mean()).values)
    mk = ((SLOT_MIN - 570) % every == 0)[None, :] & (d["J"] >= 0)
    side = np.sign(np.where(mk, diff, np.nan))
    side = pd.DataFrame(side).ffill(axis=1).values
    prev = np.column_stack([np.full(len(side), np.nan), side[:, :-1]])
    win = E.in_window(spec)
    first = np.zeros(E.SLOTS, bool)
    first[np.argmax(win & ((SLOT_MIN - 570) % every == 0))] = True
    with np.errstate(invalid="ignore"):
        flip_up = mk & (side > 0) & ((prev < 0) | first[None, :])
        flip_dn = mk & (side < 0) & ((prev > 0) | first[None, :])
    return dict(long=flip_up & win[None, :], short=flip_dn & win[None, :], inside=_empty(d),
                atr=E.on_grid(d, d["atr5"]), exit_long=mk & (side < 0), exit_short=mk & (side > 0))


def filtered(d, spec, base, trend_sma=0, vxn_days=0, vxn_high=True, er_min=0.0, **kw):
    """Another family's signals with session filters: longs only above the `trend_sma`-session mean and shorts
    only below it; only sessions whose prior VXN close is at or above (vxn_high) or below its median of the
    previous `vxn_days`; only slots where the session's efficiency ratio so far is above er_min."""
    s = dict(base(d, spec, **kw))
    keep_l = keep_s = np.ones(len(d["days"]), bool)
    if trend_sma:
        t = trend_sign(d, trend_sma)
        keep_l, keep_s = t > 0, t < 0
    if vxn_days:
        v = pd.Series(d["vol"])
        hi = (v >= v.rolling(vxn_days).median().shift(1)).values
        keep_l, keep_s = keep_l & (hi == vxn_high), keep_s & (hi == vxn_high)
    s["long"], s["short"] = s["long"] & keep_l[:, None], s["short"] & keep_s[:, None]
    if er_min:
        with np.errstate(invalid="ignore"):
            er = session_er(d) > er_min
        s["long"], s["short"] = s["long"] & er, s["short"] & er
    return s


# ---------------------------------------------------------------- the strategies, in the order they were written

ONCE_10 = dict(window_start="10:00", window_end="10:01", rearm="once")
FLIP = dict(window_start="10:00", window_end="15:06", rearm="always")  # entries at 10:00 and at band breaks
S29 = dict(every=60, band_mult=1.25, last="14:00")  # OptionsBacktests S29: hourly checks, no flips after 14:00

STRATEGIES: list[Strategy] = [
    # ---- bought: a call on a long signal, a put on a short one
    Strategy(
        key="N01", name="First half hour, at the money",
        source="Gao, Han, Li & Zhou (2018); OptionsBacktests' core signal",
        idea="The first half hour's direction was the best single signal in OptionsBacktests. A naked option keeps "
             "the whole of a trend day instead of the spread's width.",
        rules="At 10:00, buy the at-the-money 0DTE call if the 10:00 close is above the 09:30 open, the put if "
              "below. No stop. Sell at 15:55.",
        fn=first_half_hour, spec=Spec(**ONCE_10)),
    Strategy(
        key="N02", name="First half hour, half a move out, closed at 15:30",
        source="OptionsBacktests: out-of-the-money strikes and 15:30 exits helped every spread",
        idea="OptionsBacktests' two lessons, applied to a single option: a cheaper, further strike gives more R per "
             "trend day, and the last 25 minutes add risk, not edge.",
        rules="N01's 10:00 direction, buying the option 0.5 expected moves out of the money. No stop. Sell at 15:30.",
        fn=first_half_hour, spec=Spec(**ONCE_10, offset=0.5, exit_time="15:30")),
    Strategy(
        key="N03", name="Stop-and-reverse (OptionsBacktests S29), a quarter move out",
        source="OptionsBacktests S29",
        idea="S29 reached +160R as debit spreads with one position. Reversing a losing morning option on a band "
             "break should cut the -1R days short.",
        rules="At 10:00, the first half hour's direction. At 11:00, 12:00, 13:00 and 14:00 only: a close outside the "
              "noise band (14 sessions, 1.25 x wider) against the open option sells it, and 5 minutes later the "
              "other side is bought. Options 0.25 expected moves out of the money. Sell at 15:30. One at a time.",
        fn=reverse_general, params=S29, spec=Spec(**FLIP, offset=0.25, exit_time="15:30")),
    Strategy(
        key="N04", name="Two playbooks (OptionsBacktests S30), a quarter move out (up to two open)",
        source="OptionsBacktests S30",
        idea="S30 was the strongest spread strategy (+255R). Its two playbooks trade different days: the morning "
             "trend and the later breakout.",
        rules="Playbook A: the 10:00 morning trade, reversed on band breaks checked every 15 minutes from 10:30 to "
              "15:00 on a 10-session band x 1.25. Playbook B: the first half-hour close outside the noise band "
              "(20 sessions) from 10:30 to 15:00, held. Options 0.25 expected moves out of the money, sold at 15:30. "
              "Up to two open.",
        fn=None, spec=Spec(offset=0.25, exit_time="15:30"),
        members=(
            Strategy(key="N04a", name="reversing morning trade", idea="", rules="", fn=reverse_general,
                     params=dict(every=15, lookback=10, band_mult=1.25),
                     spec=Spec(**FLIP, offset=0.25, exit_time="15:30")),
            Strategy(key="N04b", name="first band break from 10:30", idea="", rules="", fn=half_hour_noise,
                     params=dict(band_exit=False, lookback=20),
                     spec=Spec(window_start="10:30", window_end="15:01", rearm="once", offset=0.25,
                               exit_time="15:30")))),
    Strategy(
        key="N05", name="Noise-area breakouts with a band exit",
        source="Zarattini, Aziz & Barbon (2024); NasdaqBacktests' noise band",
        idea="The SPY noise-area strategy, on QQQ options: buy the break, sell when the half-hour close comes back "
             "inside the band.",
        rules="At each half-hour mark from 10:00 to 14:30, buy the at-the-money call above the noise band (14 "
              "sessions) or the put below it. Sell at a half-hour close back inside the band, or at 15:55. Re-arm "
              "after a close inside the band.",
        fn=half_hour_noise, spec=Spec(window_start="10:00", window_end="15:00")),
    Strategy(
        key="N06", name="NasdaqBacktests' five-condition entry with its ATR stop and trail",
        source="NasdaqBacktests, rule for rule",
        idea="The NAS100 strategy that earned about +30R a year on the index itself, traded with options instead "
             "of the CFD.",
        rules="A 5-minute close beyond the noise band and the prior 8-candle high (low), above (below) a rising "
              "(falling) EMA16, with ER20 above 0.40, from 09:40 to 15:00: buy the at-the-money call (put). Sell when "
              "QQQ hits a 2 x ATR14 stop or a 3.5 x ATR14 trail, or at 15:55. Re-arm after a close inside the band.",
        fn=noise_breakout, spec=Spec(stop_atr=2.0, trail_atr=3.5)),
    Strategy(
        key="N07", name="Opening-range breakout at 09:35",
        source="Zarattini & Aziz (2023); OptionsBacktests S03",
        idea="The first 5-minute candle's direction, with a tight stop at its other end; an option keeps the loss "
             "at the premium when the stop gaps.",
        rules="At 09:35, buy the at-the-money call if the first 5-minute candle closed up, the put if down. Sell if "
              "QQQ crosses the other end of that candle, or at 15:55.",
        fn=opening_range, spec=Spec(window_start="09:35", window_end="09:36", rearm="once")),
    Strategy(
        key="N08", name="Into-the-close momentum, held to expiry",
        source="Baltussen, Da, Lammers & Martens (2021); OptionsBacktests S05",
        idea="Hedging flows push a big day further into the close; a 0DTE option bought at 14:30 is cheap and pays "
             "if they do.",
        rules="At 14:30, if QQQ is more than 0.5 implied daily moves from the prior close, buy the at-the-money "
              "option that way. Hold to the 16:00 expiry.",
        fn=close_momentum, spec=Spec(window_start="14:30", window_end="14:31", rearm="once", exit_time="16:00")),
    Strategy(
        key="N09", name="Gap and go",
        source="OptionsBacktests S20",
        idea="A big gap that the first half hour extends, in the daily trend's direction, is a trend day more often "
             "than not.",
        rules="At 10:00, if QQQ opened more than 0.5 implied daily moves above (below) the prior close, the first "
              "half hour went up (down) and the prior close is above (below) its 20-session mean, buy the "
              "at-the-money call (put). Sell at 15:55.",
        fn=gap_and_go, spec=Spec(**ONCE_10)),
    Strategy(
        key="N10", name="Held trend, bought for the afternoon",
        source="OptionsBacktests S21",
        idea="A day outside its noise band at 11:30, 12:30 and 13:30 is trending; options bought at 13:30 are cheap "
             "for what is left.",
        rules="At 13:30, if the half-hour closes at 11:30, 12:30 and 13:30 were all above (below) the noise band and "
              "ER20 is above 0.40, buy the call (put) 0.25 expected moves out of the money. Sell at 15:55.",
        fn=held_trend, spec=Spec(window_start="13:30", window_end="13:31", rearm="once", offset=0.25)),
    Strategy(
        key="N11", name="Volatility-expansion breakout",
        source="OptionsBacktests S19",
        idea="A band break on a day that is already moving more than VXN expected has the realised volatility the "
             "option needs.",
        rules="From 10:00 to 15:00, the first half-hour close outside the noise band on a session that has realised "
              "at least the variance VXN expected by then, with EMA16 sloping the same way: buy the at-the-money "
              "option that way. Sell at 15:55. One a session.",
        fn=vol_expansion, spec=Spec(window_start="10:00", window_end="15:00", rearm="once")),
    Strategy(
        key="N12", name="Lottery ticket: first half hour, one move out, held to expiry",
        source="N01's signal; the far-out-of-the-money 0DTE option retail traders buy",
        idea="Most far options expire worthless, but a trend day pays many times the premium. Is the first half "
             "hour's direction enough to make that pay?",
        rules="At 10:00, buy the option one expected move out of the money in the first half hour's direction. "
              "Hold to the 16:00 expiry.",
        fn=first_half_hour, spec=Spec(**ONCE_10, offset=1.0, exit_time="16:00")),
    Strategy(
        key="N13", name="First half hour with a double-or-half bracket",
        source="N01's signal with a common retail exit",
        idea="Take the double when it comes, and cut the option at half its price instead of riding it to zero.",
        rules="N01's at-the-money 10:00 option. Sell when it is worth twice its entry price, or half of it, or at "
              "15:55. Both levels are checked on each minute's best and worst price.",
        fn=first_half_hour, spec=Spec(**ONCE_10, target=2.0, stop=0.5)),
    Strategy(
        key="N14", name="Long straddle on fast mornings",
        source="The same-day volatility factor measured for OptionsBacktests' model",
        idea="Days that start fast keep moving; if the move left beats what the straddle prices in, buying both "
             "sides pays without guessing the direction.",
        rules="At 10:00, if QQQ has realised at least 1.5 times the variance VXN expected by then, buy the "
              "at-the-money call and put. Sell both at 15:30.",
        fn=timed_entry, params=dict(at="10:00", q_min=1.5),
        spec=Spec(**ONCE_10, pair=True, exit_time="15:30")),
    # ---- sold naked: a put on a long signal, a call on a short one, or a call and a put together
    Strategy(
        key="N15", name="Sell the other side of the first half hour",
        source="N01's signal, sold instead of bought",
        idea="If the morning's direction holds, the option on the other side decays to nothing. Selling it far out "
             "collects the premium the buyer of N12's lottery ticket pays.",
        rules="At 10:00, sell the put (after an up first half hour) or the call (after a down one) one expected move "
              "out of the money. Buy it back if it is worth 3 x the credit (1R = 2 x credit + costs); otherwise "
              "hold to the 16:00 expiry.",
        fn=first_half_hour, spec=Spec(**ONCE_10, sell=True, offset=1.0, stop=3.0, exit_time="16:00")),
    Strategy(
        key="N16", name="Sell against the stop-and-reverse direction",
        source="OptionsBacktests S29, sold instead of bought",
        idea="S29's direction, traded by selling the option it says will die. A reversal buys it back before the "
             "loss grows.",
        rules="N03's signals: at 10:00 and on band breaks at 11:00-14:00, sell the put (long signal) or call (short "
              "signal) 0.5 expected moves out of the money; a reversal buys it back and sells the other side. Buy "
              "back at 3 x the credit (1R = 2 x credit + costs) or at 15:30.",
        fn=reverse_general, params=S29, spec=Spec(**FLIP, sell=True, offset=0.5, stop=3.0, exit_time="15:30")),
    Strategy(
        key="N17", name="Short strangle every day at 10:00 (benchmark)",
        source="The volatility risk premium: implied volatility tends to sit above realised",
        idea="The plainest premium sale: if 0DTE options are dear on average, selling both wings every day earns "
             "it.",
        rules="Every session at 10:00, sell the call and the put one expected move out of the money. Buy both back "
              "if the pair is worth 3 x the credit (1R = 2 x credit + costs); otherwise hold to the 16:00 expiry.",
        fn=timed_entry, params=dict(at="10:00"),
        spec=Spec(**ONCE_10, pair=True, sell=True, offset=1.0, stop=3.0, exit_time="16:00")),
    Strategy(
        key="N18", name="Calm-day short strangle",
        source="N17 with NasdaqBacktests' noise band as a range filter",
        idea="Sell premium only when the market is quiet: VXN below its recent median and the first half hour "
             "still inside the noise band.",
        rules="At 10:00, only if VXN is below its median of the previous 60 sessions and the 10:00 close is inside "
              "the noise band: sell the call and the put one expected move out of the money. Buy back at 2 x the "
              "credit (1R = credit + costs); otherwise hold to the 16:00 expiry.",
        fn=timed_entry, params=dict(at="10:00", inside_band=True, calm_days=60),
        spec=Spec(**ONCE_10, pair=True, sell=True, offset=1.0, stop=2.0, exit_time="16:00")),
    Strategy(
        key="N19", name="Afternoon short straddle on range days",
        source="NasdaqBacktests' noise band, read the other way",
        idea="A day still inside its noise band at 14:00 is a range day; the at-the-money straddle loses most of "
             "its value in the last two hours.",
        rules="At 14:00, if the 14:00 close is inside the noise band, sell the at-the-money call and put. Buy back "
              "at 1.5 x the credit (1R = half the credit + costs) or at 15:55.",
        fn=timed_entry, params=dict(at="14:00", inside_band=True),
        spec=Spec(window_start="14:00", window_end="14:01", rearm="once", pair=True, sell=True, stop=1.5)),
    Strategy(
        key="N20", name="Last-hour short strangle",
        source="The variance clock: the last hour holds little of the day's variance",
        idea="By 15:00 an option one expected move out needs a fast late move to pay; sell both wings and let them "
             "expire.",
        rules="Every session at 15:00, sell the call and the put one expected move out of the money. Buy both back at "
              "3 x the credit (1R = 2 x credit + costs); otherwise hold to the 16:00 expiry.",
        fn=timed_entry, params=dict(at="15:00"),
        spec=Spec(window_start="15:00", window_end="15:01", rearm="once", pair=True, sell=True, offset=1.0, stop=3.0,
                  exit_time="16:00")),
]

# ---- round 2: the four best of 63 searched variants, one per signal family (search.py)
STRATEGIES += [
    Strategy(
        key="N21", name="Keltner channel breakouts, out at the EMA",
        source="Keltner channel (EMA20 +- 2 x ATR14) on M5 candles; search.py KC1w",
        idea="A close two ATRs past its 20-candle mean is a move the option needs; leaving on the first close back "
             "through the mean cuts losers early and lets the trend days run to 15:30.",
        rules="From 10:00 to 15:00, an M5 close above EMA20 + 2 x ATR14 buys the call 0.25 expected moves out of the "
              "money; a close below EMA20 - 2 x ATR14 buys the put. Sell at an M5 close back through EMA20, or at "
              "15:30. Re-arm after a close back inside the channel. One at a time.",
        fn=keltner, spec=Spec(window_start="10:00", window_end="15:00", offset=0.25, exit_time="15:30")),
    Strategy(
        key="N22", name="15-minute opening-range breakouts, stop at the midpoint",
        source="Opening-range breakout (Crabel; Zarattini & Aziz 2023) with Market Profile's balance; search.py OR15w",
        idea="The first 15 minutes set the day's balance; a close outside it is the day choosing a side, and the "
             "range's midpoint says when that choice failed.",
        rules="The high and low of 09:30-09:45. From 09:50 to 15:00, an M5 close above the high buys the call 0.25 "
              "expected moves out of the money, below the low the put. Sell if QQQ crosses the range's midpoint, or "
              "at 15:30. Re-arm after a close back inside the range. One at a time.",
        fn=initial_balance, params=dict(ib="09:45", stop="mid"),
        spec=Spec(window_start="09:50", window_end="15:00", offset=0.25, exit_time="15:30")),
    Strategy(
        key="N23", name="Standardised-move momentum, every 15 minutes",
        source="A z-score of the move since the open against VXN's own expected move; search.py Z12",
        idea="The noise band measures a big move against the last 14 days; this measures it against what the "
             "options themselves price in, on the same business clock the option model uses.",
        rules="Every 15 minutes from 10:00 to 15:00, z = ln(close / 09:30 open) / (VXN x sqrt(variance time since "
              "09:30)). Above 0.6 buy the call 0.25 expected moves out of the money, below -0.6 the put. Sell when z "
              "is back through 0 at a 15-minute mark, or at 15:30. The next signal can open at once.",
        fn=zscore_momentum, params=dict(every=15, z_in=0.6),
        spec=Spec(window_start="10:00", window_end="15:00", rearm="always", offset=0.25, exit_time="15:30")),
    Strategy(
        key="N24", name="NasdaqBacktests' five conditions plus an EMA cross (up to two open)",
        source="NasdaqBacktests' entry (ER20 > 0.30 here) and an EMA9/EMA21 cross; search.py FP2",
        idea="NasdaqBacktests' entry is picky and alone stays under +90R; an EMA cross trades the trend days it "
             "waits through. Both cut a loser on a close back through their own average.",
        rules="Playbook A: NasdaqBacktests' five conditions (close beyond the noise band and the prior 8-candle "
              "high or low, EMA16 on that side and sloping with it, ER20 above 0.30) from 10:00 to 15:00; sell at an "
              "M5 close back through EMA16; re-arm inside the band. Playbook B: EMA9 crossing EMA21 on M5 candles "
              "from 10:00 to 15:00 (at 10:00, the side they are on), reversing on the next cross. Options 0.25 "
              "expected moves out of the money, sold at 15:30. Up to two open.",
        fn=None, spec=Spec(offset=0.25, exit_time="15:30"),
        members=(
            Strategy(key="N24a", name="five conditions, EMA exit", idea="", rules="", fn=noise_breakout,
                     params=dict(ema_exit=True, er_min=0.30),
                     spec=Spec(window_start="10:00", window_end="15:00", offset=0.25, exit_time="15:30")),
            Strategy(key="N24b", name="EMA9/21 cross", idea="", rules="", fn=ema_cross,
                     spec=Spec(window_start="10:00", window_end="15:00", rearm="always", offset=0.25,
                               exit_time="15:30")))),
]

# ---- round 2, follow-up: near misses modified to stay positive in every year (search.py batches goal, goal2)
STRATEGIES += [
    Strategy(
        key="N25", name="NasdaqBacktests' five conditions plus noise-area breakouts (up to two open)",
        source="NasdaqBacktests' entry (ER20 > 0.20 here) and Zarattini, Aziz & Barbon's noise area; search.py FP3",
        idea="N24 lost money in 2026 through its EMA-cross playbook. Pair the five conditions instead with N05's "
             "noise-area breakouts, which were positive in every year, and loosen ER20 so the entry trades more.",
        rules="Playbook A: NasdaqBacktests' five conditions (close beyond the noise band and the prior 8-candle high "
              "or low, EMA16 on that side and sloping with it, ER20 above 0.20) from 10:00 to 15:00; sell at an M5 "
              "close back through EMA16; re-arm inside the band. Playbook B: at each half-hour mark from 10:00 to "
              "14:30, the close outside the noise band (14 sessions) buys that way; sell at a half-hour close back "
              "inside it; re-arm inside it. Options 0.25 expected moves out of the money, sold at 15:30. Up to two "
              "open.",
        fn=None, spec=Spec(offset=0.25, exit_time="15:30"),
        members=(
            Strategy(key="N25a", name="five conditions, EMA exit", idea="", rules="", fn=noise_breakout,
                     params=dict(ema_exit=True, er_min=0.20),
                     spec=Spec(window_start="10:00", window_end="15:00", offset=0.25, exit_time="15:30")),
            Strategy(key="N25b", name="noise-area breakouts", idea="", rules="", fn=half_hour_noise,
                     spec=Spec(window_start="10:00", window_end="15:00", offset=0.25, exit_time="15:30")))),
    Strategy(
        key="N26", name="Standardised-move momentum, threshold 0.65",
        source="N23 with a higher threshold; search.py Z21",
        idea="N23 lost 3.5R in 2026 on its weakest signals; a slightly higher threshold drops some of them.",
        rules="N23's rules with 0.65 in place of 0.6: every 15 minutes from 10:00 to 15:00, z above 0.65 buys the "
              "call 0.25 expected moves out of the money, below -0.65 the put; sell when z is back through 0 at a "
              "15-minute mark, or at 15:30.",
        fn=zscore_momentum, params=dict(every=15, z_in=0.65),
        spec=Spec(window_start="10:00", window_end="15:00", rearm="always", offset=0.25, exit_time="15:30")),
]

# ---- round 2, the bar raised to +180R: the searched variant that clears it every year (search.py batch goal2, ZP4)
STRATEGIES += [
    Strategy(
        key="N27", name="Z-score momentum plus a trend-filtered 15-minute opening range (up to two open)",
        source="search.py ZP4: N26's z-score (threshold 0.7) and N22's opening range with a 20-session trend filter",
        idea="The z-score and the opening range each fell short of +180R alone and lost money in 2026 in some "
             "shapes. Run side by side, with the opening range taken only in the daily trend's direction, they "
             "trade different moments of the same trend days.",
        rules="Playbook A: every 15 minutes from 10:00 to 15:00, z = ln(close / 09:30 open) / (VXN x sqrt(variance "
              "time since 09:30)); above 0.7 buy the call, below -0.7 the put; sell when z is back through 0 at a "
              "15-minute mark; the next signal can open at once. Playbook B: the high and low of 09:30-09:45; from "
              "10:00 to 15:00 an M5 close above the high buys the call if the prior close is above its 20-session "
              "mean, a close below the low buys the put if it is below; sell if QQQ crosses the range's midpoint; "
              "re-arm inside the range. Options 0.25 expected moves out of the money, sold at 15:30. Up to two open.",
        fn=None, spec=Spec(offset=0.25, exit_time="15:30"),
        members=(
            Strategy(key="N27a", name="z-score momentum", idea="", rules="", fn=zscore_momentum,
                     params=dict(every=15, z_in=0.7),
                     spec=Spec(window_start="10:00", window_end="15:00", rearm="always", offset=0.25,
                               exit_time="15:30")),
            Strategy(key="N27b", name="opening range with the trend", idea="", rules="", fn=filtered,
                     params=dict(base=initial_balance, trend_sma=20, ib="09:45", stop="mid"),
                     spec=Spec(window_start="10:00", window_end="15:00", offset=0.25, exit_time="15:30")))),
]

assert len({s.key for s in STRATEGIES}) == len(STRATEGIES) == 27
