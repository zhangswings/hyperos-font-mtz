# -*- coding: utf-8 -*-
"""Build a HyperOS / MIUI font theme package (.mtz) from any TTF/OTF font.

What it does
------------
1. Reads the font's weight axis (fvar) if present, else OS/2 weight class.
2. Renders four 1080x1920 preview cards + one 285x74 thumbnail with Pillow.
3. Writes a description.xml (version 5.6 / uiVersion 10) whose <fontWeight>
   matches the font's real weight stops.
4. Zips description.xml + fonts/Roboto-Regular.ttf + preview/* into one .mtz.

The font bytes are copied untouched (only the entry name inside the zip is
"fonts/Roboto-Regular.ttf", as the theme engine expects).

Usage
-----
    python3 build_mtz.py --font /path/to/font.ttf \
        --title "My Font 4.0" --author "Foundry" \
        --out-dir ./out
"""
import argparse
import hashlib
import os
import struct
import sys
import zipfile

from PIL import Image, ImageDraw, ImageFont

# ---------------------------------------------------------------- palette ---
W, H = 1080, 1920
M = 140  # safe margin: survives the store's side-cropped preview cards

BG = (244, 245, 241)
INK = (17, 20, 19)
SOFT_INK = (58, 64, 61)
MUTE = (111, 120, 115)
ACCENT = (11, 143, 91)
ACCENT_SOFT = (223, 240, 232)
CARD = (255, 255, 255)
HAIR = (219, 223, 218)

WEIGHT_NAMES = {
    100: "Thin", 200: "ExtraLight", 300: "Light", 400: "Regular",
    350: "Normal", 500: "Medium", 600: "Semibold", 700: "Bold", 800: "ExtraBold", 900: "Black",
}
WEIGHT_NAMES_ZH = {
    100: "极细", 200: "超细", 300: "细体", 400: "常规", 350: "标准",
    500: "中等", 600: "中粗", 700: "粗体", 800: "特粗", 900: "极粗",
}


# ---------------------------------------------------------- font metadata ---
def read_font_meta(path):
    """Return (weights, is_variable). weights: sorted list of int wght stops."""
    with open(path, "rb") as f:
        data = f.read(4096)
        f.seek(0)
        # We only need the small fvar / OS/2 tables; read whole file (fonts fit memory).
        whole = f.read()

    sfnt, num_tables = struct.unpack(">IH", whole[:6])
    tables = {}
    for i in range(num_tables):
        tag, _cs, off, ln = struct.unpack(">4sIII", whole[12 + i * 16: 28 + i * 16])
        tables[tag] = (off, ln)

    weights = []
    is_var = False
    if b"fvar" in tables:
        off, _ = tables[b"fvar"]
        _maj, _min, ax_off, _res, ax_cnt, ax_size, inst_cnt, inst_size = struct.unpack(
            ">HHHHHHHH", whole[off:off + 16]
        )
        axis = None
        for a in range(ax_cnt):
            p = off + ax_off + a * ax_size
            tag, mn, df, mx, _fl, _nid = struct.unpack(">4siiiHH", whole[p:p + 20])
            if tag == b"wght":
                axis = (mn / 65536.0, df / 65536.0, mx / 65536.0)
                break
        if axis:
            is_var = True
            for k in range(inst_cnt):
                p = off + ax_off + ax_cnt * ax_size + k * inst_size
                _nid, _flags = struct.unpack(">HH", whole[p:p + 4])
                coord = struct.unpack(">i", whole[p + 4:p + 8])[0] / 65536.0
                weights.append(int(round(coord)))
    if not weights and b"OS/2" in tables:
        off, _ = tables[b"OS/2"]
        weights = [struct.unpack(">H", whole[off + 4: off + 6])[0]]

    weights = sorted(set(w for w in weights if 1 <= w <= 1000))
    if not weights:
        weights = [400]
    return weights, is_var


def pick_five(weights):
    if len(weights) <= 5:
        return weights
    idx = [round(i * (len(weights) - 1) / 4) for i in range(5)]
    return sorted(set(weights[i] for i in idx))


# --------------------------------------------------------------- rendering ---
class Painter:
    def __init__(self, font_path):
        self.path = font_path
        self.cache = {}

    def font(self, size, wght=400):
        key = (size, wght)
        if key not in self.cache:
            f = ImageFont.truetype(self.path, size)
            try:
                f.set_variation_by_axes([wght])
            except Exception:
                pass  # static font: one face only, weight ignored
            self.cache[key] = f
        return self.cache[key]

    def text(self, d, xy, s, size, wght=400, fill=INK, anchor="la"):
        d.text(xy, s, font=self.font(size, wght), fill=fill, anchor=anchor)

    def fit(self, d, s, size, wght, max_w, min_size=20):
        while size > min_size:
            box = d.textbbox((0, 0), s, font=self.font(size, wght))
            if box[2] - box[0] <= max_w:
                break
            size -= 2
        return size

    def center(self, d, y, s, size, wght=400, fill=INK, max_w=None):
        if max_w:
            size = self.fit(d, s, size, wght, max_w)
        self.text(d, (W // 2, y), s, size, wght, fill, anchor="ma")

    def card(self):
        img = Image.new("RGB", (W, H), BG)
        return img, ImageDraw.Draw(img)

    def header(self, d, zh, en):
        self.text(d, (M, 150), zh, 30, 600, ACCENT)
        self.text(d, (W - M, 150), en, 26, 500, MUTE, anchor="ra")
        self.hairline(d, 212)

    def hairline(self, d, y):
        d.line([(M, y), (W - M, y)], fill=HAIR, width=2)


def split_title(title):
    """'Name 4.0' -> ('Name', '4.0'); 'Name' -> ('Name', '')."""
    parts = title.rsplit(" ", 1)
    if len(parts) == 2 and any(c.isdigit() for c in parts[1]):
        return parts[0], parts[1]
    return title, ""


def render_previews(p, title, tagline, tagline_en, weights, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    stops = pick_five(weights)

    # ---------------------------------------------------------------- cover
    img, d = p.card()
    chip = "免费商用 · 字重 %d - %d" % (stops[0], stops[-1]) if len(stops) > 1 else "免费商用"
    cw = d.textbbox((0, 0), chip, font=p.font(30, 500))
    cw = cw[2] - cw[0]
    pad_x, ch, top = 40, 68, 132
    x0 = (W - cw - pad_x * 2) // 2
    d.rounded_rectangle([x0, top, x0 + cw + pad_x * 2, top + ch], radius=ch // 2, fill=ACCENT_SOFT)
    p.text(d, (W // 2, top + ch // 2 - 2), chip, 30, 500, ACCENT, anchor="mm")

    l1, l2 = split_title(title)
    if l2:
        p.center(d, 380, l1, 156, 700, INK, max_w=W - M * 2)
        p.center(d, 600, l2, 330, 700, ACCENT, max_w=W - M * 2)
        rule_y, tag_y = 1010, 1080
    else:
        p.center(d, 520, l1, 168, 700, INK, max_w=W - M * 2)
        rule_y, tag_y = 820, 890
    d.rounded_rectangle([W // 2 - 48, rule_y, W // 2 + 48, rule_y + 8], radius=4, fill=INK)
    p.center(d, tag_y, tagline, 56, 500, INK, max_w=W - M * 2)
    p.center(d, tag_y + 88, tagline_en, 32, 400, MUTE, max_w=W - M * 2)

    rail_y = 1420
    xs = [M + 62 + i * ((W - 2 * M - 124) // max(len(stops) - 1, 1)) for i in range(len(stops))]
    if len(stops) > 1:
        d.line([(xs[0], rail_y), (xs[-1], rail_y)], fill=HAIR, width=3)
    for x, w in zip(xs, stops):
        p.text(d, (x, rail_y - 34), str(w), 56, w, INK, anchor="ms")
        d.ellipse([x - 7, rail_y - 7, x + 7, rail_y + 7], fill=ACCENT)
        p.text(d, (x, rail_y + 26), WEIGHT_NAMES.get(w, str(w)), 26, 500, MUTE, anchor="ma")

    p.hairline(d, 1736)
    p.text(d, (M, 1772), "简体中文 · English · 0123456789", 28, 400, MUTE)
    p.text(d, (W - M, 1772), "Variable Font" if len(weights) > 1 else "Font", 28, 500, INK, anchor="ra")
    img.save(os.path.join(out_dir, "preview_fonts_0.jpg"), quality=92)

    # -------------------------------------------------------------- weights
    img, d = p.card()
    span = "%d - %d" % (stops[0], stops[-1]) if len(stops) > 1 else str(stops[0])
    p.header(d, "字重 · WEIGHT", span)
    top, step = 262, 236
    if len(stops) == 1:
        # Static font: one centred showcase instead of a single lonely row.
        w = stops[0]
        p.center(d, 620, "清晰阅读 Aa", 118, w, INK, max_w=W - M * 2)
        d.rounded_rectangle([W // 2 - 36, 850, W // 2 + 36, 856], radius=3, fill=ACCENT)
        p.center(d, 892, "单字重 · %d %s %s" % (w, WEIGHT_NAMES.get(w, ""), WEIGHT_NAMES_ZH.get(w, "")),
                 34, 500, MUTE, max_w=W - M * 2)
        p.center(d, 960, "标题加粗由系统自动合成", 30, 400, MUTE, max_w=W - M * 2)
        p.center(d, 1740, title, 30, 500, MUTE)
    else:
        for i, w in enumerate(stops):
            y = top + i * step
            p.text(d, (M, y + 72), str(w), 34, 500, ACCENT)
            p.text(d, (M + 132, y + 6), "清晰阅读 Aa", 84, w, INK)
            p.text(d, (W - M, y + 56), "%s %s" % (WEIGHT_NAMES.get(w, ""), WEIGHT_NAMES_ZH.get(w, "")),
                   28, 500, MUTE, anchor="ra")
            p.hairline(d, y + 168)
        ty = 1580
        xs = [M + 30 + i * ((W - 2 * M - 60) // max(len(stops) - 1, 1)) for i in range(len(stops))]
        d.line([(xs[0], ty), (xs[-1], ty)], fill=HAIR, width=3)
        for x, w in zip(xs, stops):
            d.ellipse([x - 6, ty - 6, x + 6, ty + 6], fill=INK if w == 400 else ACCENT)
            p.text(d, (x, ty + 24), str(w), 26, 500, MUTE, anchor="ma")
        p.center(d, 1720, "字重可连续调节 · Variable weight axis", 30, 400, MUTE, max_w=W - M * 2)
    img.save(os.path.join(out_dir, "preview_fonts_1.jpg"), quality=92)

    # --------------------------------------------------------------- glyphs
    img, d = p.card()
    p.header(d, "字形 · GLYPHS", "Simplified Chinese")
    p.center(d, 300, "横平竖直", 138, 600, INK, max_w=W - M * 2)
    p.center(d, 476, "疏密有致", 138, 300, INK, max_w=W - M * 2)
    d.rounded_rectangle([W // 2 - 36, 700, W // 2 + 36, 706], radius=3, fill=ACCENT)
    y = 772
    for ln in ("笔画干净，结构舒展，节奏稳定。", "从一行正文到一屏标题，", "都让阅读清晰、从容、不费力。"):
        p.center(d, y, ln, 44, 400, SOFT_INK, max_w=W - M * 2 - 40)
        y += 84
    p.hairline(d, 1128)
    p.text(d, (M, 1176), "的一是不了人我在有他这为之大来以个中上们", 36, 500, INK)
    p.text(d, (M, 1238), "到说国和地也子时道出而要于就下得可你年生", 36, 400, MUTE)
    p.text(d, (M, 1330), "，。、；：？！“”‘’（）《》——……", 38, 500, INK)
    p.hairline(d, 1448)
    p.text(d, (M, 1492), "标点 · 全角与半角", 28, 500, ACCENT)
    p.text(d, (M, 1560), "， 、 。 ： ； ？ ！", 54, 400, INK)
    p.text(d, (W - M, 1568), ", . : ; ? !", 50, 400, MUTE, anchor="ra")
    p.center(d, 1740, title, 30, 500, MUTE)
    img.save(os.path.join(out_dir, "preview_fonts_2.jpg"), quality=92)

    # ------------------------------------------------------------- numbers
    img, d = p.card()
    p.header(d, "数字与界面 · FIGURES & UI", "OpenType")
    p.center(d, 286, "08:30", 270, 700, INK, max_w=W - M * 2)
    p.center(d, 610, "12月16日 星期三", 48, 500, INK, max_w=W - M * 2)
    p.center(d, 686, "正文字号 · 行高 · 字重", 30, 400, MUTE)

    x0, y0, x1, y1 = M, 800, W - M, 1240
    d.rounded_rectangle([x0, y0, x1, y1], radius=44, fill=CARD, outline=HAIR, width=2)
    p.text(d, (x0 + 56, y0 + 52), "通知中心", 30, 600, ACCENT)
    p.text(d, (x1 - 56, y0 + 52), "08:30", 30, 500, MUTE, anchor="ra")
    p.text(d, (x0 + 56, y0 + 118), "阅读模式已开启", 56, 600, INK)
    p.text(d, (x0 + 56, y0 + 214), "正文字号 16 px，行高 1.6 倍。", 36, 400, SOFT_INK)
    p.text(d, (x0 + 56, y0 + 270), "西文与数字自动匹配，标点居中。", 36, 400, SOFT_INK)
    bw1, bw2, bh, by = 250, 210, 84, y0 + 352
    bx1 = x0 + 56
    d.rounded_rectangle([bx1, by, bx1 + bw1, by + bh], radius=bh // 2, outline=HAIR, width=2)
    p.text(d, (bx1 + bw1 // 2, by + bh // 2 - 2), "稍后提醒", 32, 500, INK, anchor="mm")
    bx2 = bx1 + bw1 + 20
    d.rounded_rectangle([bx2, by, bx2 + bw2, by + bh], radius=bh // 2, fill=ACCENT)
    p.text(d, (bx2 + bw2 // 2, by + bh // 2 - 2), "知道了", 32, 600, (255, 255, 255), anchor="mm")

    p.center(d, 1310, "0123456789", 66, 600, INK, max_w=W - M * 2)
    p.center(d, 1420, "等宽数字 · 上下标 · 分数与居中冒号", 28, 400, MUTE, max_w=W - M * 2)
    p.hairline(d, 1510)
    p.center(d, 1546, "Aa Bb Cc Dd Ee Ff Gg Hh Ii Jj Kk Ll Mm", 34, 500, INK, max_w=W - M * 2)
    p.center(d, 1604, "Nn Oo Pp Qq Rr Ss Tt Uu Vv Ww Xx Yy Zz", 34, 500, MUTE, max_w=W - M * 2)
    p.center(d, 1740, title, 30, 500, MUTE)
    img.save(os.path.join(out_dir, "preview_fonts_3.jpg"), quality=92)

    # --------------------------------------------------------------- thumb
    sm = Image.new("RGB", (285, 74), BG)
    sd = ImageDraw.Draw(sm)
    sd.rounded_rectangle([16, 24, 42, 50], radius=8, fill=ACCENT)
    size = p.fit(sd, title, 32, 700, 215)
    p.text(sd, (54, 37), title, size, 700, INK, anchor="lm")
    sm.save(os.path.join(out_dir, "preview_fonts_small_0.png"))


# --------------------------------------------------------------- packaging ---
def description_xml(title, author, desc, desc_en, weights):
    w = ",".join(str(x) for x in weights)
    return f'''<?xml version="1.0" encoding="UTF-8" standalone="no"?>
<theme>
<version><![CDATA[5.6]]></version>
<uiVersion>10</uiVersion>
<author><![CDATA[{author}]]></author>
<designer><![CDATA[{author}]]></designer>
<title><![CDATA[{title}]]></title>
<description><![CDATA[{desc}]]></description>
<fontWeight>{w}</fontWeight>
<authors>
<author locale="zh_CN"><![CDATA[{author}]]></author>
<author locale="en_US"><![CDATA[{author}]]></author>
</authors>
<designers>
<designer locale="zh_CN"><![CDATA[{author}]]></designer>
<designer locale="en_US"><![CDATA[{author}]]></designer>
</designers>
<titles>
<title locale="zh_CN"><![CDATA[{title}]]></title>
<title locale="en_US"><![CDATA[{title}]]></title>
</titles>
<descriptions>
<description locale="zh_CN"><![CDATA[{desc}]]></description>
<description locale="en_US"><![CDATA[{desc_en}]]></description>
</descriptions>
</theme>
'''


def main():
    ap = argparse.ArgumentParser(description="Build a HyperOS / MIUI font theme (MTZ) from a font file.")
    ap.add_argument("--font", required=True, help="path to .ttf/.otf font (variable font supported)")
    ap.add_argument("--title", required=True, help='theme name, e.g. "My Font 4.0"')
    ap.add_argument("--author", default="Unknown", help="author / foundry shown in the theme detail page")
    ap.add_argument("--desc", default="", help="Chinese description (default: generated)")
    ap.add_argument("--desc-en", default="", help="English description (default: generated)")
    ap.add_argument("--tagline", default="为屏幕阅读而生的现代黑体", help="cover tagline (Chinese)")
    ap.add_argument("--tagline-en", default="A modern sans, drawn for the screen.", help="cover tagline (English)")
    ap.add_argument("--out-dir", default="./out", help="output directory (default: ./out)")
    ap.add_argument("--name", default="", help="MTZ file base name (default: derived from title)")
    args = ap.parse_args()

    font_path = os.path.abspath(args.font)
    if not os.path.isfile(font_path):
        sys.exit("font not found: " + font_path)
    out_dir = os.path.abspath(args.out_dir)
    pre_dir = os.path.join(out_dir, "preview")
    os.makedirs(pre_dir, exist_ok=True)

    weights, is_var = read_font_meta(font_path)
    print("font   :", font_path, "%.2f MiB" % (os.path.getsize(font_path) / 1048576))
    print("weights:", weights, "(variable)" if is_var else "(static)")

    desc = args.desc or f"{args.title} 官方字体。字重 {weights[0]}-{weights[-1]}，针对屏幕阅读优化。"
    desc_en = args.desc_en or f"{args.title} official font, weight {weights[0]}-{weights[-1]}."

    painter = Painter(font_path)
    render_previews(painter, args.title, args.tagline, args.tagline_en, weights, pre_dir)

    desc_path = os.path.join(out_dir, "description.xml")
    with open(desc_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(description_xml(args.title, args.author, desc, desc_en, weights))

    base = args.name or "".join(ch for ch in args.title if ch.isalnum()) or "font"
    mtz = os.path.join(out_dir, base + ".mtz")
    with zipfile.ZipFile(mtz, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        z.write(desc_path, "description.xml")
        z.write(font_path, "fonts/Roboto-Regular.ttf")
        for n in sorted(os.listdir(pre_dir)):
            if n.startswith("preview_fonts"):
                z.write(os.path.join(pre_dir, n), "preview/" + n)

    size = os.path.getsize(mtz)
    print("mtz    :", mtz, "%.2f MiB" % (size / 1048576))
    print("sha256 :", hashlib.sha256(open(mtz, "rb").read()).hexdigest())
    with zipfile.ZipFile(mtz) as z:
        print("entries:", len(z.namelist()), "corrupt:", z.testzip())


if __name__ == "__main__":
    main()
