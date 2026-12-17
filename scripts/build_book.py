# -*- coding: utf-8 -*-
"""《润泽说 道可道之蒙求》合册阅读版构建器。

产物：`book/蒙求·阅读版.html` —— 单文件自包含，全 75 课正文内嵌，
配图由 `配图/lessonNNN.png` 转 WebP base64，线谱内联 SVG，零外链、零脚本。

流程：
  1. `bs.load_lessons()` 取全卷课数据（缺省 title/vol/side 按 OUTLINE 补齐）；
  2. 逐课调 `bs.lesson_page(d, svg)` 取整页，正则拆出儿童版／家长版两节，
     拆掉页壳、顶栏、切换条、播放条；
  3. hero 图改 WebP base64（无母图的课不插图）；
  4. 组装封面 → 扉页 → 前言 → 凡例 → 目录 → 全卷七十五课 → 卷末。

红线：不改 `build_site.py`／`outline.py`／`data_*.py`／`配图/*.png`／`docs/*`。
"""
import os, re, sys, glob, base64, io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import build_site as bs  # noqa: E402
from outline import OUTLINE  # noqa: E402

DOCS = os.path.join(ROOT, "docs")
BOOK_DIR = os.path.join(ROOT, "book")
PNG_DIR = os.path.join(ROOT, "配图")
OUT_HTML = os.path.join(BOOK_DIR, "蒙求·阅读版.html")

BOOK_TITLE = "润泽说 道可道之蒙求"
BOOK_SUB = "蒙学读本 · 通释"
VERSION = "0.78.0"
MONTH = "二〇二六年十二月"

# SIP 扩展区兜底字模（只含 11 字，内联进合册，零外链）
SIP_WOFF2 = os.path.join(ROOT, "fonts", "SIPFallback.woff2")
SIP_RANGE = ("U+21484,U+21A15,U+2239E,U+244F0,U+248E5,U+24A0F,"
             "U+2664D,U+26D4F,U+26D9F,U+28F7B,U+2B74A")


def sip_inline_face():
    """读 SIPFallback.woff2 → base64 内联 @font-face（同站点码位表）。"""
    raw = open(SIP_WOFF2, "rb").read()
    b64 = base64.b64encode(raw).decode()
    return (f'@font-face{{font-family:"SIPFallback";'
            f'src:url("data:font/woff2;base64,{b64}") format("woff2");'
            f'font-display:swap;unicode-range:{SIP_RANGE};}}')


# ---------- 素材 ----------

def load_svg(no):
    """读线谱 SVG，去 XML 头与 xmlns（内联 HTML 不需要命名空间标识），加 class。"""
    p = os.path.join(DOCS, "fig", f"线谱-{no:03d}.svg")
    if not os.path.exists(p):
        return ""
    s = open(p, encoding="utf-8").read()
    s = re.sub(r"^<\?xml[^>]*\?>\s*", "", s)
    s = s.replace(' xmlns="http://www.w3.org/2000/svg"', "")
    s = re.sub(r"<svg ", '<svg class="tonefig" ', s, count=1)
    return s


def webp_data_uri(no, quality=82, width=1040):
    """配图/lessonNNN.png → WebP base64；无母图返回 None。"""
    from PIL import Image
    src = os.path.join(PNG_DIR, f"lesson{no:03d}.png")
    if not os.path.exists(src):
        return None
    im = Image.open(src).convert("RGB")
    w, h = im.size
    if w > width:
        im = im.resize((width, round(h * width / w)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=quality, method=6)
    b64 = base64.b64encode(buf.getvalue()).decode()
    return f"data:image/webp;base64,{b64}"


def extract_sections(page_html):
    """从整页 HTML 拆出儿童版、家长版两节（拆页壳，只留正文）。"""
    kid = re.search(r'<section class="v-kid kid">.*?</section>', page_html, re.S)
    par = re.search(r'<section class="v-parent par">.*?</section>', page_html, re.S)
    return (kid.group(0) if kid else "", par.group(0) if par else "")


def clean_lesson(kid, par, no, quality, width):
    """去掉播放条；hero 换 WebP base64；无母图则去图。"""
    kid = re.sub(r'<div class="audiorow">.*?</audio></div>', "", kid, flags=re.S) if kid else kid
    par = re.sub(r'<div class="audiorow">.*?</audio></div>', "", par, flags=re.S) if par else par
    # hero：不依赖 docs/img 是否已转出；母图在就由 PNG 直接转 WebP 内嵌
    kid = re.sub(r'<figure class="hero">.*?</figure>', "", kid, flags=re.S)
    uri = webp_data_uri(no, quality=quality, width=width)
    if uri:
        fig = (f'<figure class="hero"><img src="{uri}" alt="第{no:03d}课配图" loading="lazy">'
               f'<figcaption>图 · 八句八景</figcaption></figure>\n  ')
        if '<div class="scorebox">' in kid:
            kid = kid.replace('<div class="scorebox">', fig + '<div class="scorebox">', 1)
        else:
            kid = kid.replace("</section>", fig + "</section>", 1)
    return kid, par


# ---------- 前置页 ----------

def cover():
    return f"""  <section class="cover">
    <div class="series">润 泽 说 · 道 可 道</div>
    <div class="stage">
      <div class="gatha l">先认其人<br>后自评语</div>
      <div class="center">
        <h1>{BOOK_TITLE}</h1>
        <div class="sub">{BOOK_SUB}</div>
        <div class="tag">七十五课 · 二百九十八对 · 五百九十六句</div>
        <div class="seal">蒙</div>
      </div>
      <div class="gatha r">一字一人<br>一事一典</div>
    </div>
    <div class="meta"><span>底本：四库全书本《蒙求集注》二卷</span><span>唐 · 李瀚撰　宋 · 徐子光注</span><span>{MONTH}</span></div>
  </section>
"""


def frontis():
    return f"""<div class="frontis">
  <div class="fseries">润 泽 说 · 道 可 道</div>
  <div class="ftitle">蒙 求</div>
  <div class="fsub">{BOOK_TITLE} · 通释</div>
  <div class="frule"></div>
  <div class="fname">润泽　著</div>
  <div class="fmeta">底本　四库全书本《蒙求集注》二卷（汉籍リポジトリ KR3k0010）<br>
  体例　七十五课 · 一课八句 · 四对一韵<br>
  参证　《全唐诗》卷八八一 · 《蒙求》通行本<br>
  版本　v{VERSION} · {MONTH}</div>
  <div class="fseal">蒙</div>
</div>
"""


PREFACE = """<section class="fm">
  <h2 class="ch">前 言</h2>
  <p>《蒙求》是蒙书里唯一的「以人立课」之作：四字一句，两两成对，一对称一典。唐李瀚取经史旧事，把五百九十六个古人排成二百九十八对——王戎与裴楷并站，孔明与吕望同列，不讲解、不评断，只把人摆出来，让孩子先认人、再认事、后自出评语。</p>
  <p>本卷七十五课，八句一韵一课（原书八句换韵，故课断在八句上，不按故事长短断）；卷上三十五课（对 1–140），卷下四十课（对 141–298），末附收卷四句一课。每课四层：拼音声调线谱；儿童版只认「这八句说的是谁、做了什么」；家长版逐对读解——上句下句怎么咬合、典出何书；徐子光注节引在家长版每对之下，另可展开四库本原注全文核对。</p>
  <p>底本用四库全书本《蒙求集注》二卷（唐李瀚撰、宋徐子光注），参校《全唐诗》卷八八一、《蒙求》通行本。四库本夺字四例已据内证与史传补（李廞、江逌、发鬒、谢躄），异文入台账，不径改。</p>
</section>
"""

RULES = """<section class="fm">
  <h2 class="ch">凡 例</h2>
  <p>这一卷怎么读，四步走完一课，才算读过：</p>
  <ol class="rules">
    <li><b>先听一遍</b>　不看字，只听：一句一人，两两成对。先记住人名，再记事。</li>
    <li><b>照线谱念</b>　手指点格，一字一顿，逗号停半拍，句号停一拍；红线是声调走向，高处起声，低处落声。</li>
    <li><b>接下半句</b>　家长说上句，孩子接下句；接不上就翻回去看，不催。</li>
    <li><b>找一个词用出去</b>　这一课里挑一个词，今天用它说一句话，才算读过。</li>
  </ol>
  <p class="tip">蒙求不讲解、不评断：先认人，再认事，评语留给孩子自己长。正文用简体，徐子光引书照繁体原貌存，不擅改字。</p>
</section>
"""


def toc(lessons):
    rows = []
    cur_vol = None
    for d in lessons:
        if d["vol"] != cur_vol:
            cur_vol = d["vol"]
            rows.append(f'<li class="toc-vol">{cur_vol}</li>')
        rows.append(
            f'<li><a href="#lesson{d["no"]:03d}"><i>{d["no"]:03d}</i>{d["title"]}</a></li>')
    return f"""<section class="fm">
  <h2 class="ch">目 录</h2>
  <ul class="toc">
    {''.join(rows)}
  </ul>
</section>
"""


# ---------- 课页装配 ----------

def lesson_block(d, quality, width):
    no = d["no"]
    svg = load_svg(no)
    page = bs.lesson_page(d, svg)
    kid, par = extract_sections(page)
    kid, par = clean_lesson(kid, par, no, quality, width)
    tag_html = "".join(f'<span class="tag">{t}</span>' for t in d.get("tags", [d["vol"], "八句一课"]))
    return f"""<article class="lesson" id="lesson{no:03d}">
  <header class="lhead">
    <div class="lmeta">{d['side']}</div>
    <h3 class="ltitle">{d['title']}</h3>
    <div class="ltags">{tag_html}</div>
  </header>
  {kid}
  {par}
</article>
"""


def volume_divider(vol, idx0, idx1):
    return f'<h2 class="volh">{vol}（对 {idx0}–{idx1}）</h2>'


# ---------- 样式 ----------

def book_css():
    base = open(os.path.join(DOCS, "base.css"), encoding="utf-8").read()
    # 合册零外链：摘掉站点版外链 @font-face，改由内联 data URI 提供兜底字模
    base = re.sub(r'@font-face\{font-family:"SIPFallback"[^}]*\}\n?', "", base)
    theme = open(os.path.join(DOCS, "theme.css"), encoding="utf-8").read()
    # 从 build_site.HEAD 里取课页追加的那层样式（对句层、徐注行等）
    extra = bs.HEAD.split("<style>")[1].split("</style>")[0]
    cover_css = """
/* 封面 · 扉页（系列套件口径） */
.cover{position:relative;margin:0 0 44px;padding:78px 46px 56px;min-height:560px;display:flex;flex-direction:column;justify-content:center;overflow:hidden;
  border:1px solid var(--line);background:radial-gradient(130% 90% at 50% 0%,#FCFAF6 0%,#F7F4EE 62%,#F1EADB 100%);}
.cover::before{content:"";position:absolute;inset:13px;border:1px solid #E0D6C4;pointer-events:none;}
.cover::after{content:"";position:absolute;inset:18px;border:1px solid #EFE7D8;pointer-events:none;}
.cover .series{font-size:11.5px;letter-spacing:.52em;color:var(--ink3);text-align:center;}
.cover .stage{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:20px;margin-top:30px;}
.cover .gatha{writing-mode:vertical-rl;font-size:14px;line-height:2.5;letter-spacing:.2em;color:#6E6153;}
.cover .gatha.l{justify-self:start;text-align:left;}
.cover .gatha.r{justify-self:end;text-align:left;}
.cover .center{text-align:center;}
.cover h1{writing-mode:vertical-rl;font-size:36px;font-weight:700;letter-spacing:.22em;line-height:1.4;
  margin:0 auto;color:var(--ink);}
.cover .sub{margin-top:18px;font-size:13px;color:var(--ink2);letter-spacing:.14em;}
.cover .tag{display:inline-block;margin-top:12px;padding:3px 12px;font-size:11px;letter-spacing:.14em;white-space:nowrap;
  color:var(--red);border:1px solid #D8B9AE;}
.cover .seal{width:46px;height:46px;margin:22px auto 0;background:var(--red);color:#FCFAF6;
  display:grid;place-items:center;font-size:17px;box-shadow:0 0 0 3px #F7F4EE,0 0 0 4px #E2D5C0;}
.cover .meta{margin-top:30px;padding-top:16px;border-top:1px solid #E6DECF;
  font-size:11.5px;color:#9C8E7C;letter-spacing:.16em;text-align:center;}
.cover .meta span:not(:last-child)::after{content:"　·　";color:#C4B9A8;}
.frontis{position:relative;margin:0 0 46px;padding:72px 40px 56px;border:1px solid var(--line);
  background:var(--card);text-align:center;}
.frontis .fseries{font-size:11.5px;letter-spacing:.5em;color:var(--ink3);}
.frontis .ftitle{font-size:34px;font-weight:700;letter-spacing:.28em;margin:26px 0 10px;color:var(--ink);}
.frontis .fsub{font-size:13.5px;color:var(--ink2);letter-spacing:.16em;}
.frontis .frule{width:46px;height:1px;background:#C8B79F;margin:30px auto 26px;}
.frontis .fname{font-size:15px;letter-spacing:.4em;color:var(--ink);}
.frontis .fmeta{margin-top:26px;font-size:12px;line-height:2.35;color:#8E8071;letter-spacing:.1em;}
.frontis .fseal{width:34px;height:34px;margin:30px auto 0;background:none;border:1px solid var(--red);
  color:var(--red);display:grid;place-items:center;font-size:13px;}
/* 合册专属 */
.fm{margin:0 0 40px;}
.fm h2.ch{font-size:24px;letter-spacing:.24em;text-align:center;margin:0 0 22px;font-weight:600;color:var(--ink);}
.fm p{font-size:16.5px;line-height:1.95;color:#37312A;margin:12px 0;}
.fm ol.rules{padding-left:1.4em;}
.fm ol.rules li{margin:12px 0;font-size:16.5px;line-height:1.9;color:#37312A;}
.fm ol.rules b{color:var(--red);letter-spacing:.08em;}
.fm .tip{font-size:14px;color:var(--ink2);}
.toc{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:1fr 1fr;gap:6px 26px;}
.toc-vol{grid-column:1/-1;font-family:var(--sans);font-size:13px;letter-spacing:.2em;color:var(--red);
  margin:14px 0 4px;border-bottom:1px solid var(--line);padding-bottom:4px;}
.toc a{display:flex;gap:10px;color:var(--ink);text-decoration:none;font-size:15.5px;line-height:1.9;}
.toc a i{font-style:normal;font-family:var(--sans);font-size:12px;color:var(--ink3);min-width:2.4em;}
.toc a:hover{color:var(--red);}
.lesson{margin:0 0 52px;padding-top:10px;}
.lhead{text-align:center;margin:0 0 20px;}
.lmeta{font-family:var(--sans);font-size:12.5px;letter-spacing:.2em;color:var(--ink3);}
.ltitle{font-size:28px;font-weight:600;letter-spacing:.18em;margin:6px 0 8px;color:var(--ink);}
.ltags{margin:0;}
.volh{font-size:21px;letter-spacing:.2em;text-align:center;margin:44px 0 24px;color:var(--ink);
  border-top:1px double var(--line);border-bottom:1px double var(--line);padding:12px 0;}
.bookend{margin:60px 0 20px;padding:34px 24px;border:1px solid var(--line);background:var(--card);text-align:center;}
.bookend .be-n{font-size:22px;letter-spacing:.16em;color:var(--ink);margin:0 0 10px;}
.bookend .be-s{font-size:14px;color:var(--ink2);letter-spacing:.12em;}
/* 合册：儿童版与家长版同页并陈，不做切换显隐 */
.v-kid,.v-parent{display:block !important;}
.wrap2{display:block !important;}
@media(max-width:640px){
  .cover{padding:46px 18px 36px;min-height:auto;}
  .cover .stage{grid-template-columns:1fr;gap:14px;}
  .cover .gatha{display:none;}
  .cover h1{writing-mode:horizontal-tb;font-size:28px;letter-spacing:.2em;}
  .cover .meta{font-size:10.5px;letter-spacing:.08em;margin-top:26px;}
  .cover .meta span{display:block;line-height:2.1;}
  .cover .meta span:not(:last-child)::after{content:"";}
  .frontis{padding:52px 20px 44px;}
  .frontis .ftitle{font-size:24px;letter-spacing:.18em;}
  .toc{grid-template-columns:1fr;}
  .ltitle{font-size:23px;}
}
"""
    # 合册正文栈末位挂兜底字模（不抢主字体，仅补缺字）
    body_fallback = "body{font-family:var(--serif),SIPFallback;}"
    return (sip_inline_face() + "\n" + base + "\n" + theme + "\n"
            + extra + "\n" + cover_css + "\n" + body_fallback)


# ---------- 组装 ----------

def build(quality, width):
    lessons = bs.load_lessons()
    by_no = {o["no"]: o for o in OUTLINE}
    for d in lessons:
        o = by_no[d["no"]]
        d.setdefault("title", o["tag"])
        d.setdefault("vol", o["vol"])
        d.setdefault("side", o["vol"])

    parts = []
    parts.append(cover())
    parts.append(frontis())
    parts.append(PREFACE)
    parts.append(RULES)
    parts.append(toc(lessons))

    cur_vol = None
    for d in lessons:
        if d["vol"] != cur_vol:
            cur_vol = d["vol"]
            o0 = next(x for x in OUTLINE if x["no"] == d["no"])
            last = [x for x in OUTLINE if x["vol"] == cur_vol][-1]
            parts.append(volume_divider(cur_vol, o0["idx0"], last["idx1"]))
        parts.append(lesson_block(d, quality, width))

    parts.append("""<div class="bookend">
  <p class="be-n">全卷七十五课 · 二百九十八对 · 五百九十六句</p>
  <p class="be-s">浩浩万古，不可备甄；芟繁摭华，尔曹勉旃。</p>
</div>""")

    css = book_css()
    html = f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{BOOK_TITLE} · 合册阅读版</title>
<meta name="description" content="七十五课 · 二百九十八对 · 五百九十六句；拼音声调线谱、逐句读解、家长版徐子光注节引。单文件离线可读。">
<style>
{css}
</style>
</head>
<body><div class="page">
{''.join(parts)}
<footer><span>{BOOK_TITLE}</span><span>七十五课 · 八句一韵 · 二百九十八对</span></footer>
</div></body></html>
"""
    os.makedirs(BOOK_DIR, exist_ok=True)
    open(OUT_HTML, "w", encoding="utf-8").write(html)
    return os.path.getsize(OUT_HTML)


def main():
    size = build(quality=82, width=1040)
    mb = size / 1048576.0
    print(f"[合册] 首版 {size} 字节 / {mb:.2f} MB")
    if size > 15 * 1048576:
        print("[合册] 超 15 MB，降图重出（q78 / 宽 900）")
        size = build(quality=78, width=900)
        mb = size / 1048576.0
        print(f"[合册] 降图版 {size} 字节 / {mb:.2f} MB")
    print("[合册] 产物：", OUT_HTML)


if __name__ == "__main__":
    main()
