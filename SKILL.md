---
version: "1.1.0"
name: "hyperos-font-mtz"
display_name: "把字体装进 HyperOS 主题商店"
display_name_en: "Install a custom font on HyperOS via MTZ"
description_zh: "把任意 TTF/OTF 字体（含可变字体）打包成 MTZ 主题包，并用 adb + 主题商店本地导入让它在小米/红米/POCO 的 HyperOS 或 MIUI 上生效：自动生成 4 张 1080×1920 字体预览图、匹配字重的 description.xml，免 Root 完成导入与应用；内置 5 套 OFL 开源字体的现成 MTZ 可直接下载。当用户说「把某字体装到小米/红米手机」「字体做成主题包」「HyperOS 换字体」「ttf 转 mtz」「字体预览图」时使用。"
description_en: "Package any TTF/OTF font (variable fonts included) into a HyperOS/MIUI theme (.mtz) and install it without root via adb and the Themes app local import flow: auto-generates 1080x1920 preview cards, a description.xml whose fontWeight matches the font's real weight stops, and walks the on-device import/apply UI."
category: "mobile"
---

# HyperOS 字体主题（MTZ）制作与安装

把用户自备的字体文件做成主题商店能识别的字体主题包，并在小米 / 红米 / POCO（HyperOS 或 MIUI）上免 Root 应用。

**合规前提（每次先确认）**
- 字体来源合法：用户自己下载或购买、授权允许个人使用；仓库与产物里不附带字体二进制，也不替用户二次分发。
- 只在用户本人的设备上操作；不抓取、不记录设备序列号、账号、手机号。

## 内置字体目录（可直接下载，不用打包）

`fonts/catalog.json` 与 `docs/fonts.md` 收录了 5 套 **OFL-1.1** 开源中文字体的现成 `.mtz`（Noto Sans SC、Noto Serif SC、LXGW WenKai、Smiley Sans、ZCOOL KuaiLe），全部托管在本仓库 Releases：

```
https://github.com/zhangswings/hyperos-font-mtz/releases/download/v1.0.0/<Asset>.mtz
```

用户点名要其中某款时，直接下载对应 `.mtz` 跳到第 3 步即可；需要别的字体再走下面的打包流程。只收录 OFL 等允许再分发的字体——「免费商用但禁止再分发」的厂商字体不放进目录，用户要就自己从官方页面拿源文件本地打包。

## 前置条件

| 项 | 要求 |
|---|---|
| 电脑 | Python 3.9+、`pip install Pillow`、`adb`（platform-tools） |
| 手机 | 已开「开发者选项 → USB 调试」，数据线连接后已授权本机调试 |
| 字体 | 本地 `.ttf` / `.otf`；可变字体优先（能保留连续字重） |

## 五步流程

工作目录记为 `$WORK`，以下路径以 `scripts/` 相对本 skill 根目录。

### 1. 检查字体

```bash
python3 scripts/inspect_font.py "$WORK/font.ttf"
```

看三件事：
- `fvar` 的 `wght` 轴与实例（例如 300/400/500/600/700）——这就是后面 `<fontWeight>` 的取值来源；
- `OS/2 weight`：静态字体只有单一字重，也照样能装，但字重不可调；
- `CJK probe missing`：缺汉字时预览图会出豆腐块，提前告知用户。

### 2. 生成预览图并打包 MTZ

```bash
python3 scripts/build_mtz.py \
  --font "$WORK/font.ttf" \
  --title "字体名 4.0" --author "出品方" \
  --out-dir "$WORK/out"
```

产物（`$WORK/out/`）：

| 文件 | 说明 |
|---|---|
| `*.mtz` | 主题包：`description.xml` + `fonts/Roboto-Regular.ttf` + `preview/*` |
| `description.xml` | version 5.6 / uiVersion 10，`<fontWeight>` 自动取字体实例值 |
| `preview/preview_fonts_0..3.jpg` | 1080×1920 封面 / 字重 / 字形 / 数字与界面 四张样张 |
| `preview/preview_fonts_small_0.png` | 285×74 列表缩略图 |

要点：
- 字体字节原样写入 zip，仅条目名改成 `fonts/Roboto-Regular.ttf`，不改动字体文件本身（授权通常禁止改编）。
- 预览图为通用字体样张，不含任何第三方品牌或用户业务信息；`--tagline` 可换文案。
- 生成后先自己看一眼四张图：文字溢出、缺字、对齐问题都在这一步修。

### 3. 推送并按 MediaStore 扫描

```bash
scripts/adb_install.sh push "$WORK/out/<name>.mtz" /sdcard/Download
```

必须扫描：`adb push` 进 `/sdcard/Download` 的文件不会自动进系统媒体库，主题商店的文件选择器只列已索引文件，**不扫描会在选择器里看不到 mtz**。脚本里的 `content call … scan_file` 就是干这个的。

### 4. 主题商店里导入并应用

保持屏幕常亮、已解锁：

```bash
scripts/adb_install.sh awake        # svc power stayon usb + 唤醒
scripts/adb_install.sh open-themes  # 启动主题商店
```

界面路径（中文系统）：

1. 主题商店底部 **我的**（右下 tab）
2. 第一行磁贴点 **主题**（4 列网格第 2 列；不要点第二行的「字体」磁贴）
3. 页面底部 **从SD卡导入** → 打开文件选择器（顶部标题可能写「选择文件」或「选择目录」）
4. 点 **内部存储设备** → 进入 Download / 下载 目录 → 点选 `*.mtz`
5. 回到「主题」页：**本地列表不会多出条目，这是正常的** —— 字体资源落在字体页
6. 返回「我的」→ 点 **字体** 磁贴 → 顶部 **本地** tab → 出现 `<title>` 条目
7. 点开条目（进入详情页）→ 底部 **应用**

坐标怎么来：

```bash
scripts/adb_install.sh dump-ui ui.xml   # 读节点的 text / content-desc / bounds
adb shell input tap <cx> <cy>           # bounds 取中心点
```

- 分辨率因设备而异（实测设备为 1280×2772）；一律从 `bounds` 现算，不要照抄文档坐标。
- 长文本节点用 `content-desc` 更稳；点击后等 2–4 秒再 dump，避免抓到过渡动画。
- 返回键：`adb shell input keyevent 4`。

### 5. 验证

三处交叉验证，全过才算成功：

| 验证点 | 命令 / 观察 | 期望 |
|---|---|---|
| 主题商店 | 我的 → 字体 → 本地 | 条目带 `正在使用,<title>` 标记 |
| 应用日志 | `adb logcat -d \| grep APP-AVTT` | `DRM_SUCCESS, ApplyCodeSet = [fonts]`，且 `font_var_weight=[…]` 与实例一致 |
| 视觉 | 打开设置页截图 | 系统界面已换字形 |
| 402 体检 | 电脑端 `scripts/collect_env.sh [--watch N]` | 只读采集账号有无 / VPN / 代理 / 主题商店版本 / DRM 日志并出报告；复现 402 时先开 `--watch` 再点「应用」 |

验证完把手机里的临时 mtz 删掉（`adb shell rm -f <path>`），只留主题商店私有缓存里的字体本体。

## 常见坑（按踩到顺序）

| 现象 | 原因 | 处理 |
|---|---|---|
| 选择器里文件夹「0 项」、看不到 mtz | 文件未进 MediaStore | 先 `scan_file`，再重新进入目录 |
| 导入后「主题」本地没变化 | 字体不注册在主题列表 | 去 我的 → 字体 → 本地 找 |
| logcat 有 `can not find id for path …/.download/x.mtz` | 该警告在成功后也会出现 | 不要据此判失败，去字体列表与 `APP-AVTT` 日志确认 |
| 操作到一半失败、界面回到桌面 | 手机息屏/锁屏 | `svc power stayon usb`；`input keyevent KEYCODE_WAKEUP` 后上滑；有密码锁则需用户手动解锁 |
| 重复导入后列表出现多个同名条目 | 每次导入新建一条资源 | 长按只会进详情页，未发现删除入口；建议一次导入到位 |
| 换了字体但某些 App 没变 | App 自带字体/自绘文字 | 正常现象，系统级替换管不到 |
| 系统大版本更新后字体回默认 | 主题资源被重置 | 回字体列表重新应用即可 |
| 单字重静态字体只有一档 `fontWeight=400` | 正常（字体本身只有一个字重） | 界面粗体由系统合成；不要为它伪造多档字重 |
| 提示主题不兼容 / 校验失败 | 部分机型/版本有签名策略 | 无解时如实告知用户，不要尝试绕过系统校验 |
| 点「应用」弹「服务暂时不可用 / downloadRight!402」 | 主题商店的 DRM 授权校验（third-party / auth rejected 402），与包本身无关 | 先按 README「应用时报 402」排查（关 VPN → 退出主题商店账号 → 清主题商店数据 → 允许设备 ID → 卸载更新 → Shizuku 类工具）；用户**自己持有**与该 MTZ 配套的 `.mra` 证书时，可用 `scripts/cert_flow.sh check/push` 写入 `rights/theme`（见 docs/cert-method.md，不生成/不伪造证书，不附带版权字体）；仍无效则如实说明该 ROM 已收紧，不代做 Root/刷机 |

## 交付清单

- `out/*.mtz` + `description.xml` + `preview/`（预览图可单独给用户看效果）
- 手机上已应用 `<title>` 并完成三处验证
- 过程中未在仓库/日志里留下序列号、账号、手机号、本机用户名等个人信息
