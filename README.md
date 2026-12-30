# BeekeepingForgeKit

[简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md)

## 1. 简介

零依赖 Python 3 养蜂计算工具：蜂群数量估算、蜂蜜产量与留蜜量、糖浆配比（1:1 / 2:1）、蜂箱容积与巢框数、越冬饲料估算，并附带瓦螨负荷与子脾出房日期等小工具。所有数字都是规划估算，请按本地气候、蜂种与箱型校准参数。

## 2. 功能

- 蜂群：按蜂覆盖巢框数估算成蜂数量与群势等级，反算所需巢框数
- 蜂蜜：按蜜框数估算产量，按气候留蜜标准计算可取蜜量与缺口
- 糖浆：1:1（春季刺激饲喂）与 2:1（秋季补饲）按糖、水或总重三种入口配比
- 蜂箱：朗氏深/中/浅继箱与 5 框交尾箱预设容积、自定义尺寸容积、可容纳巢框数
- 越冬：留蜜目标与冬季消耗取大值，算缺口、需糖量与加水量（含转化效率）
- 附加：瓦螨侵染率分级、蜂王/工蜂/雄蜂出房日期、蜂蜜折光度估算含水量

## 3. 安装

无需安装，克隆后在仓库根目录直接运行（Python 3.9+，零第三方依赖）：

```bash
python3 -m beekeepingforgekit --help
```

## 4. 命令行用法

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

输出为 JSON，便于脚本调用。

## 5. Python API

```python
from beekeepingforgekit import (
    estimate_population, harvestable_honey, syrup_from_sugar,
    box_preset, winter_feed_plan,
)

estimate_population(10, coverage=0.8)          # 16000
harvestable_honey(35, climate="temperate")     # 可取 15kg，留蜜 20kg
syrup_from_sugar(10, "2:1").water_litres       # 5.0
box_preset("langstroth_deep_10")["volume_litres"]
winter_feed_plan(colonies=4, current_stores_kg=40, climate="cold")
```

## 6. 公式与假设

- 成蜂数 = 覆盖框数 × 覆盖率 × 每框蜂数（默认 2000，中/浅框请调小）
- 留蜜标准（每群）：温和 15kg、温带 20kg、寒冷 25kg、严寒 30kg
- 糖浆比例按质量计；1 升水约 1kg
- 越冬需储量 = max(留蜜目标, 群数 × 月数 × 每群每月消耗)；需糖量 = 缺口 ÷ 转化效率（默认 0.8）
- 子脾周期：蜂王 16 天、工蜂 21 天、雄蜂 24 天
- 瓦螨分级：<1% 低、1%–3% 中、≥3% 高（仅为规划参考，防治请遵本地规范）

## 7. 测试

```bash
python3 -m unittest discover -s tests -v
```

共 50 项测试，覆盖全部计算函数、参数校验与 CLI 子命令。

## 8. 许可证

MIT，见 [LICENSE](LICENSE)。
