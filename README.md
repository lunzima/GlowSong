# 星霞宋体 GlowSong

![](preview.png)

面向屏幕显示的中文宋体。12–16 像素范围内使用内嵌点阵，共 12、13、14、15、16
五档，其余字号使用轮廓。字符集覆盖 GBK（CP936），另附 CJK 扩展 A 作为缺字回退。

GBK 与 GB2312 各有比例与等宽两款，同组两款的字形与度量相同，仅族名、`isFixedPitch`
与 PANOSE 不同；Ext A 为单款。ASCII 为半角（0.5 em）；CP936 双字节字符及制表符
区块为整格（1 em），包括希腊字母、西里尔字母与带重音的拉丁字母。字体只有这两种宽度。

全部字面与星霞黑体共用 1.140625 em 的行高（292/256），可按同一基线混排；完整度量与
系统宋体、黑体的逐字段比较见 `glowsong-base-1.008/METRICS.md`。

## 内容

轮廓与点阵按各自的许可分别发布，需在本地拼合使用。

| 目录 / 文件 | 内容 | 许可 |
|---|---|---|
| `glowsong-base-1.008/` | 轮廓字体、Ext A、矢量管线源码 | SIL OFL 1.1 |
| `glowsong-bitmap-1.008/` | 点阵字体、五档 BDF 源码 | GPL v2 + 字体嵌入例外 |
| `sbitgraft-1.008/` | 拼合工具，单个 C 文件 | MIT |
| `LICENSE-MIT` | 字体 `fpgm` 表内 hinting 运行时的许可 | MIT |
| `65-glowsong.conf`、`check-fontconfig.sh` | fontconfig 配置与自查脚本 | CC0 1.0 |
| `APPENDIX-toolkits.md` | 各桌面工具包行为的实测记录（英文） | CC0 1.0 |

各子目录的 `README.md` 说明对应部分的用法。

`glowsong-base` 中的等宽变体（`GlowSongBaseMono-Regular.ttf`、
`GlowSongGBBaseMono-Regular.ttf`）无需拼合，可直接安装。它们是由对应比例版派生的
独立文件，不依赖点阵，也不依赖下节的工具。等宽款的 fontconfig 分类由
`65-glowsong.conf` 处理，说明见该文件。

## 本地拼合

需要一个 C99 编译器，无其他依赖。

```sh
BASE=glowsong-base-1.008
BITS=glowsong-bitmap-1.008
GRAFT=sbitgraft-1.008

make -C "$GRAFT"

"$GRAFT/sbitgraft"        "$BASE/GlowSongBase-Regular.ttf" \
                          "$BITS/GlowSongBitmap.otb"       GlowSong-Regular.ttf
"$GRAFT/sbitgraft" --mono "$BASE/GlowSongBase-Regular.ttf" \
                          "$BITS/GlowSongBitmap.otb"       GlowSongMono-Regular.ttf
"$GRAFT/sbitgraft" --pack GlowSong-GBK.ttc \
                          GlowSong-Regular.ttf GlowSongMono-Regular.ttf
```

把 `GlowSongBase` 换成 `GlowSongGBBase`、`GlowSongBitmap` 换成 `GlowSongGBBitmap`，
即得到 GB2312 版。两侧字符集必须一致，工具会先行比对，不一致时报错退出。

`GlowSongExtA-Regular.ttf` 只有轮廓，不需要拼合。

## 安装

Linux：

```sh
mkdir -p ~/.local/share/fonts ~/.config/fontconfig/conf.d
cp GlowSong-GBK.ttc glowsong-base-1.008/GlowSongExtA-Regular.ttf \
   ~/.local/share/fonts/
cp 65-glowsong.conf ~/.config/fontconfig/conf.d/
fc-cache -f
```

配置文件与 `fc-cache -f` 都不可省略，作用有三项。

其一，控制内嵌点阵。配置在 12–16px 启用内嵌点阵并关闭抗锯齿，17px 及以上相反。
这两项的默认值本已正确，但桌面环境与发行版可能改动。文件编号 65，排在
`50-user.conf` 与 `51-local.conf` 之后，优先级高于用户配置与发行版本的本地配置。

其二，修正等宽分类。fontconfig 扫描字体时按 advance 的种数推断 `spacing`：只有一种
为 `FC_MONO`（100），恰好两种且成倍数关系为 `FC_DUAL`（90）。半宽 ASCII 与全宽汉字
并存，必然落入后者，Sarasa、思源等宽黑体也是如此。Pango 将 `FC_DUAL` 视为等宽，
GTK 系不受影响；Qt 系（含 TDE 的 TQt3）要求 `spacing` 不小于 100，缺少此文件时等宽款
不会出现在其等宽字体列表中，但按名称仍可选中。

这一项无法在字体内部修正。fontconfig 计算 `spacing` 时只统计 advance，不读
`post.isFixedPitch`，也不读 PANOSE。本字体已按等宽正确填写这两个字段，Windows 下的
分类正常。配置通过扫描期规则改写该值，而字体列表取自扫描缓存，因此安装后必须运行
`fc-cache -f`，否则缓存中会保留旧判定。

其三，映射旧族名。配置把几个常见的旧宋体族名指向本字体，仍引用旧名的文档也能正常
显示。

安装后可运行 `sh check-fontconfig.sh` 自查，检查项包含等宽分类。各桌面工具包的取舍
与源码出处见 `APPENDIX-toolkits.md`，供打包者与反馈问题者参考。

Windows：右键安装 TTC。内嵌点阵仅在 GDI 下生效；DirectWrite 不读取内嵌点阵，因此
UWP 应用、新版 Office 与浏览器显示的是轮廓。

## 字形来源

汉字、假名、注音、标点与制表符的轮廓取自思源宋体 SC，拉丁轮廓取自 Liberation
Serif，两者均为 SIL OFL 1.1。点阵的全角部分取自文泉驿点阵宋体，ASCII 取自 X.org
misc-fixed。

上游缺失或在该尺寸下效果欠佳的字形由本项目按几何生成，包括 23 个制表符与块元素、
省略号与间隔号一类点状标点，以及半角的句点、逗号、冒号、分号。

## 项目

源码与问题跟踪：<https://github.com/lunzima/GlowSong>

联系：lunzima@lunzima.net

## 许可

三个目录各自独立，许可见各自目录内的 `LICENSE`。顶层的三个文件（fontconfig 配置、
自查脚本、工具包附录）为 CC0，全文见 `LICENSE-CC0`，可任意使用，无需署名。字体
文件的 `name` 表带有各自的版权与许可声明（name ID 0、13、14）；点阵部分另在 BDF
文件头的注释中声明。

拼合成品同时衍生自 OFL 与 GPL 两部分的材料，两个许可对衍生作品的要求互斥，因此
拼合结果仅供自用，不得再分发。需要分发时，发布上述三个目录，由使用者自行拼合。
