# hyperos-font-mtz

把任意 TTF/OTF 字体（含可变字体）打包成 **MTZ 主题包**，免 Root 装进小米 / 红米 / POCO 的 **HyperOS / MIUI** 主题商店，并应用为系统字体。

A tiny toolkit + agent skill: turn any TTF/OTF font (variable fonts supported) into a `.mtz` theme and install it on Xiaomi / Redmi / POCO phones running HyperOS or MIUI — no root.

---

## 它解决什么

| 痛点 | 做法 |
|---|---|
| 系统设置里没有「安装本地字体」入口 | 把字体打成主题商店认的 MTZ，走「我的 → 主题 → 从SD卡导入」 |
| 手写 `description.xml` 容易和字体字重对不上 | 脚本读取 `fvar` 轴，自动生成匹配的 `<fontWeight>` |
| 主题商店详情页只有灰底空白图 | 脚本用字体本身渲染 4 张 1080×1920 样张 + 1 张 285×74 缩略图 |
| `adb push` 后选择器里看不到文件 | 附带 MediaStore 扫描命令 |
| 界面路径反直觉（导入后主题列表不新增，字体在字体页） | 完整路径与踩坑表写在 `SKILL.md` / `docs/` |

## 仓库结构

```
hyperos-font-mtz/
├── SKILL.md                  # agent 可执行的操作手册（WorkBuddy skill 格式）
├── README.md
├── LICENSE                   # MIT（仅覆盖脚本与文档，不含任何字体）
├── scripts/
│   ├── inspect_font.py       # 读字体：fvar 轴/实例、OS/2 字重、name、CJK 覆盖
│   ├── build_mtz.py          # 渲染预览图 + description.xml + 打包 .mtz
│   └── adb_install.sh        # push / 扫描 / 开主题商店 / dump UI / 截图
└── docs/
    ├── mtz-format.md         # MTZ 包结构与 description.xml 字段
    └── hyperos-flow.md       # HyperOS 上的导入/应用界面流程与实测记录
```

## 快速开始

依赖：Python 3.9+、Pillow、`adb`（Android platform-tools）。

```bash
pip install pillow

# 1. 看看字体是什么结构（可变轴、字重实例、汉字覆盖）
python3 scripts/inspect_font.py /path/to/font.ttf

# 2. 生成预览图并打包（产物在 ./out）
python3 scripts/build_mtz.py \
  --font /path/to/font.ttf \
  --title "My Font 4.0" \
  --author "Foundry" \
  --out-dir ./out

# 3. 推到手机并登记到媒体库
scripts/adb_install.sh push out/MyFont40.mtz /sdcard/Download

# 4. 打开主题商店，按 SKILL.md 第 4 步完成导入与应用
scripts/adb_install.sh awake
scripts/adb_install.sh open-themes
```

## 产物

```
out/
├── <name>.mtz
├── description.xml
└── preview/
    ├── preview_fonts_0.jpg   # 封面：字体名 + 标语 + 字重轨道
    ├── preview_fonts_1.jpg   # 字重阶梯
    ├── preview_fonts_2.jpg   # 汉字与标点样张
    ├── preview_fonts_3.jpg   # 数字、西文与通用界面示例
    └── preview_fonts_small_0.png
```

预览文案全部为通用字体样张，可用 `--tagline` / `--desc` / `--desc-en` 覆盖。

## 兼容性与边界

- 实测通过：**HyperOS 4**（Android 17），可变字体，字重 300–700，免 Root，无签名拦截。
- 理论上适用于使用同一主题引擎的 HyperOS / MIUI 版本；MTZ 校验策略因机型与版本而异，少数机器可能提示不兼容——这种情况不要尝试绕过。
- 更换字体只作用于系统层；自带字体的 App（社交、支付、短视频等）不会跟随。
- 系统大版本更新后可能需要重新应用。
- 仅支持 TTF/OTF（`glyf`/`CFF`）；`ttc` 字体集合需先拆成单字体。

## 字体授权

本仓库**不包含任何字体文件**，也不会替任何人分发字体。你放入的字体须自己有权使用；打包只把字体字节原样放进 zip（条目名改为 `fonts/Roboto-Regular.ttf`，这是主题引擎要求的路径），不改动字形、不做二次开发。字体各自的授权条款仍然约束你如何使用与分发它。

## 作为 Skill 安装

把整个目录复制到 `~/.workbuddy/skills/hyperos-font-mtz/`（或项目内 `.workbuddy/skills/`），对话里提到「把字体装到小米/红米」「ttf 转 mtz」「换个系统字体」即可触发。

## License

脚本与文档采用 MIT License，见 [LICENSE](LICENSE)。
