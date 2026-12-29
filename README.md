# Plant chandelier

A hexagonal LED halo (95+ CRI, 2700-5000 K tunable, 13-bit 9.8 kHz PWM) with six
trailing plants hanging from its corners. It is the room light and the plants'
grow light at once, and its photoperiod schedule runs on the ESP32. Home
Assistant control is through ESPHome.

- `docs/DESIGN.md`: the design and why: shape, light levels, flicker and
  dimming, wiring, assembly, commissioning
- `docs/BOM.md`: parts with purchase links and prices
- `docs/grow-light-cost-and-schedule.md`: what the grow lights cost on the SDG&E
  plan by schedule, what the plants need, and the current schedules (red8);
  `tools/light_cost.py` reproduces the numbers
- `docs/premade-options.md`: premade grow pendants for the living-room bay
  window (SolTech Aspect Gen 2 recommended), if building this is too much work
- `esphome/plant-chandelier.yaml`: controller firmware for the QuinLED An-Penta-Mini.
  `secrets.example.yaml` is the secrets template.
- `homeassistant/dashboard-card.yaml`: Lovelace card
- `cad/*.dxf`: laser-cut halo and crown plates for SendCutSend. Regenerate them
  with `tools/halo_dxf.py`.
- `tools/ppfd.py`: plant-light (PPFD and DLI) model and `images/ppfd_map.png`
- `tools/sketch.py`, `tools/render.py`: side view, ControlNet guide and mockup,
  and the SDXL concept render (uses the GPU venv in
  `~/gdrive_backup/coding/automatic1111/sd-cli/venv`)

Setup: `python3 -m venv .venv && .venv/bin/pip install esphome ezdxf matplotlib astral`.
Build the firmware **outside** Google Drive, because PlatformIO breaks on the
spaces in the Drive path. See DESIGN.md, "Commissioning".
