#!/usr/bin/env bash
# 证书（.mra）+ 原版 MTZ 路线的小工具：只做校验与搬运，不生成、不改写证书，也不动字体字节。
#
#   ./cert_flow.sh check  <font.mtz> [cert.mra]   # 离线核对：sha1 配对、证书应叫什么名字
#   ./cert_flow.sh push   <font.mtz> <cert.mra>   # 把证书放进 rights/theme + 推送 MTZ 并登记媒体库
#   ./cert_flow.sh status                         # 看设备上已有的证书、命名异常项、最近 DRM 日志
#
# 原理与边界见 docs/cert-method.md。.mra 必须是你自己有权使用的授权凭据：
# 本脚本既不附带任何证书/字体，也不接受把别人的证书打包进仓库。
set -euo pipefail

ADB="${ADB:-adb}"
DEV_RIGHTS="/sdcard/Android/data/com.android.thememanager/files/MIUI/theme/.data/rights/theme"

MTZ_SHA=""
FONT_SHA=""
FONT_ENTRY=""

die() { echo "错误：$*" >&2; exit 1; }
note() { echo "  $*"; }

sha1_of() {
  if command -v shasum >/dev/null 2>&1; then shasum -a 1 "$1" | awk '{print $1}'
  else sha1sum "$1" | awk '{print $1}'; fi
}

sha1_stdin() {
  if command -v shasum >/dev/null 2>&1; then shasum -a 1 | awk '{print $1}'
  else sha1sum | awk '{print $1}'; fi
}

# MTZ 里的字体条目，主题引擎固定读 fonts/<something>.ttf（本项目为 fonts/Roboto-Regular.ttf）
mtz_font_entry() {
  local mtz="$1" e=""
  e="$(unzip -Z1 "$mtz" 2>/dev/null | grep -E '^fonts/.+' | head -n 1 || true)"
  if [ -z "$e" ]; then
    e="$(unzip -l "$mtz" 2>/dev/null | awk '$4 ~ /^fonts\/.+/ {print $4; exit}')"
  fi
  [ -n "$e" ] && printf '%s\n' "$e"
}

# 证书里的资产 uid：<sha1(mtz)>:<sha1(font)>
mra_uid() {
  LC_ALL=C tr -d '\r\n' < "$1" | grep -oE '[0-9a-f]{40}:[0-9a-f]{40}' | head -n 1 || true
}

analyze() {
  local mtz="$1" cert="${2:-}" uid uid_mtz uid_font base
  [ -f "$mtz" ] || die "找不到 MTZ：$mtz"
  MTZ_SHA="$(sha1_of "$mtz")"
  FONT_ENTRY="$(mtz_font_entry "$mtz" || true)"
  [ -n "$FONT_ENTRY" ] || die "MTZ 里没有 fonts/ 条目，不是主题商店能识别的字体包：$mtz"
  FONT_SHA="$(unzip -p "$mtz" "$FONT_ENTRY" | sha1_stdin)"

  echo "MTZ       : $mtz"
  note "sha1(mtz)   = $MTZ_SHA"
  note "字体条目     = $FONT_ENTRY"
  note "sha1(font)  = $FONT_SHA"
  note "证书应命名   = $MTZ_SHA.mra"

  [ -n "$cert" ] || return 0
  [ -f "$cert" ] || die "找不到证书文件：$cert"

  uid="$(mra_uid "$cert")"
  [ -n "$uid" ] || die "这个文件不像 .mra：里面找不到 <o-dd:uid> 的 40:40 hash 对：$cert"

  uid_mtz="${uid%%:*}"
  uid_font="${uid##*:}"
  if [ "$uid_mtz" = "$MTZ_SHA" ] && [ "$uid_font" = "$FONT_SHA" ]; then
    note "证书配对    = 匹配 ✓"
  elif [ "$uid_mtz" = "$MTZ_SHA" ]; then
    note "证书里的字体 hash = ${uid_font}（与包内字体不一致）"
    die "MTZ 被重新打包或换过字体：证书只认打包时那一份字节，请用原始未改动的 MTZ"
  elif [ "$uid_font" = "$FONT_SHA" ]; then
    die "证书不是给这个 MTZ 的：mtz hash 对不上（当前 ${MTZ_SHA}，证书 ${uid_mtz}）"
  else
    die "证书与 MTZ 完全不配对：证书 uid = $uid"
  fi

  base="$(basename "$cert")"
  if [ "$base" != "$MTZ_SHA.mra" ]; then
    note "注意：文件名是 ${base}，主题管理器只认 $MTZ_SHA.mra；push 时会自动按正确名字写入"
  fi
  case "$base" in
    *'('*|*')'*|*' '*) note "注意：文件名含空格或 (1)/(2) 之类的重复下载后缀——这正是社区里「证书放了却没生效」最常见的原因" ;;
  esac
}

device_check() {
  "$ADB" get-state >/dev/null 2>&1 || die "没有检测到 adb 设备：先连手机并打开 USB 调试"
}

cmd_check() {
  analyze "${1:?用法: check <font.mtz> [cert.mra]}" "${2:-}"
}

cmd_push() {
  local mtz="${1:?用法: push <font.mtz> <cert.mra>}" cert="${2:?用法: push <font.mtz> <cert.mra>}"
  local target tmp dev_sha cert_sha script_dir

  analyze "$mtz" "$cert"
  device_check

  if ! "$ADB" shell "[ -d '$DEV_RIGHTS' ]" >/dev/null 2>&1; then
    cat >&2 <<EOF
设备上还没有证书目录：
  $DEV_RIGHTS
先在主题商店里随便应用一款字体（比如系统自带的小米兰亭 Pro）或一个主题，让这个目录自动生成；
然后重跑本命令。不要手动层层建目录。
EOF
    exit 1
  fi

  target="$DEV_RIGHTS/$MTZ_SHA.mra"
  if ! "$ADB" push "$cert" "$target" >/dev/null 2>&1; then
    tmp="/data/local/tmp/cert_flow.mra"
    "$ADB" push "$cert" "$tmp" >/dev/null
    "$ADB" shell "cat '$tmp' > '$target' && rm -f '$tmp'"
  fi

  cert_sha="$(sha1_of "$cert")"
  dev_sha="$("$ADB" shell "sha1sum '$target' 2>/dev/null | cut -d' ' -f1" | tr -d '\r' || true)"
  if [ -z "$dev_sha" ]; then
    dev_sha="$("$ADB" shell "toybox sha1sum '$target' 2>/dev/null | cut -d' ' -f1" | tr -d '\r' || true)"
  fi
  if [ -n "$dev_sha" ]; then
    [ "$dev_sha" = "$cert_sha" ] || die "证书写入后校验不一致：设备 $dev_sha ≠ 本地 $cert_sha"
    note "证书已写入并校验通过：$target"
  else
    note "证书已写入：${target}（设备缺 sha1sum，未能二次校验）"
    "$ADB" shell "ls -l '$target'" | tr -d '\r'
  fi

  script_dir="$(cd "$(dirname "$0")" && pwd)"
  if [ -f "$script_dir/adb_install.sh" ]; then
    ADB="$ADB" bash "$script_dir/adb_install.sh" push "$mtz" /sdcard/Download
  else
    "$ADB" push "$mtz" "/sdcard/Download/$(basename "$mtz")" >/dev/null
    "$ADB" shell content call --uri content://media/external/file --method scan_file \
      --arg "/sdcard/Download/$(basename "$mtz")" >/dev/null
    note "MTZ 已推送并登记：/sdcard/Download/$(basename "$mtz")"
  fi

  cat <<EOF

接下来在手机上：
  1) 主题商店 → 我的 → 主题 → 滑到底 → 从SD卡导入 → 内部存储 → Download → 选 $(basename "$mtz")
  2) 我的 → 字体 → 本地 → 点开刚导入的字体 → 应用
  3) 想看授权校验日志：电脑另开一个终端跑 scripts/collect_env.sh --watch 25，再点「应用」

提醒：证书与 MTZ 必须成对，MTZ 不要再重新打包；页面提示「服务不可用」时先看 status 里的命名异常项。
EOF
}

cmd_status() {
  device_check
  echo "证书目录：$DEV_RIGHTS"
  "$ADB" shell "ls -l '$DEV_RIGHTS' 2>/dev/null" | tr -d '\r' || true
  echo
  echo "命名检查（只认 40 位 hex 的 .mra；带空格、(1)、(2) 的一律不会被命中）："
  "$ADB" shell "ls '$DEV_RIGHTS' 2>/dev/null" | tr -d '\r' | while IFS= read -r n; do
    [ -n "$n" ] || continue
    case "$n" in
      *.mra)
        printf '%s\n' "$n" | grep -qE '^[0-9a-f]{40}\.mra$' || echo "  [!] $n"
        ;;
      *)
        echo "  [!] ${n}（不是 .mra）"
        ;;
    esac
  done
  echo
  echo "最近与字体授权/DRM 相关的日志（末尾 12 行）："
  "$ADB" shell "logcat -d -t 400 2>/dev/null | grep -E 'APP-AVTT|drm|DRM|downloadRight|CheckPresetFont|rights|ApplyCodeSet' | tail -n 12" | tr -d '\r' || true
}

case "${1:-}" in
  check)  shift; cmd_check "$@" ;;
  push)   shift; cmd_push "$@" ;;
  status) shift; cmd_status "$@" ;;
  *) echo "用法: $0 {check <font.mtz> [cert.mra] | push <font.mtz> <cert.mra> | status}" >&2; exit 1 ;;
esac
