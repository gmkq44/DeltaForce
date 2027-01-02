# 电脑版切片软件设定表 v1（Entina TINA2S）

- 打印机：喷头最高 260 °C，热床最高 100 °C，喷嘴 0.4 mm，料 1.75 mm
- 「原本」= 软件默认值（从你的截图抄下来的）
- **粗体** = 要改的；没有粗体 = 保持原本
- 一次只打一种料；换料以后记得改温度

## Basic 分页

| 设定 | 原本 | PLA | PETG（透明） | TPU 95A（透明） |
|---|---|---|---|---|
| Material | — | PLA | **PETG**（没有就选 PLA 再改温度） | **TPU**（没有就选 PLA 再改温度） |
| Layer Height（层高） | 0.1 | **0.2** | **0.2** | **0.2** |
| Speed（速度） | 40 | **50** | 40 | **20** |
| Infill（填充） | 20% | 20%（要坚固就 100%） | 20%（卡扣、小零件 100%） | 看零件：套子 100% |
| Support（支撑） | — | 看零件，能不用就不用 | 看零件 | 尽量不用（TPU 支撑很难拆） |
| Filament Temp（喷头） | 200 | 200（拉丝多就 195） | **240**（拉丝多就 235） | **225**（拉丝多就 220） |
| Adhesion（底部附着） | None | None；底面小或会翘就 **Brim** | 小零件 **Brim** | 窄的零件 **Brim**，底面大就 Skirt |
| Platform Temp（热床） | 60 | 60 | **75** | **50** |

## Advanced → Speed

| 设定 | 原本 | PLA | PETG | TPU 95A |
|---|---|---|---|---|
| Top/Bottom Speed | 30 | 30 | 30 | **20** |
| Outer shell speed | 17 | 17 | 17 | **15** |
| Inner shell speed | 20 | 20 | 20 | **17** |
| Infill Speed | 40 | 40 | 40 | **20** |
| Support Infill Speed | 45 | 45 | 45 | **20** |
| Support Interface Speed | 30 | 30 | 30 | **20** |
| Initial Layer Speed | 22 | 22 | 22 | **15** |
| Travel speed（空跑） | 65 | **120** | **120** | **100** |
| Raft Top / Middle / Base | 40 / 33 / 20 | 不用改 | 不用改 | 不用改 |

## Advanced → Infill

| 设定 | 原本 | 全部料 |
|---|---|---|
| Infill Pattern | Grid | Grid（有 Gyroid 可以选 Gyroid，比较均匀） |
| Infill Before Walls | 不勾 | 不勾 |
| Outer Before Inner Walls | 不勾 | 不勾 |

## Advanced → Support（要开支撑时才有用）

| 设定 | 原本 | 全部料 |
|---|---|---|
| Support Pattern | Zig Zag | Zig Zag |
| Overhang angle for support | 60 | 60 |
| Support infill density | 15% | 15% |
| Support Top Gap | 0.18 | 0.18（PETG 可以加到 **0.25**，比较好拆） |
| Support Bottom Gap | 0.1 | 0.1 |
| Distance X/Y | 0.7 | 0.7 |
| Enable Support Interface | 勾 | 勾 |
| Support Top / Bottom Thickness | 0.8 / 0.8 | 0.8 / 0.8 |
| Support Interface Density | 70% | 70% |
| Support Interface Infill Pattern | Lines | Lines |
| Connect Support | 不勾 | 不勾 |

## Advanced → Build Plate Adhesion

| 设定 | 原本 | PLA | PETG | TPU 95A |
|---|---|---|---|---|
| Brim line amount（裙边圈数） | 20 | **5** | **6** | **5** |
| Skirt Line Count | 2 | 2 | 2 | 2 |
| Raft Air Gap / Extra Margin / Base thickness | 0.19 / 8 / 0.35 | 不用改 | 不用改 | 不用改 |
| Initial Layer Z Overlap | 0.09 | 0.09 | 0.09 | 0.09 |

## Advanced → Retraction（回抽，拉丝主要靠这里）

| 设定 | 原本 | PLA | PETG | TPU 95A |
|---|---|---|---|---|
| Horizontal Travel Retraction | 勾 | 勾 | 勾 | 勾 |
| Retract at Layer Change | 不勾 | **勾** | **勾** | 不勾 |
| Retraction speed | 28 | **35** | **30** | **20** |
| Retraction distance | 3 | **4** | **3.5** | **1** |
| Retraction Minimum Travel | 0.8 | 0.8 | 0.8 | 0.8 |
| Z Hop When Retracted | 勾（高度 0） | **不勾** | **不勾** | **不勾** |
| Z Hop Height | 0 | 0 | 0 | 0 |
| Limit Support Retractions | 勾 | 勾 | 勾 | 勾 |

## Advanced → Material

| 设定 | 原本 | PLA | PETG | TPU 95A |
|---|---|---|---|---|
| Filament flow | 95% | 95% | 95% | **100%** |
| Filament Diameter | 1.75 | 1.75 | 1.75 | 1.75 |
| Initial layer Increment（第一层加温） | 15 | **10**（第一层 210） | **10**（第一层 250） | **5**（第一层 230） |
| Infill Flow | 90 | 90 | 90 | **100** |
| Support Flow | 90 | 90 | 90 | 90 |

## Advanced → Travel

| 设定 | 原本 | 全部料 |
|---|---|---|
| Combing Mode | Off | **All**（没有 All 就选 Within Infill） |

## Advanced → Machine / Line Width

| 设定 | 原本 | 全部料 |
|---|---|---|
| Right Nozzle Diameter | 0.4 | 0.4（不要改，除非换喷嘴） |
| 所有 Line Width | 0.4（Infill 0.5） | 不用改 |
| Initial Layer Line Width Factor | 125% | 125% |

## Seam（Z 接缝）

| 设定 | 原本 | 全部料 |
|---|---|---|
| Z Seam Type | Shortest | Shortest；想把接缝藏在背面就选 User Specified，再填 X / Y |

## 常见问题

| 问题 | 先试 |
|---|---|
| 很多粗丝 | Combing 开 All → Travel 120 → 回抽照上表 → 温度降 5 °C → **料可能受潮：PLA 45–50 °C、PETG 60 °C、TPU 50 °C 烘 4–6 小时** |
| 第一层不黏 | 平台擦干净（酒精）、Adhesion 开 Brim、平台温度加 5 °C |
| 零件黏太紧拿不下来（PETG 常见） | 等平台完全凉；软磁铁平台就弯一下；不要硬撬 |
| TPU 在送料齿轮打结 | 速度再慢（15）、回抽再少（0.5 或关掉） |
| 层跟层裂开 | 温度加 5 °C、速度慢一点 |
