# 电脑版切片软件设定 v2（照软件画面的英文、顺序排）

- 顺序：Basic → Advanced 的分页从左到右（Speed, Infill, Support, Build Plate Adhesion, Retraction, Material, Travel, Machine, Line Width）→ 最下面 Seam。
  每一页**先左栏由上到下，再右栏由上到下**，跟你画面一样。
- ✏️ = 跟软件原本的数字不一样，**要改**；没有 ✏️ 的保持原本，不用动。
- 软件每次都会回到原本的数字，所以每次打印**只要照「快速清单」改 ✏️ 那几项**就好。
- Basic 分页的英文名是照之前截图记的，画面上如果名字有一点不一样，照位置找。


---

## PLA 200 °C

### 快速清单：只要改这 12 项（照顺序）

| # | 分页 | 英文设定（照软件） | 原本 | 改成 |
|---|---|---|---|---|
| 1 | Basic | `Material` | — | **PLA** |
| 2 | Basic | `Support` | — | **看零件** |
| 3 | Basic | `Layer Height` | 0.1 | **0.2** |
| 4 | Basic | `Speed` | 40 | **50** |
| 5 | Advanced → Speed | `Travel speed(mm/s)` | 65 | **120** |
| 6 | Advanced → Build Plate Adhesion | `Brim line amount` | 20 | **5** |
| 7 | Advanced → Retraction | `Retract at Layer Change` | 不勾 | **勾** |
| 8 | Advanced → Retraction | `Retraction speed(mm/s):` | 28 | **35** |
| 9 | Advanced → Retraction | `Retraction distance(mm):` | 3 | **4** |
| 10 | Advanced → Retraction | `Z Hop When Retracted` | 勾 | **不勾** |
| 11 | Advanced → Material | `Initial layer Increment(°C)` | 15 | **10** |
| 12 | Advanced → Travel | `Combing Mode` | Off | **All** |

<details><summary>完整列表（全部 71 项）</summary>

| 分页 | 英文设定（照软件） | 原本 | 填 | |
|---|---|---|---|---|
| Basic | `Material` | — | **PLA** | ✏️ |
| Basic | `Support` | — | **看零件** | ✏️ |
| Basic | `Layer Height` | 0.1 | **0.2** | ✏️ |
| Basic | `Speed` | 40 | **50** | ✏️ |
| Basic | `Infill` | 20% | 20%（要坚固 100%） |  |
| Basic | `Filament Temp` | 200 | 200 |  |
| Basic | `Adhesion` | None | None（会翘才 Brim） |  |
| Basic | `Platform Temp` | 60 | 60 |  |
| Advanced → Speed | `Top/Bottom Speed(mm/s)` | 30 | 30 |  |
| Advanced → Speed | `Outer shell speed(mm/s)` | 17 | 17 |  |
| Advanced → Speed | `Inner shell speed(mm/s)` | 20 | 20 |  |
| Advanced → Speed | `Infill Speed(mm/s)` | 40 | 40 |  |
| Advanced → Speed | `Support Infill Speed(mm/s)` | 45 | 45 |  |
| Advanced → Speed | `Support Interface Speed(mm/s)` | 30 | 30 |  |
| Advanced → Speed | `Initial Layer Speed(mm/s)` | 22 | 22 |  |
| Advanced → Speed | `Travel speed(mm/s)` | 65 | **120** | ✏️ |
| Advanced → Speed | `Raft Top Print Speed(mm/s)` | 40 | 40 |  |
| Advanced → Speed | `Raft Middle Print Speed(mm/s)` | 33 | 33 |  |
| Advanced → Speed | `Raft Base Print Speed(mm/s)` | 20 | 20 |  |
| Advanced → Infill | `Infill Pattern:` | Grid | Grid |  |
| Advanced → Infill | `Infill Before Walls:` | 不勾 | 不勾 |  |
| Advanced → Infill | `Outer Before Inner Walls:` | 不勾 | 不勾 |  |
| Advanced → Support | `Support Pattern:` | Zig Zag | Zig Zag |  |
| Advanced → Support | `Overhang angle for support(°):` | 60 | 60 |  |
| Advanced → Support | `Support infill density(%):` | 15 | 15 |  |
| Advanced → Support | `Support Top Gap(mm):` | 0.18 | 0.18 |  |
| Advanced → Support | `Support Bottom Gap(mm):` | 0.1 | 0.1 |  |
| Advanced → Support | `Distance X/Y(mm):` | 0.7 | 0.7 |  |
| Advanced → Support | `Enable Support Interface` | 勾 | 勾 |  |
| Advanced → Support | `Support Top Thickness(mm)` | 0.8 | 0.8 |  |
| Advanced → Support | `Support Bottom Thickness(mm)` | 0.8 | 0.8 |  |
| Advanced → Support | `Support Interface Density(%)` | 70 | 70 |  |
| Advanced → Support | `Support Interface Infill Pattern` | Lines | Lines |  |
| Advanced → Support | `Connect Support` | 不勾 | 不勾 |  |
| Advanced → Build Plate Adhesion | `Raft Air Gap(mm)` | 0.19 | 0.19 |  |
| Advanced → Build Plate Adhesion | `Raft Extra Margin(mm)` | 8 | 8 |  |
| Advanced → Build Plate Adhesion | `Raft Base thickness(mm)` | 0.35 | 0.35 |  |
| Advanced → Build Plate Adhesion | `Initial Layer Z Overlap` | 0.09 | 0.09 |  |
| Advanced → Build Plate Adhesion | `Brim line amount` | 20 | **5** | ✏️ |
| Advanced → Build Plate Adhesion | `Skirt Line Count` | 2 | 2 |  |
| Advanced → Retraction | `Horizontal Travel Retraction` | 勾 | 勾 |  |
| Advanced → Retraction | `Retract at Layer Change` | 不勾 | **勾** | ✏️ |
| Advanced → Retraction | `Retraction speed(mm/s):` | 28 | **35** | ✏️ |
| Advanced → Retraction | `Retraction distance(mm):` | 3 | **4** | ✏️ |
| Advanced → Retraction | `Retraction Minimum Travel(mm):` | 0.8 | 0.8 |  |
| Advanced → Retraction | `Z Hop When Retracted` | 勾 | **不勾** | ✏️ |
| Advanced → Retraction | `Z Hop Height(mm):` | 0 | 0 |  |
| Advanced → Retraction | `Limit Support Retractions` | 勾 | 勾 |  |
| Advanced → Material | `Filament flow(%):` | 95 | 95 |  |
| Advanced → Material | `Filament Diameter(mm):` | 1.75 | 1.75 |  |
| Advanced → Material | `Initial layer Increment(°C)` | 15 | **10** | ✏️ |
| Advanced → Material | `Infill Flow` | 90 | 90 |  |
| Advanced → Material | `Support Flow` | 90 | 90 |  |
| Advanced → Travel | `Combing Mode` | Off | **All** | ✏️ |
| Advanced → Machine | `Right Nozzle Diameter(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Outer Wall Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Inner Wall(s) Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Top/Bottom Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Infill Line Width(mm)` | 0.5 | 0.5 |  |
| Advanced → Line Width | `Support Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Initial Layer Line Width Factor(%)` | 125 | 125 |  |
| Advanced → Line Width | `Skirt/Brim Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Raft Top Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Raft Middle Line Width(mm)` | 0.7 | 0.7 |  |
| Advanced → Line Width | `Raft Base Line Width(mm)` | 0.8 | 0.8 |  |
| Advanced → Line Width | `Prime Tower Line Width(mm)` | 0.4 | 0.4 |  |
| 下面 Seam | `Z Seam Type` | Shortest | Shortest |  |
| 下面 Seam | `Z Seam X(mm)` | 100 | 100 |  |
| 下面 Seam | `Z Seam Y(mm)` | 400 | 400 |  |
| 下面 Seam | `Hiding Seam Preference` | Hide Seam | Hide Seam |  |
| 下面 Seam | `Z Seam Relative` | 不勾 | 不勾 |  |

</details>

---

## 透明 PETG 240 °C

### 快速清单：只要改这 16 项（照顺序）

| # | 分页 | 英文设定（照软件） | 原本 | 改成 |
|---|---|---|---|---|
| 1 | Basic | `Material` | — | **PETG（没有就选 PLA）** |
| 2 | Basic | `Support` | — | **看零件** |
| 3 | Basic | `Layer Height` | 0.1 | **0.2** |
| 4 | Basic | `Infill` | 20% | **100%（卡扣）** |
| 5 | Basic | `Filament Temp` | 200 | **240** |
| 6 | Basic | `Adhesion` | None | **Brim** |
| 7 | Basic | `Platform Temp` | 60 | **75** |
| 8 | Advanced → Speed | `Travel speed(mm/s)` | 65 | **120** |
| 9 | Advanced → Support | `Support Top Gap(mm):` | 0.18 | **0.25** |
| 10 | Advanced → Build Plate Adhesion | `Brim line amount` | 20 | **6** |
| 11 | Advanced → Retraction | `Retract at Layer Change` | 不勾 | **勾** |
| 12 | Advanced → Retraction | `Retraction speed(mm/s):` | 28 | **30** |
| 13 | Advanced → Retraction | `Retraction distance(mm):` | 3 | **3.5** |
| 14 | Advanced → Retraction | `Z Hop When Retracted` | 勾 | **不勾** |
| 15 | Advanced → Material | `Initial layer Increment(°C)` | 15 | **10** |
| 16 | Advanced → Travel | `Combing Mode` | Off | **All** |

<details><summary>完整列表（全部 71 项）</summary>

| 分页 | 英文设定（照软件） | 原本 | 填 | |
|---|---|---|---|---|
| Basic | `Material` | — | **PETG（没有就选 PLA）** | ✏️ |
| Basic | `Support` | — | **看零件** | ✏️ |
| Basic | `Layer Height` | 0.1 | **0.2** | ✏️ |
| Basic | `Speed` | 40 | 40 |  |
| Basic | `Infill` | 20% | **100%（卡扣）** | ✏️ |
| Basic | `Filament Temp` | 200 | **240** | ✏️ |
| Basic | `Adhesion` | None | **Brim** | ✏️ |
| Basic | `Platform Temp` | 60 | **75** | ✏️ |
| Advanced → Speed | `Top/Bottom Speed(mm/s)` | 30 | 30 |  |
| Advanced → Speed | `Outer shell speed(mm/s)` | 17 | 17 |  |
| Advanced → Speed | `Inner shell speed(mm/s)` | 20 | 20 |  |
| Advanced → Speed | `Infill Speed(mm/s)` | 40 | 40 |  |
| Advanced → Speed | `Support Infill Speed(mm/s)` | 45 | 45 |  |
| Advanced → Speed | `Support Interface Speed(mm/s)` | 30 | 30 |  |
| Advanced → Speed | `Initial Layer Speed(mm/s)` | 22 | 22 |  |
| Advanced → Speed | `Travel speed(mm/s)` | 65 | **120** | ✏️ |
| Advanced → Speed | `Raft Top Print Speed(mm/s)` | 40 | 40 |  |
| Advanced → Speed | `Raft Middle Print Speed(mm/s)` | 33 | 33 |  |
| Advanced → Speed | `Raft Base Print Speed(mm/s)` | 20 | 20 |  |
| Advanced → Infill | `Infill Pattern:` | Grid | Grid |  |
| Advanced → Infill | `Infill Before Walls:` | 不勾 | 不勾 |  |
| Advanced → Infill | `Outer Before Inner Walls:` | 不勾 | 不勾 |  |
| Advanced → Support | `Support Pattern:` | Zig Zag | Zig Zag |  |
| Advanced → Support | `Overhang angle for support(°):` | 60 | 60 |  |
| Advanced → Support | `Support infill density(%):` | 15 | 15 |  |
| Advanced → Support | `Support Top Gap(mm):` | 0.18 | **0.25** | ✏️ |
| Advanced → Support | `Support Bottom Gap(mm):` | 0.1 | 0.1 |  |
| Advanced → Support | `Distance X/Y(mm):` | 0.7 | 0.7 |  |
| Advanced → Support | `Enable Support Interface` | 勾 | 勾 |  |
| Advanced → Support | `Support Top Thickness(mm)` | 0.8 | 0.8 |  |
| Advanced → Support | `Support Bottom Thickness(mm)` | 0.8 | 0.8 |  |
| Advanced → Support | `Support Interface Density(%)` | 70 | 70 |  |
| Advanced → Support | `Support Interface Infill Pattern` | Lines | Lines |  |
| Advanced → Support | `Connect Support` | 不勾 | 不勾 |  |
| Advanced → Build Plate Adhesion | `Raft Air Gap(mm)` | 0.19 | 0.19 |  |
| Advanced → Build Plate Adhesion | `Raft Extra Margin(mm)` | 8 | 8 |  |
| Advanced → Build Plate Adhesion | `Raft Base thickness(mm)` | 0.35 | 0.35 |  |
| Advanced → Build Plate Adhesion | `Initial Layer Z Overlap` | 0.09 | 0.09 |  |
| Advanced → Build Plate Adhesion | `Brim line amount` | 20 | **6** | ✏️ |
| Advanced → Build Plate Adhesion | `Skirt Line Count` | 2 | 2 |  |
| Advanced → Retraction | `Horizontal Travel Retraction` | 勾 | 勾 |  |
| Advanced → Retraction | `Retract at Layer Change` | 不勾 | **勾** | ✏️ |
| Advanced → Retraction | `Retraction speed(mm/s):` | 28 | **30** | ✏️ |
| Advanced → Retraction | `Retraction distance(mm):` | 3 | **3.5** | ✏️ |
| Advanced → Retraction | `Retraction Minimum Travel(mm):` | 0.8 | 0.8 |  |
| Advanced → Retraction | `Z Hop When Retracted` | 勾 | **不勾** | ✏️ |
| Advanced → Retraction | `Z Hop Height(mm):` | 0 | 0 |  |
| Advanced → Retraction | `Limit Support Retractions` | 勾 | 勾 |  |
| Advanced → Material | `Filament flow(%):` | 95 | 95 |  |
| Advanced → Material | `Filament Diameter(mm):` | 1.75 | 1.75 |  |
| Advanced → Material | `Initial layer Increment(°C)` | 15 | **10** | ✏️ |
| Advanced → Material | `Infill Flow` | 90 | 90 |  |
| Advanced → Material | `Support Flow` | 90 | 90 |  |
| Advanced → Travel | `Combing Mode` | Off | **All** | ✏️ |
| Advanced → Machine | `Right Nozzle Diameter(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Outer Wall Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Inner Wall(s) Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Top/Bottom Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Infill Line Width(mm)` | 0.5 | 0.5 |  |
| Advanced → Line Width | `Support Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Initial Layer Line Width Factor(%)` | 125 | 125 |  |
| Advanced → Line Width | `Skirt/Brim Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Raft Top Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Raft Middle Line Width(mm)` | 0.7 | 0.7 |  |
| Advanced → Line Width | `Raft Base Line Width(mm)` | 0.8 | 0.8 |  |
| Advanced → Line Width | `Prime Tower Line Width(mm)` | 0.4 | 0.4 |  |
| 下面 Seam | `Z Seam Type` | Shortest | Shortest |  |
| 下面 Seam | `Z Seam X(mm)` | 100 | 100 |  |
| 下面 Seam | `Z Seam Y(mm)` | 400 | 400 |  |
| 下面 Seam | `Hiding Seam Preference` | Hide Seam | Hide Seam |  |
| 下面 Seam | `Z Seam Relative` | 不勾 | 不勾 |  |

</details>

---

## TPU 95A 225 °C

### 快速清单：只要改这 24 项（照顺序）

| # | 分页 | 英文设定（照软件） | 原本 | 改成 |
|---|---|---|---|---|
| 1 | Basic | `Material` | — | **TPU（没有就选 PLA）** |
| 2 | Basic | `Support` | — | **尽量 None** |
| 3 | Basic | `Layer Height` | 0.1 | **0.2** |
| 4 | Basic | `Speed` | 40 | **20** |
| 5 | Basic | `Infill` | 20% | **100%（套子）** |
| 6 | Basic | `Filament Temp` | 200 | **225** |
| 7 | Basic | `Adhesion` | None | **Brim（底面大用 Skirt）** |
| 8 | Basic | `Platform Temp` | 60 | **50** |
| 9 | Advanced → Speed | `Top/Bottom Speed(mm/s)` | 30 | **20** |
| 10 | Advanced → Speed | `Outer shell speed(mm/s)` | 17 | **15** |
| 11 | Advanced → Speed | `Inner shell speed(mm/s)` | 20 | **17** |
| 12 | Advanced → Speed | `Infill Speed(mm/s)` | 40 | **20** |
| 13 | Advanced → Speed | `Support Infill Speed(mm/s)` | 45 | **20** |
| 14 | Advanced → Speed | `Support Interface Speed(mm/s)` | 30 | **20** |
| 15 | Advanced → Speed | `Initial Layer Speed(mm/s)` | 22 | **15** |
| 16 | Advanced → Speed | `Travel speed(mm/s)` | 65 | **100** |
| 17 | Advanced → Build Plate Adhesion | `Brim line amount` | 20 | **5** |
| 18 | Advanced → Retraction | `Retraction speed(mm/s):` | 28 | **20** |
| 19 | Advanced → Retraction | `Retraction distance(mm):` | 3 | **1** |
| 20 | Advanced → Retraction | `Z Hop When Retracted` | 勾 | **不勾** |
| 21 | Advanced → Material | `Filament flow(%):` | 95 | **100** |
| 22 | Advanced → Material | `Initial layer Increment(°C)` | 15 | **5** |
| 23 | Advanced → Material | `Infill Flow` | 90 | **100** |
| 24 | Advanced → Travel | `Combing Mode` | Off | **All** |

<details><summary>完整列表（全部 71 项）</summary>

| 分页 | 英文设定（照软件） | 原本 | 填 | |
|---|---|---|---|---|
| Basic | `Material` | — | **TPU（没有就选 PLA）** | ✏️ |
| Basic | `Support` | — | **尽量 None** | ✏️ |
| Basic | `Layer Height` | 0.1 | **0.2** | ✏️ |
| Basic | `Speed` | 40 | **20** | ✏️ |
| Basic | `Infill` | 20% | **100%（套子）** | ✏️ |
| Basic | `Filament Temp` | 200 | **225** | ✏️ |
| Basic | `Adhesion` | None | **Brim（底面大用 Skirt）** | ✏️ |
| Basic | `Platform Temp` | 60 | **50** | ✏️ |
| Advanced → Speed | `Top/Bottom Speed(mm/s)` | 30 | **20** | ✏️ |
| Advanced → Speed | `Outer shell speed(mm/s)` | 17 | **15** | ✏️ |
| Advanced → Speed | `Inner shell speed(mm/s)` | 20 | **17** | ✏️ |
| Advanced → Speed | `Infill Speed(mm/s)` | 40 | **20** | ✏️ |
| Advanced → Speed | `Support Infill Speed(mm/s)` | 45 | **20** | ✏️ |
| Advanced → Speed | `Support Interface Speed(mm/s)` | 30 | **20** | ✏️ |
| Advanced → Speed | `Initial Layer Speed(mm/s)` | 22 | **15** | ✏️ |
| Advanced → Speed | `Travel speed(mm/s)` | 65 | **100** | ✏️ |
| Advanced → Speed | `Raft Top Print Speed(mm/s)` | 40 | 40 |  |
| Advanced → Speed | `Raft Middle Print Speed(mm/s)` | 33 | 33 |  |
| Advanced → Speed | `Raft Base Print Speed(mm/s)` | 20 | 20 |  |
| Advanced → Infill | `Infill Pattern:` | Grid | Grid |  |
| Advanced → Infill | `Infill Before Walls:` | 不勾 | 不勾 |  |
| Advanced → Infill | `Outer Before Inner Walls:` | 不勾 | 不勾 |  |
| Advanced → Support | `Support Pattern:` | Zig Zag | Zig Zag |  |
| Advanced → Support | `Overhang angle for support(°):` | 60 | 60 |  |
| Advanced → Support | `Support infill density(%):` | 15 | 15 |  |
| Advanced → Support | `Support Top Gap(mm):` | 0.18 | 0.18 |  |
| Advanced → Support | `Support Bottom Gap(mm):` | 0.1 | 0.1 |  |
| Advanced → Support | `Distance X/Y(mm):` | 0.7 | 0.7 |  |
| Advanced → Support | `Enable Support Interface` | 勾 | 勾 |  |
| Advanced → Support | `Support Top Thickness(mm)` | 0.8 | 0.8 |  |
| Advanced → Support | `Support Bottom Thickness(mm)` | 0.8 | 0.8 |  |
| Advanced → Support | `Support Interface Density(%)` | 70 | 70 |  |
| Advanced → Support | `Support Interface Infill Pattern` | Lines | Lines |  |
| Advanced → Support | `Connect Support` | 不勾 | 不勾 |  |
| Advanced → Build Plate Adhesion | `Raft Air Gap(mm)` | 0.19 | 0.19 |  |
| Advanced → Build Plate Adhesion | `Raft Extra Margin(mm)` | 8 | 8 |  |
| Advanced → Build Plate Adhesion | `Raft Base thickness(mm)` | 0.35 | 0.35 |  |
| Advanced → Build Plate Adhesion | `Initial Layer Z Overlap` | 0.09 | 0.09 |  |
| Advanced → Build Plate Adhesion | `Brim line amount` | 20 | **5** | ✏️ |
| Advanced → Build Plate Adhesion | `Skirt Line Count` | 2 | 2 |  |
| Advanced → Retraction | `Horizontal Travel Retraction` | 勾 | 勾 |  |
| Advanced → Retraction | `Retract at Layer Change` | 不勾 | 不勾 |  |
| Advanced → Retraction | `Retraction speed(mm/s):` | 28 | **20** | ✏️ |
| Advanced → Retraction | `Retraction distance(mm):` | 3 | **1** | ✏️ |
| Advanced → Retraction | `Retraction Minimum Travel(mm):` | 0.8 | 0.8 |  |
| Advanced → Retraction | `Z Hop When Retracted` | 勾 | **不勾** | ✏️ |
| Advanced → Retraction | `Z Hop Height(mm):` | 0 | 0 |  |
| Advanced → Retraction | `Limit Support Retractions` | 勾 | 勾 |  |
| Advanced → Material | `Filament flow(%):` | 95 | **100** | ✏️ |
| Advanced → Material | `Filament Diameter(mm):` | 1.75 | 1.75 |  |
| Advanced → Material | `Initial layer Increment(°C)` | 15 | **5** | ✏️ |
| Advanced → Material | `Infill Flow` | 90 | **100** | ✏️ |
| Advanced → Material | `Support Flow` | 90 | 90 |  |
| Advanced → Travel | `Combing Mode` | Off | **All** | ✏️ |
| Advanced → Machine | `Right Nozzle Diameter(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Outer Wall Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Inner Wall(s) Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Top/Bottom Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Infill Line Width(mm)` | 0.5 | 0.5 |  |
| Advanced → Line Width | `Support Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Initial Layer Line Width Factor(%)` | 125 | 125 |  |
| Advanced → Line Width | `Skirt/Brim Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Raft Top Line Width(mm)` | 0.4 | 0.4 |  |
| Advanced → Line Width | `Raft Middle Line Width(mm)` | 0.7 | 0.7 |  |
| Advanced → Line Width | `Raft Base Line Width(mm)` | 0.8 | 0.8 |  |
| Advanced → Line Width | `Prime Tower Line Width(mm)` | 0.4 | 0.4 |  |
| 下面 Seam | `Z Seam Type` | Shortest | Shortest |  |
| 下面 Seam | `Z Seam X(mm)` | 100 | 100 |  |
| 下面 Seam | `Z Seam Y(mm)` | 400 | 400 |  |
| 下面 Seam | `Hiding Seam Preference` | Hide Seam | Hide Seam |  |
| 下面 Seam | `Z Seam Relative` | 不勾 | 不勾 |  |

</details>

---

## 常见问题
| 问题 | 先试 |
|---|---|
| 很多粗丝 | `Combing Mode` 选 All → `Travel speed` 120 → 回抽照上表 → 温度降 5 °C → 料可能受潮：PLA 45–50 °C、PETG 60 °C、TPU 50 °C 烘 4–6 小时 |
| 第一层不黏 | 平台用酒精擦干净、`Adhesion` 选 Brim、`Platform Temp` 加 5 °C |
| PETG 黏太紧拿不下来 | 等平台完全凉；软磁铁平台就弯一下；不要硬撬 |
| TPU 在送料齿轮打结 | `Speed` 再慢（15）、`Retraction distance` 0.5 |
| 层跟层裂开 | 温度加 5 °C、速度慢一点 |
