# 可换章面印章

一个章身，章面随时换：章面两边是 45° 燕尾斜边，从章身侧面推进去。

| 文件 | 材料 | 怎么打 |
|---|---|---|
| stamp_handle_PLA.stl | PLA / PETG | 站着打（已摆好），不用支撑 |
| stamp_face_tingxuan_square.stl | TPU（最好）或 PLA | 字朝上平放，不用支撑 |
| stamp_face_xi_round.stl | TPU 或 PLA | 同上 |

- 章面 36 × 36 × 4.8 mm（底板 3 + 字凸 1.8），可刻范围约 31 mm
- 字已经左右反过来，盖出来是正的
- 章面背面有小箭头：箭头朝章身「封口那头」（握把顶上有小缺口那边）推进去，字就是正的
- 做新章面：`python3 make_stamp.py face "文字" square|round 文件名`

## 横的名字章（印作业簿）
| 文件 | 材料 |
|---|---|
| name_stamp_handle_PLA.stl | PLA / PETG，站着打 |
| name_face_tingxuan.stl | 「霆轩」一行 |
| name_face_tingxuan_2lines.stl | 「霆轩 / TING XUAN」两行 |

- 章面 64 × 24 mm，盖出来约 60 × 19 mm；从章身一头推进去
- 章面背面箭头 和 章身侧面三角 同一边 = 字的上方
- 新章面：`python3 make_name_stamp.py face "中文|ENGLISH" 文件名 [frame|noframe]`
