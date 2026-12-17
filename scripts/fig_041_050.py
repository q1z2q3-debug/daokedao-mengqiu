# -*- coding: utf-8 -*-
"""《润泽说 道可道之蒙求》第 041–050 课配图批产脚本。

分层 Pillow 代码作画，一次复跑出十张 1328×1776 RGB PNG。
跑法：python3 fig_041_050.py
输出：../配图/lesson041.png … lesson050.png
每课只画首对里最能入画的一典；人物一律侧脸/背影，不画正脸。
"""
import sys, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = "/home/user/.doubao/agent_mode/workspace/.user_skills/runze-scene-paint/scripts"
sys.path.insert(0, SKILL)
import scenepaint as sp  # noqa: E402

# 本机中文字体优先序（wqy-zenhei 在位，退 arphic uming）
sp.FONT_CANDIDATES.insert(0, "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc")

OUT_DIR = os.path.normpath(os.path.join(HERE, "..", "配图"))
BOOK = "润泽说 道可道之蒙求"

W, H = sp.W, sp.H


# ---------------------------------------------------------------- 通用器物 helper
def person_back(d, x, y, s=1.0, robe=(38, 46, 62), head=(198, 164, 128),
                width=None):
    """背影人物：头椭圆＋长袍三角；不出正脸。y 为脚底。"""
    w = int(70 * s) if width is None else width
    d.ellipse([x - int(16 * s), y - int(96 * s), x + int(16 * s), y - int(60 * s)],
              fill=head + (255,))
    # 后发盖顶：只露后颈，不成正脸
    d.ellipse([x - int(17 * s), y - int(98 * s), x + int(17 * s), y - int(72 * s)],
              fill=(50, 40, 36, 255))
    d.polygon([(x - w // 2, y), (x - int(20 * s), y - int(64 * s)),
               (x + int(20 * s), y - int(64 * s)), (x + w // 2, y)],
              fill=robe + (255,))
    d.polygon([(x - w // 2, y), (x - w // 2 + 6, y + int(12 * s)),
               (x + w // 2 - 6, y + int(12 * s)), (x + w // 2, y)],
              fill=tuple(max(0, c - 12) for c in robe) + (255,))


def person_bow(d, x, y, s=1.0, robe=(52, 48, 58)):
    """揖礼背影：上身前倾，拱手于前（不出脸）。y 为脚底。"""
    d.ellipse([x - int(15 * s), y - int(86 * s), x + int(15 * s), y - int(54 * s)],
              fill=(198, 164, 128) + (255,))
    d.ellipse([x - int(16 * s), y - int(88 * s), x + int(16 * s), y - int(64 * s)],
              fill=(50, 40, 36, 255))
    d.polygon([(x - int(34 * s), y), (x - int(26 * s), y - int(58 * s)),
               (x + int(22 * s), y - int(70 * s)), (x + int(38 * s), y - int(38 * s)),
               (x + int(30 * s), y)], fill=robe + (255,))
    # 拱手
    d.ellipse([x + int(18 * s), y - int(64 * s), x + int(36 * s), y - int(48 * s)],
              fill=(180, 150, 116) + (255,))


def horse(d, x, y, s=1.0, col=(96, 72, 54), mane=(52, 40, 34)):
    """马：身椭圆＋颈＋首＋四腿＋尾。y 为蹄线。"""
    d.ellipse([x - int(70 * s), y - int(70 * s), x + int(70 * s), y - int(22 * s)],
              fill=col + (255,))
    d.polygon([(x + int(30 * s), y - int(64 * s)), (x + int(58 * s), y - int(116 * s)),
               (x + int(80 * s), y - int(108 * s)), (x + int(58 * s), y - int(50 * s))],
              fill=col + (255,))
    d.ellipse([x + int(66 * s), y - int(122 * s), x + int(96 * s), y - int(96 * s)],
              fill=col + (255,))
    d.line([(x + int(56 * s), y - int(114 * s)), (x + int(44 * s), y - int(78 * s))],
           fill=mane + (255,), width=int(6 * s))
    for lx in (-48, -18, 22, 48):
        d.line([(x + int(lx * s), y - int(24 * s)), (x + int(lx * s), y)],
               fill=mane + (255,), width=int(7 * s))
    d.line([(x - int(66 * s), y - int(50 * s)), (x - int(86 * s), y - int(12 * s))],
           fill=mane + (255,), width=int(6 * s))


def carriage(d, x, y, s=1.0, body=(72, 54, 40), canopy=(46, 42, 40)):
    """古代马车：车舆＋篷＋双轮。y 为轮底线。"""
    d.polygon([(x - int(120 * s), y - int(70 * s)), (x + int(120 * s), y - int(70 * s)),
               (x + int(104 * s), y - int(20 * s)), (x - int(104 * s), y - int(20 * s))],
              fill=body + (255,))
    d.polygon([(x - int(92 * s), y - int(70 * s)), (x - int(50 * s), y - int(128 * s)),
               (x + int(70 * s), y - int(128 * s)), (x + int(108 * s), y - int(70 * s))],
              fill=canopy + (255,))
    for wx in (-66, 66):
        d.ellipse([x + int(wx * s) - int(30 * s), y - int(30 * s),
                   x + int(wx * s) + int(30 * s), y + int(30 * s)],
                  fill=(36, 30, 28) + (255,))
        d.ellipse([x + int(wx * s) - int(12 * s), y - int(12 * s),
                   x + int(wx * s) + int(12 * s), y + int(12 * s)],
                  fill=(86, 66, 44) + (255,))
    d.line([(x - int(120 * s), y - int(40 * s)), (x - int(180 * s), y - int(58 * s))],
           fill=(60, 46, 34) + (255,), width=int(8 * s))


def brazier(d, x, y, s=1.0):
    """炭炉：炉身＋炭火点＋暖晕。"""
    sp.glow(d, x, y - int(20 * s), int(46 * s), layers=7, color=(255, 150, 70),
            a0=10, a_step=3, grow=18)
    d.polygon([(x - int(52 * s), y), (x - int(38 * s), y - int(44 * s)),
               (x + int(38 * s), y - int(44 * s)), (x + int(52 * s), y)],
              fill=(40, 34, 32) + (255,))
    for _ in range(10):
        cx = x + random.randint(-28, 28)
        cy = y - random.randint(28, 40)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5],
                  fill=random.choice([(232, 110, 50, 235), (255, 178, 80, 220),
                                      (150, 60, 40, 220)]))


def jade_bi(d, x, y, r=70, col=(196, 222, 210)):
    """玉璧：圆环＋柔光。"""
    sp.glow(d, x, y, r + 18, layers=7, color=(190, 230, 214), a0=8, a_step=2, grow=16)
    d.ellipse([x - r, y - r, x + r, y + r], fill=col + (255,))
    d.ellipse([x - r // 3, y - r // 3, x + r // 3, y + r // 3],
              fill=(226, 236, 228, 255))
    d.ellipse([x - r + 14, y - r + 10, x + r - 26, y + r - 30],
              fill=(220, 240, 230, 120))


def heavy_block(d, x, y, s=1.0, col=(88, 80, 74)):
    """重物（石鼎/巨岩）：方身＋三足。"""
    d.polygon([(x - int(70 * s), y - int(90 * s)), (x + int(70 * s), y - int(90 * s)),
               (x + int(58 * s), y - int(16 * s)), (x - int(58 * s), y - int(16 * s))],
              fill=col + (255,))
    for lx in (-42, 0, 42):
        d.line([(x + int(lx * s), y - int(16 * s)), (x + int(lx * s), y)],
               fill=tuple(max(0, c - 18) for c in col) + (255,), width=int(10 * s))
    d.ellipse([x - int(20 * s), y - int(104 * s), x + int(20 * s), y - int(84 * s)],
              fill=tuple(max(0, c - 10) for c in col) + (255,))


def bamboo_slips(d, x, y, s=1.0):
    """案上简牍：一束竖简＋横编绳。"""
    for i in range(7):
        sx = x + i * int(12 * s)
        d.line([(sx, y), (sx, y - int(120 * s))], fill=(178, 146, 92) + (255,),
               width=int(8 * s))
    for ry in (y - int(30 * s), y - int(80 * s)):
        d.line([(x - 4, ry), (x + int(80 * s), ry)], fill=(110, 84, 50) + (255,),
               width=int(5 * s))


def rain(d, x1, x2, y1, y2, n=120, seed=1):
    random.seed(seed)
    for _ in range(n):
        rx = random.randint(x1, x2)
        ry = random.randint(y1, y2)
        d.line([(rx, ry), (rx - 8, ry + 34)], fill=(178, 196, 210, 90), width=2)


def caption(d, title, dark=False):
    """dark=True 用于日景/浅底：题款改墨色，避免浅字压浅底。"""
    if dark:
        sp.caption(d, title, BOOK, [], note=None,
                   ink=(56, 46, 38), sub=(96, 84, 66), rule=(150, 118, 60))
    else:
        sp.caption(d, title, BOOK, [], note=None)


# ---------------------------------------------------------------- 各课构图
def l041():
    """041 冯异大树：诸将并坐论功，异常独屏树下。（第一对·冯异大树）"""
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (46, 52, 74)), (0.45, (118, 96, 82)),
                      (0.62, (86, 70, 58)), (1.0, (40, 34, 30))])
    sp.ridges(d, 1000, [(900, (58, 56, 58), 40), (960, (40, 38, 40), 18)])
    d.polygon([(0, 1120), (360, 1180), (760, 1160), (W, 1210), (W, H), (0, H)],
              fill=(38, 34, 32, 255))
    d.polygon([(0, 1230), (420, 1290), (W, 1260), (W, H), (0, H)],
              fill=(28, 26, 26, 255))
    # 道旁古树
    sp.tree(d, 300, 1360, trunk=(56, 42, 34), widths=(30,),
            boughs=[(312, 1080, 470, 980, 16), (300, 1140, 170, 1040, 14),
                    (318, 1000, 360, 880, 12)],
            leaf_cols=[(176, 118, 46, 235), (150, 96, 38, 235), (120, 74, 32, 230),
                       (196, 140, 54, 220)],
            seed=41, per_node=20, spread=64, fallen=24, fallen_box=(120, 420, 900, 1400))
    # 独屏树下（背影独坐）
    person_back(d, 300, 1340, s=0.9, robe=(62, 52, 48))
    d.polygon([(258, 1340), (342, 1340), (320, 1372), (280, 1372)],
              fill=(46, 38, 34, 255))
    # 远处诸将并坐（一组小背影，不入正脸）
    for i, gx in enumerate((930, 1030, 1130)):
        person_back(d, gx, 1240, s=0.62, robe=(44, 48, 58))
        d.polygon([(gx - 26, 1240), (gx + 26, 1240), (gx + 16, 1262), (gx - 16, 1262)],
                  fill=(34, 32, 30, 255))
    caption(d, "冯异大树")
    return img


def l042():
    """042 伊籍一拜：堂下阶前，一揖而辞捷。（第一对·伊籍一拜）"""
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (226, 220, 200)), (0.55, (206, 196, 168)),
                      (1.0, (170, 162, 138))])
    # 殿堂背景
    d.polygon([(120, 760), (220, 620), (1108, 620), (1208, 760)], fill=(96, 78, 56, 255))
    d.rectangle([180, 760, 1148, 1080], fill=(64, 54, 46, 255))
    for px in (260, 560, 860):
        d.rectangle([px, 760, px + 44, 1080], fill=(48, 40, 34, 255))
    # 台阶
    d.polygon([(120, 1080), (1208, 1080), (1280, 1200), (60, 1200)],
              fill=(150, 140, 118, 255))
    d.polygon([(60, 1200), (1280, 1200), (W, H), (0, H)], fill=(128, 118, 98, 255))
    # 阶前揖礼者（背影）
    person_bow(d, 660, 1300, s=1.5, robe=(52, 56, 70))
    caption(d, "伊籍一拜", dark=True)
    return img


def l043():
    """043 豫让吞炭：暗室炭火光，一人背影变形。（第一对·豫让吞炭）"""
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (10, 12, 18)), (0.6, (18, 16, 20)), (1.0, (12, 10, 12))])
    # 四壁暗块
    d.rectangle([0, 900, W, H], fill=(16, 13, 15, 255))
    brazier(d, 420, 1330, s=1.3)
    # 变形背影：佝偻、宽袍
    person_back(d, 760, 1330, s=1.2, robe=(56, 48, 54), head=(150, 120, 96))
    d.polygon([(700, 1330), (720, 1230), (800, 1220), (830, 1330)],
              fill=(46, 40, 46, 255))
    # 木墙残柱
    d.line([(1080, 900), (1080, 1330)], fill=(34, 28, 26, 255), width=18)
    sp.lantern(d, 1160, 1000)
    caption(d, "豫让吞炭")
    return img


def l044():
    """044 王俭坠车：雨后泥路，车倾人坠。（第一对·王俭坠车）"""
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (150, 156, 158)), (0.5, (128, 128, 122)),
                      (1.0, (96, 92, 84))])
    sp.ridges(d, 980, [(880, (86, 88, 86), 36), (950, (66, 66, 64), 16)])
    # 泥路
    d.polygon([(0, 1120), (W, 1080), (W, H), (0, H)], fill=(74, 66, 56, 255))
    d.polygon([(0, 1240), (W, 1180), (W, H), (0, H)], fill=(58, 50, 44, 255))
    random.seed(44)
    for _ in range(26):
        mx, my = random.randint(60, W - 60), random.randint(1200, H - 60)
        d.ellipse([mx, my, mx + 26, my + 10], fill=(92, 80, 66, 200))
    carriage(d, 700, 1240, s=1.15)
    # 坠车者（倒在车旁背影，不出脸）
    d.polygon([(300, 1330), (380, 1280), (440, 1310), (400, 1360), (320, 1360)],
              fill=(46, 50, 62, 255))
    d.ellipse([296, 1284, 326, 1314], fill=(198, 164, 128, 255))
    caption(d, "王俭坠车", dark=True)
    return img


def l045():
    """045 石庆数马：马厩之中，执策数马。（第一对·石庆数马）"""
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (214, 208, 186)), (0.55, (192, 182, 156)),
                      (1.0, (150, 138, 112))])
    # 厩栏
    d.rectangle([0, 900, W, 1160], fill=(120, 100, 74, 255))
    for px in range(80, W, 150):
        d.line([(px, 900), (px, 1160)], fill=(84, 64, 44, 255), width=12)
    d.line([(0, 1020), (W, 1020)], fill=(90, 70, 46, 255), width=10)
    d.polygon([(0, 1160), (W, 1160), (W, H), (0, H)], fill=(96, 80, 60, 255))
    horse(d, 420, 1240, s=1.1, col=(104, 78, 56))
    horse(d, 880, 1250, s=1.0, col=(80, 64, 52))
    # 执策者（背影）
    person_back(d, 660, 1260, s=1.05, robe=(52, 56, 66))
    d.line([(700, 1180), (760, 1260)], fill=(120, 88, 50, 255), width=7)
    caption(d, "石庆数马", dark=True)
    return img


def l046():
    """046 师旷清耳：听者侧身举手于耳，旁悬钟。（第一对·师旷清耳）"""
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (14, 20, 34)), (0.55, (26, 28, 38)), (1.0, (16, 16, 20))])
    d.rectangle([0, 1000, W, H], fill=(18, 16, 18, 255))
    # 悬钟
    d.line([(1000, 760), (1000, 900)], fill=(70, 58, 40, 255), width=10)
    d.polygon([(920, 900), (1080, 900), (1060, 1060), (940, 1060)],
              fill=(110, 96, 66, 255))
    d.line([(920, 960), (1080, 960)], fill=(86, 74, 50, 255), width=6)
    # 听者（背影，手抬于耳侧）
    person_back(d, 480, 1280, s=1.2, robe=(40, 44, 58))
    d.ellipse([510, 1160, 544, 1196], fill=(198, 164, 128, 255))
    d.line([(500, 1200), (528, 1172)], fill=(198, 164, 128, 255), width=10)
    sp.lantern(d, 180, 1000)
    caption(d, "师旷清耳")
    return img


def l047():
    """047 叔宝玉润：案上玉璧，柔光朗照。（第一对·叔宝玉润）"""
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (230, 232, 226)), (0.55, (206, 216, 210)),
                      (1.0, (168, 186, 178))])
    sp.ridges(d, 1000, [(900, (150, 166, 158), 34), (960, (120, 138, 132), 16)])
    # 案几
    d.polygon([(300, 1240), (1028, 1240), (1060, 1320), (268, 1320)],
              fill=(96, 76, 54, 255))
    d.line([(360, 1320), (360, 1420)], fill=(72, 56, 40, 255), width=16)
    d.line([(968, 1320), (968, 1420)], fill=(72, 56, 40, 255), width=16)
    jade_bi(d, 664, 1150, r=84)
    caption(d, "叔宝玉润", dark=True)
    return img


def l048():
    """048 恶来多力：力士背影，举重物过顶。（第一对·恶来多力）"""
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (196, 190, 172)), (0.55, (168, 158, 138)),
                      (1.0, (120, 108, 92))])
    sp.ridges(d, 960, [(880, (120, 112, 100), 38), (950, (92, 86, 76), 18)])
    d.polygon([(0, 1140), (W, 1120), (W, H), (0, H)], fill=(96, 84, 70, 255))
    # 力士（背影，双臂上举）
    person_back(d, 620, 1360, s=1.3, robe=(56, 50, 46), head=(190, 154, 120))
    d.polygon([(560, 1360), (574, 1180), (666, 1180), (680, 1360)],
              fill=(50, 44, 40, 255))
    d.line([(580, 1200), (540, 1060)], fill=(176, 138, 104, 255), width=16)
    d.line([(660, 1200), (700, 1060)], fill=(176, 138, 104, 255), width=16)
    heavy_block(d, 620, 1040, s=1.1)
    caption(d, "恶来多力", dark=True)
    return img


def l049():
    """049 广汉钩距：夜案灯影，简牍参伍。（第一对·广汉钩距）"""
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (12, 16, 26)), (0.55, (22, 22, 30)), (1.0, (14, 12, 14))])
    d.rectangle([0, 1020, W, H], fill=(18, 14, 14, 255))
    # 案
    d.polygon([(240, 1240), (1088, 1240), (1120, 1320), (208, 1320)],
              fill=(58, 44, 32, 255))
    bamboo_slips(d, 360, 1230, s=1.1)
    bamboo_slips(d, 760, 1230, s=0.9)
    sp.lantern(d, 1000, 1120)
    sp.light_path(d, 1000, 1240, color=(246, 192, 96), n=40, width0=10,
                  grow=1.0, alpha0=50, step=8)
    # 案后背影（执笔沉思）
    person_back(d, 620, 1230, s=1.0, robe=(36, 40, 52))
    caption(d, "广汉钩距")
    return img


def l050():
    """050 虞卿担簦：雨中路远，担簦负装背影。（第一对·虞卿担簦）"""
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (130, 142, 150)), (0.55, (104, 116, 122)),
                      (1.0, (72, 80, 84))])
    sp.ridges(d, 980, [(880, (78, 88, 92), 36), (950, (58, 66, 70), 16)])
    d.polygon([(0, 1140), (W, 1100), (W, H), (0, H)], fill=(64, 66, 62, 255))
    d.polygon([(0, 1280), (W, 1220), (W, H), (0, H)], fill=(48, 50, 48, 255))
    rain(d, 0, W, 300, H, n=130, seed=50)
    # 担簦者（背影）：肩扛簦柄，背负行囊
    person_back(d, 620, 1360, s=1.15, robe=(42, 48, 56))
    d.line([(540, 1180), (700, 1200)], fill=(96, 72, 44, 255), width=10)
    d.ellipse([500, 1120, 600, 1210], fill=(70, 58, 44, 255))
    # 簦（伞笠）侧影
    d.polygon([(660, 1120), (760, 1060), (860, 1120)], fill=(120, 104, 76, 255))
    caption(d, "虞卿担簦", dark=True)
    return img


LESSONS = [
    (41, "冯异大树", l041),
    (42, "伊籍一拜", l042),
    (43, "豫让吞炭", l043),
    (44, "王俭坠车", l044),
    (45, "石庆数马", l045),
    (46, "师旷清耳", l046),
    (47, "叔宝玉润", l047),
    (48, "恶来多力", l048),
    (49, "广汉钩距", l049),
    (50, "虞卿担簦", l050),
]


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    for no, title, fn in LESSONS:
        random.seed(100 + no)  # 每课固定种子，保证可复跑
        img = fn()
        path = os.path.join(OUT_DIR, f"lesson{no:03d}.png")
        sp.save(img, path)
        print("ok", path, img.size, img.mode)


if __name__ == "__main__":
    main()
