# 字体目录

全部为 **SIL Open Font License 1.1** 授权，可自由使用、修改与再分发（含随包附带许可证文本）。每个 `.mtz` 由对应上游文件原样打包，未改动字形。

下载：到 [Releases](https://github.com/zhangswings/hyperos-font-mtz/releases/tag/v1.0.0) 取对应的 `.mtz`，或点击下表下载链接。

| 字体 | 中文名 | 类型 | 字重 | 大小 | 下载 | 许可证 |
|---|---|---|---|---|---|---|
| **Noto Sans SC** | 思源黑体 | 无衬线黑体 / Sans | 100,300,350,400,500,700,900 | 11.21 MB | [⬇ NotoSansSC.mtz](https://github.com/zhangswings/hyperos-font-mtz/releases/download/v1.0.0/NotoSansSC.mtz) | [OFL-1.1](licenses/OFL-NotoSansSC.txt) |
| **Noto Serif SC** | 思源宋体 | 宋体 / Serif | 200,300,400,500,600,700,900 | 15.2 MB | [⬇ NotoSerifSC.mtz](https://github.com/zhangswings/hyperos-font-mtz/releases/download/v1.0.0/NotoSerifSC.mtz) | [OFL-1.1](licenses/OFL-NotoSerifSC.txt) |
| **LXGW WenKai** | 霞鹜文楷 | 楷体 / Kai | 400 | 12.66 MB | [⬇ LXGWWenKai.mtz](https://github.com/zhangswings/hyperos-font-mtz/releases/download/v1.0.0/LXGWWenKai.mtz) | [OFL-1.1](licenses/OFL-LXGW-WenKai.txt) |
| **Smiley Sans** | 得意黑 | 展示黑体 / Display | 400 | 1.88 MB | [⬇ SmileySans.mtz](https://github.com/zhangswings/hyperos-font-mtz/releases/download/v1.0.0/SmileySans.mtz) | [OFL-1.1](licenses/OFL-SmileySans.txt) |
| **ZCOOL KuaiLe** | 站酷快乐体 | 标题字 / Display | 400 | 1.39 MB | [⬇ ZCOOLKuaiLe.mtz](https://github.com/zhangswings/hyperos-font-mtz/releases/download/v1.0.0/ZCOOLKuaiLe.mtz) | [OFL-1.1](licenses/OFL-ZCOOLKuaiLe.txt) |

## 上游来源与校验

| 字体 | 上游仓库 | 取用路径 | SHA-256 |
|---|---|---|---|
| Noto Sans SC | [notofonts/noto-cjk](https://github.com/notofonts/noto-cjk) | `Sans/Variable/TTF/Subset/NotoSansSC-VF.ttf` | `2738b091f1d29d8484211d93d52c7cad58cc120a2f4bfadd073bacf69dcb8a1f` |
| Noto Serif SC | [notofonts/noto-cjk](https://github.com/notofonts/noto-cjk) | `Serif/Variable/TTF/Subset/NotoSerifSC-VF.ttf` | `20b9bbb6e5eac2ad275b5a86500556e6a7485967bf4c4bf4b76b755857d82f0e` |
| LXGW WenKai | [lxgw/LxgwWenKai](https://github.com/lxgw/LxgwWenKai) | `releases/tag/v1.530 (LXGWWenKai-Regular.ttf)` | `093deb3c8dee34a2ad286de1d104be812b3bffc5cda4021d3bbbf9fd9ae88b64` |
| Smiley Sans | [atelier-anchor/smiley-sans](https://github.com/atelier-anchor/smiley-sans) | `releases/tag/v2.0.1 (SmileySans-Oblique.ttf)` | `5fe78923cdaeec9e1e7d1b3e88af383956effcdca8f31765f8616024da46ee16` |
| ZCOOL KuaiLe | [google/fonts](https://github.com/google/fonts) | `ofl/zcoolkuaile/ZCOOLKuaiLe-Regular.ttf` | `a50d1187b81270a454360bac67a87814212356ba7ad3bc8d784e140b85e69c5c` |

## 复现构建

```bash
# 以 Noto Sans SC 为例（可变字体）
python3 scripts/inspect_font.py NotoSansSC-VF.ttf
python3 scripts/build_mtz.py --font NotoSansSC-VF.ttf \
  --title "Noto Sans SC" --author "Google · Adobe" \
  --tagline "覆盖完整的现代无衬线黑体" --name NotoSansSC --out-dir out/noto-sans-sc
```

## 为什么不打包「大厂免费商用字体」

很多品牌字体（手机厂商系统字体、互联网公司品牌字体）虽然**个人与企业可免费商用**，但授权条款里通常写着「不得改编」「不得另开下载渠道」「不得单独再分发」。这类字体放进公开仓库的 Release 就等于替别人开下载渠道，属于越权分发，所以本项目**只收录 OFL 等明确允许再分发的开源字体**。

如果你要用某款「免费商用但禁止再分发」的字体，请自己从官方页面下载源文件，用 `scripts/build_mtz.py` 在本地打包自用——脚本完全通用。
