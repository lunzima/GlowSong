# 星霞宋体 GlowSong

中文宋体的轮廓部分。可以单独安装，也可以与「星霞点阵体」拼合；拼合后在 12–16px
使用内嵌点阵，字形锐利。

族名为「星霞宋体」/ `GlowSong`。文件名中的 Base 表示这份下载不含点阵，并非另一款
字体，因此拼合成品无需改名，也不应与这份同时安装。

## 内容

| 文件 | 说明 |
|---|---|
| `GlowSongBase-Regular.ttf` | GBK 全集 |
| `GlowSongGBBase-Regular.ttf` | GB2312 子集 |
| `GlowSongBaseMono-Regular.ttf` | GBK 全集，等宽 |
| `GlowSongGBBaseMono-Regular.ttf` | GB2312 子集，等宽 |
| `GlowSongExtA-Regular.ttf` | CJK 扩展 A 的缺字回退，无需拼合 |
| `build/` | 生成比例版与 Ext A 的矢量管线源码 |

两份等宽字体由 `sbitgraft --derive-mono` 从对应的比例版派生，只改族名、
`post.isFixedPitch`、PANOSE 三处，字形与度量逐字节不变。之所以独立成文件，而不是
依赖应用把拼合点阵后的字体认作等宽变体，是因为字体选择框读取文件自身列出的 family，
不读 fontconfig 事后添加的别名；后者 `fc-list` 可见，但不会出现在选择框中。

## 安装

```sh
mkdir -p ~/.local/share/fonts
cp *.ttf ~/.local/share/fonts/
fc-cache -f
```

需要使用内嵌点阵时，请先不要安装，按「星霞点阵体」的说明拼合后再安装成品。

## 设计要点

`unitsPerEm` 为 256，与 16×16 的点阵档对齐，坐标均为小整数。

只有两种宽度：ASCII 与不带 CP936 双字节编码的西文符号为半角 128 单位（0.5 em）；
CP936 双字节字符及制表符区块为整格 256 单位（1 em），希腊字母、西里尔字母与带重音的
拉丁字母同样占整格。拉丁字符原为比例宽度，其中半角的部分已重塑为半角宽度，并按边
施加笔画粗细补偿，否则横向压缩会使竖笔变细。`OS/2.xAvgCharWidth` 固定写为 128
（半格），供 GDI 按字符单元取平均宽度，它不是全字体 advance 的算术平均值。

单倍行距 1.140625 em（292/256），与星霞黑体共用同一行框；比例、等宽、基本区、Ext A
与黑体可按同一基线混排。完整字段、与系统宋体及黑体的比较、制表符占框说明见
`METRICS.md`。

字体不含 `GSUB`/`GPOS`、`kern` 与竖排表。

带有 Chlorophytum 生成的 TrueType 指令，收益集中在 12px 及以下的密集汉字：横画不
粘连，笔画数可辨。只在大字号用字或在意外文件体积时，可用另一份下载中的
`sbitgraft --strip` 将其去除，轮廓、度量、字符映射与命名均不受影响。

## 字形来源

汉字、假名、注音、标点和制表符取自思源宋体 SC Regular，拉丁字形取自 Liberation
Serif，两者均为 SIL Open Font License 1.1。

轮廓经过大幅几何简化以压缩体积：降低曲线精度、消除共线点、压平浅弧。简化逐字验收：
每个字形简化前后都渲染比对，形状偏差超过 1% 的拟合退回更保守的一档，仍不合格的保留
未简化的原轮廓。

## 构建

`build/` 是矢量管线源码，与字体同属 OFL。在本目录下运行：

```sh
python -m build.fetch_sources    # 下载并校验源字体包到 sources/
python -m build.cli              # 生成三个轮廓 TTF 到 out/
```

`build.cli` 的默认目标为 `slim`（GB2312）、`full`（GBK）、`ext_a`，也可单独指定。
默认跳过 FontForge 简化与 hinting；需要时加 `--fontforge` 或 `--hinting`。简化需要
FontForge、`freetype-py` 与 `Pillow`，hinting 需要 Chlorophytum 与 ttfautohint。
请求的步骤缺少所需工具时构建报错退出，不会生成未执行该步骤的成品。缺少
ttfautohint 而 Chlorophytum 可用时，hinting 改由 Chlorophytum 处理整个字体。简化前后以
渲染结果比对形状，偏差超过 1% 的拟合一律退回；该检查不可省略。思源宋体源包固定使用
SC 2.003R，版本与校验和记录在 `build/fetch_sources.py`。

发布前的回归测试在本目录运行：

```sh
python -m unittest discover -s ../tests -v
```

测试读取根目录的五个成品，核对全部字面的布局度量、轮廓行框和请求缺少工具时的
报错；另核对制表符的 y 映射表与其越界报错。

## 许可

按 SIL Open Font License 1.1 分发，全文见 `LICENSE`。
