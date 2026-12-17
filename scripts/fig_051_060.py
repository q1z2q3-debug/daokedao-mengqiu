# -*- coding: utf-8 -*-
"""蒙求 051–060 配图批量脚本（分层 Pillow 代码作画，可复跑）。

跑法：
    python3 fig_051_060.py            # 全部十张，输出到 ../配图/
    python3 fig_051_060.py 51          # 只出 051

画幅 1328×1776 RGB；引擎见 runze-scene-paint/scripts/scenepaint.py。
每课只画最能入画的一对；人物只取背影/侧影，不画正脸。
"""
import sys, os, random, math

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/user/.doubao/agent_mode/workspace/.user_skills/runze-scene-paint/scripts")
import scenepaint as sp  # noqa: E402

# 本机中文字体为 wqy-zenhei（引擎候选表未列），前置补上，避免豆腐块
sp.FONT_CANDIDATES.insert(0, "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc")

OUT_DIR = os.path.normpath(os.path.join(HERE, "..", "配图"))
BOOK_TITLE = "润泽说 道可道之蒙求"

W, H = sp.W, sp.H


# ---------- 通用小器物 helper ----------

def person_back(d, cx, base, h, robe=(46, 50, 66), hair=(36, 28, 24),
                arm=None, head_r=26, robe_lobe=44):
    """背影人物：头为发髻，衣为梯形；arm=(x2,y2) 时画一臂上举。"""
    hy = base - h + 34
    d.ellipse([cx - head_r, hy - head_r, cx + head_r, hy + head_r], fill=hair + (255,))
    d.polygon([(cx - robe_lobe, base), (cx - 30, base - h + 56),
               (cx + 30, base - h + 56), (cx + robe_lobe, base)], fill=robe + (255,))
    if arm:
        d.line([(cx, base - h + 70), arm], fill=robe + (255,), width=14)
        d.ellipse([arm[0] - 9, arm[1] - 9, arm[0] + 9, arm[1] + 9],
                  fill=hair + (255,))


def figure_seat(d, cx, base, h, robe=(60, 52, 46), hair=(36, 28, 24)):
    """端坐背影（老亲/老者）。"""
    hy = base - h + 30
    d.ellipse([cx - 24, hy - 24, cx + 24, hy + 24], fill=hair + (255,))
    d.polygon([(cx - 52, base), (cx - 34, base - h + 48),
               (cx + 34, base - h + 48), (cx + 52, base)], fill=robe + (255,))


def caption_backing(d, light=False):
    """日景在题款后垫一层淡暗底，保证浅墨可读；夜景直接落墨。"""
    if light:
        d.rectangle([58, 108, 600, 330], fill=(18, 22, 30, 118))


def draw_caption(d, title):
    sp.caption(d, title, BOOK_TITLE, [])


def day_sky(img, d):
    sp.vgrad(img, d, [(0.0, (226, 222, 204)), (0.55, (200, 202, 186)),
                      (0.62, (178, 186, 168)), (1.0, (120, 132, 120))])


def dusk_sky(img, d):
    sp.vgrad(img, d, [(0.0, (58, 52, 74)), (0.45, (120, 84, 78)),
                      (0.6, (168, 116, 78)), (1.0, (60, 50, 52))])


def night_sky(img, d):
    sp.vgrad(img, d, [(0.0, (10, 18, 38)), (0.52, (30, 32, 52)),
                      (0.6, (44, 40, 52)), (1.0, (14, 22, 32))])


# ---------- 051 相如题柱（日景 · 昇仙桥） ----------

def fig_051():
    img, d = sp.canvas()
    day_sky(img, d)
    sp.clouds(d, 660, [(300, 280), (430, 210)])
    horizon = 1030
    sp.ridges(d, horizon, [(880, (96, 110, 96), 40), (950, (74, 88, 76), 20)])
    sp.water(d, horizon, deep=(58, 86, 84), seed=51)

    # 桥身（昇仙桥）
    d.polygon([(60, 1180), (1268, 1180), (1268, 1226), (60, 1226)],
              fill=(96, 72, 48, 255))
    d.polygon([(60, 1180), (1268, 1180), (1268, 1194), (60, 1194)],
              fill=(126, 96, 62, 255))
    # 桥柱（前景左，题字所在）
    d.rectangle([408, 700, 462, 1180], fill=(72, 52, 36, 255))
    d.rectangle([408, 700, 462, 730], fill=(92, 68, 44, 255))
    d.rectangle([408, 1150, 462, 1180], fill=(56, 40, 28, 255))
    # 柱上题字（竖排四笔，代「大丈夫」誓语；不写成可错认的正字）
    for i, yy in enumerate(range(780, 1000, 56)):
        d.line([(435, yy), (435, yy + 34)], fill=(30, 24, 20, 255), width=8)
        d.line([(422, yy + 16), (448, yy + 16)], fill=(30, 24, 20, 255), width=6)
    # 相如背影：仰首向柱，举笔
    person_back(d, 586, 1180, h=300, robe=(52, 58, 72),
                arm=(452, 800), head_r=28)
    # 对岸草树
    sp.tree(d, 1080, 1060, widths=(20,),
            boughs=[(1096, 900, 1180, 860, 10), (1090, 940, 1020, 900, 10)],
            leaf_cols=[(116, 140, 96, 235), (92, 120, 80, 230)],
            seed=51, per_node=12, spread=44)
    caption_backing(d, light=True)
    draw_caption(d, "相如题柱")
    return img


# ---------- 052 朱云折槛（殿内 · 暗调） ----------

def fig_052():
    img, d = sp.canvas()
    night_sky(img, d)
    # 殿墙与地面
    d.rectangle([0, 700, W, 1240], fill=(34, 30, 34, 255))
    d.rectangle([0, 1240, W, H], fill=(26, 22, 24, 255))
    # 殿柱
    for x in (180, 1140):
        d.rectangle([x - 30, 560, x + 30, 1240], fill=(46, 36, 34, 255))
    # 殿槛（栏杆）：两段，中段攀折断裂
    rail_y = 1010
    d.rectangle([120, rail_y - 14, 560, rail_y + 10], fill=(86, 62, 42, 255))
    d.rectangle([760, rail_y - 14, 1208, rail_y + 10], fill=(86, 62, 42, 255))
    # 断裂处：斜茬木茬
    d.polygon([(560, rail_y - 14), (612, rail_y - 30), (600, rail_y + 12),
               (560, rail_y + 10)], fill=(110, 80, 52, 255))
    d.polygon([(760, rail_y - 14), (706, rail_y - 28), (720, rail_y + 12),
               (760, rail_y + 10)], fill=(110, 80, 52, 255))
    for x in range(160, 560, 70):
        d.line([(x, rail_y + 10), (x, rail_y + 90)], fill=(70, 50, 34, 255), width=8)
    for x in range(790, 1200, 70):
        d.line([(x, rail_y + 10), (x, rail_y + 90)], fill=(70, 50, 34, 255), width=8)
    # 朱云背影：攀槛而上，一臂抓住断槛
    person_back(d, 640, 1240, h=320, robe=(58, 40, 44),
                arm=(612, rail_y - 10), head_r=28)
    # 殿上微光（高窗）
    d.rectangle([560, 600, 768, 700], fill=(70, 64, 66, 255))
    d.rectangle([580, 620, 748, 680], fill=(96, 86, 76, 120))
    draw_caption(d, "朱云折槛")
    return img


# ---------- 053 陈逵豪爽（暮 · 牛渚望山） ----------

def fig_053():
    img, d = sp.canvas()
    dusk_sky(img, d)
    sp.stars(d, ymax=420, n=26, seed=53)
    horizon = 1000
    sp.ridges(d, horizon, [(820, (72, 60, 70), 44), (900, (52, 44, 54), 24),
                           (960, (38, 32, 42), 14)])
    sp.water(d, horizon, deep=(40, 44, 56), seed=53)
    # 近处石台（右）
    d.polygon([(760, 1180), (1328, 1100), (1328, H), (700, H)],
              fill=(44, 40, 42, 255))
    # 陈逵背影坐于石上，如意拄颊，望左侧远山
    figure_seat(d, 1010, 1180, h=230, robe=(70, 62, 58))
    # 如意（细杖斜倚颊边）
    d.line([(1010, 1010), (1056, 940)], fill=(150, 116, 72, 255), width=10)
    d.ellipse([1046, 928, 1074, 952], fill=(150, 116, 72, 255))
    # 远处一叶小舟
    sp.boat(d, 360, 1120, person=(378, 1104), shadow=False)
    caption_backing(d, light=False)
    draw_caption(d, "陈逵豪爽")
    return img


# ---------- 054 句践投醪（暮江 · 醪入上流） ----------

def fig_054():
    img, d = sp.canvas()
    dusk_sky(img, d)
    horizon = 980
    sp.ridges(d, horizon, [(860, (60, 56, 64), 36), (940, (44, 40, 48), 18)])
    sp.water(d, horizon, deep=(30, 40, 54), seed=54)

    # 上游岸（左上）：酒醪罐
    d.polygon([(0, 900), (300, 860), (360, 980), (0, 1000)],
              fill=(40, 36, 34, 255))
    # 陶罐
    d.ellipse([120, 700, 260, 860], fill=(120, 84, 56, 255))
    d.rectangle([150, 660, 230, 710], fill=(96, 68, 44, 255))
    d.ellipse([150, 660, 230, 680], fill=(70, 48, 32, 255))
    # 醪流入江（酒色流注）
    for i in range(14):
        yy = 850 + i * 12
        xx = 190 + i * 18
        d.ellipse([xx - 10, yy - 8, xx + 10, yy + 8],
                  fill=(176, 128, 60, 150))
    # 下游饮者背影（右岸，三人俯身就水）
    for i, bx in enumerate((880, 1010, 1140)):
        person_back(d, bx, 1080, h=190, robe=(48, 52, 66), head_r=22)
        # 俯身手臂伸到水面
        d.line([(bx, 1000), (bx - 18, 1060)], fill=(48, 52, 66, 255), width=12)
    # 水面醪色微光
    sp.light_path(d, 300, horizon, color=(176, 128, 60), n=40, width0=14,
                  grow=1.0, alpha0=40, step=10)
    draw_caption(d, "句践投醪")
    return img


# ---------- 055 孟阳掷瓦（庭 · 小儿掷瓦） ----------

def fig_055():
    img, d = sp.canvas()
    day_sky(img, d)
    # 院墙
    d.rectangle([0, 760, W, 1180], fill=(150, 140, 120, 255))
    d.rectangle([0, 740, W, 780], fill=(110, 96, 80, 255))
    # 庭院地面
    d.rectangle([0, 1180, W, H], fill=(120, 108, 92, 255))
    # 庭树
    sp.tree(d, 220, 1180, widths=(22,),
            boughs=[(236, 960, 320, 900, 12), (228, 1000, 150, 940, 10)],
            leaf_cols=[(120, 146, 92, 235), (96, 124, 80, 230)],
            seed=55, per_node=14, spread=48)
    # 张载背影（中行，被掷者）
    person_back(d, 620, 1240, h=290, robe=(56, 52, 50), head_r=26)
    # 小儿背影/侧影（右侧二人，只后脑与衣）
    for bx in (1000, 1130):
        person_back(d, bx, 1240, h=150, robe=(86, 72, 58), head_r=18,
                    robe_lobe=28)
        d.line([(bx, 1160), (bx - 60, 1110)], fill=(86, 72, 58, 255), width=9)
    # 瓦石在空中
    random.seed(55)
    for _ in range(12):
        wx = random.randint(680, 1000)
        wy = random.randint(900, 1160)
        d.polygon([(wx, wy), (wx + 22, wy + 6), (wx + 14, wy + 22),
                   (wx - 10, wy + 16)], fill=(110, 104, 98, 255))
    caption_backing(d, light=True)
    draw_caption(d, "孟阳掷瓦")
    return img


# ---------- 056 老莱斑衣（堂前 · 彩衣戏亲） ----------

def fig_056():
    img, d = sp.canvas()
    day_sky(img, d)
    # 堂屋
    d.rectangle([0, 640, W, 1200], fill=(150, 124, 92, 255))
    d.rectangle([0, 600, W, 660], fill=(96, 72, 48, 255))
    # 门柱
    for x in (260, 1060):
        d.rectangle([x - 26, 660, x + 26, 1200], fill=(86, 62, 40, 255))
    # 地面
    d.rectangle([0, 1200, W, H], fill=(120, 100, 80, 255))
    # 老亲端坐（堂内侧影）
    figure_seat(d, 560, 1160, h=220, robe=(96, 84, 74))
    # 老莱斑衣背影（前，彩块拼衣）
    cx, base, h = 820, 1240, 250
    hy = base - h + 30
    d.ellipse([cx - 24, hy - 24, cx + 24, hy + 24], fill=(36, 28, 24, 255))
    # 衣身五色拼块
    robe_top = base - h + 52
    d.polygon([(cx - 46, base), (cx - 28, robe_top), (cx + 28, robe_top),
               (cx + 46, base)], fill=(176, 60, 56, 255))
    d.rectangle([cx - 30, robe_top + 20, cx - 6, base - 30], fill=(56, 96, 150, 230))
    d.rectangle([cx + 2, robe_top + 20, cx + 26, base - 30], fill=(216, 170, 60, 230))
    d.polygon([(cx - 46, base), (cx + 46, base), (cx + 30, base - 24),
               (cx - 30, base - 24)], fill=(70, 140, 90, 230))
    # 堂前灯
    sp.lantern(d, 330, 900)
    caption_backing(d, light=True)
    draw_caption(d, "老莱斑衣")
    return img


# ---------- 057 女娲补天（夜空裂隙 · 五色石） ----------

def _stone(d, cx, cy, rx, ry, col, seed=1, glow=True):
    """不规则石块：七边多边形，带内发光；不是正圆点。"""
    random.seed(seed)
    pts = []
    n = 7
    for k in range(n):
        a = -math.pi / 2 + k * 2 * math.pi / n
        rr = random.uniform(0.72, 1.12)
        pts.append((cx + rx * rr * math.cos(a), cy + ry * rr * math.sin(a)))
    if glow:
        sp.glow(d, cx, cy, max(rx, ry), layers=5, color=col, a0=7,
                a_step=2, grow=12)
    d.polygon(pts, fill=col + (238,))
    d.ellipse([cx - rx * 0.34, cy - ry * 0.3, cx + rx * 0.18, cy + ry * 0.22],
              fill=col + (110,))


def fig_057():
    img, d = sp.canvas()
    night_sky(img, d)
    sp.stars(d, ymax=700, n=90, seed=57)

    # 天裂：自左上斜贯右上的裂口，边缘暖色光渗
    crack = [(150, 150), (360, 220), (540, 176), (740, 250),
             (930, 206), (1160, 290)]
    # 外层暖光
    for i in range(len(crack) - 1):
        x1, y1 = crack[i]
        x2, y2 = crack[i + 1]
        d.line([(x1, y1), (x2, y2)], fill=(236, 196, 120, 46), width=34)
    for i in range(len(crack) - 1):
        x1, y1 = crack[i]
        x2, y2 = crack[i + 1]
        d.line([(x1, y1), (x2, y2)], fill=(246, 224, 168, 170), width=12)
    # 裂口暗芯
    for i in range(len(crack) - 1):
        x1, y1 = crack[i]
        x2, y2 = crack[i + 1]
        d.line([(x1, y1), (x2, y2)], fill=(20, 18, 26, 220), width=4)

    # 远山两层（压在天边，裂口不悬虚空）
    horizon = 1010
    sp.ridges(d, horizon, [(860, (46, 44, 58), 40), (940, (32, 30, 42), 20)])
    # 大地坡岸
    d.polygon([(0, 1160), (420, 1080), (900, 1120), (1328, 1060),
               (1328, H), (0, H)], fill=(34, 30, 34, 255))
    d.polygon([(0, 1320), (600, 1240), (1328, 1300), (1328, H), (0, H)],
              fill=(26, 23, 28, 255))
    # 岸侧小村舍、篱、草（尺度参照）
    sp.hut(d, 1120, 1080)
    sp.fence(d, 980, 1260, 1090, 1140, rails=(1104, 1122))
    sp.grass(d, 60, 300, 1240)
    sp.grass(d, 900, 1100, 1210)

    # 五色石：青赤黄白黑，散在裂口上下
    stone_specs = [
        (300, 420, 34, 28, (70, 150, 170)),    # 青
        (980, 400, 32, 26, (206, 72, 64)),     # 赤
        (820, 560, 30, 24, (216, 170, 60)),    # 黄
        (1120, 560, 28, 24, (232, 228, 216)),  # 白
        (220, 620, 28, 24, (52, 50, 58)),      # 黑
    ]
    for i, (sx, sy, rx, ry, col) in enumerate(stone_specs):
        _stone(d, sx, sy, rx, ry, col, seed=57 + i)

    # 女娲：侧背影立于坡上，双脚落地，双臂上托最大一块五色石
    bx, base, h = 620, 1330, 380
    hy = base - h + 36
    # 衣裾（上窄下宽，落于坡面）
    d.polygon([(bx - 62, base), (bx - 30, base - h + 60),
               (bx + 30, base - h + 60), (bx + 62, base)],
              fill=(72, 60, 88, 255))
    # 发髻（背影）
    d.ellipse([bx - 28, hy - 28, bx + 28, hy + 28], fill=(34, 26, 24, 255))
    d.ellipse([bx - 12, hy - 40, bx + 12, hy - 26], fill=(34, 26, 24, 255))
    # 双臂上举，托石（石在头顶上方，不遮头）
    stone_cx, stone_cy = bx, base - h - 16
    d.line([(bx - 24, base - h + 84), (stone_cx - 26, stone_cy + 18)],
           fill=(72, 60, 88, 255), width=16)
    d.line([(bx + 24, base - h + 84), (stone_cx + 26, stone_cy + 18)],
           fill=(72, 60, 88, 255), width=16)
    # 双足落坡
    d.polygon([(bx - 40, base), (bx - 14, base), (bx - 14, base + 14),
               (bx - 40, base + 14)], fill=(30, 24, 24, 255))
    d.polygon([(bx + 14, base), (bx + 40, base), (bx + 40, base + 14),
               (bx + 14, base + 14)], fill=(30, 24, 24, 255))
    # 最大一块五色石（被托向裂口，石面五色斑驳）
    _stone(d, stone_cx, stone_cy, 62, 46, (150, 96, 120), seed=570)
    d.polygon([(stone_cx - 40, stone_cy - 22), (stone_cx - 6, stone_cy - 30),
               (stone_cx + 4, stone_cy + 6)], fill=(70, 150, 170, 220))
    d.polygon([(stone_cx + 6, stone_cy - 28), (stone_cx + 40, stone_cy - 16),
               (stone_cx + 26, stone_cy + 22)], fill=(206, 72, 64, 220))
    d.polygon([(stone_cx - 30, stone_cy + 10), (stone_cx + 4, stone_cy + 4),
               (stone_cx - 4, stone_cy + 30)], fill=(216, 170, 60, 220))
    d.polygon([(stone_cx + 10, stone_cy + 12), (stone_cx + 36, stone_cy + 8),
               (stone_cx + 22, stone_cy + 30)], fill=(232, 228, 216, 210))

    draw_caption(d, "女娲补天")
    return img


# ---------- 058 常林带经（田垄 · 负耒带经） ----------

def fig_058():
    img, d = sp.canvas()
    day_sky(img, d)
    horizon = 980
    sp.ridges(d, horizon, [(880, (110, 122, 100), 36), (950, (86, 100, 84), 18)])
    # 田垄：横向犁沟
    for y in range(1020, H, 70):
        d.line([(0, y), (W, y - 24)], fill=(110, 92, 66, 255), width=6)
    # 田埂斜向
    for x in range(120, W, 260):
        d.line([(x, 1020), (x - 80, H)], fill=(96, 80, 56, 220), width=5)
    # 负耒者背影
    cx, base, h = 620, 1300, 300
    person_back(d, cx, base, h=h, robe=(64, 58, 50), head_r=26)
    # 耒（犁杖）扛肩
    d.line([(cx - 120, base - h + 90), (cx + 140, base - h + 60)],
          fill=(110, 82, 52, 255), width=12)
    d.line([(cx + 140, base - h + 60), (cx + 156, base - h + 110)],
          fill=(110, 82, 52, 255), width=10)
    # 经卷负于背（卷册）
    d.rectangle([cx - 44, base - h + 90, cx - 8, base - h + 150],
                fill=(216, 200, 160, 255))
    d.rectangle([cx - 44, base - h + 90, cx - 8, base - h + 104],
                fill=(150, 120, 76, 255))
    d.line([(cx - 36, base - h + 116), (cx - 16, base - h + 116)],
           fill=(90, 74, 52, 255), width=4)
    # 邻田一两株草
    sp.grass(d, 60, 300, 1180)
    sp.grass(d, 1000, 1280, 1180)
    caption_backing(d, light=True)
    draw_caption(d, "常林带经")
    return img


# ---------- 059 寇恂借一（城下 · 遮道借留） ----------

def fig_059():
    img, d = sp.canvas()
    dusk_sky(img, d)
    sp.stars(d, ymax=360, n=20, seed=59)
    # 城墙与雉堞
    wall_y = 900
    d.rectangle([0, wall_y, W, 1220], fill=(78, 70, 66, 255))
    for x in range(0, W, 90):
        d.rectangle([x, wall_y - 44, x + 56, wall_y], fill=(88, 78, 72, 255))
    d.rectangle([0, 1220, W, H], fill=(50, 44, 42, 255))
    # 城门
    d.rectangle([560, 1000, 768, 1220], fill=(36, 30, 28, 255))
    d.arc([560, 960, 768, 1100], 180, 360, fill=(36, 30, 28, 255), width=20)
    # 寇恂与使者剪影（城门外）
    person_back(d, 620, 1300, h=260, robe=(44, 40, 44), head_r=24)
    person_back(d, 760, 1300, h=240, robe=(56, 50, 52), head_r=22)
    # 遮道百姓：一排后脑剪影（极简，不画正脸）
    random.seed(59)
    for bx in range(180, 1080, 90):
        if abs(bx - 620) < 80 or abs(bx - 760) < 80:
            continue
        d.ellipse([bx - 16, 1260, bx + 16, 1292], fill=(40, 36, 36, 255))
        d.polygon([(bx - 22, 1300), (bx - 14, 1280), (bx + 14, 1280),
                   (bx + 22, 1300)], fill=(40, 36, 36, 255))
    draw_caption(d, "寇恂借一")
    return img


# ---------- 060 孟尝还珠（海 · 舟珠岸） ----------

def fig_060():
    img, d = sp.canvas()
    day_sky(img, d)
    horizon = 1000
    sp.ridges(d, horizon, [(880, (104, 122, 124), 30), (950, (82, 100, 104), 16)])
    sp.water(d, horizon, deep=(52, 96, 108), seed=60)
    # 岸（右）
    d.polygon([(1000, 1020), (1328, 980), (1328, H), (960, H)],
              fill=(96, 86, 64, 255))
    sp.tree(d, 1180, 1080, widths=(18,),
            boughs=[(1192, 940, 1260, 900, 10)],
            leaf_cols=[(108, 136, 92, 235), (88, 116, 78, 230)],
            seed=60, per_node=10, spread=40)
    # 舟与舟人背影
    sp.boat(d, 480, 1180, person=(500, 1162), pole=False)
    # 还珠：水面上浮起的珠，柔光
    pearl_cols = [(236, 232, 220), (220, 228, 236), (244, 236, 210)]
    pearls = [(380, 1300), (560, 1360), (680, 1280), (300, 1400)]
    for i, (px, py) in enumerate(pearls):
        sp.glow(d, px, py, 26, layers=5, color=(236, 232, 210), a0=8,
                a_step=2, grow=14)
        d.ellipse([px - 16, py - 16, px + 16, py + 16],
                  fill=pearl_cols[i % 3] + (240,))
        d.ellipse([px - 6, py - 8, px + 2, py - 2], fill=(255, 255, 255, 200))
    caption_backing(d, light=True)
    draw_caption(d, "孟尝还珠")
    return img


PAINT = {
    51: fig_051, 52: fig_052, 53: fig_053, 54: fig_054, 55: fig_055,
    56: fig_056, 57: fig_057, 58: fig_058, 59: fig_059, 60: fig_060,
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    only = None
    if len(sys.argv) > 1:
        only = int(sys.argv[1])
    for no, fn in PAINT.items():
        if only and no != only:
            continue
        random.seed(no)  # 固定全局随机，保证 ridges 等未自带 seed 的层可复现
        img = fn()
        path = os.path.join(OUT_DIR, f"lesson{no:03d}.png")
        sp.save(img, path)
        print(f"ok lesson{no:03d}.png {img.size} {img.mode}")


if __name__ == "__main__":
    main()
