#!/usr/bin/env bash
# collect_env.sh — 应用字体报 downloadRight!402 时，在电脑端一键采集环境（只读，不改手机）
#
# 用法：
#   scripts/collect_env.sh                 # 体检并生成 env-report.txt
#   scripts/collect_env.sh --out -         # 只打印，不写文件
#   scripts/collect_env.sh -s <serial>     # 多台设备时指定
#   scripts/collect_env.sh --watch 25      # 监听 25 秒，期间在手机上点「应用」复现 402，抓相关日志
#   scripts/collect_env.sh --no-logcat     # 不抓历史日志（更快）
#
# 只读：仅调用 getprop / dumpsys / settings / pm / logcat，不安装、不清理、不改任何设置。
# 隐私：不读账号名、手机号、序列号；账号只输出「有/无」。

set -u

ADB="${ADB:-}"
if [ -z "$ADB" ]; then
  ADB="$(command -v adb 2>/dev/null || true)"
fi
if [ -z "$ADB" ] && [ -n "${ANDROID_HOME:-}" ] && [ -x "$ANDROID_HOME/platform-tools/adb" ]; then
  ADB="$ANDROID_HOME/platform-tools/adb"
fi
if [ -z "$ADB" ] && [ -x "$HOME/Library/Android/sdk/platform-tools/adb" ]; then
  ADB="$HOME/Library/Android/sdk/platform-tools/adb"
fi

SERIAL=""
OUT="env-report.txt"
WATCH=0
USE_LOG=1
TS="$(date +%Y%m%d-%H%M%S)"

usage() {
  sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'
}

while [ $# -gt 0 ]; do
  case "$1" in
    -s|--serial) SERIAL="${2:-}"; shift 2 ;;
    -o|--out)    OUT="${2:-env-report.txt}"; shift 2 ;;
    --watch)     WATCH="${2:-25}"; shift 2 ;;
    --no-logcat) USE_LOG=0; shift ;;
    -h|--help)   usage; exit 0 ;;
    *) echo "未知参数: ${1}（用 --help 看用法）" >&2; exit 2 ;;
  esac
done

if [ -z "$ADB" ] || [ ! -x "$ADB" ]; then
  echo "找不到 adb。请先安装 platform-tools，或用 ADB=/path/to/adb scripts/collect_env.sh" >&2
  exit 1
fi

sizes="$("$ADB" devices 2>/dev/null | awk 'NR>1 && $2=="device"{print $1}')"
if [ -z "$sizes" ]; then
  echo "没有检测到已授权的设备。" >&2
  echo "请用 USB 连接手机，打开「开发者选项 → USB 调试」，并在手机上点『允许调试』。" >&2
  "$ADB" devices -l 2>/dev/null | sed -n '1,6p' >&2
  exit 1
fi

if [ -n "$SERIAL" ]; then
  if ! printf '%s\n' "$sizes" | grep -qx "$SERIAL"; then
    echo "指定设备 $SERIAL 不在已连接列表：$(printf '%s ' $sizes)" >&2
    exit 1
  fi
else
  COUNT="$(printf '%s\n' "$sizes" | wc -l | tr -d ' ')"
  if [ "$COUNT" -gt 1 ]; then
    echo "检测到多台设备，请用 -s <serial> 指定：" >&2
    printf '  %s\n' $sizes >&2
    exit 1
  fi
  SERIAL="$(printf '%s\n' "$sizes" | head -1)"
fi

REPORT="$(mktemp "${TMPDIR:-/tmp}/env-report.XXXXXX")"
trap 'rm -f "$REPORT"' EXIT

# 只读执行（自动去掉 CR）
A() { "$ADB" -s "$SERIAL" shell "$@" 2>/dev/null | tr -d '\r'; }
P() { A getprop "$1" | head -1; }

WARN_LIST=""
say()  { printf '%s\n' "$*" | tee -a "$REPORT"; }
sec()  { printf '\n===== %s =====\n' "$*" | tee -a "$REPORT"; }
warn() { WARN_LIST="${WARN_LIST}
- $*"; say "[WARN] $*"; }
ok()   { say "[ OK ] $*"; }
info() { say "[INFO] $*"; }

{
  echo "hyperos-font-mtz environment report"
  echo "generated: $TS"
} >> "$REPORT"

say "hyperos-font-mtz 环境体检报告（${TS}）"
say "说明：只读采集，不改手机；账号只判断有无，不读取账号名/号码/序列号。"

# ---------------------------------------------------------------- 1. 设备与系统
sec "1. 设备与系统"
MODEL="$(P ro.product.model)"
DEVICE="$(P ro.product.device)"
MOD_DEVICE="$(P ro.product.mod_device)"
BRAND="$(P ro.product.brand)"
REGION="$(P ro.miui.region)"; [ -z "$REGION" ] && REGION="$(P ro.mi.region)"
OS_NAME="$(P ro.mi.os.version.name)"; [ -z "$OS_NAME" ] && OS_NAME="$(P ro.miui.ui.version.name)"
OS_CODE="$(P ro.mi.os.version.code)"
ANDROID_VER="$(P ro.build.version.release)"
INCREMENTAL="$(P ro.build.version.incremental)"
BUILD_TYPE="$(P ro.build.type)"
BUILD_TAGS="$(P ro.build.tags)"
UNLOCKED="$(P ro.boot.vbmeta.device_state)"
SU_BIN="$(A 'command -v su 2>/dev/null | head -1')"

info "model          : ${MODEL:-?} (brand=${BRAND:-?}, device=${DEVICE:-?}, mod_device=${MOD_DEVICE:-?})"
info "region         : ${REGION:-?}"
info "HyperOS / MIUI : ${OS_NAME:-?}  (code=${OS_CODE:-?})"
info "Android        : ${ANDROID_VER:-?}  build=${INCREMENTAL:-?}  type=${BUILD_TYPE:-?}  tags=${BUILD_TAGS:-?}"
info "bootloader     : ${UNLOCKED:-?}  su=$( [ -n "$SU_BIN" ] && echo present || echo absent )"

# ---------------------------------------------------------------- 2. 主题商店版本
sec "2. 主题相关应用版本"
pkgver() {
  local pkg="$1" field="$2"
  local path
  path="$(A pm path "$pkg" | head -1)"
  if [ -z "$path" ]; then
    echo "未安装"
    return
  fi
  local val
  val="$(A dumpsys package "$pkg" | grep -m1 "$field=" | sed -n "s/.*${field}=\([^[:space:]]*\).*/\1/p")"
  if [ -n "$val" ]; then echo "${field}=${val}"; else echo "${field}=?"; fi
}
TS_VER="$(pkgver com.miui.themestore versionName)"
TS_CODE="$(pkgver com.miui.themestore versionCode)"
TM_VER="$(pkgver com.android.thememanager versionName)"
TM_CODE="$(pkgver com.android.thememanager versionCode)"
info "主题商店 com.miui.themestore       : ${TS_VER}  ${TS_CODE}"
info "主题/主题管理器 com.android.thememanager : ${TM_VER}  ${TM_CODE}"

# ---------------------------------------------------------------- 3. 账号与网络
sec "3. 账号与网络（402 高频诱因）"
ACC_N="$(A dumpsys account | grep -ciE 'type=com\.xiaomi|com\.xiaomi\.account' || true)"
ACC_N="${ACC_N:-0}"
if [ "$ACC_N" -gt 0 ]; then
  ok "小米账号：已存在登录记录（仅判断有无，不读取账号）"
else
  warn "小米账号：未检测到。主题商店授权校验可能失败 → 去 设置→账号 登录后再试"
fi

PROXY="$(A settings get global http_proxy)"
if [ -z "$PROXY" ] || [ "$PROXY" = "null" ] || [ "$PROXY" = ":0" ]; then
  ok "系统代理：未设置"
else
  warn "系统代理：已设置（${PROXY}）。先关掉代理/加速器再试"
fi

VPN_HIT="$(A 'dumpsys connectivity 2>/dev/null | grep -m1 -E "Transports: [^}]*VPN|type: VPN|VPN" | head -1')"
if [ -n "$VPN_HIT" ]; then
  warn "VPN：检测到 VPN/代理网络在活动。先在状态栏关掉 VPN 再点『应用』"
else
  ok "VPN：未检测到活动 VPN"
fi

AIRPLANE="$(A settings get global airplane_mode_on)"
if [ "$AIRPLANE" = "1" ]; then
  warn "飞行模式开启，主题商店无法联网校验"
fi

# ---------------------------------------------------------------- 4. 最近主题/DRM 日志
if [ "$USE_LOG" = "1" ]; then
  sec "4. 最近主题 / DRM 相关日志（最多 40 行）"
  RAWLOG="$(mktemp "${TMPDIR:-/tmp}/env-logcat.XXXXXX")"
  if ! "$ADB" -s "$SERIAL" logcat -d -t 4000 > "$RAWLOG" 2>/dev/null; then
    "$ADB" -s "$SERIAL" logcat -d 2>/dev/null | tail -n 4000 > "$RAWLOG"
  fi
  LOG_HITS="$(grep -iE 'downloadRight|APP-AVTT|ThemeImportManager|ApplyCodeSet|DRM_|DrmManager|themestore|thememanager|com\.miui\.theme' "$RAWLOG" | tail -n 40 || true)"
  if [ -n "$LOG_HITS" ]; then
    printf '%s\n' "$LOG_HITS" | tee -a "$REPORT"
    if printf '%s\n' "$LOG_HITS" | grep -q 'downloadRight'; then
      warn "日志里出现 downloadRight → 就是主题商店授权校验被拒（402 类）"
    fi
  else
    info "最近日志里没有相关记录。可跑 --watch 25 后立刻在手机上点『应用』复现"
  fi
  rm -f "$RAWLOG"
fi

# ---------------------------------------------------------------- 5. 基线对照
sec "5. 与实测可用基线对照"
BASE_OS="4.0.6.0.XHPCNXM"
BASE_DEV="warsaw"
info "已实测可成功应用的基线：Redmi K100（warsaw）/ HyperOS ${BASE_OS} 国行"
if [ "$OS_NAME" = "$BASE_OS" ] || [ "$DEVICE" = "$BASE_DEV" ]; then
  ok "系统与基线一致/同机型：同一版本下 402 更可能是账号、网络或缓存问题（先试 退账号→清数据→关 VPN）"
else
  info "与基线不同（${OS_NAME:-?} / ${DEVICE:-?}）：若仍 402，可能是该 ROM/主题商店版本收紧了本地导入策略"
fi

# ---------------------------------------------------------------- 6. 结论与建议
sec "6. 结论"
if [ -n "$WARN_LIST" ]; then
  say "检测到以下风险项：${WARN_LIST}"
else
  say "未发现明显的账号 / 网络 / 代理风险项。"
fi
say ""
say "通用排查顺序："
say "  1) 关 VPN / 代理，切 4G/5G 或换个 Wi-Fi"
say "  2) 主题商店 → 我的 → 设置 → 退出小米账号，再点『应用』"
say "  3) 设置 → 应用 → 主题商店 / 主题 → 清除数据 + 缓存，重新导入"
say "  4) 主题商店 → 我的 → 设置 → 隐私 → 权限详情 → 允许「设备 ID」"
say "  5) 设置 → 应用 → 主题商店 → ⋮ → 卸载更新（回到出厂版本）"
say "  6) 还不行：Shizuku + 第三方编辑器（ChaoMe / MTZ Studio）或 Root 模块（有风险）"
say "详见 README「应用时报 downloadRight!402？」一节。"

# ---------------------------------------------------------------- 7. --watch 复现抓日志
if [ "$WATCH" -gt 0 ]; then
  sec "7. 复现抓日志（${WATCH}s）"
  say "现在请在手机上复现：主题商店 → 我的 → 字体 → 本地 → 点开字体 → 点『应用』（出现 402 即可）"
  WLOG="$(mktemp "${TMPDIR:-/tmp}/env-watch.XXXXXX")"
  "$ADB" -s "$SERIAL" logcat -v time > "$WLOG" 2>/dev/null &
  LPID=$!
  SLEPT=0
  while [ "$SLEPT" -lt "$WATCH" ]; do
    sleep 1
    SLEPT=$((SLEPT + 1))
  done
  kill "$LPID" 2>/dev/null || true
  wait "$LPID" 2>/dev/null || true
  WHITS="$(grep -iE 'downloadRight|APP-AVTT|ThemeImportManager|ApplyCodeSet|DRM_|DrmManager|themestore|thememanager' "$WLOG" | tail -n 60 || true)"
  if [ -n "$WHITS" ]; then
    printf '%s\n' "$WHITS" | tee -a "$REPORT"
    if printf '%s\n' "$WHITS" | grep -q 'downloadRight'; then
      warn "复现成功抓到 downloadRight → 主题商店授权校验被拒"
    fi
  else
    info "这段时间没抓到相关日志（可能还没点，或系统日志被过滤）"
  fi
  rm -f "$WLOG"
fi

# ---------------------------------------------------------------- 输出
say ""
if [ "$OUT" = "-" ]; then
  say "（--out - ：不写文件，请直接复制以上内容）"
else
  cp "$REPORT" "$OUT" 2>/dev/null && say "报告已保存：$OUT" || echo "写入 $OUT 失败，请直接复制上方输出" >&2
fi
