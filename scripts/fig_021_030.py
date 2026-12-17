# -*- coding: utf-8 -*-
"""蒙求 021–030 配图批产脚本（分层 Pillow 代码作画）。

跑法：
    python3 fig_021_030.py
输出：
    ../配图/lesson021.png … lesson030.png（1328×1776 RGB PNG）

分层顺序（守技能第三条）：天色 → 天象 → 远山 → 水 → 岸物 → 舟人 → 灯火 → 题款。
每课场景固定 random.seed，重跑同图。引擎通用件取自 scenepaint；
本批特殊器物（雾市棚、井、车辖、堂阶、灯案、雪、杖头钱、林下席、
山营、石椁、铜炉）由本文件 helper 自绘，形立地面、色不出 palette。
"""
import sys, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SP_DIR = "/home/user/.doubao/agent_mode/workspace/.user_skills/runze-scene-paint/scripts"
sys.path.insert(0, SP_DIR)
import scenepaint as sp  # noqa: E402

# 引擎字体候选补 wqy-zenhei 与 Noto Serif CJK（microhei 本机缺失）
sp.FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
    "/usr/share/fonts/truetype/arphic/uming.ttc",
    "/usr/share/fonts/truetype/arphic/ukai.ttc",
]

W, H = sp.W, sp.H
OUT_DIR = os.path.normpath(os.path.join(HERE, "..", "配图"))

BOOK = "润泽说 道可道之蒙求"

# ---------- 调色板 ----------
DAY_SKY = [(0.0, (224, 220, 204)), (0.5, (204, 200, 178)),
           (0.62, (176, 184, 166)), (1.0, (148, 156, 138))]
DAY_RIDGES = [(860, (150, 158, 140), 40), (940, (108, 118, 102), 20)]
NIGHT_SKY = [(0.0, (12, 24, 46)), (0.52, (44, 48, 62)),
             (0.58, (60, 54, 62)), (1.0, (14, 26, 38))]
COLD_SKY = [(0.0, (34, 50, 70)), (0.5, (66, 84, 102)),
            (0.68, (138, 156, 172)), (1.0, (176, 190, 200))]


# ---------- 通用 helper ----------
def caption_panel(d, alpha=132):
    """题款淡底：压在左上角暗处/亮处均可读。"""
    d.rounded_rectangle([40, 96, 492, 322], radius=18,
                        fill=(16, 22, 30, alpha))


def caption(d, title):
    caption_panel(d)
    sp.caption(d, title, BOOK, [])


def robed(d, x, y, h=190, robe=(52, 58, 72), head=(206, 172, 132),
          facing="back", arm=None):
    """立姿长袍人。facing: back / side；不画面部。arm: None / "point" / "bow"。"""
    head_r = h * 0.11
    head_y = y - h + head_r
    bw = h * 0.30
    # 长袍（梯形，落地）
    d.polygon([(x - bw, y), (x - bw * 0.72, y - h * 0.46),
               (x + bw * 0.72, y - h * 0.46), (x + bw, y)],
              fill=robe + (255,))
    # 腰带
    d.line([(x - bw * 0.7, y - h * 0.42), (x + bw * 0.7, y - h * 0.42)],
          fill=(30, 34, 44, 255), width=5)
    # 头（背/侧，无五官）
    hx = x + (head_r * 0.5 if facing == "side" else 0)
    d.ellipse([hx - head_r, head_y - head_r, hx + head_r, head_y + head_r],
              fill=head + (255,))
    # 发髻
    d.ellipse([hx - head_r * 0.55, head_y - head_r * 1.25,
               hx + head_r * 0.55, head_y - head_r * 0.35],
              fill=(32, 26, 24, 255))
    w = int(h * 0.07)
    if arm == "point":
        d.line([(x + bw * 0.6, y - h * 0.5), (x + bw * 1.7, y - h * 0.62)],
               fill=robe + (255,), width=w)
    elif arm == "bow":  # 双手据地（强项：身不俯）
        d.line([(x - bw * 0.6, y - h * 0.3), (x - bw * 1.1, y)],
               fill=robe + (255,), width=w)
        d.line([(x + bw * 0.6, y - h * 0.3), (x + bw * 1.1, y)],
               fill=robe + (255,), width=w)


def seated(d, x, y, h=130, robe=(56, 62, 74), head=(206, 172, 132),
           facing="back", gesture=False):
    """坐姿长袍人（席地），y 为坐席基线。"""
    head_r = h * 0.13
    head_y = y - h + head_r
    bw = h * 0.34
    d.polygon([(x - bw, y), (x - bw * 0.85, y - h * 0.55),
               (x + bw * 0.85, y - h * 0.55), (x + bw, y)],
              fill=robe + (255,))
    hx = x + (head_r * 0.5 if facing == "side" else 0)
    d.ellipse([hx - head_r, head_y - head_r, hx + head_r, head_y + head_r],
              fill=head + (255,))
    d.ellipse([hx - head_r * 0.55, head_y - head_r * 1.25,
               hx + head_r * 0.55, head_y - head_r * 0.35],
              fill=(32, 26, 24, 255))
    if gesture:
        d.line([(x + bw * 0.6, y - h * 0.5), (x + bw * 1.5, y - h * 0.75)],
               fill=robe + (255,), width=int(h * 0.08))


def mats(d, items, col=(120, 100, 70)):
    """席地坐垫：items=[(x,y), ...]。"""
    for x, y in items:
        d.ellipse([x - 70, y - 14, x + 70, y + 14], fill=col + (235,))


# =====================================================================
# 021 公超雾市 —— 张楷隐于农山，学者随之成市，五里雾中（日景雾市）
# =====================================================================
def scene_021():
    random.seed(21)
    img, d = sp.canvas(bg=(180, 182, 178))
    sp.vgrad(img, d, DAY_SKY)
    # 远山没入雾
    sp.ridges(d, 960, DAY_RIDGES)
    # 坡岸
    d.polygon([(0, 1080), (320, 1010), (760, 1060), (1328, 1000),
               (1328, H), (0, H)], fill=(116, 122, 108, 255))
    d.polygon([(0, 1240), (420, 1160), (900, 1220), (1328, 1170),
               (1328, H), (0, H)], fill=(92, 98, 86, 255))

    def stall(x, y, awning=(150, 110, 62)):
        d.line([(x - 64, y), (x - 64, y - 70)], fill=(72, 58, 40, 255), width=6)
        d.line([(x + 64, y), (x + 64, y - 70)], fill=(72, 58, 40, 255), width=6)
        d.polygon([(x - 84, y - 70), (x, y - 116), (x + 84, y - 70)],
                  fill=awning + (255,))
        d.rectangle([x - 56, y - 34, x + 56, y], fill=(86, 70, 50, 255))

    # 雾中三棚、数人（背/侧），远近错落
    stall(300, 1180, awning=(140, 104, 60))
    stall(720, 1120, awning=(120, 116, 92))
    stall(1050, 1200, awning=(150, 110, 62))
    robed(d, 220, 1230, h=120, robe=(70, 76, 82), facing="side")
    robed(d, 380, 1210, h=110, robe=(86, 78, 66), facing="back")
    robed(d, 660, 1170, h=104, robe=(64, 72, 80), facing="side")
    robed(d, 820, 1190, h=116, robe=(78, 72, 64), facing="back")
    robed(d, 1000, 1250, h=108, robe=(66, 74, 78), facing="side")
    robed(d, 1140, 1230, h=112, robe=(84, 76, 62), facing="back")

    # 疏树（雾中半隐）
    sp.tree(d, 120, 1180, widths=(20,),
            boughs=[(132, 980, 220, 930, 12), (120, 1050, 60, 1000, 10)],
            leaf_cols=[(140, 146, 120, 200), (120, 128, 104, 190)],
            seed=21, per_node=10, spread=46, size=(8, 14))
    sp.tree(d, 1220, 1160, widths=(18,),
            boughs=[(1208, 980, 1130, 940, 10)],
            leaf_cols=[(140, 146, 120, 200)],
            seed=22, per_node=8, spread=40, size=(8, 13))

    # 五里雾：数层半透明横雾带，压在人与棚之间与之上
    for i, (yy, span, al) in enumerate([(1000, 560, 60), (1120, 620, 74),
                                         (1260, 600, 66), (1380, 520, 56)]):
        cx = 660 + (i % 2) * 120
        d.ellipse([cx - span, yy - 44, cx + span, yy + 44],
                  fill=(228, 228, 224, al))

    caption(d, "公超雾市")
    return img


# =====================================================================
# 022 陈遵投辖 —— 闭门大饮，客车辖投井中（夜宴留客）
# =====================================================================
def scene_022():
    random.seed(22)
    img, d = sp.canvas(bg=(14, 20, 30))
    sp.vgrad(img, d, NIGHT_SKY)
    sp.stars(d, ymax=560, n=40, seed=22, avoid=(1020, 260, 130))
    sp.moon(d, 1020, 260, 72)

    # 院落地坪
    d.polygon([(0, 1000), (1328, 960), (1328, H), (0, H)],
              fill=(34, 32, 30, 255))
    # 右后方堂屋（亮窗）
    sp.hut(d, 1030, 930, lamp=True)
    d.rectangle([880, 800, 1180, 930], fill=(40, 34, 30, 255))
    d.polygon([(860, 800), (1030, 730), (1200, 800)], fill=(58, 44, 32, 255))

    # 酒案（中左）：案面 + 两只杯 + 宾主背影
    tx, ty = 430, 1250
    d.rectangle([tx - 150, ty - 26, tx + 150, ty], fill=(70, 52, 34, 255))
    d.rectangle([tx - 120, ty, tx - 104, ty + 40], fill=(54, 40, 28, 255))
    d.rectangle([tx + 104, ty, tx + 120, ty + 40], fill=(54, 40, 28, 255))
    for cx in (tx - 50, tx + 40):
        d.ellipse([cx - 12, ty - 44, cx + 12, ty - 18], fill=(236, 214, 170, 255))
    robed(d, 350, 1250, h=160, robe=(62, 52, 66), facing="back")
    robed(d, 520, 1250, h=160, robe=(48, 58, 72), facing="back")

    # 井（中院偏左）：石栏 + 辘轳
    wx, wy = 760, 1330
    d.ellipse([wx - 78, wy - 26, wx + 78, wy + 26], fill=(104, 100, 92, 255))
    d.ellipse([wx - 60, wy - 18, wx + 60, wy + 18], fill=(18, 22, 26, 255))
    d.line([(wx - 60, wy - 26), (wx - 60, wy - 84)], fill=(72, 56, 36, 255), width=7)
    d.line([(wx + 60, wy - 26), (wx + 60, wy - 84)], fill=(72, 56, 36, 255), width=7)
    d.line([(wx - 60, wy - 84), (wx + 60, wy - 84)], fill=(72, 56, 36, 255), width=7)
    # 投辖之人（井边侧身，手向井）
    robed(d, 660, wy - 10, h=150, robe=(70, 60, 50), facing="side")
    # 车辖（小销子）在空中落向井口
    d.line([(700, wy - 60), (736, wy - 30)], fill=(190, 176, 140, 255), width=6)

    # 左门侧车（一轮，辖已拔去）
    cx, cy = 150, 1360
    d.ellipse([cx - 66, cy - 66, cx + 66, cy + 66], outline=(96, 74, 46, 255), width=10)
    for a in range(0, 360, 45):
        import math
        d.line([(cx, cy), (cx + 62 * math.cos(a), cy + 62 * math.sin(a))],
               fill=(96, 74, 46, 255), width=4)
    d.rectangle([cx - 30, cy - 110, cx + 150, cy - 50], fill=(58, 44, 32, 255))

    # 灯火：堂屋灯 + 院角灯，光晕压七层以内
    sp.lantern(d, 1080, 858)
    sp.lantern(d, 250, 1080)
    sp.glow(d, 1030, 900, 40, layers=6, a0=9, a_step=2, grow=18)

    caption(d, "陈遵投辖")
    return img


# =====================================================================
# 023 董宣强项 —— 堂阶前挺颈不俯，执法架势（背影/侧身）
# =====================================================================
def scene_023():
    random.seed(23)
    img, d = sp.canvas(bg=(120, 118, 112))
    sp.vgrad(img, d, [(0.0, (168, 164, 154)), (0.55, (138, 136, 128)),
                      (0.7, (110, 108, 102)), (1.0, (84, 82, 78))])

    # 殿身：大柱 + 檐 + 阶
    d.rectangle([0, 700, W, 1080], fill=(96, 86, 72, 255))
    d.polygon([(0, 700), (664, 600), (W, 700)], fill=(72, 56, 40, 255))
    d.polygon([(0, 700), (664, 636), (W, 700)], fill=(56, 44, 34, 255))
    # 柱子
    for px in (180, 500, 828, 1148):
        d.rectangle([px - 34, 700, px + 34, 1060], fill=(78, 66, 54, 255))
        d.rectangle([px - 34, 700, px + 34, 716], fill=(60, 50, 42, 255))
    # 殿门暗部
    d.rectangle([600, 760, 728, 1060], fill=(34, 30, 28, 255))
    # 台阶（三层）
    for i, (yy, hh) in enumerate([(1060, 30), (1100, 30), (1140, 30)]):
        d.rectangle([200 - i * 40, yy, W - 200 + i * 40, yy + hh],
                    fill=(110, 104, 96, 255))
    # 地坪
    d.polygon([(0, 1170), (1328, 1170), (1328, H), (0, H)],
              fill=(92, 88, 82, 255))

    # 强项令：阶前一人，背影，昂首不俯，双手据地
    robed(d, 664, 1240, h=210, robe=(46, 54, 66), facing="back", arm="bow")
    # 两侧卫士（远处背影，不压主位）
    robed(d, 300, 1170, h=150, robe=(62, 58, 52), facing="back")
    robed(d, 1028, 1170, h=150, robe=(62, 58, 52), facing="back")

    caption(d, "董宣强项")
    return img


# =====================================================================
# 024 震畏四知 —— 夜中独坐空堂，一盏灯（杨震却金，四围无人）
# =====================================================================
def scene_024():
    random.seed(24)
    img, d = sp.canvas(bg=(14, 18, 28))
    sp.vgrad(img, d, NIGHT_SKY)

    # 空堂四壁
    d.rectangle([0, 0, W, H], fill=(28, 26, 28, 255))
    d.rectangle([0, 0, W, 120], fill=(22, 20, 22, 255))
    # 后墙板线
    for xx in range(120, W, 180):
        d.line([(xx, 120), (xx, 1200)], fill=(38, 34, 36, 255), width=3)
    # 右侧门洞：门外夜色、星月
    d.rectangle([980, 300, 1220, 1200], fill=(14, 24, 42, 255))
    sp.stars(d, ymax=560, n=24, seed=24, avoid=(1100, 380, 90))
    sp.moon(d, 1100, 380, 56)
    d.rectangle([960, 280, 1240, 300], fill=(46, 38, 32, 255))
    d.rectangle([960, 1180, 1240, 1200], fill=(46, 38, 32, 255))

    # 地坪
    d.polygon([(0, 1200), (1328, 1200), (1328, H), (0, H)],
              fill=(36, 32, 30, 255))

    # 书案（中左）：案面、卷册、灯
    dx, dy = 520, 1180
    d.rectangle([dx - 190, dy - 30, dx + 190, dy], fill=(64, 48, 34, 255))
    d.rectangle([dx - 160, dy, dx - 142, dy + 54], fill=(48, 36, 26, 255))
    d.rectangle([dx + 142, dy, dx + 160, dy + 54], fill=(48, 36, 26, 255))
    # 案上卷册
    d.rectangle([dx - 120, dy - 52, dx - 30, dy - 30], fill=(206, 196, 168, 235))
    d.rectangle([dx + 20, dy - 48, dx + 110, dy - 30], fill=(190, 180, 154, 235))
    # 独坐之人（背影）
    robed(d, dx, dy - 6, h=176, robe=(44, 52, 64), facing="back")
    # 一盏灯（案上）
    lx, ly = dx + 150, dy - 70
    d.rectangle([lx - 10, ly - 16, lx + 10, ly + 10], fill=(60, 44, 28, 255))
    d.ellipse([lx - 8, ly - 12, lx + 8, ly + 4], fill=(255, 214, 120, 255))
    sp.glow(d, lx, ly - 4, 34, layers=7, color=(255, 198, 100),
            a0=9, a_step=2, grow=18)
    # 灯光在案面与墙的一小片暖晕
    d.ellipse([dx - 160, dy - 60, dx + 220, dy + 10], fill=(236, 178, 84, 26))

    caption(d, "震畏四知")
    return img


# =====================================================================
# 025 孙康映雪 —— 雪夜借雪光读书（寒夜雪光，不设灯）
# =====================================================================
def scene_025():
    random.seed(25)
    img, d = sp.canvas(bg=(60, 76, 92))
    sp.vgrad(img, d, COLD_SKY)
    sp.stars(d, ymax=520, n=26, seed=25)

    # 远岸覆雪
    sp.ridges(d, 920, [(860, (120, 138, 152), 36), (940, (96, 114, 128), 18)])
    # 雪地
    d.polygon([(0, 1000), (1328, 960), (1328, H), (0, H)], fill=(214, 222, 228, 255))
    d.polygon([(0, 1240), (420, 1180), (900, 1230), (1328, 1190),
               (1328, H), (0, H)], fill=(196, 206, 214, 255))

    # 左后方茅屋（雪顶，窗内微白）
    sp.hut(d, 250, 940, lamp=None)
    d.rectangle([180, 860, 320, 940], fill=(200, 208, 214, 220))
    # 雪压屋顶
    d.polygon([(140, 920), (250, 866), (360, 920)], fill=(226, 232, 236, 255))

    # 檐下读书之人（背影，持书）
    robed(d, 430, 1180, h=168, robe=(56, 66, 82), facing="back")
    # 手中书卷
    d.rectangle([408, 1090, 462, 1128], fill=(226, 220, 198, 255))

    # 右旁秃树（枝上积雪）
    sp.tree(d, 1080, 1180, widths=(20,),
            boughs=[(1090, 980, 1180, 920, 12), (1080, 1040, 1000, 990, 10),
                    (1090, 1010, 1150, 1000, 9)],
            leaf_cols=[(226, 232, 236, 230)],
            seed=25, per_node=8, spread=30, size=(7, 12))

    # 雪片
    for _ in range(120):
        sx, sy = random.randint(0, W), random.randint(200, 1500)
        s = random.choice([2, 2, 3])
        d.ellipse([sx, sy, sx + s, sy + s], fill=(240, 244, 248, 190))

    caption(d, "孙康映雪")
    return img


# =====================================================================
# 026 阮宣杖头 —— 林阜间步行，杖头挂百钱，独赴酒店（日景）
# =====================================================================
def scene_026():
    random.seed(26)
    img, d = sp.canvas(bg=(180, 186, 168))
    sp.vgrad(img, d, DAY_SKY)
    sp.ridges(d, 960, DAY_RIDGES)

    # 土路坡岸
    d.polygon([(0, 1040), (360, 1000), (760, 1050), (1328, 1000),
               (1328, H), (0, H)], fill=(140, 132, 104, 255))
    d.polygon([(420, 1040), (620, 1120), (700, H), (300, H)],
              fill=(158, 148, 116, 255))

    # 左右树
    sp.tree(d, 130, 1180, widths=(24,),
            boughs=[(148, 960, 260, 900, 14), (130, 1040, 60, 990, 12)],
            leaf_cols=[(150, 130, 62, 235), (128, 104, 48, 230),
                       (176, 138, 66, 220)],
            seed=26, per_node=16, spread=50, size=(9, 16))
    sp.tree(d, 1210, 1160, widths=(22,),
            boughs=[(1196, 960, 1100, 910, 12)],
            leaf_cols=[(150, 130, 62, 235), (128, 104, 48, 230)],
            seed=27, per_node=12, spread=44, size=(9, 15))
    sp.grass(d, 20, 300, 1200)
    sp.grass(d, 1020, 1300, 1180)

    # 行人（背影，持杖，杖头挂钱串）
    px, py = 600, 1280
    robed(d, px, py, h=176, robe=(64, 60, 52), facing="back")
    # 手杖
    d.line([(px + 70, py - 20), (px + 96, py - 190)], fill=(96, 72, 44, 255), width=7)
    # 杖头百钱：三串圆钱垂挂
    for i, qx in enumerate((px + 88, px + 98, px + 108)):
        d.line([(qx, py - 180), (qx, py - 150)], fill=(150, 120, 60, 255), width=3)
        for k in range(3):
            cy = py - 146 + k * 12
            d.ellipse([qx - 8, cy - 8, qx + 8, cy + 8], fill=(196, 164, 92, 255))
            d.ellipse([qx - 3, cy - 3, qx + 3, cy + 3], fill=(120, 96, 52, 255))

    # 右远处酒旗
    bx, by = 1080, 1060
    d.line([(bx, by - 150), (bx, by + 60)], fill=(72, 56, 36, 255), width=7)
    d.polygon([(bx, by - 150), (bx + 120, by - 132), (bx, by - 104)],
              fill=(140, 62, 52, 255))
    d.rectangle([bx - 10, by + 60, bx + 10, by + 90], fill=(72, 56, 36, 255))

    caption(d, "阮宣杖头")
    return img


# =====================================================================
# 027 阮放八隽 —— 林下八伯清谈（日景，席地围坐）
# =====================================================================
def scene_027():
    random.seed(27)
    img, d = sp.canvas(bg=(180, 188, 170))
    sp.vgrad(img, d, DAY_SKY)
    sp.ridges(d, 960, DAY_RIDGES)

    # 林下地
    d.polygon([(0, 1060), (1328, 1020), (1328, H), (0, H)], fill=(126, 132, 110, 255))
    d.polygon([(0, 1280), (400, 1200), (900, 1260), (1328, 1220),
               (1328, H), (0, H)], fill=(104, 110, 92, 255))

    # 大树遮荫
    sp.tree(d, 664, 1080, widths=(30,),
            boughs=[(680, 880, 420, 780, 16), (660, 860, 900, 780, 16),
                    (664, 840, 664, 720, 14)],
            leaf_cols=[(128, 140, 104, 235), (108, 122, 88, 230),
                       (148, 156, 116, 220)],
            seed=27, per_node=22, spread=80, size=(10, 18))

    # 八席半围
    seats = [(300, 1230), (450, 1290), (620, 1320), (790, 1320),
             (960, 1290), (1110, 1230), (380, 1150), (940, 1150)]
    mats(d, seats)
    robes = [(58, 66, 78), (72, 62, 56), (52, 60, 70), (78, 70, 58),
             (60, 70, 62), (70, 60, 68), (56, 62, 76), (66, 66, 58)]
    for i, ((x, y), robe) in enumerate(zip(seats, robes)):
        seated(d, x, y, h=128, robe=robe,
               facing="side" if i % 2 else "back",
               gesture=(i == 2))

    caption(d, "阮放八隽")
    return img


# =====================================================================
# 028 邓艾大志 —— 高山大泽间，规度指画军营（日景登高）
# =====================================================================
def scene_028():
    random.seed(28)
    img, d = sp.canvas(bg=(186, 190, 176))
    sp.vgrad(img, d, DAY_SKY)
    sp.stars(d, ymax=300, n=10, seed=28)

    # 层叠远山 + 大泽
    sp.ridges(d, 900, [(760, (158, 164, 150), 50), (850, (124, 132, 118), 28),
                       (930, (96, 106, 94), 16)])
    sp.water(d, 1000, deep=(132, 146, 146), seed=28)
    sp.light_path(d, 664, 1000, color=(226, 224, 204), n=60, alpha0=40)

    # 前景山脊（立足处）
    d.polygon([(0, 1180), (360, 1100), (760, 1160), (1328, 1080),
               (1328, H), (0, H)], fill=(110, 104, 86, 255))
    d.polygon([(0, 1360), (420, 1280), (900, 1340), (1328, 1290),
               (1328, H), (0, H)], fill=(88, 82, 68, 255))

    # 远原上军营小帐（规度处所）
    for tx, ty in [(880, 1080), (980, 1110), (1080, 1070), (1180, 1100)]:
        d.polygon([(tx - 26, ty), (tx, ty - 34), (tx + 26, ty)],
                  fill=(96, 86, 70, 255))

    # 登高指画之人（侧身，手臂前指）
    robed(d, 380, 1260, h=188, robe=(54, 60, 72), facing="side", arm="point")

    # 坡草
    sp.grass(d, 40, 320, 1300)
    sp.grass(d, 980, 1280, 1280)

    caption(d, "桓温奇骨")
    return img


# =====================================================================
# 029 滕公佳城 —— 马跑地掘得石椁（阴天郊野）
# =====================================================================
def scene_029():
    random.seed(29)
    img, d = sp.canvas(bg=(120, 122, 118))
    sp.vgrad(img, d, [(0.0, (176, 176, 170)), (0.55, (148, 150, 144)),
                      (0.7, (116, 118, 112)), (1.0, (86, 88, 84))])
    sp.ridges(d, 980, [(900, (128, 130, 124), 36), (960, (100, 102, 96), 18)])

    # 野地
    d.polygon([(0, 1060), (1328, 1020), (1328, H), (0, H)], fill=(104, 102, 90, 255))
    d.polygon([(0, 1300), (400, 1230), (900, 1290), (1328, 1250),
               (1328, H), (0, H)], fill=(84, 82, 72, 255))

    # 掘坑（中）
    px, py = 664, 1250
    d.polygon([(px - 230, py - 20), (px + 230, py - 20),
               (px + 190, py + 120), (px - 190, py + 120)],
              fill=(56, 52, 46, 255))
    # 石椁（坑内，落地贴坑底）
    cx, cy = px, py + 40
    d.rounded_rectangle([cx - 170, cy - 46, cx + 170, cy + 56], radius=18,
                        fill=(86, 90, 94, 255))
    d.rectangle([cx - 170, cy - 46, cx + 170, cy - 26], fill=(98, 102, 106, 255))
    # 椁身古铭（竖线，蝌蚪文意象）
    for i in range(7):
        ix = cx - 130 + i * 42
        d.line([(ix, cy - 14), (ix, cy + 34)], fill=(150, 152, 150, 200), width=3)

    # 左马：驻足跑地（侧影，前蹄刨地）
    hx, hy = 240, 1230
    d.ellipse([hx - 90, hy - 70, hx + 70, hy - 10], fill=(74, 60, 50, 255))
    d.polygon([(hx + 50, hy - 60), (hx + 92, hy - 122), (hx + 112, hy - 110),
               (hx + 82, hy - 28)], fill=(74, 60, 50, 255))
    d.ellipse([hx + 96, hy - 132, hx + 132, hy - 100], fill=(74, 60, 50, 255))
    for lx in (-60, -30, 30, 55):
        d.line([(hx + lx, hy - 20), (hx + lx - 6, hy + 34)],
               fill=(64, 52, 44, 255), width=10)
    d.line([(hx - 90, hy - 50), (hx - 124, hy + 12)], fill=(60, 48, 40, 255), width=8)
    # 刨起的土点
    for _ in range(18):
        ex = hx - 30 + random.randint(-40, 40)
        ey = hy + 20 + random.randint(-8, 14)
        d.ellipse([ex, ey, ex + 8, ey + 6], fill=(96, 88, 74, 255))

    # 掘土士卒（背影，坑两侧）
    robed(d, 400, 1210, h=140, robe=(58, 62, 66), facing="side")
    robed(d, 930, 1210, h=140, robe=(58, 62, 66), facing="side")
    robed(d, 1080, 1260, h=132, robe=(66, 60, 54), facing="back")

    caption(d, "滕公佳城")
    return img


# =====================================================================
# 030 邓通铜山 —— 赐铜山铸钱（薄暮炉火，铜山在前）
# =====================================================================
def scene_030():
    random.seed(30)
    img, d = sp.canvas(bg=(26, 28, 34))
    sp.vgrad(img, d, [(0.0, (30, 34, 50)), (0.5, (58, 52, 56)),
                      (0.62, (86, 66, 54)), (1.0, (34, 30, 28))])
    sp.stars(d, ymax=420, n=22, seed=30)

    # 铜山（远，赭铜色层叠）
    sp.ridges(d, 960, [(820, (110, 86, 66), 44), (920, (84, 66, 52), 22)])

    # 坡地
    d.polygon([(0, 1040), (1328, 1000), (1328, H), (0, H)], fill=(58, 48, 40, 255))
    d.polygon([(0, 1280), (400, 1210), (900, 1270), (1328, 1230),
               (1328, H), (0, H)], fill=(44, 38, 32, 255))

    # 左：铜矿石堆
    for ox, oy, r in [(200, 1280, 70), (300, 1300, 56), (130, 1320, 46)]:
        d.ellipse([ox - r, oy - r * 0.6, ox + r, oy + r * 0.6],
                  fill=(122, 88, 56, 255))
        d.ellipse([ox - r * 0.5, oy - r * 0.4, ox + r * 0.3, oy],
                  fill=(148, 108, 66, 255))

    # 中：熔炉（炉身 + 火口 + 暖晕）
    fx, fy = 700, 1230
    d.polygon([(fx - 110, fy + 90), (fx - 80, fy - 60),
               (fx + 80, fy - 60), (fx + 110, fy + 90)], fill=(64, 52, 44, 255))
    d.rectangle([fx - 80, fy - 60, fx + 80, fy - 34], fill=(50, 40, 34, 255))
    # 火口
    d.ellipse([fx - 60, fy - 10, fx + 60, fy + 44], fill=(236, 110, 44, 255))
    d.ellipse([fx - 38, fy, fx + 38, fy + 34], fill=(255, 196, 92, 255))
    sp.glow(d, fx, fy + 16, 60, layers=7, color=(255, 150, 70),
            a0=10, a_step=2, grow=20)

    # 右：铜锭 / 钱范
    for ix, iy in [(1000, 1300), (1080, 1320), (1160, 1300)]:
        d.polygon([(ix - 34, iy), (ix - 22, iy - 26), (ix + 22, iy - 26),
                   (ix + 34, iy)], fill=(150, 108, 62, 255))
    # 铸钱工人（背影）
    robed(d, 520, 1240, h=150, robe=(58, 52, 46), facing="side")
    robed(d, 880, 1240, h=150, robe=(62, 56, 50), facing="side")

    caption(d, "邓通铜山")
    return img


SCENES = {
    21: scene_021, 22: scene_022, 23: scene_023, 24: scene_024,
    25: scene_025, 26: scene_026, 27: scene_027, 28: scene_028,
    29: scene_029, 30: scene_030,
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for no, fn in SCENES.items():
        img = fn()
        out = os.path.join(OUT_DIR, f"lesson{no:03d}.png")
        sp.save(img, out)
        print(f"ok {out} {img.size} {img.mode}")


if __name__ == "__main__":
    main()
