# -*- coding: utf-8 -*-
"""Inspect a TTF/OTF font before packaging it as a HyperOS / MIUI theme.

Prints: sfnt version, variable axes + named instances, OS/2 weight class,
name-table family/full name, glyph count and basic CJK coverage.

Usage:
    python3 inspect_font.py /path/to/font.ttf
"""
import struct
import sys

CJK_PROBE = "的一是不了人我在有他这为之大来以个中上们天地玄黄宇宙洪荒"


def read_tables(data):
    sfnt, n = struct.unpack(">IH", data[:6])
    tables = {}
    for i in range(n):
        tag, _cs, off, ln = struct.unpack(">4sIII", data[12 + i * 16: 28 + i * 16])
        tables[tag.decode("latin1")] = (off, ln)
    return sfnt, tables


def parse_fvar(data, tables):
    if "fvar" not in tables:
        return None
    off, _ = tables["fvar"]
    _maj, _min, ax_off, _res, ax_cnt, ax_size, inst_cnt, inst_size = struct.unpack(
        ">HHHHHHHH", data[off:off + 16]
    )
    axes = []
    for a in range(ax_cnt):
        p = off + ax_off + a * ax_size
        tag, mn, df, mx, _fl, _nid = struct.unpack(">4siiiHH", data[p:p + 20])
        axes.append((tag.decode("latin1"), mn / 65536.0, df / 65536.0, mx / 65536.0))
    instances = []
    for k in range(inst_cnt):
        p = off + ax_off + ax_cnt * ax_size + k * inst_size
        nid, _flags = struct.unpack(">HH", data[p:p + 4])
        coords = []
        for a in range(ax_cnt):
            coords.append(struct.unpack(">i", data[p + 4 + a * 4:p + 8 + a * 4])[0] / 65536.0)
        instances.append((nid, coords))
    return axes, instances


def parse_name(data, tables, want):
    if "name" not in tables:
        return {}
    off, _ = tables["name"]
    _fmt, count, str_off = struct.unpack(">HHH", data[off:off + 6])
    out = {}
    for i in range(count):
        pid, eid, lid, nid, length, soff = struct.unpack(
            ">HHHHHH", data[off + 6 + i * 12: off + 18 + i * 12]
        )
        if nid not in want or nid in out:
            continue
        raw = data[off + str_off + soff: off + str_off + soff + length]
        try:
            if pid == 3 or (pid == 0):
                out[nid] = raw.decode("utf-16-be", "ignore")
            elif pid == 1 and eid == 0:
                out[nid] = raw.decode("latin1", "ignore")
        except Exception:
            pass
    return out


def cmap_chars(data, tables):
    """Collect codepoints reachable from any cmap subtable (best effort)."""
    if "cmap" not in tables:
        return set()
    off, _ = tables["cmap"]
    _ver, n = struct.unpack(">HH", data[off:off + 4])
    cps = set()
    for i in range(n):
        pid, eid, sub_off = struct.unpack(">HHI", data[off + 4 + i * 8: off + 12 + i * 8])
        p = off + sub_off
        fmt = struct.unpack(">H", data[p:p + 2])[0]
        try:
            if fmt == 4:
                seg_x2 = struct.unpack(">H", data[p + 6:p + 8])[0]
                seg = seg_x2 // 2
                ends = struct.unpack(">%dH" % seg, data[p + 14:p + 14 + seg_x2])
                starts = struct.unpack(">%dH" % seg, data[p + 16 + seg_x2:p + 16 + 2 * seg_x2])
                for s, e in zip(starts, ends):
                    if s == 0xFFFF:
                        continue
                    cps.update(range(s, e + 1))
            elif fmt == 12:
                groups = struct.unpack(">I", data[p + 12:p + 16])[0]
                for g in range(groups):
                    s, e, _gid = struct.unpack(">III", data[p + 16 + g * 12: p + 28 + g * 12])
                    cps.update(range(s, e + 1))
        except Exception:
            continue
    return cps


def main():
    if len(sys.argv) != 2:
        sys.exit("usage: inspect_font.py <font.ttf>")
    path = sys.argv[1]
    with open(path, "rb") as f:
        data = f.read()
    sfnt, tables = read_tables(data)
    print("file        :", path, "%.2f MiB" % (len(data) / 1048576))
    print("sfnt        :", hex(sfnt), "(0x10000 TrueType, 0x4f54544f CFF)")
    print("tables      :", ", ".join(sorted(tables)))

    names = parse_name(data, tables, {1, 2, 4, 6, 16, 17})
    labels = {1: "family", 2: "subfamily", 4: "full name", 6: "ps name", 16: "typographic family", 17: "typographic subfamily"}
    for nid in sorted(names):
        print("name %-22s: %s" % (labels.get(nid, nid), names[nid]))

    if "OS/2" in tables:
        off, _ = tables["OS/2"]
        weight = struct.unpack(">H", data[off + 4: off + 6])[0]
        print("OS/2 weight :", weight)

    fv = parse_fvar(data, tables)
    if fv:
        axes, instances = fv
        print("variable    : yes")
        for tag, mn, df, mx in axes:
            print("  axis %-4s  min %g  default %g  max %g" % (tag, mn, df, mx))
        wght_inst = []
        for nid, coords in instances:
            print("  instance nameID=%s coords=%s" % (nid, coords))
            if axes and axes[0][0] == "wght":
                wght_inst.append(int(round(coords[0])))
        if wght_inst:
            print("  -> <fontWeight>:", ",".join(str(x) for x in sorted(set(wght_inst))))
    else:
        print("variable    : no (static font, single weight)")

    cps = cmap_chars(data, tables)
    missing = [c for c in CJK_PROBE if ord(c) not in cps]
    print("cmap        : ~%d codepoints; CJK probe missing: %s" % (len(cps), "".join(missing) or "none"))
    if missing:
        print("warning     : font lacks some common Hanzi; preview cards assume CJK coverage.")


if __name__ == "__main__":
    main()
