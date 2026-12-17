# -*- coding: utf-8 -*-
"""SIPFallback 字模生成器：从 GlyphWiki 取单字轮廓，自造只含 11 个扩展区字的 woff2。

为什么不直接下整字库：
  · BabelStone Han 全字库 51.9 MB，本线网速 ~0.6 MB/min，拖不完；
  · GlyphWiki 单字 TTF 是「部件合成」结构（.notdef + 若干部件 + 合成字），
    多字合并会撞部件名，故改用单字 SVG 轮廓自造字体。

用法：
    python3 scripts/mkfont_sip.py            # 取字 → 造 TTF → 压 woff2 → 逐字验字模
产物：
    fonts/SIPFallback.ttf / fonts/SIPFallback.woff2（几 KB）
    fontsrc/svg/uXXXXX.svg（缓存，复跑不再联网）

口径：原文一字不改，本字体只在字体栈**末位**兜底；字形取 GlyphWiki（cjkvi 谱系）。
"""
import os, re, sys, math, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SVGDIR = os.path.join(ROOT, "fontsrc", "svg")
OUTDIR = os.path.join(ROOT, "fonts")

# 11 个本机字体全无收录的扩展区字（码位 → 出处课次）
CANON = {
    0x21484: "𡒄 036",
    0x21A15: "𡨕 041/063/067",
    0x2239E: "𢎞 001 起多课",
    0x244F0: "𤓰 041",
    0x248E5: "𤣥 002 起多课",
    0x24A0F: "𤨏 027",
    0x2664D: "𦙍 025",
    0x26D4F: "𦵏 028/029/031",
    0x26D9F: "𦶟 021",
    0x28F7B: "𨽻 002 起多课",
    0x2B74A: "𫝊 007",
}
UPEM = 1000
VIEW = 200.0            # GlyphWiki viewBox 0 0 200 200，基线下沿在 y=200
SCALE = 0.90            # 收一成，免得兜底字比宋体大一圈
K = UPEM / VIEW * SCALE


def fetch_svg(cp):
    os.makedirs(SVGDIR, exist_ok=True)
    name = "u%05x" % cp
    p = os.path.join(SVGDIR, name + ".svg")
    if os.path.exists(p) and os.path.getsize(p) > 500:
        return p
    url = "https://glyphwiki.org/glyph/%s.svg" % name
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; SIPFallback-builder/1.0)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                data = r.read().decode("utf-8")
            if "<path" not in data:
                raise RuntimeError("no path in %s" % name)
            open(p, "w", encoding="utf-8").write(data)
            return p
        except Exception as e:
            if attempt == 2:
                raise
    return p


NUM = re.compile(r"[-+]?[0-9]*\.?[0-9]+")


def parse_path(d):
    """把 SVG path d 解析成 [(cmd, [(x,y),...]), ...]；只处理 M/L/H/V/C/Q/Z（含相对式）。"""
    toks = re.findall(r"[MLHVCQZmlhvcqz]|[-+]?[0-9]*\.?[0-9]+", d)
    out, i, cur = [], 0, (0.0, 0.0)
    cmd = None
    while i < len(toks):
        t = toks[i]
        if re.match(r"[A-Za-z]", t):
            cmd = t
            i += 1
            if cmd in "Zz":
                out.append(("Z", []))
                continue
            if i >= len(toks):
                break
        rel = cmd.islower()
        c = cmd.upper()
        need = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "Q": 4}[c]
        vals = []
        while i < len(toks) and not re.match(r"[A-Za-z]", toks[i]):
            vals.append(float(toks[i]))
            i += 1
        if len(vals) < need:
            break
        pts = []
        if c == "M":
            x, y = vals[0], vals[1]
            if rel:
                x, y = cur[0] + x, cur[1] + y
            cur = (x, y)
            out.append(("M", [(x, y)]))
            cmd = "l" if rel else "L"      # 后续隐式 lineto
            rest = vals[2:]
            while len(rest) >= 2:
                x, y = rest[0], rest[1]
                if rel:
                    x, y = cur[0] + x, cur[1] + y
                cur = (x, y)
                out.append(("L", [(x, y)]))
                rest = rest[2:]
        elif c == "L":
            x, y = vals[0], vals[1]
            if rel:
                x, y = cur[0] + x, cur[1] + y
            cur = (x, y)
            out.append(("L", [(x, y)]))
        elif c == "H":
            x = cur[0] + vals[0] if rel else vals[0]
            cur = (x, cur[1])
            out.append(("L", [cur]))
        elif c == "V":
            y = cur[1] + vals[0] if rel else vals[0]
            cur = (cur[0], y)
            out.append(("L", [cur]))
        elif c == "C":
            x1, y1, x2, y2, x3, y3 = vals[:6]
            if rel:
                x1, y1 = cur[0] + x1, cur[1] + y1
                x2, y2 = cur[0] + x2, cur[1] + y2
                x3, y3 = cur[0] + x3, cur[1] + y3
            cur = (x3, y3)
            out.append(("C", [(x1, y1), (x2, y2), (x3, y3)]))
        elif c == "Q":
            x1, y1, x2, y2 = vals[:4]
            if rel:
                x1, y1 = cur[0] + x1, cur[1] + y1
                x2, y2 = cur[0] + x2, cur[1] + y2
            cur = (x2, y2)
            out.append(("Q", [(x1, y1), (x2, y2)]))
    return out


def svg_paths(svg_text):
    return re.findall(r'<path[^>]*\sd="([^"]+)"', svg_text)


def to_font_xy(x, y):
    return (x * K, (VIEW - y) * K)


def build_ttf(cps, out_ttf):
    from fontTools.fontBuilder import FontBuilder
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    fb = FontBuilder(UPEM, isTTF=True)
    glyph_order = [".notdef"] + ["uni%05X" % cp for cp in cps]
    fb.setupGlyphOrder(glyph_order)
    fb.setupCharacterMap({cp: "uni%05X" % cp for cp in cps})
    # 名字表
    fb.setupNameTable({"familyName": "SIPFallback", "styleName": "Regular",
                       "uniqueFontIdentifier": "SIPFallback-Regular",
                       "fullName": "SIPFallback Regular", "psName": "SIPFallback-Regular"})
    fb.setupHorizontalMetrics({g: (UPEM, 0) for g in glyph_order})
    fb.setupHorizontalHeader(ascent=880, descent=-120)
    fb.setupOS2(sTypoAscender=880, sTypoDescender=-120, usWinAscent=880, usWinDescent=120)
    fb.setupPost()
    glyf = {}
    # .notdef 画一个空框，便于目检时区分「缺字」与「字模过细」
    pen = TTGlyphPen(None)
    for (x0, y0, x1, y1) in [(60, 0, 940, 880)]:
        pen.moveTo((x0, y0)); pen.lineTo((x0, y1)); pen.lineTo((x1, y1)); pen.lineTo((x1, y0)); pen.closePath()
    glyf[".notdef"] = pen.glyph()

    for cp in cps:
        p = fetch_svg(cp)
        txt = open(p, encoding="utf-8").read()
        pen = TTGlyphPen(None)
        npaths = 0
        # 用 fontTools 自带的 SVG path 解析器（能吃压缩式 "L x y x y"、c/q 相对式）
        from fontTools.svgLib.path import parse_path
        from fontTools.pens.transformPen import TransformPen
        for d in svg_paths(txt):
            tp = TransformPen(pen, (K, 0, 0, -K, 0, VIEW * K))
            parse_path(d, tp)
            npaths += d.count("Z") + d.count("z")
        if npaths == 0:
            raise RuntimeError("空轮廓：U+%04X" % cp)
        glyf["uni%05X" % cp] = pen.glyph()

    fb.setupGlyf(glyf)
    fb.save(out_ttf)
    return out_ttf


def verify(ttf):
    from fontTools.ttLib import TTFont
    from fontTools.pens.boundsPen import BoundsPen
    f = TTFont(ttf)
    gs = f.getGlyphSet()
    cm = f.getBestCmap()
    rows, missing = [], []
    for cp, src in CANON.items():
        g = cm.get(cp)
        ok = False; b = None
        if g:
            bp = BoundsPen(gs)
            gs[g].draw(bp)
            b = bp.bounds
            ok = bool(b) and (b[2] - b[0]) >= 2 and (b[3] - b[1]) >= 2
        rows.append((cp, chr(cp), src, g or "-", b, ok))
        if not ok:
            missing.append(cp)
    return rows, missing


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    ttf = os.path.join(OUTDIR, "SIPFallback.ttf")
    build_ttf(list(CANON), ttf)
    # 压 woff2（flavor 直接写，不必再过 pyftsubset）
    from fontTools.ttLib import TTFont
    f = TTFont(ttf)
    f.flavor = "woff2"
    woff2 = os.path.join(OUTDIR, "SIPFallback.woff2")
    f.save(woff2)
    print("[字模] %s %d 字节 / %s %d 字节" % (ttf, os.path.getsize(ttf), woff2, os.path.getsize(woff2)))
    rows, missing = verify(ttf)
    print("%-8s %-8s %-18s %-10s %-22s %s" % ("字", "码位", "出处", "glyph", "bounds", "成字"))
    for cp, ch, src, g, b, ok in rows:
        print("%-8s U+%05X %-18s %-10s %-22s %s" % (ch, cp, src, g, str(b), "是" if ok else "否"))
    if missing:
        print("[缺口] %s" % " ".join("U+%05X" % m for m in missing))
        sys.exit(2)


if __name__ == "__main__":
    main()
