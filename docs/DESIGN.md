# Plant chandelier: design

A ceiling-hung hexagonal light halo with six trailing plants hanging from its
corners. The halo is the room light and the plants' grow light at once, so the
light has to be both high colour quality and genuinely flicker-free and smoothly
dimmable. Parts and links: [BOM.md](BOM.md). Concept images: `images/`.

![concept](../images/render.png)

| | |
|---|---|
| ![side view](../images/side_view.png) | ![PPFD map](../images/ppfd_map.png) |

## Shape: why a hexagon, not a circle

The obvious design, a round LED ring with the strip facing down, does not work
with good LEDs. A flat LED strip lying face-down in a horizontal circle has to
bend *within its own plane*, and flexible PCB strip cannot do that. The only
strips that do (side-bend neon flex, zig-zag "S" strip) are low-CRI and come in
limited whites. So the halo is built from six **straight** aluminium channels.
Any high-CRI strip and any normal channel and diffuser can be used. The six
channels sit under a **laser-cut 1/8" aluminium hexagon** (`cad/halo_plate.dxf`),
which:

- holds the geometry exactly (no bending, no jig)
- is the heatsink (black powder coat radiates well)
- has every hole pre-cut: cable grippers, pot carabiners, channel clips, and
  wire pass-throughs so the jumpers between channels run over the top, out of sight

The dimensions are 29" (737 mm) across the corners, 25" (638 mm) across the
flats, and a 50 mm band. The plate weighs 0.87 kg. 29" keeps the part inside
SendCutSend's 30 × 36" powder-coat limit. Each side carries a 310 mm channel
holding 12" (six 2" cut segments) of each strip.

## Hanging and the plants

- **Six 1/16" aircraft cables** run from a 130 mm crown plate on the ceiling to
  the six corners. Grippers let you level the halo and set its height (24"
  below an 8'6" ceiling as drawn).
- The crown plate (`cad/crown_plate.dxf`) has slots at the standard 3.5" spacing
  of ceiling-box screws. Any ceiling box installed for a light fixture is rated
  for 50 lb (NEC 314.27), and the loaded chandelier is about 10 kg (22 lb). With
  no box, use two #10 wood screws into a joist, through the same slots, with the
  slots running along the joist.
- **Each pot hangs from its own corner** by its own hanger and a mini carabiner
  through an 8 mm hole. Each pot's load therefore goes straight up its cable,
  and the plate carries no bending.
  - To water a plant, unclip that pot, water it at the sink, and clip it back.
  - The pots are self-watering with closed bottoms, so nothing drips onto the
    table.
- The pot drops are staggered (6-10" from the halo to the rim) so it reads as
  a chandelier, not a shelf.
  - Keep them short: the light falls off fast with distance (table below).
- **Plants.** At the light levels below, choose low-to-medium-light trailers:
  - pothos ('Global Green', 'Marble Queen')
  - *Scindapsus pictus* 'Exotica' and 'Silvery Ann' (silver, near-iridescent)
  - *Philodendron hederaceum* 'Micans' (velvet) and 'Brasil'
  - *Rhaphidophora*
  - *Peperomia* 'Hope'

  Hoyas will live but won't bloom at this light. Avoid succulents such as
  string-of-pearls.

## Light: how much the plants get

The figures come from `tools/ppfd.py`, a numerical line-source model. It assumes
both strips at full power, 1476 lm/m per strip (450 lm/ft), an opal diffuser
that passes 75% of the light (the vendor quotes 60-65% for opal), and
0.014 µmol/s per lm.

| Depth below LEDs | PPFD at a corner pot | DLI over a 13 h day |
|---|---|---|
| 10 cm (foliage tops, with the 6-10" drops) | ~95 µmol/m²/s | ~4.5 mol/m²/day |
| 15 cm | ~75 | ~3.6 |
| 25 cm | ~55 | ~2.5 |
| 35 cm (long vines) | ~40 | ~1.9 |

That is a good low-light houseplant level: pothos and philodendron want about
3-6 mol/m²/day. It is not a high-light grow light. To get more:

- shorten the pot drops: the foliage tops get the most light
- use a frosted diffuser instead of opal (about 25% more light)
- lengthen the day, or run the evening phase brighter
- move the pot holes from the corners toward the middle of each side, where
  the light is about 30% stronger (the PPFD map shows this)

The coffee table, 1.5 m below, gets about 500 lux at full power. That is good
room light, and well dimmed in the evening.

**Measure it.** Once it's built, put a PAR meter where the leaves are and
adjust the day brightness and pot drops. This model is an estimate within ±25%.

## Light quality

The strips are **Waveform Lighting CENTRIC 95-CRI, 24 V**. Two strips run side
by side in each channel: CENTRIC HOME 2700 K and CENTRIC DAYLIGHT 5000 K.
Waveform's store pages give 95 CRI and R9 > 90 for both.

- The 2700 K datasheet gives Ra 95+, R9 90+, R13 90+, TM-30 Rf 90+, Rg ~100.
  - High R9 (saturated red) matters here. Low-CRI LEDs make leaves look grey-green
    and skin look ill.
  - Rg ~100 means the colours are not artificially boosted.
- Waveform says the CENTRIC strips have extra circuitry for flicker-free output
  at full power. That is the strip's own constant-current regulation; dimming is
  still our PWM.
- Mixing the two channels gives any white from 2700 K to 5000 K. Both strips at
  full power is ~3500 K, which is also the most light, so the day setting
  defaults to 3500 K.

## Dimming: flicker-free and smooth

What makes a dimmed LED look bad, and what this design does about each:

| Problem | Cause | Here |
|---|---|---|
| Visible flicker or strobing (phantom array when you move your eyes) | PWM at a few hundred Hz to 2 kHz (most cheap controllers) | PWM at **9.8 kHz**. That is over 3x the IEEE 1789 "no observable effect at any modulation depth" limit of 3 kHz. |
| Banding in phone photos and video | Rolling shutter shorter than the PWM period | At 9.8 kHz the period is 0.1 ms, so banding needs a shutter faster than 1/10000 s. Indoors that essentially never happens. If you ever see it, switch to 19.5 kHz (one line in the YAML). |
| Steps or jumps when fading near the bottom | Too few PWM steps at low duty | **13-bit** PWM (8192 steps). On the C3's 80 MHz clock, 9.8 kHz is the fastest frequency that keeps 13 bits; 19.5 kHz drops to 12. |
| The slider is all at the top: 50% looks almost like 100% | The eye is logarithmic | `gamma_correct: 2.2`, so the slider is roughly perceptually even |
| The bottom 10% of the slider does nothing, or 1% is too bright | Dead zone or no floor | `min_power` sets the slider's 1% at the faintest visible level. Tune it once by eye. |
| Pops when changing | Instant changes | 1.5 s default fade. The schedule's sunrise fades over 30 min, and the move into evening over 20 min. |
| Colour shifts as it dims | Constant-current (CCR) dimming changes the phosphor's operating point | PWM keeps every LED at its rated current, so the colour holds all the way down |

Why PWM instead of "true DC" constant-current dimming:

- Analog CCR drivers (e.g. Mean Well HLG/XLG 0-10 V) usually bottom out at
  5-10%, and they shift colour as they dim.
- High-frequency PWM goes down to a fraction of a percent with no colour shift,
  and is invisible at this frequency.
- Waveform recommends PWM at 25 kHz or more for film work. Its "FilmGrade
  flicker-free dimmer" reportedly uses 25 kHz PWM (a search snippet; the product
  page didn't load). Either way it is a manual knob with no Home Assistant
  control.

The controller is a **QuinLED An-Penta-Mini**: an ESP32-C3 with five good
MOSFET channels, fuses and 12-48 V input, designed for ~20 kHz PWM. It runs our
ESPHome firmware, `esphome/plant-chandelier.yaml`.

- **L1 (GPIO5): 5000 K strip.**
- **L2 (GPIO4): 2700 K strip.**

## Schedule (runs on the controller, not in HA)

The photoperiod runs **on the ESP32**, so the plants still get their day when
Home Assistant, Wi-Fi or the internet is down. The clock is SNTP, and the
schedule only waits for a valid time after boot.

| Phase | Default | Light |
|---|---|---|
| Sunrise | 07:00, 30-min fade | to Day |
| Day | 07:00-20:00 | 100%, 3500 K (both strips full) |
| Evening | 20:00-23:00, 20-min fade in | 35% slider (~10% output), 2700 K |
| Night | 23:00, 15-min fade out | off |

- Every time, level, colour temperature and the sunrise fade length is an
  entity in Home Assistant (`time.*` and `number.*`), and the device stores
  them across reboots.
- **Manual changes stick until the next phase boundary.** Dim it for a movie
  and it stays dimmed until 23:00. It does not snap back.
- `switch.plant_chandelier_plant_schedule` turns the schedule off for fully
  manual control. Turning it back on applies the current phase at once.
- `sensor.plant_chandelier_photoperiod` shows the hours of light per day.

## Electrical

```
wall outlet ── Mean Well GST90A24 (24 V, 90 W brick) ── 18/2 cord along ceiling ──┐
                                                                                  │ down one cable
                         halo top:  QuinLED An-Penta-Mini  ◄──────────────────────┘
                                     V+ ─────────┬───────────────► all strips' + (shared)
                                     L1 (5000 K −) ──────────────► 5000 K strip −
                                     L2 (2700 K −) ──────────────► 2700 K strip −
     6 channels daisy-chained: 3 jumper wires per corner (V+, 5000−, 2700−), up through
     the wire hole past one channel's end and down through the hole at the next
```

- **Only 24 V (Class 2) goes to the fixture.** No mains voltage is overhead and
  no electrician is needed. If there is a switched ceiling box at the spot, an
  alternative is the Mean Well LPV-100-24 mounted on top of the halo, fed by
  lamp cord from the box (see BOM.md). With that option you need to put the mains
  splices in a listed enclosure.
- **Load.** 6 sides × 0.305 m × 2 strips × 17.7 W/m ≈ **65 W**, about 2.7 A at
  full power. That is 70% of the brick's rating.
  - The drop over a 5 m 18 AWG run is about 0.55 V (2%), which is fine.
  - The total strip run per colour is 1.8 m, well under Waveform's 5 m maximum
    single-feed run.
- **Heat.** At full power, 65 W spread over the ~0.3 m² of black plate and
  channels runs about 15-20 °C above room temperature. That is fine for the
  LEDs. The plants are below, and the heat rises away from them. If you want
  the strips cooler, add `max_power: 0.85` to the two outputs; you lose 15% of
  the light.

## Assembly

1. **Plates.** Upload the two DXFs to SendCutSend: 0.125" 5052 aluminium, black
   powder coat, units mm. The underside is the side you see. Powder coat both
   sides.
2. **Channels.** Cut six 310 mm pieces of channel from 2 m. Stick a 12"
   (six 2" segments) piece of each strip in each one, both strips facing the
   same way with the + pads at the same end.
3. Solder the three-wire jumpers. Leave about 120 mm per corner: the wire goes up
   through one wire hole, across the top, and down the next.
   - At the feed corner, take the controller's three wires down the same way.
   - **Check the polarity on every segment before closing the diffusers.**
4. Fix the channels to the plate underside on the band's centre line, using the
   channel's clips through the 3.4 mm holes. Add a strip of thermal tape along
   the length for heat transfer.
5. Stick or screw the An-Penta-Mini on top of the plate next to the feed corner.
   Bring the 24 V cord in at its V+ / GND input.
6. Fit the 1/4-20 grippers to the six corner holes and the six crown holes,
   with a nut and lock washer on each.
   - Do the crown **before** it goes up. Its holes are on a 76 mm circle so the
     nuts sit inside a 4" ceiling box's opening.
   - On a bare joist with no box, put spacers on the two mounting screws.
   - Hang it, then level it with the grippers.
7. Pots: plant them, fill the reservoirs, and clip them on.

## Commissioning

1. Flash: `esphome run esphome/plant-chandelier.yaml`. Plug in by USB the first
   time; after that it updates over Wi-Fi.
   - Do not build inside Google Drive. PlatformIO fails on the space in the
     path. Copy the YAML and `secrets.yaml` to a local dir and build there.
   - Use a venv outside Drive (e.g. `/tmp`).
2. HA discovers it. Adopt it with the API key from `secrets.yaml`.
3. **Floor.** Turn the schedule off, set colour to 2700 K, and set brightness
   to 1%.
   - If it's dark, raise `min_power`; if it's too bright, lower it.
   - Repeat for 5000 K. The shared value is the higher of the two.
4. **Flicker check.** Point a phone at it in slow-motion video (240 fps) at 1%,
   10% and 50%. There should be no banding.
   - A cheap flicker meter, or the Photone app on iPhone, gives numbers.
5. **Light check.** Put a PAR meter at foliage height under a corner at full
   power. If you get under ~60 µmol/m²/s, shorten the pot drops or lengthen the
   day.
6. Turn the schedule back on.
