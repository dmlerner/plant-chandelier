# Grow-light cost and schedule (todo red8, 2026-12-04)

> **Update 2026-12-04 (todo mrnq):** the "Plants" Shelly (.208 relay 0) no longer has a
> schedule. It now powers four office Hue bulbs (office_7/8/14/15), stays always on, and Hue
> controls the light. The cabinet rows below are history.

## The short answer

- **A 100 W light costs about 2.6-4.6¢ an hour, so $100-150 a year** on your plan (SDG&E
  TOU-DR1 Baseline tier, after the baseline credit). Run 12 h a day, that's about $10-14 a month.
- **Your metered plant light (the cabinet, Shelly "Plants Channel 1") draws 36 W, not 100 W.**
  "100 W" on a grow light is usually an "equivalent" rating. It costs about $45-53 a year.
  The two greenhouse plugs (Kasa HS103) have no power meter, so their real draw is unknown.
- **Hours matter more than timing.** Cost scales directly with hours on. For the same 12 hours,
  timing changes the yearly cost by about 16% ($124 vs $147 per 100 W): on-peak (4-9 pm, every day) costs 40-46¢, off-peak 28-33¢,
  super off-peak (midnight-6 am, and weekend mornings to 2 pm) 21-26¢.
- **Sunrise-to-sunset is backwards for a light that helps the sun.** It gives the plants the
  most lamp light in June (14.3 h, sunset 8 pm, so 4 h of on-peak) and the least in December
  (10 h), when the sun is weakest and they need it most.
- **Not running it when the sun is down is fine for the plants, and so is a cap on hours.**
  It just means less light in total. The plants count photons per day (DLI), and at houseplant
  light levels a lamp photon is worth about the same at 7 am, noon or 7 pm.

## What I changed

**Update 2026-12-10 (todo md0f): superseded.** Alex asked for one schedule for all the
plant plugs. The greenhouse plugs and the new "monstera" Tapo P115 (192.168.0.216,
`switch.monstera_plug`, ~74 W) now follow the plants plug's AppDaemon `plants_plug` app (todo
wdqq): on once Alex is up (never before sunrise, or before 08:30 in guest mode, noon
fallback), off at sunset + 1 h or 12 h after coming on, whichever is first. In December that
is about 07:00 to 17:40, so the greenhouse now runs ~1.7 h into SDG&E on-peak again. The
`grow_lights` app is retired, and the greenhouse plugs' own device-side sunset-off rules are
disabled (kept on the plugs) so they don't cut the lights an hour early. The table below is the
red8 history.

The AppDaemon `grow_lights` app (`~/appdaemon/apps/apps.yaml`, commit `09613886d98e`) now takes
an `off_at` per light:

| light | before | now | why |
|---|---|---|---|
| greenhouse, greenhouse back (Kasa) | sunrise to sunset | **sunrise to 16:00** | Skips on-peak. Example City sunset is never before 16:40, so winter loses at most 45 min a day and summer, when the sun is strong, loses up to 4 h. Saves about $40 a year per 100 W of light (28%). |
| plant cabinet (Shelly, 36 W) | 08:00 to sunset (8.7 h now) | **08:00 to 20:00 (12 h)** | Your cabinet reference (`plant_cabinet_climate/docs/cabinet-climate-reference-v2.md`) sets 12 h fixed. In the cabinet the lamp is the only light, so the old sunset cut its daily light by about a quarter in winter. This costs about $7.60 a year more. |

Guest mode still holds every light until 08:30. The greenhouse plugs keep their own
device-side sunset-off as a backstop. To undo either change, delete its `off_at` line
(the default is sunset).

## Cost by schedule (per 100 W, 2027)

From `tools/light_cost.py` (5-minute steps, real Example City sunrise and sunset, SDG&E TOU
holidays). Multiply by 0.36 for the cabinet light.

| schedule | hours/yr | kWh | $/yr | ¢/kWh | Dec $ | Jul $ |
|---|---|---|---|---|---|---|
| sunrise to sunset (greenhouse before) | 4457 | 446 | 142 | 31.9 | 10.12 | 13.91 |
| 08:00 to sunset (cabinet before) | 3865 | 386 | 126 | 32.5 | 8.89 | 12.23 |
| 12 h, 08:00-20:00 (cabinet now) | 4380 | 438 | 147 | 33.5 | 12.83 | 12.28 |
| 12 h, 06:00-18:00 | 4380 | 438 | 137 | 31.3 | 12.32 | 11.08 |
| 12 h, 04:00-16:00 (no on-peak) | 4380 | 438 | 124 | 28.3 | 11.48 | 9.58 |
| 10 h, 06:00-16:00 (no on-peak) | 3650 | 365 | 106 | 29.1 | 9.86 | 8.26 |
| sunrise to 16:00 (greenhouse now) | 3527 | 353 | 103 | 29.1 | 9.20 | 8.36 |

Cost of one hour of 100 W, after the credit:

| | super off-peak | off-peak | on-peak 4-9 pm |
|---|---|---|---|
| winter (Nov-May) | 2.6¢ | 3.3¢ | 4.0¢ |
| summer (Jun-Oct) | 2.1¢ | 2.8¢ | 4.6¢ |

## How the plan prices it

- **Rates:** SDG&E 4/1/2026 TOU-DR1 Baseline tier total rates, minus the 8.5¢ credit you get
  on every kWh while the month stays under 130% of baseline. These are the same numbers
  `~/homeassistant/scripts/oil_heater_cost_report.py` uses, which were checked against your bills.
  In a month over 130% (Feb-Mar 2026, while the panels were down), each kWh costs 8.5¢ more,
  so a 100 W light costs about 1¢ an hour more.
- **Solar (NEM):** you are a net consumer on NEM, so a kWh the light uses while the panels export
  is a kWh you don't get credit for. It costs about the same as buying one. Sunny hours are not free.
- **Generation:** local utility, a little cheaper than these bundled rates, so these
  figures run slightly high.

## What the plants need

- **Total light per day (DLI) is what grows them.** A supplemental lamp adds the same photons
  whenever it runs. Running it while the sun is out is not wasted, and running it only then is
  not harmful: low-light houseplants are far from light saturation, so the photons add up.
- **They need a dark period.** Keep at least 8 h dark. 12-16 h of light suits most foliage
  plants. Every schedule above leaves 8+ h of dark.
- **Short-day bloomers are the exception.** Christmas cactus, kalanchoe and poinsettia need long,
  fully dark nights in fall to bloom. A light running past sunset in their room would stop
  that. Ending by 16:00 helps them.
- **The cheapest window, overnight super off-peak, I left alone.** Only 6 weekday hours fit in it, and
  they save about 0.7¢ an hour per 100 W over daytime off-peak, about $15 a year. In return the lights would be on at
  night in rooms you use, and short-day plants would get no night. That isn't worth it.
- **If you want more winter light for the greenhouse plants,** move the on-time earlier (e.g.
  06:00 fixed instead of sunrise). A 06:00-16:00 schedule costs $106 a year per 100 W and gives a
  steady 10 h a day. I kept sunrise because the plugs were on sunrise on purpose and a light
  coming on in the dark may bother someone.
