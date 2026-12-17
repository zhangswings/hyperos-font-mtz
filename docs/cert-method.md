# 证书法：`.mra` + 原版 MTZ

社区教程（如小红书「小米红米，iOS苹方可变字体 + 证书使用教程」）里那套流程的拆解、自动化用法和边界说明。

> 适用范围：本地导入 MTZ 后在主题商店点「应用」报 `downloadRight!402` / 「服务暂时不可用」，或想避免应用时联网校验的场景。
> 本项目**不附带**任何 `.mra` 证书与不可再分发的字体（包括 iOS 苹方）；`scripts/cert_flow.sh` 只做校验与搬运，不生成、不改写证书。

## 1. 原理

主题商店的字体授权按「包」发放，凭据是一个约 1.6 KB 的 XML 文件（ODRL 格式，扩展名 `.mra`），放在：

```
/sdcard/Android/data/com.android.thememanager/files/MIUI/theme/.data/rights/theme/<sha1(mtz)>.mra
```

实测其关键字段（HyperOS 4，K100 国行）：

| 字段 | 含义 |
|---|---|
| `<o-ex:asset>…<o-dd:uid>` | `<sha1(整个 .mtz 文件)>:<sha1(包内字体文件)>`，两个 40 位 hex |
| 文件名 | 必须等于 `<sha1(mtz)>.mra`，差一个字符都不命中 |
| `<o-dd:datetime>` | 「从SD卡导入」时本机自动生成的那份带起止时间（约 3 天窗口）和 `P0DT0H5M00S` |
| `<o-dd:export/>` | 主题商店官方预设字体（如小米兰亭 Pro）的那份带这个标记，无时间窗 |
| 签名 | digest / 加密字段均为 `nop`，文件里**没有** IMEI 等设备标识 |

点「应用」时主题管理器做两件事：先查 `rights/theme/<sha1(mtz)>.mra` 是否存在且 uid 对得上；命中就直接 `DRM_SUCCESS`，不再向服务器要授权。没命中才走 `downloadRight` 联网申请——402 / 服务不可用就出在这一步。

由此得出三条硬约束：

1. **一个证书只能配一个原版 MTZ**。MTZ 重新打包、换字体、增删文件都会改 `sha1(mtz)`，证书立刻失效。
2. **证书是预置凭据，不是安装器**。它不能给任意字体「签名」，也不能通用。
3. **是否被重新校验取决于 ROM**。时间窗、系统更新、主题商店升级后是否仍认，没有官方保证。

## 2. 教程原步骤（6 步）

1. 网盘下载成对的「字体 `.mtz`」+「证书 `.mra`」。
2. 装 MT 管理器，把两个文件移到本地存储。
3. MT 管理器 → `Android/data/com.android.thememanager/files/MIUI/theme/.data`；没有 `rights` 文件夹就先在主题商店随便应用一款字体，目录会自动生成。
4. 进 `rights/theme`，把证书**复制**（不是移动）进去。
5. 主题商店 → 我的 → 主题 → 滑到底 → 从SD卡导入 → 选那款 `.mtz`。
6. 我的 → 字体 → 本地 → 点开刚导入的字体 → 应用 → 「配置成功」。

## 3. 更省事的做法：两条 adb 命令

不用 MT 管理器，也不用 Shizuku；手机连电脑即可：

```bash
# 1) 离线核对：证书是否就是这个 MTZ 的、应该叫什么名字
scripts/cert_flow.sh check /path/font.mtz /path/font.mra

# 2) 写入证书（自动按 sha1(mtz).mra 命名并校验）+ 推送 MTZ 并登记媒体库
scripts/cert_flow.sh push /path/font.mtz /path/font.mra

# 3) 出问题时看设备上的证书列表、命名异常项和最近 DRM 日志
scripts/cert_flow.sh status
```

`push` 之后按屏幕提示走第 5、6 步（导入 → 应用）即可；复现失败时另开终端跑 `scripts/collect_env.sh --watch 25` 再点「应用」抓 `APP-AVTT` / DRM 日志。

## 4. 常见坑

| 现象 | 原因 | 处理 |
|---|---|---|
| 证书放进去了，点应用还是报错 / 回退 | 文件名带 `(1)`、`(2)`、空格或中文后缀（重复下载自动加） | 重命名为 `<sha1(mtz)>.mra`；`cert_flow.sh push` 会自动写对 |
| 用 MT 管理器移动后无效 | 社区反馈要「复制」而不是「移动」 | 用 `push`，它写的是副本 |
| 自己转的 MTZ 用不了 | 证书绑定了原包的 `sha1(mtz)` | 必须用证书配套的那份原版 MTZ，不要重新打包 |
| `rights/theme` 不存在 | 还没触发过授权目录创建 | 先在主题商店任意应用一款字体或主题，再重跑 `push` |
| OS4 上完全找不到 `.data` 子目录 / 导入第三方字体失效 | 评论区已有多条 OS4 失败反馈 | 以 `status` 的日志和 `collect_env.sh` 报告为准，不行就走 README 里 402 的其他路线 |
| 用几天后掉回默认字体 | 本地导入生成的凭据带约 3 天时间窗；系统更新也可能重置授权 | 重新应用一次；仍不行则证书已失效 |
| 选文件时找不到推送到 `/sdcard/Download` 的 MTZ | 文件选择器里的「下载」是 `/sdcard/下载`（里面还套了一个空的 `Download`），不是 `/sdcard/Download` | 进「内部存储设备」根目录找 `Download`；或直接把 MTZ 复制到 `/sdcard/下载/` 再选 |
| 微信 / 部分 App 字体没变 | App 自带字体 | 与证书无关，见 README 常见问题 |

## 5. 实测记录（Redmi K100 / HyperOS 4.0.6.0.XHPCNXM 国行，2026-12-17）

用仓库自带的 OFL 字体 **LXGW WenKai**（`8cc5fff1…`）与它在 K100 上「从SD卡导入」时主题商店自己签发的 `.mra` 做验证：

1. 备份并删除设备上的 `rights/theme/8cc5fff1…mra`，运行 `cert_flow.sh push`：证书按 `<sha1(mtz)>.mra` 写回并通过设备侧 sha1 校验，MTZ 推送并登记媒体库。
2. 对已导入条目点「应用」→ `APP-AVTT: check after apply task :result = DRM_SUCCESS,ApplyCodeSet = [fonts],Resource = 8cc5fff1…,title = LXGW WenKai,rightPath = null`；`drm : checking asset b682c097…（字体 hash）with …/8cc5fff1….mra` → `right object has matched imei`。全程无 `downloadRight`。
3. 再走一次「主题 → 从SD卡导入 → 选 `LXGWWenKai.mtz` → 字体 → 本地 → 应用」，新导入条目同样 `DRM_SUCCESS`。
4. 应用完成后证书文件未被主题商店改写（仍是 `push` 写的那份，sha1 一致）；`cert_flow.sh status` 正常列出证书与命名检查。

**结论与边界**：预置证书 + 原版 MTZ 的链路在 K100 上有效。但 K100 本身对本地导入较宽松（导入时主题商店会自己生成带 3 天时间窗的 `.mra`），本次用的也是本机自签的证书——**没有验证**别人分享的证书、其它机型，以及 3 天窗口到期后的行为。

## 6. 合规与安全边界

- **不伪造、不改写 `.mra`**。文件里加密字段是 `nop` 不代表可以自己造：那属于绕过授权校验，也有法律风险，本项目不提供、不教、不接受此类 PR。
- **不随仓库分发证书**。`.mra` 是他人账号 / 设备上的授权凭据，来源与授权范围不明；请只使用你自己有权使用的证书（例如自己在主题商店获取或导入生成的）。
- **不分发版权字体**。iOS 苹方等字体版权归 Apple / 原厂所有，许可不涵盖再分发；要公开分享字体包，只用 OFL 等明确允许再分发的字体。
- 若只是想把 OFL 字体装进系统，优先用 README 的「方式 A / B」：`adb_install.sh push` + 主题商店从 SD 卡导入，不需要证书。
