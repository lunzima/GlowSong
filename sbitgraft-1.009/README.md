# sbitgraft

把一个 TrueType 字体中的内嵌点阵（`EBDT` / `EBLC` / `EBSC`）移植到另一个 TrueType
字体上，并可将拼好的字体制成 TrueType Collection。另有 `--derive-mono`，可从比例
轮廓直接派生等宽命名与标记。

## 编译

```sh
make
```

需要一个 C99 编译器，无其他依赖。

## 用法

```sh
sbitgraft [--mono] [--strip] <outline.ttf> <bitmap.otb> <output.ttf>
sbitgraft --pack <output.ttc> <face.ttf> [face.ttf ...]
sbitgraft --strip <input.ttf> <output.ttf>
sbitgraft --derive-mono <input.ttf> <output.ttf>
```

`--mono` 将结果标记为等宽：置 `post.isFixedPitch` 与 PANOSE 的 proportion 字节，并给
族名、全名与 PostScript 名加上 `Mono`。PostScript 名的格式为 `族名-字重`，后缀加在
连字符之前，得到 `GlowSongMono-Regular`。本地化的名称记录同样使用 ASCII 的 `Mono`，
因为工具只收到一个命令行后缀，无从得知对应语言中的写法。

`--derive-mono` 只做 `--mono` 的命名与等宽标记部分，输入输出都是单个轮廓字体，不读取
或写入点阵。族名、全名、PostScript 名、本地化记录、`post.isFixedPitch` 与 PANOSE 的
proportion 随等宽身份更新；轮廓、度量与其余表不变。

`--strip` 移除 hinting：删除 `fpgm`、`prep`、`cvt ` 三张表与各字形的指令块，并把
`maxp` 中为解释器保留的字段清零（`maxZones` 置 1，其余置 0）。`maxp` 须一并处理，
光栅器按这些数值分配栈与存储空间；若它们仍描述一个已不存在的解释器，校验工具会
报错。

简单字形与复合字形均会处理。复合字形的指令块位于最后一个组件之后，需逐个越过组件
才能定位。`gasp` 不在删除之列，它描述的是渲染方式而非网格对齐，没有 hinting 的字体
同样需要。

`--pack` 将若干 TTF 装入一个 collection。同一家族的几个 face 只在 `name`、`post`、
`OS/2` 几张表上有差别，字节相同的表只保存一份，因此 collection 的体积接近单个 face
而非各 face 之和。`head` 不参与共享：每个 face 需要各自的 `checkSumAdjustment`。

## 前提

内嵌点阵按 glyph ID 索引，两个输入必须对同一码点指向同一个 glyph ID。工具先逐码点
比对两侧的 `cmap`，不一致时打印前几个冲突码点并退出，不写任何文件。

该前提对任意一对满足条件的字体都成立：移植的是表本身，不依赖写死的字节偏移。

## 能力边界

会做：解析 SFNT 表目录；按 tag 读写表；重算各表校验和与 `head.checkSumAdjustment`；
按 tag 排序重建表目录；改写 `name` 表的变长字符串池；写出 1.0 版 collection 头。

不做：重映射 `cmap`、子集化、增删字形。`glyf` 只在 `--strip` 下解析，且只读到定位
指令块所需的深度，不解析坐标。

输入可为单个字体或 collection。collection 的每个 face 都会处理，输出仍为 collection。

## 许可

MIT，全文见 `LICENSE`。
