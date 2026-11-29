# Plant chandelier: bill of materials

Prices were checked 2026-11-09.

- **Verified**: the page was loaded and the price read.
- **Snippet**: seen only in search results. The site blocked fetching, so confirm
  the price and stock before buying.
- Amazon links are for you to open yourself (automation is barred there).

Design and rationale: [DESIGN.md](DESIGN.md).

## Light and electronics

| # | Part | Link | Price | Qty | Notes | Check |
|---|---|---|---|---|---|---|
| 1 | **Waveform CENTRIC HOME 95 CRI strip, 24 V, 2700 K**, PN 3004.27, 16 ft reel | [waveform](https://store.waveformlighting.com/products/ultra-high-95-cri-led-strip-lights-for-home-residential) (pick 2700K + **24V DC**) | $139 | 1 | Ra 95+, R9 > 90, TM-30 Rf 90+, 450 lm/ft, 10 mm wide, cut every 2". Constant-current per segment, so no dimming at the far end. Uses 6 ft. | verified, in stock |
| 2 | **Waveform CENTRIC DAYLIGHT 95 CRI strip, 24 V, 5000 K**, 16 ft reel | [waveform](https://store.waveformlighting.com/products/ultra-high-95-cri-led-strip-lights-for-commercial) (pick 5000K) | $139 | 1 | Same specs and family. Page shows PN 3004.40 for 4000K, so 5000K should be 3004.50. Uses 6 ft. | verified, in stock |
| 3 | **QuinLED An-Penta-Mini** (ESP32-C3, 5-ch PWM, 12-48 V, fused) | [drzzs.com](https://www.drzzs.com/shop/an-penta-mini/) | $39 | 1 | L1 = GPIO5 → 5000 K, L2 = GPIO4 → 2700 K ([pinout](https://quinled.info/quinled-an-penta-mini-pinout-guide/)) | verified, 110 in stock |
| 3b | (alt) QuinLED An-Penta-Plus (ESP32, Ethernet) | [drzzs.com](https://www.drzzs.com/shop/an-penta-plus/) | $52 | – | Pins GPIO33 / GPIO32, board `esp32dev`, and a bigger case | verified |
| 4 | **Mean Well GST90A24-P1M**, 24 V 3.75 A plug-in brick | [amazon B0131V8XWQ](https://www.amazon.com/dp/B0131V8XWQ) | $26 | 1 | Plug is **5.5 × 2.5 mm** (not 2.1). The AC inlet is C14, so it needs a C13 PC power cord. The load is 64 W. | verified by research agent |
| 4b | (alt, hardwire on top of the halo) Mean Well LPV-100-24, IP67 | [amazon B01DM238P6](https://www.amazon.com/dp/B01DM238P6) | $29.45 | – | Only if feeding from a ceiling box. The mains splices go in a listed enclosure. | verified by research agent |
| 5 | 5.5 × 2.5 mm female barrel pigtail | any, e.g. search "5.5x2.5 female pigtail 18AWG" | ~$8 | 1 | Joins the brick to the ceiling cord | – |
| 6 | White 18/2 SPT-1 lamp cord, 25 ft | e.g. Cerrowire at Home Depot ([category](https://homedepot.com/b/Electrical-Wire/BellO/Cerrowire/White/Not-Specified/N-5yc1vZbm7vZ54iZ6guZ1z0liptZ1z0nd9s)) | ~$9 | 1 | Wall outlet → ceiling → down one cable. 18 AWG over 5 m drops 2% at full power. | snippet |
| 7 | White adhesive cable clips, 50-pack | [amazon B0D4DT4181](https://www.amazon.com/dp/B0D4DT4181) | ~$8 | 1 | For the ceiling run | snippet |
| 8 | 22 AWG hookup wire, red/black/white (silicone) | any | ~$10 | ~2 m each | Corner jumpers: V+, 5000 K −, 2700 K − | – |

The Waveform 2-pin solderless connectors (PN 3071, $26 per 10) are optional;
soldering the corner jumpers is neater and they're hidden on top.

## Halo and hanging

| # | Part | Link | Price | Qty | Notes | Check |
|---|---|---|---|---|---|---|
| 9 | **Halo plate + crown plate**, laser-cut | [SendCutSend 5052 aluminium](https://sendcutsend.com/materials/5052-aluminum/). Upload `cad/halo_plate.dxf` and `cad/crown_plate.dxf`. | quote on upload | 1 each | 0.125" 5052-H32, **black matte powder coat**, units mm. The halo is 737 × 638 mm (29.0 × 25.1"), inside SendCutSend's 30 × 36" powder-coat limit. | material and coat verified; price needs upload |
| 10 | **SuperLightingLED QSG-2511 channel, black, opal PC diffuser**, 1 m | [superlightingled](https://www.superlightingled.com/aluminum-led-strip-channel-for-20mm-cct-led-light-strip-p-4846.html) | $10.98 (incl. black) | 2 | 22.5 mm inside (two 10 mm strips), 10.7 mm tall, comes with clips. Cut each into three 310 mm pieces. Order end caps: **6 plain + 6 with wire hole**. Opal passes 60-65% of the light: ask whether a frosted (~80%) diffuser fits, which would add ~25% PPFD. | verified |
| 10b | (alt) SuperLightingLED QSG-2416, 20.5 mm inside | [superlightingled](https://www.superlightingled.com/black-aluminum-led-light-strip-channel-for-20mm-double-row-led-strip-p-4845.html) | $11.98 | – | Tight fit for two 10 mm strips | verified |
| 11 | **Cable gripper, 1/16", 1/4-20 male stud**, LEDmate CAG-SLSE-16-1420M | [ledsupply](https://www.ledsupply.com/suspension-hardware/gripper-1-4-20-male-thread) | $2.39 | 12 | One at each end of the 6 cables. The plate holes are 6.8 mm. Add 12 × 1/4-20 nuts and lock washers (hardware store). | listing verified |
| 12 | **1/16" 7×7 stainless aircraft cable**, 50 ft | [zoro 33RG71](https://www.zoro.com/zoro-select-cable-116-in-50-ft-7-x-7-ss-33rg71/i/G1962040/) | $18.29 | 1 | 96 lb working load per cable. Each cable carries about 4 lb. | snippet |
| 13 | 304 stainless spring snap hooks, ~40 mm, 10-pack | [amazon B0HK8437R6](https://www.amazon.com/dp/B0HK8437R6) | ~$9 | 1 | Clip each pot hanger through the 8 mm corner hole | snippet |
| 14 | Thermally conductive double-sided tape, 20-25 mm | any (e.g. 3M 8805/8810) | ~$12 | 2 m | Channel → plate, for heat transfer. The clips do the holding. | – |

## Pots and plants

I found no off-the-shelf 6" self-watering pot that both hangs and has a closed
bottom. Two options:

| # | Option | Link | Price | Qty | Notes | Check |
|---|---|---|---|---|---|---|
| 15 | **Bloem Ariana 6" self-watering pot** (sealed reservoir, not a hanging pot) + a DIY 3-leg hanger | [amazon B01N9M3P8Q](https://www.amazon.com/dp/B01N9M3P8Q) or Target | ~$11 | 6 | Drill three 3 mm holes just under the rim, **above** the reservoir. Make the legs from the leftover 1/16" cable with crimp ferrules, or 2 mm black cord, joined at a small ring. The ring takes the snap hook. | snippet |
| 15b | 6.5" self-watering hanging planter (Walmart) | [walmart 5823001757](https://www.walmart.com/ip/5823001757) | ? | 6 | Comes with a hanger. The listing mentions drainage holes: check that they drain into the reservoir and not out the bottom. | snippet |

Plants: see DESIGN.md. In short, pothos, *Scindapsus pictus*, *Philodendron
hederaceum* 'Micans' / 'Brasil', *Rhaphidophora*, *Peperomia* 'Hope'.

## Optional

| # | Part | Link | Price | Notes |
|---|---|---|---|---|
| 16 | DANOPLUS DP-355 quantum PAR meter | [amazon B0BTYW7SDP](https://www.amazon.com/dp/B0BTYW7SDP) | ~$60-120 | Budget meters are ±15-25%, which is fine for setting levels (snippet) |
| 17 | 1/8IP threaded cord grip, black | [amazon B0986MWMVQ](https://www.amazon.com/dp/B0986MWMVQ) | ~$9 / 10 | Only for the hardwire option, in the crown's 10.5 mm centre hole (snippet) |

## Rough total

| Item | Cost |
|---|---|
| Strips | $278 |
| Controller | $39 |
| Power supply and cord bits | ~$60 |
| Channel | ~$25 + end caps |
| Hanging hardware | ~$75 |
| Pots | ~$66 |
| **Total** | **≈ $550, plus the SendCutSend plates** |

The plates have no quote yet. Upload the DXFs to SendCutSend to get one.

About 10 ft of each strip is left over.
