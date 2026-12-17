<div align="center">

# hyperos-font-mtz

**把喜欢的字体，装进小米 / 红米 / POCO 的系统里。**

一条命令把 TTF/OTF 打包成 HyperOS 主题包 · 免 Root · 自动生成 4 张字体样张 · 附 5 套开源字体开箱即用

[![License](https://img.shields.io/badge/code%20license-MIT-blue.svg?style=flat-square)](LICENSE)
[![Fonts](https://img.shields.io/badge/bundled%20fonts-OFL--1.1-2ea44f.svg?style=flat-square)](docs/fonts.md)
[![Platform](https://img.shields.io/badge/platform-HyperOS%20%7C%20MIUI-ff6900.svg?style=flat-square)](#兼容性与边界)
[![Root](https://img.shields.io/badge/root-not%20required-success.svg?style=flat-square)](#常见问题)

<img src="docs/previews/gallery.jpg" alt="五款内置字体的封面样张" width="100%">

<sub>Noto Sans SC · Noto Serif SC · LXGW WenKai · Smiley Sans · ZCOOL KuaiLe — 全部 OFL 开源许可，可自由商用</sub>

</div>

---

## ✨ 这是什么

HyperOS / MIUI **没有「安装本地字体」的入口**，换系统字体只能通过主题商店的字体主题包（`.mtz`）。市面上的教程要么让你手动改 zip 结构、拼 `description.xml`，要么给一堆没有预览图的野包。

这个项目把它做成了一条完整的流水线：

- 🧰 **`build_mtz.py`** — 给任意 TTF/OTF（含可变字体），自动读取字重轴、生成 4 张 1080×1920 样张 + 缩略图、写出字重匹配的 `description.xml`、打包成 `.mtz`
- 📦 **5 套内置 OFL 字体** — 在 [Releases](https://github.com/zhangswings/hyperos-font-mtz/releases) 直接下 `.mtz`，不用自己打包
- 📱 **免 Root 安装** — `adb` 推送 + 主题商店「从SD卡导入」，全程不碰系统分区、不解锁 BL
- 🤖 **Agent Skill** — 整个流程写成 [SKILL.md](SKILL.md)，装进 WorkBuddy 后一句话就能让 AI 帮你完成
- 📖 **踩坑已踩完** — 导入后主题列表不显示字体？选择器看不到文件？日志里的「假报错」长什么样？都写在 [docs/hyperos-flow.md](docs/hyperos-flow.md) 里

## 📦 内置字体（开箱即用）

全部 **SIL Open Font License 1.1** —— 免费、可商用、可再分发。

| 字体 | 中文名 | 类型 | 字重 | 大小 | 下载 |
|---|---|---|---|---|---|
| **Noto Sans SC** | 思源黑体 | 无衬线黑体 | 100 – 900 可变（7 档） | 11.2 MB | [⬇ NotoSansSC.mtz](https://github.com/zhangswings/hyperos-font-mtz/releases/download/v1.0.0/NotoSansSC.mtz) |
| **Noto Serif SC** | 思源宋体 | 宋体 | 200 – 900 可变（7 档） | 15.2 MB | [⬇ NotoSerifSC.mtz](https://github.com/zhangswings/hyperos-font-mtz/releases/download/v1.0.0/NotoSerifSC.mtz) |
| **LXGW WenKai** | 霞鹜文楷 | 楷体 | Regular 400 | 12.7 MB | [⬇ LXGWWenKai.mtz](https://github.com/zhangswings/hyperos-font-mtz/releases/download/v1.0.0/LXGWWenKai.mtz) |
| **Smiley Sans** | 得意黑 | 展示黑体（斜体） | Regular 400 | 1.9 MB | [⬇ SmileySans.mtz](https://github.com/zhangswings/hyperos-font-mtz/releases/download/v1.0.0/SmileySans.mtz) |
| **ZCOOL KuaiLe** | 站酷快乐体 | 标题字 | Regular 400 | 1.4 MB | [⬇ ZCOOLKuaiLe.mtz](https://github.com/zhangswings/hyperos-font-mtz/releases/download/v1.0.0/ZCOOLKuaiLe.mtz) |

详细来源、SHA-256、许可证 → [docs/fonts.md](docs/fonts.md) ｜ 机器可读 → [fonts/catalog.json](fonts/catalog.json)

> ⚠️ **为什么没有「OPPO Sans / 小米 MiSans / 鸿蒙字体」这种大厂字体？**
> 它们虽然「个人和企业免费商用」，但授权条款通常禁止**再分发 / 另开下载渠道**。把它们放进公开仓库的 Release 属于越权分发，所以本项目只收录明确允许再分发的 OFL 字体。想用这类字体，请到官方页面自行下载源文件，再用 [build_mtz.py](scripts/build_mtz.py) 本地打包自用——脚本不限于内置字体。

## 🚀 快速开始

### 方式 A：直接用现成的（1 分钟）

1. 从上方表格下载任意 `.mtz` 发到手机（或 `adb push`）
2. 手机打开 **主题商店 → 我的 → 主题 → 从SD卡导入**，选中 `.mtz`
3. 返回 **我的 → 字体 → 本地**，点开刚导入的字体 → **应用**

> 导入后「主题」列表不会多出条目，字体在「我的 → 字体 → 本地」里——这是最反直觉的一步，其余细节见 [docs/hyperos-flow.md](docs/hyperos-flow.md)。

### 方式 B：打包你自己的字体

```bash
pip install pillow
git clone https://github.com/zhangswings/hyperos-font-mtz && cd hyperos-font-mtz

# 1) 先看字体结构：字重实例、字重值、汉字覆盖
python3 scripts/inspect_font.py /path/to/font.ttf

# 2) 生成样张 + description.xml + .mtz
python3 scripts/build_mtz.py \
  --font /path/to/font.ttf \
  --title "My Font 4.0" --author "Foundry" \
  --tagline "为屏幕阅读而生的现代黑体" \
  --out-dir out/my-font

# 3) 推到手机并登记到媒体库（关键：不扫描选择器里看不到）
scripts/adb_install.sh push out/my-font/MyFont40.mtz /sdcard/Download
scripts/adb_install.sh awake
scripts/adb_install.sh open-themes
```

产物：

```
out/my-font/
├── MyFont40.mtz              # 主题包
├── description.xml           # version 5.6 / uiVersion 10，字重自动对齐
└── preview/
    ├── preview_fonts_0.jpg   # 封面：字体名 + 标语 + 字重轨道
    ├── preview_fonts_1.jpg   # 字重阶梯（可变 5 档 / 静态单档居中版）
    ├── preview_fonts_2.jpg   # 汉字与标点样张
    ├── preview_fonts_3.jpg   # 数字、西文与通用界面示例
    └── preview_fonts_small_0.png
```

常用参数：`--desc` / `--desc-en` / `--name` / `--out-dir`，完整见 `python3 scripts/build_mtz.py -h`。

### 方式 C：作为 WorkBuddy Skill 使用

```bash
git clone https://github.com/zhangswings/hyperos-font-mtz ~/.workbuddy/skills/hyperos-font-mtz
```

之后直接说「把 `/path/字体.ttf` 装到我手机上」，AI 会按 [SKILL.md](SKILL.md) 检查字体 → 打包 → adb 推送 → 主题商店导入 → 应用 → 三处验证。

## 🖼 预览样张

每套字体都用**字体本身**渲染四张 1080×1920 样张，统一版式、统一配色，全部为通用字体文案：

| 封面 | 字重 | 字形 | 数字与界面 |
|---|---|---|---|
| 字体名 + 标语 + 字重轨道 | 各字重并排对比 | 汉字、常用字表、全半角标点 | 08:30、通用通知卡片、等宽数字、英文大小写 |

- 版式留了 140px 安全边距，主题商店详情页会把竖图左右各裁掉约 100px 也不会切字。
- 静态单字重字体自动切换为居中展示版式。
- 不包含任何第三方品牌、业务字样；`--tagline` 可换文案。

## ⚙️ 命令参考

| 命令 | 作用 |
|---|---|
| `scripts/inspect_font.py <font>` | 读 `fvar` 轴与实例、`OS/2` 字重、name 表、CJK 覆盖，打印应写入 `<fontWeight>` 的值 |
| `scripts/build_mtz.py --font … --title … [options]` | 生成预览图、`description.xml`、打包 `.mtz` 并打印 SHA-256 |
| `scripts/adb_install.sh push <mtz> [dir]` | `adb push` + MediaStore `scan_file` |
| `scripts/adb_install.sh scan <device_file>` | 只登记一个已存在的文件 |
| `scripts/adb_install.sh open-themes` | 启动主题商店主界面 |
| `scripts/adb_install.sh awake` | USB 连接时保持常亮 + 唤醒屏幕 |
| `scripts/adb_install.sh dump-ui [out.xml]` | dump 界面层级，用来算点击坐标 |
| `scripts/adb_install.sh shot <out.png>` | 截屏 |
| `scripts/collect_env.sh [--watch N]` | 只读采集体检（账号有无 / VPN / 代理 / 主题商店版本 / DRM 日志），输出 `env-report.txt`，排查 402 用 |
| `scripts/cert_flow.sh check\|push\|status` | 证书法工具：校验 `.mra` 与 MTZ 的 sha1 配对、按正确文件名写入 `rights/theme`、查看证书与 DRM 日志；不生成/不改写证书，见 [docs/cert-method.md](docs/cert-method.md) |

## 🧭 实测记录

| 项目 | 结果 |
|---|---|
| 环境 | HyperOS 4（Android 17），1280×2772 屏，中文系统，免 Root |
| 可变字体（5 个字重实例：300/400/500/600/700） | ✅ 导入、应用成功；`DRM_SUCCESS, ApplyCodeSet=[fonts]`，`font_var_weight` 与 `<fontWeight>` 一致 |
| 静态单字重字体（LXGW WenKai Regular） | ✅ 导入、应用成功；`font_var_weight=[400]`，界面切换为楷体 |
| 7 档实例的 Noto 可变包 | 由同一脚本生成，未单独在机身上逐一验证（导入逻辑相同，欢迎反馈） |
| 自绘 4 张预览图 | ✅ 主题商店详情页正常展示，无裁切 |
| 证书法（`cert_flow.sh push` 预置 LXGW 的 `.mra` → 从SD卡导入 → 应用） | ✅ 2026-12-17 实机验证：`DRM_SUCCESS, ApplyCodeSet=[fonts]`，无 `downloadRight`；证书未被主题商店改写（明细见 [docs/cert-method.md](docs/cert-method.md#5-实测记录redmi-k100--hyperos-4060xhpncm-国行2026-12-17)） |

## 兼容性与边界

- 目标设备：小米 / 红米 / POCO，HyperOS 或 MIUI，主题引擎为同一套即可；不同机型/地区的文案与签名策略可能有差异。
- 不支持：TTF Collection（`.ttc`）需先拆单个字体；部分机型/版本若提示主题不兼容，属系统侧校验，本项目不做绕过。
- 字体生效范围：系统层。自带字体的 App（社交、支付、短视频等）不会跟随变化。
- 系统大版本更新后字体可能回退默认，重新应用一次即可。
- 重复导入同名包会出现多条条目（目前没有删除入口），建议一次导入到位。
- 部分 ROM / 主题商店版本对本地导入的字体做 DRM 授权校验，应用时会报 `downloadRight!402`，见下方[排查一节](#-应用时报-downloadright402)。

## 🩺 应用时报 `downloadRight!402`？

**现象**：MTZ 导入成功、详情页和预览图正常显示，点「应用」时弹「服务暂时不可用，请稍后重试 / error: downloadRight!402」。

这不是包坏了。包已经被识别，卡住的是主题商店向小米服务器做的 **DRM 授权校验**（社区里对应的原始报错是 `third-party sources are not supported / auth rejected: 402`）。它只看账号、网络和 ROM 策略，不读包内字段——**改 `description.xml` 或重新打包解决不了**。部分 HyperOS 版本（尤其国际版 ROM 和新版主题商店）已收紧本地导入字体的应用策略。

> **2026-12 读者反馈**：小米 14、Redmi K90 / K90 Pro Max 等较新机型同样点应用报「服务不可用」，且关掉 VPN / 代理后仍失败——**VPN 不是主因**。更可能是这些机型自带的新版主题商店 / ROM 收紧了本地导入，具体以 `scripts/collect_env.sh` 报告里的系统与主题商店版本为准。

按成本从低到高，先试免 Root 的：

| 顺序 | 做法 | 说明 |
|---|---|---|
| 1 | 主题商店 → 我的 → 设置 → 退出小米账号，再点「应用」 | 社区多帖反馈退出后能通过；成功后再登录 |
| 2 | 设置 → 应用 → 主题商店 / 主题 → 清除数据 + 缓存，重新导入 | 对 `getOrder 200003` 等同类错误普遍有效 |
| 3 | 设置 → 应用 → 主题商店 → ⋮ → 卸载更新（回到出厂版本） | HyperOS 3 部分机型恢复本地导入；有些 ROM 无效 |
| 4 | 主题商店 → 我的 → 设置 → 隐私 → 权限详情 → 允许「设备 ID」 | xiaomi.eu 社区成功案例 |
| 5 | 关掉 VPN / 代理，切 4G/5G 或换 Wi-Fi 重试 | **不是主因**（多人反馈关掉仍失败），但顺手排除掉 |
| 6 | Shizuku（无线调试）+ 第三方编辑器（如 ChaoMe Theme Editor / MTZ Studio）导入后应用 | 非官方工具；新版主题商店可能拒绝改包，只允许单品混搭；注意权限 |

仍然不行，说明该 ROM 已从系统层收紧，只剩需要更多权限的路。**以下自行评估风险：解锁 BL、Root、OTA 与支付类 App 可能受影响，本项目不提供也不背书**：

- Magisk / KernelSU 模块绕过或解除主题商店的授权 / 区域校验（如 MIUI Theme & Font Rights Enabler、Root MTZ Import、Theme Manager Region Fix）
- 刷 xiaomi.eu 等社区 ROM
- 或先换回默认字体，等系统更新后再试

> 以上整理自公开社区反馈（MIUI 论坛、xiaomi.eu、XDA、r/HyperOS），非官方支持，效果因机型、ROM、主题商店版本而异。本项目实测基线只有一台 HyperOS 4 国行机（见[实测记录](#-实测记录)），不代表所有机型。

**免安装体检**：手机连电脑跑 `scripts/collect_env.sh`（只读、不装 APK、不改手机）：

```bash
# 体检并生成 env-report.txt（没设备时可直接复制输出）
scripts/collect_env.sh

# 复现 402：先开监听 25 秒，再在手机上点「应用」，抓 downloadRight / DRM / APP-AVTT 日志
scripts/collect_env.sh --watch 25
```

自动检查：机型 / ROM / 区域、主题商店与主题管理器版本号、小米账号有无、VPN / 代理、最近主题日志，并与本仓库实测可用基线（Redmi K100 / `4.0.6.0.XHPCNXM` 国行）对照。只读采集：不读账号名、手机号、序列号。

遇到 402 欢迎开 issue，请带上：机型、ROM 类型（国行 / 国际 / eu）、HyperOS 版本、主题商店版本、是否登录小米账号、是否开 VPN、上述哪一步有效，以及 `env-report.txt`。目前已反馈 402 的机型：小米 14、Redmi K90、Redmi K90 Pro Max（均较新机型，待收版本号做矩阵）；已知可成功：Redmi K100 / HyperOS 4.0.6.0.XHPCNXM 国行（唯一实测基线）。

## 🔐 证书法（`.mra` + 原版 MTZ）

2026-12 社区流传的「可变字体 + 证书」教程（如 iOS 苹方可变字体），本质是**预置授权凭据**：把 `<sha1(mtz)>.mra` 放进主题商店的 `rights/theme/`，校验直接命中，不再走联网 `downloadRight`（402 就出在那一步）。`.mra` 的资产 uid 是 `sha1(mtz):sha1(font)`——**一个证书只配一个未改动的 MTZ**，重打包即失效。

本项目把它从「MT 管理器手动复制」压成两条命令（免 MT 管理器、免 Shizuku）：

```bash
scripts/cert_flow.sh check /path/font.mtz /path/font.mra   # 离线校验配对与证书命名
scripts/cert_flow.sh push  /path/font.mtz /path/font.mra   # 按 <sha1(mtz)>.mra 写入证书 + 推送 MTZ
scripts/cert_flow.sh status                                # 已有证书、命名异常项、最近 DRM 日志
```

然后照常：主题商店 → 我的 → 主题 → 从SD卡导入 → 我的 → 字体 → 本地 → 应用。

- 常见失败：证书文件名带 `(1)` / 空格（重复下载自动加后缀）；MT 管理器里「移动」而非复制；`rights/theme` 不存在（先随便应用一款字体生成）；自己重打包过 MTZ；OS4 上已有失败反馈（见评论区）。
- **红线**：仓库不附带任何 `.mra`、不分发 iOS 苹方等版权字体；脚本只搬运你**自己有权使用**的证书，不生成、不改写、不伪造。要公开分享请只用 OFL 字体走上面的方式 A/B。
- 完整原理、字段、坑表 → [docs/cert-method.md](docs/cert-method.md)。**实测状态**：2026-12-17 在 K100 国行用仓库自带 OFL 字体 LXGW WenKai + 本机签发的证书走通 `push`→导入→应用（`DRM_SUCCESS`，无 `downloadRight`）；他人分享的证书、其它机型、3 天窗口到期后的行为仍未验证。

## 常见问题

<details>
<summary><b>为什么文件选择器里看不到我 push 进去的 .mtz？</b></summary>

`adb push` 的文件不会自动进入媒体库，主题商店的文件选择器只列已索引文件。执行 `scripts/adb_install.sh push …`（内部调用 `content call … scan_file`）后再重新进入目录即可。
</details>

<details>
<summary><b>导入完了，主题列表里怎么没有？</b></summary>

字体主题注册在「我的 → 字体 → 本地」，不在「我的 → 主题」列表。logcat 里 `can not find id for path …` 是假警告，成功导入也会出现。
</details>

<details>
<summary><b>应用了但微信/抖音还是原字体？</b></summary>

这些 App 自带字体或自绘文字，系统字体替换对它们无效，属正常现象。
</details>

<details>
<summary><b>为什么不用 Root / Magisk？</b></summary>

替换 `/system/fonts` 需要解锁 BL + Root，会失去 OTA、易被系统更新打回。走主题商店的字体主题包免 Root，成本最低、可随时切换。
</details>

<details>
<summary><b>我自己的字体授权允许吗？</b></summary>

本项目只对 OFL 等可再分发字体做分发；你自行打包的字体请自行确认授权。脚本只把字体字节原样放进 zip（条目名 `fonts/Roboto-Regular.ttf` 是主题引擎要求），不改字形。
</details>

## 📁 项目结构

```
hyperos-font-mtz/
├── SKILL.md                    # Agent Skill：AI 可执行的完整操作手册
├── README.md
├── LICENSE                     # MIT（仅脚本与文档）
├── fonts/
│   └── catalog.json            # 内置字体目录（来源 / 许可证 / SHA-256 / 下载地址）
├── scripts/
│   ├── build_mtz.py            # 渲染预览图 + description.xml + 打包 .mtz
│   ├── inspect_font.py         # 读字体元数据
│   ├── collect_env.sh          # 只读体检（402 排查）
│   └── cert_flow.sh            # 证书法：配对校验 / 写入 rights / 状态
├── docs/
│   ├── fonts.md                # 字体目录与上游校验表
│   ├── mtz-format.md           # MTZ 包结构 / description.xml 字段 / 预览图规格
│   ├── hyperos-flow.md         # 主题商店导入路径、日志特征、adb 注意事项
│   ├── cert-method.md          # 证书法原理、步骤、坑表与合规边界
│   └── previews/               # 内置字体封面展示
└── licenses/                   # 各内置字体上游 OFL 原文（随字体分发）
```

## 🤝 贡献

- 想加新字体？必须是 **OFL / 允许再分发** 的授权，并在 PR 里附上上游许可证原文与来源链接；仅「免费商用但禁止再分发」的字体不接受打包进 Release。
- 发现某个 HyperOS / MIUI 版本上行为不同，欢迎带 `adb logcat | grep APP-AVTT` 片段开 issue。

## 📜 字体许可与致谢

- **Noto Sans SC / Noto Serif SC** — © Google LLC / Adobe，SIL OFL 1.1（[文本](licenses/OFL-NotoSansSC.txt)）
- **LXGW WenKai（霞鹜文楷）** — © 2021–2026 LXGW，SIL OFL 1.1（[文本](licenses/OFL-LXGW-WenKai.txt)）
- **Smiley Sans（得意黑）** — © 2022–2024 atelierAnchor，SIL OFL 1.1（[文本](licenses/OFL-SmileySans.txt)）
- **ZCOOL KuaiLe（站酷快乐体）** — © 2018 The ZCOOL KuaiLe Project Authors，SIL OFL 1.1（[文本](licenses/OFL-ZCOOLKuaiLe.txt)）

各字体版权归原作者所有；`.mtz` 包内为未经修改的字体文件，随包分发时保留其许可证。项目代码与文档采用 [MIT License](LICENSE)。

## ⚖️ License

MIT © hyperos-font-mtz contributors
