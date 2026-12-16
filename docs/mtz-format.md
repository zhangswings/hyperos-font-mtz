# MTZ 字体主题包结构

`.mtz` 本质是一个 zip，扩展名改成 `.mtz`。字体主题最小可用结构：

```
theme.mtz
├── description.xml
├── fonts/
│   └── Roboto-Regular.ttf     # 字体本体；文件名必须是这个，内容原样拷贝
└── preview/
    ├── preview_fonts_0.jpg    # 1080×1920
    ├── preview_fonts_1.jpg    # 1080×1920
    ├── preview_fonts_2.jpg    # 1080×1920
    ├── preview_fonts_3.jpg    # 1080×1920
    └── preview_fonts_small_0.png  # 285×74，列表缩略图
```

## description.xml

```xml
<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<theme>
  <version><![CDATA[5.6]]></version>
  <uiVersion>10</uiVersion>
  <author><![CDATA[作者]]></author>
  <designer><![CDATA[作者]]></designer>
  <title><![CDATA[主题名]]></title>
  <description><![CDATA[中文简介]]></description>
  <fontWeight>300,400,500,600,700</fontWeight>
  <authors>   <author locale="zh_CN">…</author>   <author locale="en_US">…</author></authors>
  <designers><designer locale="zh_CN">…</designer><designer locale="en_US">…</designer></designers>
  <titles>    <title locale="zh_CN">…</title><title locale="en_US">…</title></titles>
  <descriptions>
    <description locale="zh_CN">…</description>
    <description locale="en_US">…</description>
  </descriptions>
</theme>
```

| 字段 | 说明 |
|---|---|
| `version` / `uiVersion` | 主题引擎版本号，字体包用 `5.6` / `10` |
| `fontWeight` | 可用字重档位，逗号分隔。**必须与字体的实际实例一致**：可变字体取 `fvar` 实例坐标（如 300,400,500,600,700），静态字体填单一 `OS/2.usWeightClass` |
| `title` | 主题商店里显示的字体名；应和字体自身的 family name 区分得开，避免用户混淆 |
| `author` / `designer` | 详情页「字体作者」展示 |
| 本地化块 | `zh_CN` 与 `en_US` 各一份，缺了英文块时部分版本会显示空白 |

## 打包细节

- `fonts/Roboto-Regular.ttf` 必须是单个字体文件；可变字体也是单个文件，可直接放。
- 字体字节不改，仅条目改名——很多字体授权禁止修改/改编，改名不算改字形。
- zip 使用 deflate（`compresslevel=6` 足够），单文件签名非必需。
- 包体大约等于字体大小 + 预览图（四张 jpg 共约 300–500 KB）。

## 预览图规格（实测）

| 文件 | 尺寸 | 用途 |
|---|---|---|
| `preview_fonts_0..3.jpg` | 1080×1920 | 详情页横向滑动的大图；展示时左右各裁掉约 100px（显示宽高比约 0.46） |
| `preview_fonts_small_0.png` | 285×74 | 字体列表小缩略图 |

设计注意：
- 关键文字离左右边缘至少 140px，否则在详情页被裁切。
- 四张图统一底色和配色，形成一组；封面放字体名与字重范围，其余展示字重阶梯、汉字标点、数字界面。
- 用字体本身渲染样张（可变字体按各字重分别实例化），不要用系统字体代替。
