"""What a grow light costs on Alex's SDG&E plan, for several schedules (todo red8).

Rates: SDG&E 4/1/2026 TOU-DR1 Baseline tier total rates minus the 8.535c
baseline credit, the same table ~/homeassistant/scripts/oil_heater_cost_report.py
uses (checked against his bills there). TOU periods: on-peak 16-21 every day;
weekdays super off-peak 00-06 (and 10-14 in March/April); weekends and holidays
super off-peak 00-14. Summer = June-October. He is on NEM solar and a net
consumer, so a kWh used while the panels export costs about what a bought one does.

    .venv/bin/python tools/light_cost.py [--watts 100] [--year 2027]
"""
from __future__ import annotations

import argparse
import datetime as dt
from zoneinfo import ZoneInfo

from astral import LocationInfo
from astral.sun import sun

TZ = ZoneInfo("America/Los_Angeles")
SAN_DIEGO = LocationInfo("Example City", "USA", "America/Los_Angeles", 34.05, -118.24)

CREDIT = 0.08535
RATES = {  # $/kWh before the baseline credit
    "summer": {"on": 0.54054, "off": 0.36762, "super": 0.29919},
    "winter": {"on": 0.48220, "off": 0.41817, "super": 0.34705},
}


def holidays(year: int) -> set[dt.date]:
    """SDG&E TOU holidays (fixed-date ones plus the usual Monday/Thursday ones)."""
    def nth(month: int, weekday: int, n: int) -> dt.date:
        d = dt.date(year, month, 1)
        d += dt.timedelta((weekday - d.weekday()) % 7)
        return d + dt.timedelta(weeks=n - 1)

    def last(month: int, weekday: int) -> dt.date:
        d = dt.date(year, month + 1, 1) - dt.timedelta(1)
        return d - dt.timedelta((d.weekday() - weekday) % 7)

    return {dt.date(year, 1, 1), nth(2, 0, 3), last(5, 0), dt.date(year, 7, 4), nth(9, 0, 1),
            dt.date(year, 11, 11), nth(11, 3, 4), dt.date(year, 12, 25)}


def rate(t: dt.datetime, hol: set[dt.date]) -> float:
    season = "summer" if 6 <= t.month <= 10 else "winter"
    h = t.hour
    if 16 <= h < 21:
        period = "on"
    elif t.weekday() >= 5 or t.date() in hol:
        period = "super" if h < 14 else "off"
    elif h < 6 or (t.month in (3, 4) and 10 <= h < 14):
        period = "super"
    else:
        period = "off"
    return RATES[season][period] - CREDIT


def at(day: dt.date, hours: float) -> dt.datetime:
    return dt.datetime.combine(day, dt.time(), TZ) + dt.timedelta(hours=hours)


def suntimes(day: dt.date) -> tuple[dt.datetime, dt.datetime]:
    s = sun(SAN_DIEGO.observer, date=day, tzinfo=TZ)
    return s["sunrise"], s["sunset"]


def schedules():
    """name -> f(day) -> (on, off)."""
    def sr_ss(d):
        return suntimes(d)

    def eight_ss(d):
        return at(d, 8), suntimes(d)[1]

    def sr_capped_16(d):
        sr, ss = suntimes(d)
        return sr, min(ss, at(d, 16))

    return {
        "sunrise to sunset (window lights now)": sr_ss,
        "08:00 to sunset (cabinet light now)": eight_ss,
        "12 h fixed, 08:00-20:00": lambda d: (at(d, 8), at(d, 20)),
        "12 h fixed, 06:00-18:00": lambda d: (at(d, 6), at(d, 18)),
        "12 h fixed, 04:00-16:00 (no on-peak)": lambda d: (at(d, 4), at(d, 16)),
        "10 h fixed, 06:00-16:00 (no on-peak)": lambda d: (at(d, 6), at(d, 16)),
        "sunrise to sunset, but off by 16:00": sr_capped_16,
    }


def run(window, year: int, watts: float):
    hol = holidays(year)
    step = dt.timedelta(minutes=5)
    kwh_step = watts / 1000 * step.total_seconds() / 3600
    hours = dollars = 0.0
    by_month = [0.0] * 13
    day = dt.date(year, 1, 1)
    while day.year == year:
        on, off = window(day)
        t = on
        while t < off:
            r = rate(t, hol)
            dollars += r * kwh_step
            by_month[day.month] += r * kwh_step
            hours += step.total_seconds() / 3600
            t += step
        day += dt.timedelta(1)
    return hours, dollars, by_month


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--watts", type=float, default=100)
    ap.add_argument("--year", type=int, default=2027)
    a = ap.parse_args()
    print(f"{a.watts:g} W light, {a.year}, local TOU-DR1 utility rate after the credit")
    print(f"{'schedule':40} {'h/yr':>6} {'kWh':>6} {'$/yr':>7} {'c/kWh':>6} {'Dec $':>6} {'Jul $':>6}")
    for name, window in schedules().items():
        h, d, m = run(window, a.year, a.watts)
        kwh = h * a.watts / 1000
        print(f"{name:40} {h:6.0f} {kwh:6.0f} {d:7.2f} {100 * d / kwh:6.1f} {m[12]:6.2f} {m[7]:6.2f}")
    print("\ncents per hour of a 100 W light, after the credit:")
    for season in ("winter", "summer"):
        cells = ", ".join(f"{p} {10 * (RATES[season][p] - CREDIT):.1f}c" for p in ("super", "off", "on"))
        print(f"  {season}: {cells}")
    for label, d in (("Dec 21", dt.date(a.year, 12, 21)), ("Jun 21", dt.date(a.year, 6, 21))):
        sr, ss = suntimes(d)
        print(f"  {label}: sunrise {sr:%H:%M}, sunset {ss:%H:%M}, {(ss - sr).total_seconds() / 3600:.1f} h")


if __name__ == "__main__":
    main()
