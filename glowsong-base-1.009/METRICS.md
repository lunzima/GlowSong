# 度量与行框

本文记录 GlowSong 五个字面的布局度量、与系统参考字体的比较，以及制表符占框的
处理。README 只保留字体说明与用法；这里的字段细节供审阅和排查排版问题使用。

所有字体 `unitsPerEm` 为 256，表中数值都按这个 em 计。参考字体取自 Windows 的
SimSun、NSimSun（`simsun.ttc` 两个字面）与 SimHei，OS/2 版本均为 3。

## 宽度归类

字体的 advance 只有 128（半角）与 256（整格）两种。GBK 与 GB2312 的双字节字符、
制表符区块与扩展 A 汉字占整格；ASCII 与 CP936 未编码的西文符号占半角。宽度按
CP936 的编码字节数决定，不按 Unicode East Asian Width；这与 KDE3、TDE、Qt3、
TQt3 的兼容要求一致。拉丁字符原为比例宽度，其中要排成半角的部分在重塑时按边补偿
笔画粗细，避免横向压缩把竖笔变细。

`OS/2.xAvgCharWidth` 固定为 128，供 GDI 按字符单元取平均宽度；它不是全字体 advance
的算术平均值。

## 布局度量

五个 GlowSong 字面完全一致：

| 字段 | GlowSong | SimSun / NSimSun | SimHei |
|---|---:|---:|---:|
| `OS/2.sTypoAscender` / `sTypoDescender` / `sTypoLineGap` | 220 / -36 / 36 | 220 / -36 / 36 | 220 / -36 / 36 |
| `OS/2.usWinAscent` / `usWinDescent` | 232 / 60 | 220 / 36 | 220 / 36 |
| `hhea.ascent` / `descent` / `lineGap` | 232 / -60 / 0 | 220 / -36 / 36 | 220 / -36 / 36 |
| `OS/2.xAvgCharWidth` | 128 | 128 | 128 |
| `OS/2.usWeightClass` / `usWidthClass` | 400 / 5 | 400 / 5 | 400 / 5 |
| `OS/2.fsSelection` | 64 | 64 | 64 |
| `OS/2.usDefaultChar` / `usBreakChar` / `usMaxContext` | 0 / 32 / 1 | 0 / 32 / 1 | 0 / 36 / 1 |
| `OS/2.ySubscriptX/YSize`、`X/YOffset` | 128 / 128 / 0 / 16 | 同左 | 同左 |
| `OS/2.ySuperscriptX/YSize`、`X/YOffset` | 128 / 128 / 0 / 128 | 同左 | 同左 |
| `OS/2.yStrikeoutSize` / `yStrikeoutPosition` | 12 / 65 | 12 / 65 | 12 / 65 |
| `post.underlinePosition` / `underlineThickness` | -22 / 12 | -22 / 12 | -22 / 12 |
| `post.formatType` / `italicAngle` | 3.0 / 0 | 3.0 / 0 | 3.0 / 0 |
| `head.flags` / `lowestRecPPEM` / `macStyle` | 0x000B / 12 / 0 | 0x000B / 12 / 0 | 0x000B / 12 / 0 |
| `head.fontDirectionHint` / `indexToLocFormat` / `glyphDataFormat` | 2 / 1 / 0 | 2 / 1 / 0 | 2 / 1 / 0 |
| `hhea.caretSlopeRise` / `caretSlopeRun` / `caretOffset` / `metricDataFormat` | 1 / 0 / 0 / 0 | 1 / 0 / 0 / 0 | 1 / 0 / 0 / 0 |
| `OS/2.sFamilyClass` | 0 | 0 | 0 |

三套行度量合计都是 292 单位，即 1.140625 em。系统参考字体用 typo 220/-36 加 36 的
lineGap，或 Win/hhea 220/36；GlowSong 与 GlowHei 同用 232/-60 的框，使 Win、typo
与 hhea 都覆盖同一个 292 单位行高。GDI 取 Win 上下界之和，FreeType 取 hhea，两者
都得到 292 单位。

实际宋体与黑体的 `usBreakChar` 并不一致：SimSun、NSimSun 为 32，SimHei 为 36。
GlowSong 采用 ASCII 空格的 32，与半角 ASCII 与全角汉字的宽度安排一致。

## 字面相关字段

以下字段由各字面的字形覆盖和实际墨迹决定，不要求跨字体相同：

| 字段 | Ext A | GB2312 比例 / 等宽 | GBK 比例 / 等宽 |
|---|---|---|---|
| 字形数 / cmap 数 | 6583 / 6582 | 7793 / 7792 | 22010 / 22009 |
| `sxHeight` / `sCapHeight` | 0 / 0 | 125 / 176 | 125 / 176 |
| `head` 边界框 | 0,-36,258,216 | 0,-60,258,232 | 0,-60,260,232 |
| `hhea` advanceWidthMax / minLSB / minRSB / xMaxExtent | 256 / 0 / -2 / 258 | 256 / 0 / -2 / 258 | 256 / 0 / -4 / 260 |
| `post.isFixedPitch` | 0 | 比例 0 / 等宽 1 | 比例 0 / 等宽 1 |
| PANOSE family / serif / weight / proportion | 2 / 2 / 5 / 0 | 2 / 2 / 5 / 0 与 9 | 2 / 2 / 5 / 0 与 9 |

Ext A 不包含 ASCII 的 `x` 与 `H`，两项高度保留 0；基本区的高度取自本字体的 x 与 H。
SimSun、NSimSun 的 sx/cap 为 116/175，SimHei 为 117/176；本字体实际为 125/176。字符
覆盖、Unicode ranges、族名、厂商字符串与 PANOSE 的其余项同样随字面用途变化，不
改变布局度量。厂商字符串为 `GSng`。系统字体的 PANOSE 是 SimSun `2/1/6/0`、
NSimSun `2/1/6/9`、SimHei `2/1/6/9`；本字体按自己的字面另写。

## PANOSE 与 gasp

PANOSE 只向字体匹配器描述字形类别，不参与字宽、行高或度量计算。两套 Glow 字体共用
family 2（Latin text）、weight 5 和 proportion 0/9（比例/等宽）；只有 serif 档按字形
风格分开：GlowHei 是黑体，取 11（Normal Sans）；GlowSong 是宋体，取 2（Cove）。
本字体其余分类项为 0。这是对成品字形的描述，不沿用 SimSun、NSimSun 的 serif 1；
Ext A 单款也保留宋体的 serif 2。内嵌点阵两款沿用相同分类，只以族名区分。

`gasp` 描述不同像素尺寸下轮廓的栅格化策略。GlowHei 没有点阵，全尺寸允许
grid-fitting 并启用灰度抗锯齿。GlowSong 的轮廓与内嵌点阵分工不同，因此阶梯按最大
ppem 分三段：

| 最大 ppem | `gasp` 值 | 含义 |
|---|---|---|
| 8 | `0x02` | 只用灰度抗锯齿，不给过小的尺寸强加 grid-fitting |
| 16 | `0x01` | 只允许 grid-fitting，关闭灰度抗锯齿 |
| `0xFFFF` | `0x03` | grid-fitting 与灰度抗锯齿都启用 |

9–16px 通常直接由内嵌点阵成像；这一段的轮廓设置是给没有对应点阵而回退到轮廓的字形
用的，单色渲染能让回退字形与旁边的点阵保持同样的黑白边缘。17px 起点阵停止、轮廓接手，
重新启用灰度抗锯齿。带 hinting 与不带 hinting 的成品共用同一阶梯，不另设无 hinting
变体。`head.lowestRecPPEM` 仍为 12。

## 制表符与行框

GlowSong 的制表符由已发布的轮廓反推并重建，原发布使用 -56..236 的框。为与
GlowHei 共用 232/-60、总高 292 的行框，所有映射后的 y 坐标整体下移 4 单位；宽度、
水平位置、加粗与斜带宽度不变。调整后 U+2500–U+259F 的墨迹范围是 -60..232，U+2502
为 -60..232，连排时竖线可以跨行接合。

若把字体统一改成 220/-36，现有数百个轮廓的笔画会被压扁，制表符也会缩到 256 单位，
所以这里选择平移而不是重新缩放。整体下移的 160 个字形与旧发布的差别只有这 4 单位；
形状、advance 与 cmap 均未变。

修复后，在 22px 字体、26px 行距下，竖线与方块元素的接缝保留墨迹，没有整行空像素；
旧版 Hei 的同类问题也因统一到 232/-60 一并消失。17px、32px 及未移动字形的光栅结果
与修复前一致。

![22px、26px 行距下的竖线与方块：左为修复前，右为修复后](metrics-line-gap.png)

## 检查

```sh
python -m unittest discover -s ../tests -v
```

测试同时检查五个字面的上表共同字段、全部有墨字形的行框范围、U+2502 的 -60..232
高度，以及请求缺少构建工具时是否退出。OTS 结构检查与 FreeType/Pillow 光栅对比属于
发布前的人工步骤。
