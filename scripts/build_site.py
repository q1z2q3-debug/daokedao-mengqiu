# -*- coding: utf-8 -*-
"""《润泽说 道可道之蒙求》课页装配器。

数据：scripts/data_*.py，暴露 LESSONS = [dict, ...]。
课次：scripts/outline.py，OUTLINE 为全卷一百六十四课骨架（六句一课，类内成课）。
产物：docs/lessonNNN.html、docs/index.html、docs/课次表.html、docs/fig/线谱-NNN.svg。
版式沿用唐诗、宋诗、笠翁三卷的 base.css + theme.css，另加「句行」一层样式。
"""
import os, re, glob, importlib.util, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from pinyin_tone_score import build as build_score  # noqa
from outline import OUTLINE  # noqa
from pypinyin import lazy_pinyin, Style

BOOK = "润泽说 道可道之蒙求 · 蒙学"
CN = "〇一二三四五六七八九"


def cn_num(n, width=3):
    s = "".join(CN[int(c)] for c in str(n))
    return "〇" * (width - len(s)) + s


def load_lessons():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "scripts", "data_*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        out.extend(m.LESSONS)
    out.sort(key=lambda d: d["no"])
    return out


def clauses_of(lines):
    out = []
    for line in lines:
        for c in re.findall(r"[^，。？！；、]+[，。？！；]?", line):
            c = c.strip()
            if c:
                out.append(c)
    return out


# 多音字校订：键（课号, 字）→（拼音, 调号）。每课只改第一次出现。
PYFIX = {}


def _plain(py):
    import unicodedata
    out = []
    for ch in py:
        if ch == "ü":
            out.append("v")
            continue
        out.append(unicodedata.normalize("NFD", ch)[0])
    return "".join(out)


def phrases_of(lines, no=None):
    rows = []
    for line in lines:
        text = re.sub(r"[，。？！、；：“”‘’《》（）·]", "", line)
        py = lazy_pinyin(text, style=Style.TONE3, neutral_tone_with_five=False)
        row = []
        for ch, p in zip(text, py):
            tone = 0
            m = re.search(r"([1-5])$", p)
            if m:
                tone = int(m.group(1))
                tone = 0 if tone == 5 else tone
                p = p[:-1]
            fix = PYFIX.get((no, ch))
            if fix:
                p, tone = _plain(fix[0]), fix[1]
            row.append((ch, p, tone))
        for i, (ch, p, tone) in enumerate(row[:-1]):
            nxt = row[i + 1][2]
            if ch == "一" and tone == 1 and nxt == 4:
                row[i] = (ch, "yi", 2)
            elif ch == "不" and tone == 4 and nxt == 4:
                row[i] = (ch, "bu", 2)
        rows.append(row)
    return rows


HEAD = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="base.css">
<link rel="stylesheet" href="theme.css">
<style>
/* 对句层：一段里句长从三字到十一字，字号随行长收放 */
.dui{{text-align:center;margin:2px 0;line-height:2.15;letter-spacing:.06em}}
.dui.s{{font-size:clamp(21px,4.8vw,26px)}}
.dui.m{{font-size:clamp(17px,4vw,21px)}}
.dui.l{{font-size:clamp(15px,3.4vw,18px)}}
.dui.xl{{font-size:clamp(13.5px,3vw,16px)}}
@media(max-width:560px){{.page thead{{display:none}}.page table td:first-child{{white-space:normal}}}}
.dui .p{{color:#8a2f22}}
/* 自绘播放条 */
.audwrap{{display:flex;align-items:center;gap:14px;height:46px;padding:0 16px;border-radius:23px;
background:#f2f1ee;border:1px solid #e3ddd0}}
.audbtn{{flex:0 0 30px;width:30px;height:30px;border:0;border-radius:15px;background:#a6362c;
display:flex;align-items:center;justify-content:center;padding:0;cursor:pointer;-webkit-tap-highlight-color:transparent}}
.audbtn svg{{width:12px;height:12px;fill:#fdfaf4;display:block}}
.audbtn:active{{transform:scale(.94)}}
.audbar{{position:relative;flex:1 1 auto;height:4px;border-radius:2px;background:#ddd6c7;cursor:pointer}}
.audbar i{{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:2px;background:#a6362c}}
.audbar::after{{content:"";position:absolute;left:0;right:0;top:-10px;bottom:-10px}}
.audtime{{flex:0 0 auto;font:13px/1 -apple-system,"PingFang SC",sans-serif;color:#6b6459;font-variant-numeric:tabular-nums}}
.audiorow audio{{display:none}}
.zhubox{{background:#f4f2ec;border-left:3px solid #d8cfbd;padding:10px 14px;margin:10px 0}}
.zline{{display:flex;gap:10px;padding:7px 0;border-bottom:1px dotted #ddd6c7;font-size:14px;line-height:1.9}}
.zline:last-child{{border-bottom:0}}
.zl{{flex:0 0 auto;color:#8a2f22;font-weight:600}}
.zt{{flex:1 1 auto;color:#4a4439}}
tr.zrow td{{background:#f7f5ef;border-bottom:1px solid #e6e0d2}}
.zr{{font-size:13.5px;line-height:1.95;color:#4a4439}}
.zk{{display:inline-block;margin-right:.5em;padding:.1em .45em;border:1px solid #d8cfbd;border-radius:2px;
    font-size:12px;color:#8a2f22;letter-spacing:.08em;vertical-align:.08em}}
.zjy{{display:block;margin-top:.25em}}
.zduan{{display:block;margin-top:.5em;color:#6b6459}}
.zduan::before{{content:"断语 · ";color:#8a2f22}}
details{{margin-top:.45em}}
summary{{cursor:pointer;color:#8a2f22;font-size:12.5px}}
.lead2{{font-size:13px;color:#6b6459;line-height:1.9;margin:0 0 .6em}}
.zfull{{margin:.4em 0 0;font-size:12.5px;line-height:1.9;color:#6b6459;word-break:break-all}}
</style>
</head>"""

TABS = """<div class="tabs">
  <button data-v="kid" class="on">儿童版</button>
  <button data-v="parent">家长版</button>
  <button data-v="both">对读</button>
  <button data-v="print" onclick="window.print()">打印</button>
</div>"""

JS = """<script>
(function(){
  var b=document.body;
  document.querySelectorAll('.tabs button').forEach(function(btn){
    btn.addEventListener('click',function(){
      var v=btn.dataset.v; if(v==='print') return;
      b.className='v-'+v;
      document.querySelectorAll('.tabs button').forEach(function(x){x.classList.remove('on')});
      btn.classList.add('on');
      window.scrollTo({top:0,behavior:'smooth'});
    });
  });
  var pad=function(n){return n<10?'0'+n:''+n};
  var mmss=function(t){if(!isFinite(t)||t<0)t=0;return Math.floor(t/60)+':'+pad(Math.floor(t%60))};
  document.querySelectorAll('.audiorow').forEach(function(row){
    var a=row.querySelector('audio'), btn=row.querySelector('.audbtn'),
        bar=row.querySelector('.audbar'), fill=row.querySelector('.audbar i'),
        time=row.querySelector('.audtime'), icon=btn.querySelector('svg');
    var PLAY='<path d="M2 1.2v9.6L10.4 6z"/>', PAUSE='<path d="M1.6 1.2h3.1v9.6H1.6zM7.3 1.2h3.1v9.6H7.3z"/>';
    var setIcon=function(p){icon.innerHTML=p};
    var refresh=function(){
      if(a.duration&&isFinite(a.duration)) time.textContent=mmss(a.currentTime)+' / '+mmss(a.duration);
      fill.style.width=(a.duration? (a.currentTime/a.duration*100):0)+'%';
    };
    btn.addEventListener('click',function(e){
      e.preventDefault();
      document.querySelectorAll('audio').forEach(function(x){if(x!==a){x.pause()}});
      if(a.paused){a.play().catch(function(){time.textContent='点播放'})}else{a.pause()}
    });
    a.addEventListener('play',function(){setIcon(PAUSE)});
    a.addEventListener('pause',function(){setIcon(PLAY)});
    a.addEventListener('ended',function(){setIcon(PLAY);a.currentTime=0;refresh()});
    a.addEventListener('timeupdate',refresh);
    a.addEventListener('loadedmetadata',function(){refresh()});
    bar.addEventListener('click',function(e){
      if(!a.duration) return;
      var r=bar.getBoundingClientRect();
      a.currentTime=(e.clientX-r.left)/r.width*a.duration; refresh();
    });
  });
})();
</script>"""


def mark_dui(line):
    """「对」字标红：念到它停半拍，眼睛先看见。"""
    return line.replace("对", '<span class="p">对</span>')


def dui_class(line):
    n = len(line)
    return "s" if n <= 10 else ("m" if n <= 14 else ("l" if n <= 20 else "xl"))


def lesson_page(d, svg):
    no = d["no"]
    tag_html = "".join(f'<span class="tag">{t}</span>' for t in d.get("tags", [d["vol"], "六句一课"]))
    rows = []
    for l in d["lines"]:
        for part in [x for x in re.split(r"(?<=；)", l) if x]:
            rows.append(part)
    poem = "".join(f'<div class="dui {dui_class(r)}">{mark_dui(r)}</div>' for r in rows)
    what = "\n".join(f"  <p>{p}</p>" for p in d["kid"]["what"])
    steps = "\n".join(f'    <li><b>{a}</b>{b}</li>' for a, b in d["kid"]["steps"])
    zis = "\n".join(
        (f'    <div class="zibox"><div class="tian"><i class="th"></i><i class="tv"></i><span class="z">{z[0]}</span></div>'
         f'<span class="p">{z[1]}</span><span class="s">{z[2]}</span></div>'
         if len(z) == 3 else
         f'    <div class="zibox"><div class="tian"><i class="th"></i><i class="tv"></i><span class="z">{z[0]}</span></div></div>')
        for z in d["kid"]["zi"])
    why = "\n".join(f"  <p>{p}</p>" for p in d["par"]["why"])
    _z = {z[0].rstrip("。"): z for z in (d.get("zhu") or [])}
    _rows = []
    for a, b, c in d["par"]["struct"]:
        _rows.append(f'  <tr><td class="sj">{a}</td><td class="xj">{b}</td><td class="df">{c}</td></tr>')
        z = _z.get(a.rstrip("。"))
        if z:
            _rows.append(
                '  <tr class="zrow"><td colspan="3"><div class="zr">'
                f'<span class="zk">徐注</span><span class="zjy">{z[1]}</span>'
                f'<span class="zduan">{z[2]}</span>'
                f'<details><summary>原注全文（四库本原貌，未断句，供核对）</summary><p class="zfull">{z[3]}</p></details>'
                '</div></td></tr>')
    struct = "\n".join(_rows)
    yun = "\n".join(f"  <p>{p}</p>" for p in d["par"]["yun"])
    dian = "\n".join(
        f'    <div class="gloss"><b>{a}</b>　{b}</div>' for a, b in d["par"]["dian"])
    qs = "\n".join(f'  <li>{q}<span class="ans">要点：{a}</span></li>' for q, a in d["par"]["questions"])
    hero = ""
    _p = os.path.join(DOCS, "img", f"lesson{no:03d}.jpg")
    if os.path.exists(_p):
        hero = (f'<figure class="hero"><img src="img/lesson{no:03d}.jpg" alt="{d["title"]}" loading="lazy">'
                f'<figcaption>图 · 六句六景</figcaption></figure>\n')
    zhu = ""
    note = ""
    if d["par"].get("note"):
        note = f'  <h2>给家长的一句</h2>\n  <div class="gloss">{d["par"]["note"]}</div>'
    audio_block = ""
    if glob.glob(os.path.join(ROOT, "音频", f"第{no:03d}课-*-朗诵.mp3")):
        audio_block = """  <div class="audiorow"><div class="audlab">朗 诵 · 报题起头，上句一顿，下句一顿</div>
    <div class="audwrap">
      <button class="audbtn" type="button" aria-label="播放"><svg viewBox="0 0 12 12"><path d="M2 1.2v9.6L10.4 6z"/></svg></button>
      <div class="audbar"><i></i></div>
      <span class="audtime">--:--</span>
    </div>
    <audio preload="metadata"></audio></div>
"""

    return f"""{HEAD.format(title=f'第{no:03d}课 {d["title"]} · 儿童版／家长版 · 润泽说 道可道之幼学琼林',
                        desc=f'{d["title"]}。拼音声调线谱、逐句读解与音韵说明。')}
<body class="v-kid"><div class="page">

<div class="top"><span>{BOOK}</span><span>第{cn_num(no)}课</span></div>
<h1 style="font-size:min(31px, calc(300px / {max(len(d["title"]),4)}));letter-spacing:.16em">{d["title"]}</h1>
<div class="byline">{d["side"]} · 第{cn_num(no)}课　｜　唐 · 李瀚《蒙求》　宋 · 徐子光 注</div>
<div class="tags">{tag_html}</div>

{TABS}

<div class="wrap2">

<!-- ================= 儿童版 ================= -->
<section class="v-kid kid">
  <div class="kk">儿 童 版</div>
  <div class="poem">{poem}</div>
{hero}
  <div class="scorebox">
{svg}
  </div>
{audio_block}
{zhu}
  <h2>这八句在说什么</h2>
{what}
  <h2>现在做三件事</h2>
  <ul class="steps">
{steps}
  </ul>
  <h2>认三个字</h2>
  <div class="zirow">
{zis}
  </div>
</section>

<!-- ================= 家长版 ================= -->
<section class="v-parent par">
  <div class="pp">家 长 版 · 讲 义</div>
  <h2>为什么第{cn_num(no)}课是这一段</h2>
{why}
  <h2>一句一句读</h2>
  <p class="lead2">四对八句，逐对读解；每对之下附徐子光注节引（已断句、正字、标引书），注末「断语」一句点出这一对的出处；点「原注全文」可展开四库本原貌核对。</p>
  <table>
    <thead><tr><th>上句</th><th>下句</th><th>读法</th></tr></thead>
    <tbody>
{struct}
    </tbody>
  </table>
  <h2>读法与用韵</h2>
{yun}
  <h2>三个词</h2>
{dian}
  <h2>四问与答案要点</h2>
  <ol>
{qs}
  </ol>
{note}
</section>

</div>

<footer><span>{BOOK} · 第{no:03d}课</span><span>八句一韵一课 · 儿童版与家长版对读</span></footer>
</div>
{JS}
</body></html>
"""


def embed(no):
    """把朗诵 mp3 内嵌进页面（base64），手机断网也能播。"""
    import base64, glob
    hits = glob.glob(os.path.join(ROOT, "音频", f"第{no:03d}课-*-朗诵.mp3"))
    page = os.path.join(DOCS, f"lesson{no:03d}.html")
    if not hits or not os.path.exists(page):
        return False
    b64 = base64.b64encode(open(hits[0], "rb").read()).decode()
    html = open(page, encoding="utf-8").read()
    if "data:audio/mpeg;base64" in html:
        return True
    html = html.replace('<audio preload="metadata"></audio>',
                        f'<audio preload="metadata" src="data:audio/mpeg;base64,{b64}"></audio>')
    open(page, "w", encoding="utf-8").write(html)
    return "data:audio/mpeg;base64" in open(page, encoding="utf-8").read()


def verify(no):
    page = os.path.join(DOCS, f"lesson{no:03d}.html")
    html = open(page, encoding="utf-8").read()
    return dict(hero="lesson{0:03d}.jpg".format(no) in html,
                audio="data:audio/mpeg;base64" in html,
                score='class="tonefig"' in html)


def sync_img(no):
    """配图/lessonNNN.png → docs/img/lessonNNN.jpg（1040 宽、84 质、渐进）。"""
    from PIL import Image
    src = os.path.join(ROOT, "配图", f"lesson{no:03d}.png")
    dst = os.path.join(DOCS, "img", f"lesson{no:03d}.jpg")
    if not os.path.exists(src):
        return False
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
        return True
    im = Image.open(src).convert("RGB")
    im = im.resize((1040, round(im.height * 1040 / im.width)), Image.LANCZOS)
    im.save(dst, "JPEG", quality=84, optimize=True, progressive=True)
    return True


def build_lesson(d):
    phrases = phrases_of(clauses_of(d["lines"]), d["no"])
    svgpath = os.path.join(DOCS, "fig", f'线谱-{d["no"]:03d}.svg')
    build_score(d["title"], f'{d["no"]:03d}', phrases, svgpath, embed=True)
    s = open(svgpath, encoding="utf-8").read()
    s = re.sub(r"^<\?xml[^>]*\?>\s*", "", s).replace("<svg ", '<svg class="tonefig" ', 1)
    open(os.path.join(DOCS, f'lesson{d["no"]:03d}.html'), "w", encoding="utf-8").write(lesson_page(d, s))
    return svgpath



def book_block():
    """合册阅读版入口；docs/book.html 存在才出块。"""
    f = os.path.join(DOCS, "book.html")
    if not os.path.exists(f):
        return ""
    size = os.path.getsize(f) / 1048576.0
    return f"""<!-- book:start -->
<div class="bookdl">
  <p class="t">合册阅读版（单文件 · 离线可读）</p>
  <p class="f"><a href="book.html">润泽说 道可道之幼学琼林 · 合册</a> · {size:.1f} MB · 封面 · 扉页 · 前言 · 凡例 · 全卷一百六十四课</p>
  <p class="s">一次打开，从头读到尾：六格句图内嵌，零外链、零脚本。</p>
</div>
<!-- book:end -->
"""


def apk_block():
    """安卓安装包下载块；包不存在则返回空串（重灌资产时会剥掉标记段）。"""
    import glob, hashlib
    files = sorted(glob.glob(os.path.join(DOCS, "dl", "*.apk")), key=os.path.getmtime)
    if not files:
        return ""
    f = files[-1]
    name = os.path.basename(f)
    size = os.path.getsize(f) / 1048576.0
    h = hashlib.sha256(open(f, "rb").read()).hexdigest()
    return f"""<!-- apk-dl:start -->
<div class="apkdl">
  <p class="t">安卓安装包（离线全卷 · 随身可读）</p>
  <p class="f"><a href="dl/{name}">{name}</a> · {size:.1f} MB · 零权限、断网可读</p>
  <p class="s">SHA-256 {h}</p>
</div>
<!-- apk-dl:end -->
"""


def index_page(lessons):
    done = {d["no"]: d for d in lessons}
    vols = {}
    for o in OUTLINE:
        vols.setdefault(o["vol"], []).append(o)
    blocks = []
    for vol, items in vols.items():
        cells = "".join(
            (f'<a class="seg done" href="lesson{o["no"]:03d}.html">{o["tag"]}<i>{o["no"]:03d}</i></a>'
             if o["no"] in done else
             f'<span class="seg todo">{o["tag"]}<i>{o["no"]:03d}</i></span>')
            for o in items)
        blocks.append(f'  <div class="sec"><h2>{vol}（{len(items)} 课 · 对 {items[0]["idx0"]}–{items[-1]["idx1"]}）</h2>\n'
                      f'  <div class="yunlist">\n<div class="yunrow"><span class="segs">{cells}</span></div>\n  </div></div>')
    total = len(OUTLINE)
    html = f"""{HEAD.format(title="润泽说 道可道之蒙求 · 蒙学读本",
                        desc="七十五课：八句一韵一课，二百九十八对；拼音声调线谱、逐句读解、家长版徐子光注节引。")}
<body><div class="page">
<div class="top"><span>{BOOK}</span><span>七十五课 · 二百九十八对 · 五百九十六句</span></div>
<h1>蒙 求</h1>
<div class="sub">润 泽 说 · 道 可 道 · 蒙 学 读 本</div>

<style>
.yunlist{{margin:6px 0 26px}}
.yunrow{{display:flex;align-items:center;gap:10px;padding:5px 0}}
.segs{{display:flex;gap:8px;flex-wrap:wrap}}
.seg{{display:flex;align-items:baseline;gap:5px;font-size:14px;padding:3px 10px;border-radius:2px}}
.seg i{{font-style:normal;font-size:11px;color:#a89e8c;letter-spacing:.04em}}
.seg.done{{background:#f4f1e6;color:#1f2328;border:1px solid #d8d2c4}}
.seg.todo{{color:#c0b8a8;border:1px dashed #e0d9c9}}
.bookdl{{margin:26px 0 10px;padding:14px 16px;background:#f7f4ee;border:1px solid #d8d2c4;border-left:3px solid #994433}}
.bookdl .t{{margin:0 0 6px;font-size:13px;letter-spacing:.14em;color:#994433}}
.bookdl .f{{margin:4px 0;font-size:14px}}
.bookdl .s{{margin:4px 0;font-size:12px;color:#7c6d5c}}
</style>

<div class="lead">
<p>《蒙求》是蒙书里唯一的「以人立课」之作：四字一句，两两成对，一对称一典。唐李瀚取经史旧事，把五百九十六个古人排成二百九十八对——王戎与裴楷并站，孔明与吕望同列，不讲解、不评断，只把人摆出来，让孩子先认人、再认事、后自出评语。</p>
<p>本卷七十五课，八句一韵一课（原书八句换韵，故课断在八句上，不按故事长短断）；卷上三十五课（对 1–140），卷下三十九课（对 141–296），末附收卷四句一课。每课四层：拼音声调线谱；儿童版只认「这八句说的是谁、做了什么」；家长版逐对读解——上句下句怎么咬合、典出何书；徐子光注节引在家长版每对之下，另可展开四库本原注全文核对。</p>
<p>底本用四库全书本《蒙求集注》二卷（唐李瀚撰、宋徐子光注，汉籍リポジトリ KR3k0010），参校《全唐诗》卷八八一、《蒙求》通行本。四库本夺字四例已据内证与史传补（李廞、江逌、发鬒、谢躄），异文入台账，不径改。</p>
</div>

<div class="meta chips">
  <span class="chip-label">进度</span>
  <button class="chip on">已刊 {len(lessons)} / {total} 课</button>
</div>

{''.join(blocks)}

<h2>怎么用这一卷</h2>
<table>
  <tr><th>次序</th><th>做什么</th><th>要点</th></tr>
  <tr><td class="k">一</td><td>先听一遍</td><td>不看字，只听：一句一人，两两成对。</td></tr>
  <tr><td class="k">二</td><td>照线谱念</td><td>手指点格，一字一顿，逗号停半拍，句号停一拍。</td></tr>
  <tr><td class="k">三</td><td>接下半句</td><td>家长说上句，孩子接下句；接不上就翻回去看。</td></tr>
  <tr><td class="k">四</td><td>找一个词用出去</td><td>这一课里挑一个词，今天用它说一句话，才算读过。</td></tr>
</table>

{book_block()}
{apk_block()}
<footer><span>{BOOK}</span><span>七十五课 · 八句一韵 · 二百九十八对</span></footer>
</div>
</body></html>
"""
    open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(html)


def plan_page(lessons):
    done = {d["no"] for d in lessons}
    rows = []
    for o in OUTLINE:
        st = "已刊" if o["no"] in done else "待刊"
        rows.append(f'<tr><td class="k">{o["no"]:03d}</td><td>{o["vol"]}</td><td>{o["tag"]}</td>'
                    f'<td class="k">{o["idx0"]}–{o["idx1"]}</td><td>{st}</td></tr>')
    html = f"""{HEAD.format(title="课次表 · 润泽说 道可道之蒙求", desc="七十五课全卷课次表。")}
<body><div class="page">
<div class="top"><span>{BOOK}</span><span>课次表</span></div>
<h1>课 次 表</h1>
<div class="byline">七十五课 · 八句一韵 · 二百九十八对</div>
<table>
<thead><tr><th>课</th><th>卷</th><th>课名</th><th>句次</th><th>状态</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody>
</table>
<footer><span>{BOOK}</span><span><a href="index.html">回首页</a></span></footer>
</div>
</body></html>
"""
    open(os.path.join(DOCS, "课次表.html"), "w", encoding="utf-8").write(html)


def main():
    lessons = load_lessons()
    for d in lessons:
        o = next(x for x in OUTLINE if x["no"] == d["no"])
        d.setdefault("title", o["tag"])
        d.setdefault("vol", o["vol"])
        d.setdefault("side", o["vol"])
        sync_img(d["no"])
        build_lesson(d)
        embed(d["no"])
        print("ok", d["no"], d["title"], verify(d["no"]))
    index_page(lessons)
    plan_page(lessons)
    print("index:", len(lessons), "课 / 全卷", len(OUTLINE))


if __name__ == "__main__":
    main()
