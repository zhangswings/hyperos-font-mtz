# HyperOS 上的字体导入流程（实测记录）

测试环境：HyperOS 4（Android 17），分辨率 1280×2772，中文系统，免 Root。
不同版本/地区的文案与位置可能略有出入，坐标一律以 `uiautomator dump` 现场读到的 `bounds` 为准。

## 1. 入口

主题商店的启动组件：

```bash
adb shell am start -n com.miui.themestore/com.miui.thememanagerstore.ThemeResourceTabActivity
```

启动后实际落到 `com.android.thememanager/.ThemeResourceProxyTabActivity`（主题商店本体是 `com.miui.themestore`，界面与资源管理在 `com.android.thememanager`）。

## 2. 导入路径（关键：不在「我的 → 字体」里导入）

```
主题商店底部 tab：首页 / 分类 / 每日精选 / 我的
  └─ 我的
       ├─ 第一行磁贴：小部件 · 主题 · 壁纸 · 大图标
       └─ 第二行磁贴：字体 · 铃声 · 动态壁纸 · 息屏
            └─ 点「主题」磁贴
                 └─ 本地 | 收藏 | 点赞 | 订单记录
                      └─ 底部按钮「从SD卡导入」
                           └─ 系统文件选择器（com.android.fileexplorer）
                                └─ 内部存储设备 → 目录 → 选中 .mtz
```

注意：
- 「我的 → 字体」页只有 本地/收藏/点赞/订单记录 四个 tab 和已安装字体列表，**没有导入按钮**。
- 导入按钮只在「我的 → 主题」页底部。
- 文件选择器每层只列文件夹，进到目录后才列文件；只显示已进 MediaStore 的文件，未索引文件不计入目录的「N 项」。

## 3. 导入之后去哪找

导入完成后界面回到「主题 → 本地」，列表只有「默认」「无界」等主题，**不会出现新条目**——因为这是一个只含 `fonts/` 的包，被登记为字体资源。

正确位置：

```
我的 → 字体 → 本地 → 列表末尾出现 <title> 条目 → 点开（详情页）→ 底部「应用」
```

应用成功后：
- 条目左侧出现「正在使用」。
- 重新导入同名包会出现重复条目；长按条目只会进入详情页，未找到删除入口。
- 字体详情页的「预览 1 / 预览 2」横幅就是 MTZ 里 `preview/preview_fonts_*.jpg`。

## 4. 日志特征

```
APP-AVTT: check after apply task :result = DRM_SUCCESS,ApplyCodeSet = [fonts],
          Resource = <sha1>, title = <title>, rightPath = null
ActivityThread: onConfigurationChanged ... font_var_weight=[300, 400, 500, 600, 700]
```

- `DRM_SUCCESS` + `ApplyCodeSet = [fonts]` 表示应用成功。
- `font_var_weight` 列表应与 `description.xml` 的 `<fontWeight>` 一致。
- 导入阶段有一条 `W ThemeImportManager: can not find id for path : …/.download/<name>.mtz` —— 在导入成功的流程里也会出现，不能当作失败依据。

## 5. 非界面旁证：主题商店私有目录

字体资源落盘位置（adbd shell 可读，无需 root）：

```
/storage/emulated/0/Android/data/com.android.thememanager/files/MIUI/theme/
  .data/content/fonts/<uuid>.mrc   # 字体本体副本，大小与原字体一致
  .data/meta/fonts/<uuid>.mrm      # 元数据
  .data/meta/theme/<uuid>.mrm
```

- 成功导入会多出一组 `fonts/<uuid>.mrc`（大小等于字体文件）+ 一组 `theme/<uuid>.mrm`。
- 旧的导入尝试若失败，不会留下这组文件；可用来判断是否真的导入了。

## 6. adb 操作注意事项

- 息屏会中断流程：先 `adb shell svc power stayon usb`，再 `input keyevent KEYCODE_WAKEUP`；设备若设了锁屏密码，必须由机主自己解锁。
- `uiautomator dump` 在页面切换瞬间可能抓不到内容，稍等 2–4 秒或重试。
- 用 `adb shell input tap x y`，坐标取节点 `bounds` 中心；节点文本比 `content-desc` 不一定可靠，两者都读。
- 部分 App 窗口会抢焦点（例如用户正在聊天），自动化前先用 `adb shell dumpsys activity activities | grep ResumedActivity` 确认前台是主题商店。
