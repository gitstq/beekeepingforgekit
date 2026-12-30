# BeekeepingForgeKit

[简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md)

## 1. Introduction

A zero-dependency Python 3 beekeeping calculator: colony population estimates, honey yield and how much to leave, sugar syrup ratios (1:1 / 2:1), hive box volume and frame capacity, and winter feed planning, plus varroa load and brood emergence helpers. All figures are planning estimates; calibrate the parameters to your climate, bee race and hive type.

## 2. Features

- Colony: adult bees and strength label from frames covered by bees, and the inverse
- Honey: yield from honey frames, harvestable amount and shortfall vs. a climate reserve
- Syrup: 1:1 (spring stimulative feeding) and 2:1 (autumn top-up) from sugar, water or total mass
- Hive: Langstroth deep/medium/shallow and 5-frame nuc presets, custom dimensions, frames that fit
- Winter: stores needed as the larger of reserve target and expected consumption, deficit, sugar and water required (with conversion efficiency)
- Extras: varroa infestation level, queen/worker/drone emergence dates, honey moisture from Brix

## 3. Installation

No installation needed; run from the repository root (Python 3.9+, no third-party dependencies):

```bash
python3 -m beekeepingforgekit --help
```

## 4. CLI Usage

```bash
python3 -m beekeepingforgekit population --frames 10 --coverage 0.8
python3 -m beekeepingforgekit honey --frames 14 --climate temperate
python3 -m beekeepingforgekit syrup --ratio 2:1 --sugar-kg 10
python3 -m beekeepingforgekit syrup --ratio 1:1 --water-litres 5
python3 -m beekeepingforgekit hive --preset langstroth_deep_10
python3 -m beekeepingforgekit winter --colonies 4 --months 5 --current-stores-kg 40 --climate cold
python3 -m beekeepingforgekit varroa --mites 6 --bees-sampled 300
python3 -m beekeepingforgekit brood --egg-laid 2026-04-01 --caste queen
```

Output is JSON for easy scripting.

## 5. Python API

```python
from beekeepingforgekit import (
    estimate_population, harvestable_honey, syrup_from_sugar,
    box_preset, winter_feed_plan,
)

estimate_population(10, coverage=0.8)          # 16000
harvestable_honey(35, climate="temperate")     # harvest 15 kg, leave 20 kg
syrup_from_sugar(10, "2:1").water_litres       # 5.0
box_preset("langstroth_deep_10")["volume_litres"]
winter_feed_plan(colonies=4, current_stores_kg=40, climate="cold")
```

## 6. Formulas and Assumptions

- Adult bees = frames covered × coverage × bees per frame (default 2000; lower it for medium/shallow frames)
- Winter reserve per colony: mild 15 kg, temperate 20 kg, cold 25 kg, severe 30 kg
- Syrup ratios are by mass; 1 litre of water ≈ 1 kg
- Stores needed = max(reserve target, colonies × months × monthly consumption); sugar = deficit ÷ conversion efficiency (default 0.8)
- Brood cycle: queen 16 days, worker 21 days, drone 24 days
- Varroa levels: <1% low, 1%–3% moderate, ≥3% high (planning reference only; follow local treatment guidance)

## 7. Tests

```bash
python3 -m unittest discover -s tests -v
```

50 tests cover every calculator, input validation and the CLI subcommands.

## 8. License

MIT, see [LICENSE](LICENSE).
