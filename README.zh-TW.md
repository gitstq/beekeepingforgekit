# BeekeepingForgeKit

[简体中文](README.md) | [繁體中文](README.zh-TW.md) | [English](README.en.md)

## 1. 簡介

零依賴 Python 3 養蜂計算工具：蜂群數量估算、蜂蜜產量與留蜜量、糖漿配比（1:1 / 2:1）、蜂箱容積與巢框數、越冬飼料估算，並附帶瓦蟎負荷與子脾出房日期等小工具。所有數字都是規劃估算，請按本地氣候、蜂種與箱型校準參數。

## 2. 功能

- 蜂群：按蜂覆蓋巢框數估算成蜂數量與群勢等級，反算所需巢框數
- 蜂蜜：按蜜框數估算產量，按氣候留蜜標準計算可取蜜量與缺口
- 糖漿：1:1（春季刺激飼餵）與 2:1（秋季補飼）按糖、水或總重三種入口配比
- 蜂箱：朗氏深/中/淺繼箱與 5 框交尾箱預設容積、自訂尺寸容積、可容納巢框數
- 越冬：留蜜目標與冬季消耗取大值，算缺口、需糖量與加水量（含轉化效率）
- 附加：瓦蟎侵染率分級、蜂王/工蜂/雄蜂出房日期、蜂蜜折光度估算含水量

## 3. 安裝

無需安裝，複製後在倉庫根目錄直接執行（Python 3.9+，零第三方依賴）：

```bash
python3 -m beekeepingforgekit --help
```

## 4. 命令列用法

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

輸出為 JSON，便於腳本呼叫。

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

## 6. 公式與假設

- 成蜂數 = 覆蓋框數 × 覆蓋率 × 每框蜂數（預設 2000，中/淺框請調小）
- 留蜜標準（每群）：溫和 15kg、溫帶 20kg、寒冷 25kg、嚴寒 30kg
- 糖漿比例按質量計；1 公升水約 1kg
- 越冬需儲量 = max(留蜜目標, 群數 × 月數 × 每群每月消耗)；需糖量 = 缺口 ÷ 轉化效率（預設 0.8）
- 子脾週期：蜂王 16 天、工蜂 21 天、雄蜂 24 天
- 瓦蟎分級：<1% 低、1%–3% 中、≥3% 高（僅為規劃參考，防治請遵本地規範）

## 7. 測試

```bash
python3 -m unittest discover -s tests -v
```

共 50 項測試，覆蓋全部計算函數、參數校驗與 CLI 子命令。

## 8. 授權條款

MIT，見 [LICENSE](LICENSE)。
