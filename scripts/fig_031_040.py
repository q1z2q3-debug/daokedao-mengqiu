# -*- coding: utf-8 -*-
"""《润泽说 道可道之蒙求》第 031–040 课配图批脚本。

分层 Pillow 作画（引擎 runze-scene-paint / scenepaint.py），固定 seed，
一次复跑出十张 1328×1776 RGB PNG 到 ../配图/lesson031.png … lesson040.png。

三定准则：每课从四对里挑最能入画的一对，只画那一对的事；
定人（谁的处境）、定地（在哪）、定时（节令物候），一物不乱入。
人物只出背影/侧脸，不画正脸。
"""
import os, sys, random

SKILL = "/home/user/.doubao/agent_mode/workspace/.user_skills/runze-scene-paint/scripts"
sys.path.insert(0, SKILL)
import scenepaint as sp  # noqa: E402

# 字体候选：优先 Noto Serif CJK 与文泉驿正黑，再退回引擎默认
sp.FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/truetype/arphic/uming.ttc",
]

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "配图")

# ---------- 调色板 ----------
NIGHT = [(0.0, (12, 24, 46)), (0.52, (44, 48, 62)), (0.58, (60, 54, 62)), (1.0, (14, 26, 38))]
DAY = [(0.0, (226, 222, 204)), (0.55, (206, 196, 168)), (0.72, (178, 186, 168)), (1.0, (150, 158, 140))]
DUSK = [(0.0, (30, 28, 52)), (0.5, (72, 58, 66)), (0.62, (120, 84, 72)), (1.0, (28, 34, 44))]

BOOK = "润泽说 道可道之蒙求"

# ---------- 器物 helper ----------

def figure(d, x, y, robe=(38, 46, 62), h=230, skin=(196, 164, 128), hair=(30, 26, 24)):
    """背影人物：y 为脚落地线，不出正脸。"""
    hr = 26
    head_top = y - h
    d.ellipse([x - hr, head_top, x + hr, head_top + hr * 2], fill=skin + (255,))
    d.ellipse([x - hr, head_top - 6, x + hr, head_top + 20], fill=hair + (255,))
    d.ellipse([x - 10, head_top - 22, x + 10, head_top - 4], fill=hair + (255,))
    d.polygon([(x - 34, head_top + hr * 2 - 6), (x - 18, head_top + hr * 2),
               (x + 18, head_top + hr * 2), (x + 34, head_top + hr * 2 - 6),
               (x + 24, y), (x - 24, y)], fill=robe + (255,))


def table(d, x, y, w, col=(64, 46, 32)):
    """案几：y 为桌面线。"""
    d.rectangle([x - w // 2, y - 16, x + w // 2, y], fill=col + (255,))
    d.rectangle([x - w // 2 + 20, y, x - w // 2 + 50, y + 90], fill=(44, 32, 24, 255))
    d.rectangle([x + w // 2 - 50, y, x + w // 2 - 20, y + 90], fill=(44, 32, 24, 255))


def slips(d, x, y, w=120, h=70, n=5, col=(150, 120, 74)):
    """叠放的简册。"""
    for i in range(n):
        d.rectangle([x, y + i * 8, x + w, y + i * 8 + h - 14], fill=col + (235,))
    d.line([(x + 12, y), (x + 12, y + h + n * 8 - 14)], fill=(80, 58, 36, 255), width=3)
    d.line([(x + w - 12, y), (x + w - 12, y + h + n * 8 - 14)], fill=(80, 58, 36, 255), width=3)


def scrolls(d, x, y, n=3, col=(176, 158, 116)):
    """摊开/卷束的书卷。"""
    for i in range(n):
        d.rectangle([x, y - i * 16, x + 130, y - i * 16 + 26], fill=col + (235,))
        d.line([(x, y - i * 16 + 4), (x + 130, y - i * 16 + 4)], fill=(120, 96, 60, 220), width=2)


def brush(d, x, y, h=120, handle=(96, 66, 38), tip=(40, 36, 32)):
    """立笔：y 为笔杆下端。"""
    d.line([(x, y), (x, y - h)], fill=handle + (255,), width=10)
    d.polygon([(x - 12, y - h), (x + 12, y - h), (x + 6, y - h - 34), (x - 6, y - h - 34)], fill=tip + (255,))


def tube(d, x, y, h=130, col=(150, 122, 78)):
    """单支律管：y 为管底。"""
    d.rectangle([x, y - h, x + 13, y], fill=col + (255,))
    d.ellipse([x, y - h - 6, x + 13, y - h + 6], fill=(186, 156, 100, 255))


def rods(d, x, y, n=7):
    """算筹束。"""
    for i in range(n):
        d.line([(x + i * 6, y), (x + i * 6 + 40, y - 24)], fill=(120, 84, 50, 255), width=4)


def ding(d, cx, cy, s=1.0, body=(120, 72, 40), leg=(96, 56, 32)):
    """三足两耳鼎：cy 为鼎腹顶线。"""
    bw, bh = 150 * s, 88 * s
    d.ellipse([cx - bw / 2, cy, cx + bw / 2, cy + bh], fill=body + (255,))
    d.ellipse([cx - bw / 2 - 14 * s, cy - 26 * s, cx - bw / 2 + 8 * s, cy + 8 * s], fill=leg + (255,))
    d.ellipse([cx + bw / 2 - 8 * s, cy - 26 * s, cx + bw / 2 + 14 * s, cy + 8 * s], fill=leg + (255,))
    for lx in (-40, 0, 40):
        d.line([(cx + lx * s, cy + bh - 10 * s), (cx + lx * s - 8 * s, cy + bh + 44 * s)],
               fill=leg + (255,), width=int(10 * s))


def axe(d, x, y_top, y_bot, col=(70, 60, 52)):
    """长柄斧。"""
    d.line([(x, y_top), (x + 18, y_bot)], fill=col + (255,), width=10)
    d.polygon([(x - 34, y_top + 10), (x + 36, y_top + 18), (x + 28, y_top + 54), (x - 24, y_top + 46)],
              fill=(150, 148, 142, 255))


def basket(d, cx, cy, w=170, h=110):
    """竹籝（箱笼）：cy 为口沿。"""
    d.rectangle([cx - w / 2, cy, cx + w / 2, cy + h], fill=(120, 88, 52, 255))
    for i in range(1, 6):
        d.line([(cx - w / 2, cy + h * i / 6), (cx + w / 2, cy + h * i / 6)], fill=(90, 64, 36, 255), width=2)
    d.rectangle([cx - w / 2, cy, cx + w / 2, cy + 14], fill=(140, 104, 60, 255))


def ingot(d, x, y, s=1.0):
    """金锭。"""
    d.polygon([(x - 26 * s, y), (x + 26 * s, y), (x + 18 * s, y + 16 * s), (x - 18 * s, y + 16 * s)],
              fill=(226, 180, 70, 255))


def window(d, x, y, w=170, h=230, frame=(70, 58, 44)):
    """木格小窗。"""
    d.rectangle([x, y, x + w, y + h], fill=(10, 16, 28, 255))
    d.rectangle([x, y, x + w, y + h], outline=frame + (255,), width=8)
    d.line([(x + w / 2, y), (x + w / 2, y + h)], fill=frame + (255,), width=6)
    d.line([(x, y + h / 2), (x + w, y + h / 2)], fill=frame + (255,), width=6)


def caption_panel(d, x1=60, y1=104, x2=580, y2=300):
    """日景亮底上的题款淡暗底。"""
    d.rounded_rectangle([x1, y1, x2, y2], radius=18, fill=(18, 22, 32, 150))


def caption(d, title):
    sp.caption(d, title, BOOK, [])


# ---------- 各课构图 ----------

def lesson_031():
    """巫马戴星：夜未明，人在野径，星出星入。"""
    random.seed(31)
    img, d = sp.canvas()
    sp.vgrad(img, d, NIGHT)
    sp.stars(d, ymax=640, n=110, seed=31)
    horizon = 1010
    sp.ridges(d, horizon, [(880, (22, 30, 40), 46), (950, (16, 22, 31), 22)])
    # 远坡与近野
    d.polygon([(0, 1010), (300, 1080), (620, 1130), (900, 1070), (1328, 1020), (1328, sp.H), (0, sp.H)],
              fill=(30, 30, 34, 255))
    d.polygon([(0, 1180), (260, 1260), (520, 1340), (780, 1280), (1328, 1200), (1328, sp.H), (0, sp.H)],
              fill=(24, 24, 28, 255))
    # 野径（由近向远收窄）
    d.polygon([(560, sp.H), (700, sp.H), (700, 1460), (660, 1300), (620, 1180), (590, 1300), (580, 1460)],
              fill=(44, 40, 36, 255))
    sp.grass(d, 30, 420, 1260, col=(84, 72, 46, 200))
    sp.grass(d, 900, 1300, 1240, col=(80, 68, 44, 200))
    # 独行背影，星下赶路
    figure(d, 630, 1430, robe=(40, 44, 58), h=220)
    # 远岸一株孤树
    sp.tree(d, 150, 1180, widths=(18,),
            boughs=[(158, 1000, 230, 940, 10), (150, 1080, 86, 1020, 9)],
            leaf_cols=[(70, 66, 50, 220)], seed=31, per_node=10, spread=40)
    caption(d, "巫马戴星")
    return img


def lesson_032():
    """程邈隶书：狱中灯下作书，简册、刀笔。"""
    random.seed(32)
    img, d = sp.canvas()
    sp.vgrad(img, d, NIGHT)
    # 小窗与星
    window(d, 1000, 150)
    sp.stars(d, ymax=360, n=26, seed=32, avoid=(1085, 265, 120))
    # 暗壁
    d.rectangle([0, 380, sp.W, sp.H], fill=(26, 24, 28, 255))
    d.rectangle([0, 380, sp.W, 410], fill=(34, 30, 32, 255))
    # 案几
    table(d, 600, 1180, 560)
    slips(d, 380, 1080)
    scrolls(d, 700, 1160, n=3)
    brush(d, 880, 1170, h=90)
    # 伏案背影
    figure(d, 600, 1180, robe=(36, 40, 52), h=190)
    # 案头灯
    sp.lantern(d, 980, 1120)
    sp.light_path(d, 980, 1180, color=(246, 192, 96), n=40, width0=12, grow=1.0, alpha0=50, step=7)
    caption(d, "程邈隶书")
    return img


def lesson_033():
    """王充阅市：日景，书市摊案，低头阅书。"""
    random.seed(33)
    img, d = sp.canvas()
    sp.vgrad(img, d, DAY)
    sp.clouds(d, 420, [(300, 300), (380, 220), (470, 360)])
    # 远街屋舍
    d.rectangle([120, 900, 420, 1060], fill=(148, 132, 104, 255))
    d.rectangle([880, 920, 1200, 1060], fill=(140, 126, 100, 255))
    d.polygon([(90, 900), (270, 830), (450, 900)], fill=(110, 92, 66, 255))
    d.polygon([(850, 920), (1040, 850), (1230, 920)], fill=(106, 90, 64, 255))
    # 地面
    d.rectangle([0, 1060, sp.W, sp.H], fill=(158, 142, 110, 255))
    # 书摊案
    table(d, 620, 1260, 620)
    slips(d, 380, 1150)
    scrolls(d, 700, 1240, n=4)
    brush(d, 900, 1250, h=80)
    # 阅书背影
    figure(d, 600, 1260, robe=(58, 64, 78), h=200)
    caption_panel(d)
    caption(d, "王充阅市")
    return img


def lesson_034():
    """韦贤满籝：案上竹籝黄金与经卷对置，不言黄金，不如一经。"""
    random.seed(34)
    img, d = sp.canvas()
    sp.vgrad(img, d, DAY)
    # 暖壁
    d.rectangle([0, 360, sp.W, sp.H], fill=(58, 48, 40, 255))
    d.rectangle([0, 360, sp.W, 392], fill=(70, 58, 48, 255))
    # 案几
    table(d, 600, 1230, 700)
    # 籝与金锭
    basket(d, 420, 1130, w=190, h=110)
    ingot(d, 380, 1116, s=1.0)
    ingot(d, 430, 1110, s=1.1)
    ingot(d, 470, 1118, s=0.9)
    ingot(d, 420, 1096, s=0.9)
    # 经卷简册在右
    slips(d, 720, 1130)
    scrolls(d, 760, 1210, n=4)
    caption_panel(d)
    caption(d, "韦贤满籝")
    return img


def lesson_035():
    """仲连蹈海：暮色海边崖上，一人背影临海水。"""
    random.seed(35)
    img, d = sp.canvas()
    sp.vgrad(img, d, DUSK)
    sp.stars(d, ymax=520, n=40, seed=35)
    sp.ridges(d, 1000, [(890, (40, 40, 52), 40), (960, (30, 32, 42), 20)])
    sp.water(d, 1000, deep=(22, 30, 40), seed=35)
    sp.light_path(d, 260, 1000, color=(226, 170, 120), n=110, width0=16, grow=1.3, alpha0=60, step=6)
    # 崖岸（右前）
    d.polygon([(760, sp.H), (1328, sp.H), (1328, 1180), (1120, 1240), (940, 1360), (820, 1480)],
              fill=(30, 28, 30, 255))
    d.polygon([(900, sp.H), (1328, sp.H), (1328, 1300), (1080, 1380), (960, 1500)],
              fill=(24, 22, 24, 255))
    # 临崖背影，衣袂迎风
    figure(d, 1000, 1360, robe=(44, 40, 48), h=226)
    d.polygon([(1024, 1200), (1080, 1240), (1024, 1280)], fill=(44, 40, 48, 255))
    caption(d, "仲连蹈海")
    return img


def lesson_036():
    """伊尹负鼎：灶前一人负鼎而立，鼎与灶火。"""
    random.seed(36)
    img, d = sp.canvas()
    sp.vgrad(img, d, DAY)
    sp.clouds(d, 600, [(320, 260), (430, 340)])
    # 灶屋后壁
    d.rectangle([0, 400, sp.W, sp.H], fill=(74, 60, 48, 255))
    # 灶体
    d.rectangle([180, 1180, 520, 1420], fill=(88, 66, 50, 255))
    d.rectangle([240, 1260, 460, 1420], fill=(30, 24, 22, 255))
    sp.glow(d, 350, 1330, 60, layers=6, color=(236, 130, 56), a0=8, a_step=2, grow=18)
    # 负鼎背影：鼎在背上，三足落于上背
    figure(d, 760, 1420, robe=(58, 54, 46), h=230)
    ding(d, 760, 1180, s=1.05)
    # 负鼎系带
    d.line([(706, 1230), (700, 1330)], fill=(84, 60, 38, 255), width=6)
    d.line([(814, 1230), (820, 1330)], fill=(84, 60, 38, 255), width=6)
    # 案边简俎
    slips(d, 960, 1260)
    caption_panel(d)
    caption(d, "伊尹负鼎")
    return img


def lesson_037():
    """萧朱结绶：道上两人并立，绶带相联。"""
    random.seed(37)
    img, d = sp.canvas()
    sp.vgrad(img, d, DAY)
    sp.clouds(d, 500, [(280, 280), (400, 360), (520, 240)])
    sp.ridges(d, 1000, [(880, (150, 146, 128), 40), (950, (132, 128, 112), 20)])
    d.rectangle([0, 1000, sp.W, sp.H], fill=(160, 146, 116, 255))
    # 官道
    d.polygon([(520, sp.H), (820, sp.H), (760, 1300), (660, 1160), (600, 1300)],
              fill=(176, 160, 126, 255))
    # 两人背影并立
    figure(d, 560, 1390, robe=(46, 56, 74), h=218)
    figure(d, 720, 1390, robe=(70, 58, 44), h=218)
    # 相联绶带（金线弧）
    d.line([(586, 1290), (700, 1270)], fill=(206, 170, 96, 255), width=8)
    d.ellipse([576, 1278, 596, 1298], fill=(206, 170, 96, 255))
    d.ellipse([690, 1258, 710, 1278], fill=(206, 170, 96, 255))
    sp.grass(d, 60, 400, 1280, col=(104, 92, 56, 200))
    caption_panel(d)
    caption(d, "萧朱结绶")
    return img


def lesson_038():
    """蒙恬制笔：灯下案头笔束与简，伏案损益笔制。"""
    random.seed(38)
    img, d = sp.canvas()
    sp.vgrad(img, d, NIGHT)
    window(d, 1020, 150)
    sp.stars(d, ymax=360, n=24, seed=38, avoid=(1105, 265, 120))
    d.rectangle([0, 380, sp.W, sp.H], fill=(26, 24, 28, 255))
    d.rectangle([0, 380, sp.W, 410], fill=(34, 30, 32, 255))
    # 案几
    table(d, 600, 1180, 600)
    # 笔架与立笔
    d.rectangle([360, 1080, 560, 1100], fill=(72, 52, 34, 255))
    for i, bx in enumerate((392, 440, 488, 536)):
        brush(d, bx, 1080, h=110 - i * 8)
    slips(d, 640, 1080)
    scrolls(d, 760, 1160, n=3)
    # 伏案背影
    figure(d, 600, 1180, robe=(38, 42, 56), h=190)
    sp.lantern(d, 960, 1120)
    sp.light_path(d, 960, 1180, color=(246, 192, 96), n=40, width0=12, grow=1.0, alpha0=50, step=7)
    caption(d, "蒙恬制笔")
    return img


def lesson_039():
    """暴胜持斧：绣衣使臣持斧行于道上。"""
    random.seed(39)
    img, d = sp.canvas()
    sp.vgrad(img, d, DAY)
    sp.clouds(d, 600, [(300, 260), (420, 340), (540, 220)])
    sp.ridges(d, 1000, [(880, (148, 144, 126), 40), (950, (130, 126, 110), 20)])
    d.rectangle([0, 1000, sp.W, sp.H], fill=(156, 142, 112, 255))
    d.polygon([(540, sp.H), (800, sp.H), (740, 1300), (660, 1160), (600, 1300)],
              fill=(172, 156, 122, 255))
    # 绣衣使臣背影，持长斧
    figure(d, 640, 1390, robe=(52, 46, 58), h=224)
    axe(d, 700, 1120, 1420)
    # 绣衣缘饰
    d.polygon([(616, 1210), (664, 1210), (670, 1390), (610, 1390)], fill=(70, 50, 66, 255))
    sp.grass(d, 80, 420, 1280, col=(100, 88, 54, 200))
    caption_panel(d)
    caption(d, "暴胜持斧")
    return img


def lesson_040():
    """京房推律：夜案头律管、算筹，窗上星候。"""
    random.seed(40)
    img, d = sp.canvas()
    sp.vgrad(img, d, NIGHT)
    window(d, 1020, 140)
    sp.stars(d, ymax=350, n=30, seed=40, avoid=(1105, 255, 120))
    sp.ridges(d, 980, [(880, (22, 30, 40), 40), (950, (16, 22, 31), 20)])
    d.rectangle([0, 980, sp.W, sp.H], fill=(26, 24, 28, 255))
    table(d, 600, 1180, 620)
    # 律管排立
    for i, tx in enumerate((360, 396, 432, 468, 504, 540, 576, 612)):
        tube(d, tx, 1170, h=120 + (i % 3) * 18)
    rods(d, 700, 1160)
    slips(d, 820, 1090)
    # 伏案背影
    figure(d, 600, 1180, robe=(36, 40, 54), h=190)
    sp.lantern(d, 980, 1110)
    sp.light_path(d, 980, 1180, color=(246, 192, 96), n=40, width0=12, grow=1.0, alpha0=50, step=7)
    caption(d, "京房推律")
    return img


BUILDERS = {
    31: lesson_031, 32: lesson_032, 33: lesson_033, 34: lesson_034, 35: lesson_035,
    36: lesson_036, 37: lesson_037, 38: lesson_038, 39: lesson_039, 40: lesson_040,
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for no, fn in BUILDERS.items():
        img = fn()
        out = os.path.join(OUT_DIR, f"lesson{no:03d}.png")
        sp.save(img, out)
        print(f"ok lesson{no:03d}.png {img.size} {img.mode}")


if __name__ == "__main__":
    main()
