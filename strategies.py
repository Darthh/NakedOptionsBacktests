"""Every strategy tried, in the order it was written, killed ones included: the list is also the trial count.

All 20 were written down, with their rules, parameters and option structure, before the first one ran. Each
gets one run on 2024; under +25R it is killed and never run on 2025-2026, and no parameter is tuned to rescue it.

The signal families come from OptionsBacktests (github.com/Darthh/OptionsBacktests) and NasdaqBacktests
(github.com/Darthh/NasdaqBacktests); what changes here is the trade: one option bought or sold naked, not a spread.
"""
from __future__ import annotations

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


def noise_breakout(d, spec, ema=16, ema_slope_bars=3, breakout=8, er_period=20, er_min=0.40, lookback=14):
    """NasdaqBacktests' entry, rule for rule: trend (EMA), breakout, efficiency ratio and the noise band."""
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
    return dict(long=long, short=short, inside=inside, atr=atr)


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


def reverse_general(d, spec, every=30, lookback=14, band_mult=1.0, morning="10:00", first="10:30", last="15:00"):
    """OptionsBacktests' stop-and-reverse: at `morning`, the first half hour's direction; at marks `every` minutes
    apart from `first` to `last`, a close outside the noise band (`lookback` sessions, x band_mult) against the
    open trade closes it, and 5 minutes later a position opens that way (or opens one when flat)."""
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
        drift = close[:, km] / d["O"] - 1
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

assert len({s.key for s in STRATEGIES}) == len(STRATEGIES) == 20
