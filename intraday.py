"""Intraday models. Both act on completed 5-minute bars, take at most one trade a day each,
enter with a stop attached, scale out in steps, and are flat by 15:55 ET.

QQQ inverse fair value gap with the order flow (config.IFVG_*):
  1. Structure is read on 5-minute bars from 8:00 ET. A swing high/low is a bar whose high/low
     beats the two bars on each side. Order flow is bullish after a 5-minute close above the
     latest swing high and bearish after a close below the latest swing low.
  2. A fair value gap is a 3-bar gap: a bar's low above the high two bars back (bullish) or its
     high below the low two bars back (bearish).
  3. Setup: with bullish order flow, a 5-minute bar closes above the top of a bearish gap formed
     in the last hour (the gap is now "inverse"). Mirror image for shorts.
  4. Entry: a limit order at the retest of that gap's edge, for setups completing 10:00-12:00.
     It is cancelled after 45 minutes, or sooner if order flow turns the other way. Only one
     order rests at a time; the first fill is the day's trade.
  5. Stop $0.05 beyond the extreme of the leg since the gap formed (at least 0.05% of price
     away).

SPY liquidity sweep and reversal (config.SWEEP_*):
  1. Levels: the premarket (4:00-9:15 ET) high and low and the prior day's high and low.
     A high only counts if it is above the 9:30 open, a low only if it is below it.
  2. Sweep: a 5-minute bar trades beyond a level. Reclaim: that bar or one of the next two
     closes back inside it. Below a low then back above = long; above a high then back below = short.
  3. Entry on the reclaim bar's close, completed between 9:35 and 11:30. Each level gives
     one setup.
  4. Stop $0.05 beyond the sweep's extreme (at least 0.05% of price away).

Exits, SPY sweep (config.SWEEP_TARGET_R): one bracket order, take-profit at 3R, stop as above.

Exits, QQQ inverse FVG (config.SCALE_STEP_PCT): a step is 0.36% of the entry price, about 100
Nasdaq futures points. Each time price gains another step, half of what is left is closed and
the stop on the rest moves to one step behind: to entry after step 1, to step 1 after step 2,
and so on until nothing is left. On Alpaca each trade is a ladder of bracket orders, one lot
per step with its own take-profit, so the partial exits rest at the exchange; the bot moves the
stops, so it has to keep running while a trade is open.

Size = INTRADAY_RISK_PER_TRADE / stop distance, inside INTRADAY_POSITION_VALUE and the hard
limits, and never more than the account's unused equity (no margin). Anything unclear
(missing bars, a signal that completed before the bot was watching, a limit in the way,
shorting disabled) means no trade, and the reason is logged.

Definitions used where the rules leave room:
  - The prior day's high and low come from its regular-session minute bars (unadjusted prices).
  - The premarket range stops at 9:15 because Alpaca's consolidated feed is only free once
    it is 15 minutes old, and the first decision is at 9:35.
  - Live data is Alpaca's consolidated (SIP) feed for everything older than 16 minutes and
    the free IEX feed for the most recent minutes. Replays use SIP throughout.
  - Replays fill market entries at the open of the minute after the signal bar and limit
    entries at the limit price, and assume the stop came first when a 1-minute bar touches
    both stop and target.

Run:  python intraday.py                  live (both models, stays until the 15:55 flatten)
      python intraday.py --dry-run        live data, logs what it would do, places nothing
      python intraday.py --model ifvg     only one model (ifvg or sweep)
      python intraday.py --scheduled      how GitHub runs it (8:40-10:30 start window, stops about 12:45)
      python intraday.py --flatten        close open intraday trades (GitHub's 15:55 job; starts ~15:00 and waits)
      python intraday.py --replay 2026-11-06             replay one past day
      python intraday.py --replay 2025-11-01 2026-10-31  replay a date range and summarise
"""

import os
import sys

if sys.stderr is None:  # pythonw (Task Scheduler): no console
    sys.stdout = sys.stderr = open(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "bot_errors.log"), "a", encoding="utf-8"
    )

import argparse
import math
import time
import uuid

import pandas as pd
from alpaca.data.enums import Adjustment, DataFeed
from alpaca.data.requests import StockBarsRequest
from alpaca.data.timeframe import TimeFrame
from alpaca.trading.enums import OrderClass, OrderSide, OrderStatus, OrderType, QueryOrderStatus, TimeInForce
from alpaca.trading.requests import (
    GetCalendarRequest, GetOrderByIdRequest, GetOrdersRequest, LimitOrderRequest, MarketOrderRequest, ReplaceOrderRequest,
    StopLossRequest, TakeProfitRequest,
)

import bot
import config
import webhook
import journal

log = bot.log
ET = "America/New_York"
FIVE = pd.Timedelta(minutes=5)
START_WINDOW = ("08:40", "10:30")          # --scheduled only starts inside this ET window
FLATTEN_START_WINDOW = ("13:30", "15:58")  # --flatten --scheduled only starts inside this one
RUN_BUDGET = pd.Timedelta(hours=5, minutes=35)  # a GitHub job may run 6 hours; hand over before that
BOT_ORDER_TAG = "tb-"                       # client order id prefix of the bot's intraday entries
POLL_SECONDS = 20                          # how often open scale-out trades are checked


def et_time(day, hhmm):
    return pd.Timestamp(f"{day} {hhmm}", tz=ET)


def _wait(why):
    return {"status": "wait", "why": why}


def _none(why):
    return {"status": "none", "why": why}


# --------------------------------------------------------------------------- signals

def five_min_bars(m1, day, now=None):
    """Completed 5-minute bars of the regular session from 1-minute bars, with the session
    VWAP as of each bar's close."""
    cols = ["open", "high", "low", "close", "vwap"]
    if m1 is None or m1.empty:
        return pd.DataFrame(columns=cols)
    rth = m1[(m1.index >= et_time(day, "09:30")) & (m1.index < et_time(day, "16:00"))]
    if rth.empty:
        return pd.DataFrame(columns=cols)
    bar_price = rth["vwap"] if "vwap" in rth else (rth["high"] + rth["low"] + rth["close"]) / 3
    rth = rth.assign(svwap=(bar_price * rth["volume"]).cumsum() / rth["volume"].cumsum())
    g = rth.resample("5min")
    b5 = pd.DataFrame({
        "open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
        "close": g["close"].last(), "vwap": g["svwap"].last(),
    }).dropna(subset=["close"])
    if now is not None:
        b5 = b5[b5.index + FIVE <= now]
    return b5


def _still_time(b5, cutoff, waiting, gave_up):
    """After the last bar seen: keep waiting, or call it a day once the cutoff has passed."""
    if len(b5) and b5.index[-1] + 2 * FIVE > cutoff:
        return _none(gave_up)
    return _wait(waiting)


def structure_bars(m1, day, now=None):
    """Completed 5-minute bars from IFVG_STRUCTURE_FROM (premarket included) to the close."""
    cols = ["open", "high", "low", "close"]
    if m1 is None or m1.empty:
        return pd.DataFrame(columns=cols)
    x = m1[(m1.index >= et_time(day, config.IFVG_STRUCTURE_FROM)) & (m1.index < et_time(day, "16:00"))]
    if x.empty:
        return pd.DataFrame(columns=cols)
    g = x.resample("5min")
    b5 = pd.DataFrame({"open": g["open"].first(), "high": g["high"].max(), "low": g["low"].min(),
                       "close": g["close"].last()}).dropna()
    return b5[b5.index + FIVE <= now] if now is not None else b5


def ifvg_orders(b5, day):
    """Every limit order the inverse fair value gap rules would create that day, in order.
    Each: direction, time (bar completion), expire, limit, stop, plus journal details."""
    o, h, l, c = (b5[k].tolist() for k in ("open", "high", "low", "close"))
    times = list(b5.index)
    first, last = et_time(day, config.IFVG_FIRST_ORDER), et_time(day, config.IFVG_LAST_ORDER)
    life = pd.Timedelta(minutes=config.IFVG_ORDER_MINUTES)
    swing_high = swing_low = None  # [price, already broken]
    flow, gaps, orders = 0, [], []
    for j in range(len(c)):
        done = times[j] + FIVE
        if j >= 4:  # the bar two back is now confirmed as a swing (or not)
            k = j - 2
            if h[k] > max(h[k - 2], h[k - 1]) and h[k] >= max(h[k + 1], h[k + 2]):
                swing_high = [h[k], False]
            if l[k] < min(l[k - 2], l[k - 1]) and l[k] <= min(l[k + 1], l[k + 2]):
                swing_low = [l[k], False]
        broke = 0
        if swing_high and not swing_high[1] and c[j] > swing_high[0]:
            swing_high[1], broke = True, 1
        elif swing_low and not swing_low[1] and c[j] < swing_low[0]:
            swing_low[1], broke = True, -1
        if broke:
            flow = broke
            for order in orders:  # order flow turned against a resting order
                if order["sign"] == -broke:
                    order["expire"] = min(order["expire"], done)
        if j >= 2:
            if l[j] > h[j - 2]:
                gaps.append({"sign": 1, "low": h[j - 2], "high": l[j], "born": j, "live": True})
            elif h[j] < l[j - 2]:
                gaps.append({"sign": -1, "low": h[j], "high": l[j - 2], "born": j, "live": True})
        for gap in gaps:
            if not gap["live"] or gap["born"] >= j:
                continue
            if not (c[j] > gap["high"] if gap["sign"] == -1 else c[j] < gap["low"]):
                continue
            gap["live"] = False  # closed through: it is now an inverse gap for the other side
            sign = -gap["sign"]
            age = j - gap["born"]
            if flow != sign or age > config.IFVG_MAX_GAP_BARS or not (first <= done <= last):
                continue
            long_ = sign == 1
            leg = slice(max(gap["born"] - 2, 0), j + 1)
            extreme = min(l[leg]) if long_ else max(h[leg])
            limit = gap["high"] if long_ else gap["low"]
            through, old, flow_name = ("above", "bearish", "bullish") if long_ else ("below", "bullish", "bearish")
            gap_time = times[gap["born"]] + FIVE
            orders.append({
                "direction": "long" if long_ else "short", "sign": sign, "time": done, "expire": done + life,
                "limit": limit, "price": limit, "stop": extreme - sign * config.INTRADAY_STOP_BUFFER,
                "summary": (f"{flow_name} order flow, 5-min close {c[j]:.2f} {through} the {old} gap "
                            f"{gap['low']:.2f}-{gap['high']:.2f}"),
                "gates": [
                    f"Order flow {flow_name}: the last break of structure was {'up' if long_ else 'down'}",
                    f"{old.capitalize()} fair value gap {gap['low']:.2f}-{gap['high']:.2f} formed at {gap_time:%H:%M}, "
                    f"within {config.IFVG_MAX_GAP_BARS} bars",
                    f"Inverted: 5-min close {c[j]:.2f} {through} it at {done:%H:%M}",
                    f"Setup completed between {config.IFVG_FIRST_ORDER} and {config.IFVG_LAST_ORDER} ET",
                    f"Limit entry at the retest of the gap ({limit:.2f}), good for {config.IFVG_ORDER_MINUTES} minutes",
                ],
                "ctx": {
                    "flow": flow_name, "gap_low": round(gap["low"], 2), "gap_high": round(gap["high"], 2),
                    "gap_time": f"{gap_time:%H:%M}", "gap_age_bars": age, "inversion_close": round(c[j], 2),
                    "limit": round(limit, 2), "leg_extreme": round(extreme, 2),
                },
            })
    return orders


def limit_fill(order, m1):
    """When and where a resting limit order would fill on 1-minute bars: (time, price) or None."""
    sign = order["sign"]
    bars = m1[(m1.index >= order["time"]) & (m1.index < order["expire"])]
    for t, bar in bars.iterrows():
        if (bar["low"] <= order["limit"]) if sign == 1 else (bar["high"] >= order["limit"]):
            gapped = (bar["open"] < order["limit"]) if sign == 1 else (bar["open"] > order["limit"])
            return t, float(bar["open"]) if gapped else float(order["limit"])
    return None


SWEEP_LEVELS = (  # (name, key in the levels dict, direction of the trade after a sweep)
    ("premarket low", "pm_low", "long"), ("prior-day low", "pd_low", "long"),
    ("premarket high", "pm_high", "short"), ("prior-day high", "pd_high", "short"),
)


def sweep_signal(b5, day, daily, levels):
    """Liquidity sweep and reversal. `levels` = premarket and prior-day high/low (None until known)."""
    if levels is None:
        return _wait("waiting for the premarket and prior-day levels")
    if b5.empty:
        return _wait("no bars yet")
    first_entry, cutoff = et_time(day, config.SWEEP_FIRST_ENTRY), et_time(day, config.SWEEP_ENTRY_CUTOFF)
    day_open = float(b5["open"].iloc[0])
    sides = []
    for name, key, direction in SWEEP_LEVELS:
        level = levels.get(key)
        if level is not None and ((level < day_open) if direction == "long" else (level > day_open)):
            sides.append({"direction": direction, "name": name, "level": level, "left": None})
    if not sides:
        return _none("no premarket or prior-day level on either side of the open")
    shown = {k: (round(v, 2) if v is not None else None) for k, v in levels.items()}

    for t, bar in b5.iterrows():
        done = t + FIVE
        if done > cutoff:
            break
        close = float(bar["close"])
        for s in sides:
            long_ = s["direction"] == "long"
            grab = float(bar["low"] if long_ else bar["high"])
            if s["left"] is None:
                if not ((grab < s["level"]) if long_ else (grab > s["level"])):
                    continue
                s.update(left=config.SWEEP_RECLAIM_BARS, extreme=grab, sweep_time=done)
            if s["left"] <= 0:
                continue  # this level's setup was used up or timed out
            s["extreme"] = min(s["extreme"], grab) if long_ else max(s["extreme"], grab)
            s["left"] -= 1
            if not ((close > s["level"]) if long_ else (close < s["level"])):
                continue
            bars_taken, s["left"] = config.SWEEP_RECLAIM_BARS - s["left"], 0
            if done < first_entry:
                continue  # completed before the bot may enter; the other levels stay live
            beyond, back = ("below", "above") if long_ else ("above", "below")
            stop = s["extreme"] - config.INTRADAY_STOP_BUFFER if long_ else s["extreme"] + config.INTRADAY_STOP_BUFFER
            return {"status": "signal", "signal": {
                "direction": s["direction"], "time": done, "price": close, "stop": stop,
                "summary": f"swept the {s['name']} {s['level']:.2f} to {s['extreme']:.2f}, 5-min close {close:.2f} back {back} it",
                "gates": [
                    f"Level in play at the open: {s['name']} {s['level']:.2f}",
                    f"Sweep: a 5-min bar traded {beyond} it at {s['sweep_time']:%H:%M} (extreme {s['extreme']:.2f})",
                    f"Reclaim: 5-min close {close:.2f} back {back} it within {config.SWEEP_RECLAIM_BARS} bars ({done:%H:%M})",
                    f"Entry signal between {config.SWEEP_FIRST_ENTRY} and {config.SWEEP_ENTRY_CUTOFF} ET",
                ],
                "ctx": {
                    "swept_level": s["name"], "swept_price": round(s["level"], 2),
                    "sweep_time": f"{s['sweep_time']:%H:%M}", "sweep_extreme": round(s["extreme"], 2),
                    "reclaim_bars": bars_taken, "reclaim_close": round(close, 2), "levels": shown,
                },
            }}
    return _still_time(b5, cutoff, "no sweep and reclaim yet",
                       f"no level swept and reclaimed between {config.SWEEP_FIRST_ENTRY} and {config.SWEEP_ENTRY_CUTOFF}")


MODELS = {
    "ifvg": {
        "symbol": config.IFVG_SYMBOL, "setup": journal.IFVG_SETUP, "orders": ifvg_orders, "limit": True,
        "cutoff": config.IFVG_LAST_ORDER,
        "min_stop_pct": config.IFVG_MIN_STOP_PCT, "conditions": journal.IFVG_CONDITIONS, "premarket": True,
    },
    "sweep": {
        "symbol": config.SWEEP_SYMBOL, "setup": journal.SWEEP_SETUP, "find": sweep_signal,
        "cutoff": config.SWEEP_ENTRY_CUTOFF, "target_r": config.SWEEP_TARGET_R,
        "min_stop_pct": config.SWEEP_MIN_STOP_PCT, "conditions": journal.SWEEP_CONDITIONS, "levels": True, "premarket": True,
    },
}
assert len({m["symbol"] for m in MODELS.values()}) == len(MODELS), "each intraday model needs its own symbol"


def plan_trade(signal, entry, min_stop_pct=0.0, target_r=None):
    """Stop and scale-out step for an entry at `entry`. Returns (plan, None) or (None, reason).
    With `target_r` the trade is a single lot whose one "step" is a fixed target target_r * risk away."""
    sign = 1 if signal["direction"] == "long" else -1
    risk = (entry - signal["stop"]) * sign
    if risk <= 0:
        return None, f"price {entry:.2f} is already beyond the stop {signal['stop']:.2f}"
    risk = max(risk, entry * min_stop_pct / 100)
    stop = round(entry - sign * risk, 2)
    risk_ps = round(abs(entry - stop), 2)
    if risk_ps < 0.02:
        return None, f"stop {stop:.2f} is too close to entry {entry:.2f}"
    step = round(target_r * risk_ps if target_r else entry * config.SCALE_STEP_PCT / 100, 2)
    return {"entry": round(entry, 2), "stop": stop, "step": step, "target": round(entry + sign * step, 2),
            "risk_ps": risk_ps, "planned_rr": round(step / risk_ps, 2), "single": bool(target_r)}, None


def plan_lots(plan, qty):
    return [int(qty)] if plan.get("single") and qty > 0 else ladder_lots(qty)


def ladder_lots(qty):
    """Share counts closed at step 1, 2, 3...: half of what is left each time (rounded up)."""
    lots, left = [], int(qty)
    while left > 0:
        lots.append(math.ceil(left / 2))
        left -= lots[-1]
    return lots


def step_price(base, step, sign, k):
    return round(base + sign * k * step, 2)


def stop_after(base, step, sign, initial_stop, steps_done):
    """Where the stop belongs once `steps_done` steps have filled: one step behind."""
    return initial_stop if steps_done == 0 else step_price(base, step, sign, steps_done - 1)


def close_reason(exits):
    steps = sum(1 for e in exits if e["reason"].startswith("Step"))
    last = exits[-1]["reason"]
    if last.startswith("Step"):
        return "Target hit" if len(exits) == 1 else f"All {steps} steps hit"
    if last == "Stop":
        return "Stop hit" if steps == 0 else f"{'Breakeven' if steps == 1 else 'Trailing'} stop after step {steps}"
    return last if steps == 0 else f"{last} after step {steps}"


def size(risk_ps, entry, risk_dollars, value_cap):
    by_risk = math.floor(risk_dollars / risk_ps)
    by_value = math.floor(min(value_cap, config.MAX_POSITION_VALUE) / entry)
    return max(0, min(by_risk, config.MAX_SHARES_PER_TRADE, by_value))


# --------------------------------------------------------------------------- data

def fetch_minutes(clients, symbol, start, end, feed):
    df = clients.data.get_stock_bars(StockBarsRequest(
        symbol_or_symbols=symbol, timeframe=TimeFrame.Minute, feed=feed, adjustment=Adjustment.RAW,
        start=start.tz_convert("UTC").to_pydatetime(), end=end.tz_convert("UTC").to_pydatetime(),
    )).df
    if df.empty:
        return df
    df = df.xs(symbol, level="symbol")
    df.index = df.index.tz_convert(ET)
    return df


def live_minutes(clients, symbol, day, now, start="09:30"):
    """Today's 1-minute bars from `start`: consolidated (SIP) data where it is old enough to be
    free (16+ minutes), the IEX feed for the latest minutes (IEX has no premarket)."""
    start = et_time(day, start)
    split = (now - pd.Timedelta(minutes=16)).floor("min")
    parts = []
    if split > start:
        try:
            parts.append(fetch_minutes(clients, symbol, start, split, DataFeed.SIP))
        except Exception as e:
            log.warning(f"{symbol}: consolidated bars unavailable ({e}); using IEX only.")
            split = start
    parts.append(fetch_minutes(clients, symbol, max(start, split), now, DataFeed.IEX))
    parts = [p for p in parts if not p.empty]
    if not parts:
        return pd.DataFrame()
    bars = pd.concat(parts)
    return bars[~bars.index.duplicated(keep="first")].sort_index()


def levels_from(premarket, prior_session):
    """Premarket and prior-day high/low from 1-minute bars (either frame may be empty)."""
    def hi_lo(df):
        return (float(df["high"].max()), float(df["low"].min())) if df is not None and len(df) else (None, None)
    pm_high, pm_low = hi_lo(premarket)
    pd_high, pd_low = hi_lo(prior_session)
    return {"pm_high": pm_high, "pm_low": pm_low, "pd_high": pd_high, "pd_low": pd_low}


def live_levels(clients, symbol, day, daily):
    """Today's premarket range (to SWEEP_PREMARKET_END) and the prior session's range, from the
    consolidated feed. Call it 16+ minutes after SWEEP_PREMARKET_END, when that data is free."""
    def fetch(what, start, end):
        try:
            return fetch_minutes(clients, symbol, start, end, DataFeed.SIP)
        except Exception as e:
            log.warning(f"{symbol}: {what} bars unavailable ({e}); those levels are not used today.")
            return None
    prior_day = daily.index[-1].date().isoformat()
    return levels_from(
        fetch("premarket", et_time(day, "04:00"), et_time(day, config.SWEEP_PREMARKET_END)),
        fetch("prior-day", et_time(prior_day, "09:30"), et_time(prior_day, "16:00")),
    )


def describe_levels(lv):
    part = lambda name, lo, hi: f"{name} {lo:.2f}-{hi:.2f}" if lo is not None else f"{name}: no bars"
    return f"{part('premarket', lv['pm_low'], lv['pm_high'])} | {part('prior day', lv['pd_low'], lv['pd_high'])}"


def flatten_time(clients, day):
    """15:55 ET, or 5 minutes before the close on a half day (13:00 closes, e.g. Nov 27, Dec 24)."""
    normal = et_time(day, config.INTRADAY_FLATTEN_AT)
    try:
        cal = clients.trading.get_calendar(GetCalendarRequest(start=day, end=day))
        close = pd.Timestamp(cal[0].close).tz_localize(ET)  # Alpaca gives naive ET times
        return min(normal, close - pd.Timedelta(minutes=5))
    except Exception:
        log.warning("Intraday: could not read today's close from Alpaca; using the normal flatten time.")
        return normal


def sleep_until(ts):
    while (wait := (ts - bot.now_et()).total_seconds()) > 0:
        time.sleep(min(wait, 30))


def fresh_state():
    return journal.load_state()


def open_intraday(state):
    return {s: t for s, t in state["open"].items() if t.get("model") in MODELS}


def trades_today(state, day, key):
    return state.get("intraday_trades_by_day", {}).get(day, {}).get(key, 0)


# --------------------------------------------------------------------------- live trading

def build_context(signal, plan, daily, headlines, placed_at):
    return {
        "session": journal.session_label(placed_at),
        "direction": signal["direction"],
        "signal_time": f"{signal['time']:%H:%M}", "signal_minute": signal["time"].hour * 60 + signal["time"].minute,
        "placed_at": f"{placed_at:%H:%M} ET",
        "news_count": len(headlines), "headlines": headlines[:3],
        **signal["ctx"],
        **{k: plan[k] for k in ("risk_ps", "planned_rr", "step", "single")},
        "risk_pct": round(plan["risk_ps"] / plan["entry"] * 100, 3),
        **journal.daily_trend(daily, plan["entry"]),
    }


def place(clients, key, signal, daily, dry_run):
    """All gates, then the ladder: one bracket order per scale-out step (entry at market, or a
    resting limit when the signal carries a limit price). Returns True if anything was placed."""
    model, client = MODELS[key], clients.trading
    symbol, tag = model["symbol"], f"{model['symbol']} {key}"
    now = bot.now_et()
    day = now.date().isoformat()
    state = fresh_state()
    limit = signal.get("limit")
    price = round(limit, 2) if limit is not None else bot.latest_price(clients, symbol, signal["price"])
    plan, why = plan_trade(signal, price, model["min_stop_pct"], model.get("target_r"))
    if not plan:
        log.info(f"{tag}: NO TRADE: {why}.")
        return False

    account = client.get_account()
    today_pnl = bot.day_pnl(account)
    risk_dollars = min(config.INTRADAY_RISK_PER_TRADE, config.MAX_DAILY_LOSS + today_pnl)
    in_use = sum(abs(float(p.market_value)) for p in client.get_all_positions())
    value_cap = min(config.INTRADAY_POSITION_VALUE, float(account.equity) - in_use)
    qty = size(plan["risk_ps"], plan["entry"], risk_dollars, value_cap)
    context = build_context(signal, plan, daily, bot.recent_headlines(clients, symbol), now)
    blocked = journal.blocking_rules(context, journal.approved_rules(), model["conditions"])

    reasons = []
    if trades_today(state, day, key) >= config.INTRADAY_MAX_TRADES_PER_MODEL:
        reasons.append("this model already traded today")
    if state["entries_by_day"].get(day, 0) >= config.MAX_TRADES_PER_DAY:
        reasons.append(f"max {config.MAX_TRADES_PER_DAY} trades per day reached")
    if today_pnl <= -config.MAX_DAILY_LOSS:
        reasons.append(f"daily loss limit hit ({today_pnl:+.2f})")
    if symbol in state["open"] or bot.held_qty(client, symbol) > 0:
        reasons.append(f"already holding or tracking {symbol}")
    if signal["direction"] == "short" and not account.shorting_enabled:
        reasons.append("shorting is disabled on the Alpaca account")
    if qty < 1:
        reasons.append(f"size rounds to 0 shares (${risk_dollars:.0f} risk / ${plan['risk_ps']:.2f} stop, "
                       f"${max(value_cap, 0):,.0f} of position value available)")
    if blocked:
        reasons.append(f"blocked by APPROVED lessons.md rule(s) {', '.join(blocked)}")

    sign = 1 if signal["direction"] == "long" else -1
    sizes = plan_lots(plan, qty)
    how = f"limit {plan['entry']:.2f}" if limit is not None else f"market near {plan['entry']:.2f}"
    log.info(
        f"{tag}: {signal['direction'].upper()} signal ({signal['summary']}): {how}, stop {plan['stop']:.2f}, "
        f"{qty} sh, risk ${qty * plan['risk_ps']:.2f}. "
        + (f"Target {plan['target']:.2f} ({plan['planned_rr']:g}R), one bracket." if plan["single"] else
           f"Scale-out every {plan['step']:.2f} ({plan['planned_rr']:g}R): "
           f"{' / '.join(str(q) for q in sizes) or 'none'} sh from {plan['target']:.2f}.")
    )
    if reasons:
        log.info(f"{tag}: NO TRADE: {'; '.join(reasons)}.")
        return False

    mark = journal.MET
    gates = [[text, mark] for text in signal["gates"]] + [
        ["One trade per day for this model", mark],
        [f"Hard limit: max {config.MAX_SHARES_PER_TRADE} shares and ${config.MAX_POSITION_VALUE:,.0f} per position "
         f"({qty} sh, ${qty * plan['entry']:,.0f}); no margin", mark],
        [f"Hard limit: daily loss under ${config.MAX_DAILY_LOSS:,.0f} (today {today_pnl:+.2f})", mark],
        [f"Hard limit: max {config.MAX_TRADES_PER_DAY} trades per day", mark],
        ["Hard limit: stop at entry (bracket order on every lot)", mark],
        ["No APPROVED lessons.md rule blocks the entry", mark],
    ]
    items = journal.checklist(context, gates, model["conditions"])
    grade, grade_reason = journal.grade(items)
    log.info(f"{tag}: grade {grade} ({grade_reason}).")
    if dry_run:
        log.info(f"{tag}: dry run: no order placed.")
        return False

    lots = []
    for k, lot_qty in enumerate(sizes, start=1):
        take = step_price(plan["entry"], plan["step"], sign, k)
        request = dict(
            symbol=symbol, qty=lot_qty, side=OrderSide.BUY if sign == 1 else OrderSide.SELL,
            time_in_force=TimeInForce.GTC, order_class=OrderClass.BRACKET,
            take_profit=TakeProfitRequest(limit_price=take),
            stop_loss=StopLossRequest(stop_price=plan["stop"]),
            client_order_id=f"{BOT_ORDER_TAG}{key}-{k}-{uuid.uuid4().hex[:12]}",  # tells the bot's orders apart
        )
        try:
            order = client.submit_order(
                LimitOrderRequest(limit_price=plan["entry"], **request) if limit is not None else MarketOrderRequest(**request))
        except Exception as e:
            log.error(f"{tag}: lot {k} ({lot_qty} sh, take-profit {take:.2f}) was rejected: {e}")
            break
        lots.append({"k": k, "qty": lot_qty, "order_id": str(order.id), "take": take, "stop": plan["stop"],
                     "state": "pending", "tp_id": None, "stop_id": None})
    if not lots:
        return False
    log.info(f"{tag}: submitted {signal['direction'].upper()} ladder of {len(lots)} bracket order(s), "
             f"{sum(lot['qty'] for lot in lots)} sh.")

    state = fresh_state()
    state["entries_by_day"][day] = state["entries_by_day"].get(day, 0) + 1
    state.setdefault("intraday_trades_by_day", {}).setdefault(day, {})[key] = trades_today(state, day, key) + 1
    state["open"][symbol] = {
        "symbol": symbol, "direction": signal["direction"], "model": key, "qty": sum(lot["qty"] for lot in lots),
        "setup": model["setup"], "entry_order_id": lots[0]["order_id"], "entry": None, "entry_time": None,
        "stop": plan["stop"], "target": plan["target"], "stop_order_id": None, "target_order_id": None,
        "context": context, "checklist": items, "grade": grade, "grade_reason": grade_reason, "adopted": False,
        "lots": lots, "base": plan["entry"], "step": plan["step"], "partials": [],
    }
    if limit is not None:
        state["open"][symbol].update(signal_start=signal["time"].isoformat(), expire=signal["expire"].isoformat())
    journal.save_state(state)

    if limit is not None:
        log.info(f"{tag}: limit order(s) resting until {signal['expire']:%H:%M} ET.")
    else:
        time.sleep(2)
        reconcile_ladder(clients, symbol)  # records the fills and the stop/take-profit leg ids
    return True


def follow(client, order_id):
    """The order as it is now: a replaced order points to its replacement."""
    order = client.get_order_by_id(order_id)
    for _ in range(10):
        if order.status != OrderStatus.REPLACED or not order.replaced_by:
            break
        order = client.get_order_by_id(order.replaced_by)
    return order


def forget_unfilled(state, symbol, key):
    """Drop a trade none of whose entry orders filled; it doesn't use up the day's trade."""
    del state["open"][symbol]
    day = bot.now_et().date().isoformat()
    state["entries_by_day"][day] = max(0, state["entries_by_day"].get(day, 0) - 1)
    by_model = state.setdefault("intraday_trades_by_day", {}).setdefault(day, {})
    by_model[key] = max(0, by_model.get(key, 0) - 1)
    journal.save_state(state)
    log.info(f"{symbol} {key}: entry order(s) cancelled unfilled.")


def reconcile_ladder(clients, symbol, ratchet=True, own_cancels=False):
    """One pass over a scale-out trade: pick up entry fills, take-profit steps and stops, move
    the remaining stops one step behind the last step filled, and journal the trade once
    nothing is left. own_cancels: the bot just cancelled the exits itself (flatten), so cancelled
    exits are not taken as a close outside the bot. Returns "open", "closed", or None when there is no such trade."""
    client = clients.trading
    state = fresh_state()
    trade = state["open"].get(symbol)
    if not trade or not trade.get("lots"):
        return None
    tag = f"{symbol} {trade['model']}"
    sign = 1 if trade["direction"] == "long" else -1
    now = bot.now_et()
    expired = trade.get("expire") and now >= pd.Timestamp(trade["expire"])

    def exit_fill(lot, order, reason, qty=None):
        trade["partials"].append({"qty": qty or lot["qty"], "price": round(float(order.filled_avg_price), 2),
                                  "time": journal.to_et(order.filled_at or now).isoformat(), "reason": reason})

    for lot in trade["lots"]:
        if lot["state"] == "pending":
            order = client.get_order_by_id(lot["order_id"], GetOrderByIdRequest(nested=True))
            filled = float(order.filled_qty or 0)
            if order.status == OrderStatus.FILLED:
                lot.update(state="open", fill=float(order.filled_avg_price),
                           filled_at=journal.to_et(order.filled_at or now).isoformat())
                for leg in order.legs or []:
                    is_stop = leg.order_type in (OrderType.STOP, OrderType.STOP_LIMIT)
                    lot["stop_id" if is_stop else "tp_id"] = str(leg.id)
                log.info(f"{tag}: lot {lot['k']} filled, {lot['qty']} sh at {lot['fill']:.2f} "
                         f"(take-profit {lot['take']:.2f}, stop {lot['stop']:.2f}).")
            elif order.status in bot.DONE_STATUSES:
                lot["state"] = "cancelled"
                if filled > 0:  # part of the lot filled before the cancel: its exit legs never started, so close it
                    lot.update(qty=filled, fill=float(order.filled_avg_price),
                               filled_at=journal.to_et(order.filled_at or now).isoformat())
                    out = client.submit_order(MarketOrderRequest(
                        symbol=symbol, qty=filled, side=OrderSide.SELL if sign == 1 else OrderSide.BUY,
                        time_in_force=TimeInForce.DAY))
                    out = bot.wait_for_fill(client, out.id)
                    if out.status == OrderStatus.FILLED:
                        exit_fill(lot, out, "Partly filled lot closed", filled)
                    log.warning(f"{tag}: lot {lot['k']} was cancelled with {filled:g} sh filled; closed them at market.")
            elif expired:
                try:
                    client.cancel_order_by_id(lot["order_id"])
                    log.info(f"{tag}: lot {lot['k']} not filled by {pd.Timestamp(trade['expire']):%H:%M}; cancelling it.")
                except Exception:
                    pass
        if lot["state"] == "open":
            leg_statuses = []
            for leg_key, new_state, reason in (("tp_id", "tp", f"Step {lot['k']}"), ("stop_id", "stop", "Stop")):
                if not lot.get(leg_key):
                    continue
                order = follow(client, lot[leg_key])
                lot[leg_key] = str(order.id)
                leg_statuses.append(order.status)
                if order.status == OrderStatus.FILLED:
                    lot["state"] = new_state
                    exit_fill(lot, order, reason)
                    log.info(f"{tag}: {reason.lower()}: closed {lot['qty']} sh at {float(order.filled_avg_price):.2f}.")
                    break
            if not own_cancels and lot["state"] == "open" and leg_statuses and all(st in bot.DONE_STATUSES for st in leg_statuses):
                lot["state"] = "orphaned"  # its exits were cancelled by someone else (e.g. on the Alpaca site)

    orphaned = [lot for lot in trade["lots"] if lot["state"] == "orphaned"]
    if orphaned:
        settle_orphaned(clients, symbol, trade, orphaned, now, exit_fill)

    filled_lots = [lot for lot in trade["lots"] if "fill" in lot]
    if filled_lots:
        shares = sum(lot["qty"] for lot in filled_lots)
        trade["entry"] = round(sum(lot["fill"] * lot["qty"] for lot in filled_lots) / shares, 2)
        trade["entry_time"] = min(lot["filled_at"] for lot in filled_lots)
        trade["qty"] = shares
        if "futures" not in trade:  # first fill: send the same trade to the futures account
            trade["futures"] = webhook.open_trade(symbol, trade)

    live = [lot for lot in trade["lots"] if lot["state"] == "open"]
    steps_done = max([lot["k"] for lot in trade["lots"] if lot["state"] == "tp"], default=0)
    want = stop_after(trade["base"], trade["step"], sign, trade["stop"], steps_done)
    crossed = False
    if ratchet:
        for lot in live:
            if abs(lot["stop"] - want) < 0.005:
                continue
            try:
                new = client.replace_order_by_id(lot["stop_id"], ReplaceOrderRequest(stop_price=want))
                lot["stop_id"], lot["stop"] = str(new.id), want
                log.info(f"{tag}: step {steps_done} filled; stop on lot {lot['k']} ({lot['qty']} sh) moved to {want:.2f}.")
            except Exception as e:
                price = bot.latest_price(clients, symbol, want)
                crossed = crossed or (price - want) * sign <= 0.02
                log.warning(f"{tag}: could not move the stop on lot {lot['k']} to {want:.2f} ({e}); price {price:.2f}.")
    journal.save_state(state)

    if crossed:  # price is already back through the new stop level: act as that stop would have
        flatten_ladder(clients, symbol, "Stop")
        return "closed"
    if any(lot["state"] in ("pending", "open") for lot in trade["lots"]):
        return "open"
    if not trade["partials"]:
        forget_unfilled(state, symbol, trade["model"])
        return "closed"
    reason = close_reason(trade["partials"])
    webhook.close_trade(symbol, trade, reason)
    journal.record_ladder_close(state, symbol, reason)
    return "closed"


def settle_orphaned(clients, symbol, trade, lots, now, exit_fill):
    """Lots whose stop and take-profit were cancelled outside the bot. Shares no longer in the
    Alpaca position were closed by hand: record them at that closing fill. Shares still held have
    no stop any more, so close them at market."""
    client = clients.trading
    tag = f"{symbol} {trade['model']}"
    sign = 1 if trade["direction"] == "long" else -1
    close_side = OrderSide.SELL if sign == 1 else OrderSide.BUY
    try:
        position = client.get_open_position(symbol)
        held = abs(float(position.qty)) if (float(position.qty) > 0) == (sign == 1) else 0.0
    except Exception:
        held = 0.0
    still_open = sum(lot["qty"] for lot in trade["lots"] if lot["state"] == "open")
    by_hand = max(0.0, min(sum(lot["qty"] for lot in lots), sum(lot["qty"] for lot in lots) + still_open - held))

    if by_hand:
        ours = {str(v) for lot in trade["lots"] for k, v in lot.items() if k.endswith("_id") and v}
        since = min(pd.Timestamp(lot["filled_at"]) for lot in trade["lots"] if "filled_at" in lot)
        try:
            fills = client.get_orders(GetOrdersRequest(
                status=QueryOrderStatus.CLOSED, symbols=[symbol], side=close_side, limit=50,
                after=since.tz_convert("UTC").to_pydatetime()))
        except Exception:
            fills = []
        fills = sorted((o for o in fills if o.status == OrderStatus.FILLED and str(o.id) not in ours and o.filled_at),
                       key=lambda o: o.filled_at)

        class Fill:  # what exit_fill reads from an order
            filled_avg_price = (float(fills[-1].filled_avg_price) if fills
                                else bot.latest_price(clients, symbol, trade["entry"]))
            filled_at = fills[-1].filled_at if fills else now
        exit_fill(None, Fill, "Closed outside the bot", by_hand)
        log.warning(f"{tag}: {by_hand:g} sh were closed outside the bot at {Fill.filled_avg_price:.2f}; recorded.")

    rest = sum(lot["qty"] for lot in lots) - by_hand
    if rest > 0:
        out = bot.wait_for_fill(client, client.submit_order(MarketOrderRequest(
            symbol=symbol, qty=rest, side=close_side, time_in_force=TimeInForce.DAY)).id)
        if out.status == OrderStatus.FILLED:
            exit_fill(None, out, "Orders cancelled outside the bot; closed at market", rest)
        log.warning(f"{tag}: the stop on {rest:g} sh was cancelled outside the bot; closed them at market.")
    for lot in lots:
        lot["state"] = "outside"


def cancel_open_orders(client, symbol):
    """Cancel every open order on the symbol (bracket legs that still hold the shares)."""
    try:
        for o in client.get_orders(GetOrdersRequest(status=QueryOrderStatus.OPEN, symbols=[symbol], limit=100)):
            try:
                client.cancel_order_by_id(o.id)
            except Exception:
                pass
    except Exception as e:
        log.warning(f"{symbol}: could not list open orders to cancel ({e}).")


class ReadOnlyTrading:
    """Dry runs: reads go to Alpaca; anything that would place, change or cancel an order raises."""
    BLOCKED = {"submit_order", "cancel_order_by_id", "cancel_orders", "replace_order_by_id",
               "close_position", "close_all_positions"}

    def __init__(self, client):
        self._client = client

    def __getattr__(self, name):
        if name in self.BLOCKED:
            def refuse(*args, **kwargs):
                raise RuntimeError(f"dry run: {name} is blocked")
            return refuse
        return getattr(self._client, name)


def flatten_ladder(clients, symbol, reason):
    """Cancel what is resting and close what is left of a scale-out trade at market."""
    client = clients.trading
    state = fresh_state()
    trade = state["open"].get(symbol)
    if not trade or not trade.get("lots"):
        return
    if webhook.close_trade(symbol, trade, reason) is not None:  # futures first, whatever happens on Alpaca
        journal.save_state(state)
    for lot in trade["lots"]:
        order_id = lot["order_id"] if lot["state"] == "pending" else lot.get("stop_id") if lot["state"] == "open" else None
        if order_id:
            try:
                client.cancel_order_by_id(order_id)  # cancelling one bracket leg cancels the other
            except Exception:
                pass  # already filled or cancelled
    time.sleep(2)
    if reconcile_ladder(clients, symbol, ratchet=False, own_cancels=True) != "open":
        return  # everything had already filled or been cancelled; it is journaled
    state = fresh_state()
    trade = state["open"][symbol]
    live = [lot for lot in trade["lots"] if lot["state"] == "open"]
    if live:
        order, error = None, None
        for attempt in range(40):  # the shares are free once every exit leg's cancel has landed
            try:          # (on 2026-12-02 a take-profit leg took 14 s to cancel after its stop)
                order = client.close_position(symbol)
                break
            except Exception as e:
                error = e
                if attempt % 5 == 4:
                    cancel_open_orders(client, symbol)
                time.sleep(2)
        if order is None:
            log.error(f"{symbol}: could not close {sum(lot['qty'] for lot in live)} sh at market ({error}); "
                      f"check Alpaca. The next run closes it at 9:35.")
            return
        order = bot.wait_for_fill(client, order.id)
        if order.status != OrderStatus.FILLED:
            log.warning(f"{symbol}: closing order not filled yet (status={order.status.value}); check Alpaca.")
            return
        for lot in live:
            lot["state"] = "flat"
        trade["partials"].append({"qty": sum(lot["qty"] for lot in live), "price": round(float(order.filled_avg_price), 2),
                                  "time": journal.to_et(order.filled_at or bot.now_et()).isoformat(), "reason": reason})
        log.info(f"{symbol}: closed the remaining {sum(lot['qty'] for lot in live)} sh at "
                 f"{float(order.filled_avg_price):.2f} ({reason}).")
    for lot in trade["lots"]:
        if lot["state"] == "pending":
            lot["state"] = "cancelled"
    if trade["partials"]:
        journal.record_ladder_close(state, symbol, close_reason(trade["partials"]))
    else:
        forget_unfilled(state, symbol, trade["model"])


def cancel_resting(clients, key, why):
    """Cancel entry orders that have not filled. Returns "filled" if some of the ladder had
    filled (that part stays as the day's trade), "cancelled" if none had, None if nothing rested."""
    symbol, tag = MODELS[key]["symbol"], f"{MODELS[key]['symbol']} {key}"
    trade = fresh_state()["open"].get(symbol)
    if not trade or trade.get("model") != key or not trade.get("lots"):
        return None
    pending = [lot for lot in trade["lots"] if lot["state"] == "pending"]
    if not pending:
        return None
    log.info(f"{tag}: cancelling {len(pending)} unfilled entry order(s) ({why}).")
    for lot in pending:
        try:
            clients.trading.cancel_order_by_id(lot["order_id"])
        except Exception:
            pass  # already filled or cancelled; the next look says which
    time.sleep(3)
    reconcile_ladder(clients, symbol)
    return "filled" if symbol in fresh_state()["open"] else "cancelled"


def sync(clients):
    """Bring the state file up to date with Alpaca: crossover trades, then scale-out trades."""
    bot.reconcile(clients, fresh_state())
    for symbol in list(open_intraday(fresh_state())):
        reconcile_ladder(clients, symbol)


def wait_and_sync(clients, until):
    """Sleep until `until`, checking open scale-out trades every POLL_SECONDS on the way."""
    while (left := (until - bot.now_et()).total_seconds()) > 0:
        time.sleep(min(left, POLL_SECONDS))
        if open_intraday(fresh_state()):
            try:
                sync(clients)
            except Exception:
                log.exception("Intraday: trade check failed; trying again shortly")


def flatten_open_trades(clients, reason, only_before=None):
    """Close (or cancel) open intraday trades. `only_before` limits it to trades opened before
    that day (leftovers). Returns how many it handled."""
    sync(clients)
    handled = 0
    for symbol, trade in open_intraday(fresh_state()).items():
        if only_before and trade.get("entry_time") and journal.to_et(trade["entry_time"]).date().isoformat() >= only_before:
            continue
        if trade.get("lots"):
            flatten_ladder(clients, symbol, reason)
        elif trade["entry"] is None:
            state = fresh_state()
            clients.trading.cancel_order_by_id(trade["entry_order_id"])
            del state["open"][symbol]
            journal.save_state(state)
            log.info(f"{symbol}: cancelled an unfilled entry order ({reason}).")
        else:
            bot.exit_trade(clients, fresh_state(), symbol, False, reason=reason)
        handled += 1
    return handled


def manage(clients, flatten_at, deadline=None):
    """Watch open trades (moving stops as steps fill) until they close or the flatten time.
    A GitHub run stops at `deadline` and leaves the rest to the --flatten job; the stops and
    take-profits stay on Alpaca in the meantime."""
    while True:
        sync(clients)
        trades = open_intraday(fresh_state())
        if not trades:
            log.info("Intraday: no open intraday trade. Done for the day.")
            return
        now = bot.now_et()
        if now >= flatten_at:
            flatten_open_trades(clients, f"End-of-day flatten ({flatten_at:%H:%M})")
            return
        if deadline is not None and now >= deadline:
            log.info(f"Intraday: still in {', '.join(trades)} at this run's time limit; stops and take-profits "
                     f"are on Alpaca and the {config.INTRADAY_FLATTEN_AT} job takes over.")
            return
        time.sleep(POLL_SECONDS)


def run_flatten(scheduled):
    """The 15:55 job on GitHub. GitHub often starts scheduled jobs 30-50 minutes late, and this
    job also takes over the watching of open trades when the morning job reaches its time limit,
    so it starts from early afternoon and manages until 15:55 itself. Starts outside
    13:30-15:58 ET exit at once, and so does any day with no open intraday trade."""
    now = bot.now_et()
    day = now.date().isoformat()
    lo, hi = (et_time(day, t) for t in FLATTEN_START_WINDOW)
    if scheduled and not (lo <= now < hi):
        print(f"{now:%H:%M} ET is outside the {FLATTEN_START_WINDOW[0]}-{FLATTEN_START_WINDOW[1]} flatten start window; skipping.")
        return
    if not open_intraday(fresh_state()):
        print("No open intraday trade; nothing to flatten.")
        return
    bot.setup_logging()
    try:
        log.info("===== Intraday flatten job =====")
        clients = bot.Clients()
        flatten_at = flatten_time(clients, day)
        if bot.now_et() < flatten_at:
            log.info(f"Intraday: watching open trade(s) until {flatten_at:%H:%M} ET.")
        manage(clients, flatten_at)
    except Exception:
        log.exception("Intraday: flatten failed")
        sys.exit(1)


def check_model(clients, key, day, daily, dry_run, cache):
    """One look at a model after a 5-minute bar completes. Returns True when it is done for the day."""
    model = MODELS[key]
    symbol, tag = model["symbol"], f"{model['symbol']} {key}"
    now = bot.now_et()
    boundary = now.floor("5min")
    m1 = live_minutes(clients, symbol, day, now)
    for _ in range(3):  # the latest IEX minute can land a few seconds late
        if not m1.empty and m1.index[-1] >= boundary - pd.Timedelta(minutes=1):
            break
        time.sleep(3)
        m1 = live_minutes(clients, symbol, day, bot.now_et())
    levels = None
    if model.get("levels") and now >= et_time(day, config.SWEEP_FIRST_ENTRY):
        if key not in cache:
            cache[key] = live_levels(clients, symbol, day, daily)
            log.info(f"{tag}: {describe_levels(cache[key])}")
        levels = cache[key]
    result = model["find"](five_min_bars(m1, day, now), day, daily, levels)
    if result["status"] == "wait":
        log.info(f"{tag}: {now:%H:%M} {result['why']}.")
        return False
    if result["status"] == "none":
        log.info(f"{tag}: NO TRADE: {result['why']}.")
        return True
    signal = result["signal"]
    if bot.now_et() - signal["time"] > pd.Timedelta(seconds=90):
        log.info(f"{tag}: NO TRADE: the signal ({signal['summary']}) completed at {signal['time']:%H:%M}, "
                 f"before the bot was watching (now {bot.now_et():%H:%M}); too late to act on it.")
        return True
    place(clients, key, signal, daily, dry_run)
    return True


def check_limit_model(clients, key, day, daily, dry_run, cache):
    """One look at a limit-entry model after a 5-minute bar completes: watch resting orders,
    or place them for a setup that just completed. Returns True when it is done for the day."""
    model = MODELS[key]
    symbol, tag = model["symbol"], f"{model['symbol']} {key}"
    now = bot.now_et()
    cutoff = et_time(day, model["cutoff"])
    state = fresh_state()
    trade = state["open"].get(symbol)
    resting = trade is not None and trade.get("model") == key and trade["entry"] is None
    if trade is not None and not resting:
        return True  # filled: the stops and take-profits are working
    if not resting and trades_today(state, day, key) >= config.INTRADAY_MAX_TRADES_PER_MODEL:
        return True
    if not resting and now > cutoff + pd.Timedelta(seconds=90):
        log.info(f"{tag}: NO TRADE: no setup filled by {model['cutoff']} ET.")
        return True

    m1 = live_minutes(clients, symbol, day, now, start=config.IFVG_STRUCTURE_FROM)
    orders = model["orders"](structure_bars(m1, day, now), day)
    if resting:
        placed_until = pd.Timestamp(trade["expire"])
        expire = min([placed_until] + [o["expire"] for o in orders if o["time"].isoformat() == trade.get("signal_start")])
        if now < expire:
            return False
        why = "order flow turned the other way" if expire < placed_until else f"not filled in {config.IFVG_ORDER_MINUTES} minutes"
        if cancel_resting(clients, key, why) == "filled":
            return True
        return bot.now_et() > cutoff
    fresh = [o for o in orders if pd.Timedelta(0) <= now - o["time"] <= pd.Timedelta(seconds=90)]
    if fresh:
        place(clients, key, fresh[-1], daily, dry_run)
    return False


def decision_end(day, key):
    """When a model has nothing left to decide: its cutoff, plus the life of a resting order."""
    end = et_time(day, MODELS[key]["cutoff"])
    return end + pd.Timedelta(minutes=config.IFVG_ORDER_MINUTES) if MODELS[key].get("limit") else end


def run_live(args):
    started = bot.now_et()
    clients = bot.Clients()
    if args.dry_run:
        clients.trading = ReadOnlyTrading(clients.trading)
    day = started.date().isoformat()
    keys = [args.model] if args.model else list(MODELS)
    names = ", ".join(f"{MODELS[k]['symbol']} {k}" for k in keys)
    log.info(f"===== Intraday models started ({names}{', dry run' if args.dry_run else ''}) =====")
    state = fresh_state()
    journal.ensure_lessons_file()
    journal.session_briefing(state)
    clock = clients.trading.get_clock()
    if bot.market_closed_today(clients.trading, clock):
        log.info("Intraday: market is closed today. Nothing to do.")
        return
    flatten_at = flatten_time(clients, day)
    deadline = started + RUN_BUDGET if args.scheduled else None
    last_decision = max(decision_end(day, k) for k in keys)

    if bot.now_et() < last_decision:
        sleep_until(et_time(day, "09:35:05"))  # the first 5-minute bar completes at 9:35
    if not args.dry_run:  # a dry run only reads: no syncing, closing or journaling of real trades
        sync(clients)
        if flatten_open_trades(clients, "Flatten of a previous day's trade (missed the end-of-day close)", only_before=day):
            log.info("Intraday: closed a trade left open from a previous day.")

    state = fresh_state()
    pending = []
    for key in keys:
        symbol = MODELS[key]["symbol"]
        trade = state["open"].get(symbol)
        if trade and trade.get("model") == key and trade["entry"] is None:
            log.info(f"{symbol} {key}: entry order(s) already resting; watching them.")
            pending.append(key)
        elif trades_today(state, day, key) >= config.INTRADAY_MAX_TRADES_PER_MODEL:
            log.info(f"{symbol} {key}: already traded today.")
        elif trade:
            log.info(f"{symbol} {key}: {symbol} is already in a tracked trade.")
        elif bot.now_et() >= et_time(day, MODELS[key]["cutoff"]):
            log.info(f"{symbol} {key}: started after its {MODELS[key]['cutoff']} ET cutoff. Nothing to do today.")
        else:
            pending.append(key)

    daily = {key: bot.fetch_bars(MODELS[key]["symbol"], config.LOOKBACK_DAYS, clients) for key in pending}
    cache = {}
    while pending:
        for key in list(pending):
            check = check_limit_model if MODELS[key].get("limit") else check_model
            try:
                if check(clients, key, day, daily[key], args.dry_run, cache):
                    pending.remove(key)
            except Exception:
                log.exception(f"{MODELS[key]['symbol']} {key}: check failed; trying again on the next bar")
        if not pending or bot.now_et() >= min(last_decision + pd.Timedelta(minutes=2), flatten_at):
            break
        # until the next 5-minute bar: pick up fills and move stops on anything already open
        next_bar = bot.now_et().floor("5min") + FIVE + pd.Timedelta(seconds=5)
        if args.dry_run:
            sleep_until(next_bar)
        else:
            wait_and_sync(clients, next_bar)
    if args.dry_run:
        log.info("Intraday: dry run finished; nothing was placed, changed or closed.")
        return
    for key in pending:  # never leave an entry order resting with nobody watching it
        if MODELS[key].get("limit"):
            cancel_resting(clients, key, "end of the entry window")
    manage(clients, flatten_at, deadline)


# --------------------------------------------------------------------------- replay

def simulate_ladder(after, plan, sign, qty, skip_first_step):
    """Walk 1-minute bars through the scale-out. Returns the exits as [(qty, price, time, reason)].
    The stop is checked first in every bar, and a stop moved by a step applies from the next bar."""
    lots, done, stop, exits = plan_lots(plan, qty), 0, plan["stop"], []
    for i, (t, bar) in enumerate(after.iterrows()):
        if (bar["low"] <= stop) if sign == 1 else (bar["high"] >= stop):
            exits.append((sum(lots[done:]), stop, t, "Stop"))
            return exits
        if skip_first_step and i == 0:
            continue  # the bar a limit order fills in can stop out but is not credited with a step
        while done < len(lots):
            level = step_price(plan["entry"], plan["step"], sign, done + 1)
            if not ((bar["high"] >= level) if sign == 1 else (bar["low"] <= level)):
                break
            exits.append((lots[done], level, t, f"Step {done + 1}"))
            done += 1
        if done == len(lots):
            return exits
        stop = stop_after(plan["entry"], plan["step"], sign, plan["stop"], done)
    exits.append((sum(lots[done:]), float(after["close"].iloc[-1]), after.index[-1], "End-of-day flatten"))
    return exits


def replay_day(key, day, m1, daily, verbose, prev_m1=None):
    """Simulate one past day for one model. Returns a result dict."""
    model = MODELS[key]
    say = (lambda m: print(f"  {model['symbol']} {key}: {m}")) if verbose else (lambda m: None)
    prior = daily[daily.index.date < pd.Timestamp(day).date()]
    if len(prior) < config.ATR_PERIOD + 1:
        return {"day": day, "result": "no data", "why": "not enough daily history"}
    flatten_at = et_time(day, config.INTRADAY_FLATTEN_AT)
    is_limit = bool(model.get("limit"))
    if is_limit:
        signal, busy_until = None, None
        for order in model["orders"](structure_bars(m1, day), day):
            if busy_until is not None and order["time"] < busy_until:
                continue  # one resting order at a time
            got = limit_fill(order, m1)
            if got:
                signal, (start, entry) = order, got
                break
            busy_until = order["expire"]
            say(f"{order['time']:%H:%M} {order['direction'].upper()} limit {order['limit']:.2f} ({order['summary']}): "
                f"cancelled unfilled at {order['expire']:%H:%M}")
        if signal is None:
            say("NO TRADE: no setup filled")
            return {"day": day, "result": "no trade", "why": "no setup filled"}
        after = m1[(m1.index >= start) & (m1.index < flatten_at)]
    else:
        levels = None
        if model.get("levels"):
            prev_session = prev_m1[prev_m1.index.hour * 60 + prev_m1.index.minute >= 9 * 60 + 30] if prev_m1 is not None else None
            levels = levels_from(m1[m1.index < et_time(day, config.SWEEP_PREMARKET_END)], prev_session)
        result = model["find"](five_min_bars(m1, day), day, prior, levels)
        if result["status"] != "signal":
            say(f"NO TRADE: {result['why']}")
            return {"day": day, "result": "no trade", "why": result["why"]}
        signal = result["signal"]
        after = m1[(m1.index >= signal["time"]) & (m1.index < flatten_at)]
        if after.empty:
            return {"day": day, "result": "no data", "why": "no bars after the signal"}
        entry = float(after["open"].iloc[0])
    plan, why = plan_trade(signal, entry, model["min_stop_pct"], model.get("target_r"))
    if not plan:
        say(f"NO TRADE: {why}")
        return {"day": day, "result": "no trade", "why": why}
    sign = 1 if signal["direction"] == "long" else -1
    qty = size(plan["risk_ps"], entry, config.INTRADAY_RISK_PER_TRADE, config.INTRADAY_POSITION_VALUE)
    if qty < 1:
        say("NO TRADE: size rounds to 0 shares")
        return {"day": day, "result": "no trade", "why": "size rounds to 0 shares"}
    say(f"{signal['time']:%H:%M} {signal['direction'].upper()} ({signal['summary']}): "
        f"{'filled ' + format(after.index[0], '%H:%M') + ' at' if is_limit else 'entry'} {entry:.2f}, "
        f"stop {plan['stop']:.2f}, step {plan['step']:.2f} ({plan['planned_rr']:g}R), {qty} sh")
    exits = simulate_ladder(after, plan, sign, qty, is_limit)
    for lot_qty, price, t, reason in exits:
        say(f"{t:%H:%M} {reason}: {lot_qty} sh at {price:.2f}")
    pnl = sum((price - entry) * sign * lot_qty for lot_qty, price, _, _ in exits)
    r = pnl / (plan["risk_ps"] * qty)
    steps = sum(1 for e in exits if e[3].startswith("Step"))
    reason = close_reason([{"reason": e[3]} for e in exits])
    say(f"closed ({reason}) = {r:+.2f}R, ${pnl:+.2f}")
    exit_kind = "all steps" if exits[-1][3].startswith("Step") else "stop" if exits[-1][3] == "Stop" else "flatten"
    return {"day": day, "result": "trade", "direction": signal["direction"], "r": r, "pnl": pnl, "qty": qty,
            "exit": f"{exit_kind} after {steps} step(s)" if steps and exit_kind != "all steps" else exit_kind,
            "steps": steps, **plan}


def history_minutes(clients, symbol, start, end, premarket=False):
    """1-minute SIP bars for a date range, fetched in chunks: the regular session, plus the
    premarket from 4:00 (and a few earlier days, for the prior session) when `premarket` is set."""
    first_minute = 4 * 60 if premarket else 9 * 60 + 30
    parts, cursor = [], pd.Timestamp(start, tz=ET) - pd.Timedelta(days=6 if premarket else 0)
    stop = pd.Timestamp(end, tz=ET) + pd.Timedelta(days=1)
    limit = bot.now_et() - pd.Timedelta(minutes=16)
    while cursor < stop:
        chunk_end = min(cursor + pd.Timedelta(days=21), stop, limit)
        if chunk_end <= cursor:
            break
        df = fetch_minutes(clients, symbol, cursor, chunk_end, DataFeed.SIP)
        if not df.empty:
            minutes = df.index.hour * 60 + df.index.minute
            parts.append(df[(minutes >= first_minute) & (minutes < 16 * 60)])
        cursor = chunk_end
    return pd.concat(parts) if parts else pd.DataFrame()


def summarise(key, results, start, end):
    model = MODELS[key]
    counts = pd.Series([r["result"] for r in results]).value_counts().to_dict()
    print(f"\n{model['symbol']} {model['setup']}, {start} to {end}: {len(results)} trading days -> {counts}")
    trades = [r for r in results if r["result"] == "trade"]
    if not trades:
        return
    df = pd.DataFrame(trades)
    wins, losses = df[df.r > 0], df[df.r <= 0]
    avg_win = wins.r.mean() if len(wins) else 0.0
    avg_loss = -losses.r.mean() if len(losses) else 0.0
    equity = df.pnl.cumsum()
    drawdown = (equity.cummax().clip(lower=0) - equity).max()
    streak = longest = 0
    for r in df.r:
        streak = streak + 1 if r <= 0 else 0
        longest = max(longest, streak)
    print(f"Trades {len(df)} | win rate {len(wins) / len(df):.0%} | avg win {avg_win:+.2f}R | avg loss {-avg_loss:+.2f}R | "
          f"realized R:R {'1:%.2f' % (avg_win / avg_loss) if avg_loss else 'n/a'} | expectancy {df.r.mean():+.3f}R | total {df.r.sum():+.2f}R")
    for d, g in df.groupby("direction"):
        print(f"  {d:5}: {len(g)} trades, win rate {(g.r > 0).mean():.0%}, avg {g.r.mean():+.2f}R, total {g.r.sum():+.2f}R")
    print("  exits:", df["exit"].value_counts().to_dict())
    print(f"  steps reached: {df.steps.value_counts().sort_index().to_dict()} (trades by number of scale-out steps filled)")
    print(f"  at the configured size (avg {df.qty.mean():.0f} sh, avg risk ${(df.qty * df.risk_ps).mean():.0f}): "
          f"P&L ${df.pnl.sum():+,.0f}, worst day ${df.pnl.min():+,.0f}, max drawdown ${drawdown:,.0f}, "
          f"longest losing streak {longest}")
    print("  (no commissions or slippage; stop assumed first when a bar touches both)")


def run_replay(start, end, keys):
    clients = bot.Clients()
    days = [d.date().isoformat() for d in pd.bdate_range(start, end)]
    verbose = len(days) <= 5
    for key in keys:
        symbol = MODELS[key]["symbol"]
        daily = bot.alpaca_daily_bars(clients, symbol, (pd.Timestamp(start) - pd.Timedelta(days=60)).to_pydatetime())
        minutes = history_minutes(clients, symbol, start, end, premarket=bool(MODELS[key].get("premarket")))
        by_day = {d.isoformat(): g for d, g in minutes.groupby(minutes.index.date)} if not minutes.empty else {}
        sessions = sorted(by_day)
        results = []
        for i, day in enumerate(sessions):
            if day not in days:
                continue
            if verbose:
                print(f"{day}:")
            prev_m1 = by_day[sessions[i - 1]] if i else None
            results.append(replay_day(key, day, by_day[day], daily, verbose, prev_m1))
        if not verbose:
            summarise(key, results, start, end)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="live data, no orders")
    parser.add_argument("--model", choices=list(MODELS), help="only this model (default: both)")
    parser.add_argument("--replay", nargs="+", metavar="DATE", help="replay one day, or a start and end date")
    parser.add_argument("--scheduled", action="store_true",
                        help=f"GitHub run: start only between {START_WINDOW[0]} and {START_WINDOW[1]} ET, once a day; "
                             "stop after the last entry cutoff")
    parser.add_argument("--flatten", action="store_true", help="close open intraday trades (the 15:55 job)")
    args = parser.parse_args()
    if args.replay:
        run_replay(args.replay[0], args.replay[-1], [args.model] if args.model else list(MODELS))
        return
    if args.flatten:
        run_flatten(args.scheduled)
        return
    if args.scheduled:
        # GitHub's UTC schedule ignores daylight saving and can start an hour late; only the
        # first start inside the window runs, and only once per day.
        now, state = bot.now_et(), fresh_state()
        day = now.date().isoformat()
        lo, hi = (et_time(day, t) for t in START_WINDOW)
        if not (lo <= now < hi):
            print(f"{now:%H:%M} ET is outside the {START_WINDOW[0]}-{START_WINDOW[1]} start window; skipping.")
            return
        if state.get("intraday_last_start") == day:
            print(f"Already started today ({day}); skipping.")
            return
        state["intraday_last_start"] = day
        journal.save_state(state)
    bot.setup_logging()
    try:
        run_live(args)
    except Exception:
        log.exception("Intraday: run failed")
        sys.exit(1)
    finally:
        log.info("===== Intraday models finished =====")


if __name__ == "__main__":
    main()
