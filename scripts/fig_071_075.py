# -*- coding: utf-8 -*-
"""蒙求 071–075 配图批量脚本（分层 Pillow 代码作画，可复跑）。

跑法：
    python3 fig_071_075.py            # 全部五张，输出到 ../配图/
    python3 fig_071_075.py 71         # 只出 071

画幅 1328×1776 RGB；引擎见 runze-scene-paint/scripts/scenepaint.py。
每课只画最能入画的一对；人物只取背影/侧影，不画正脸。
本批为收尾批：画面比前批更收束、更静，夜与暮为主，少器物、少人。
"""
import sys, os, random

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, "/home/user/.doubao/agent_mode/workspace/.user_skills/runze-scene-paint/scripts")
import scenepaint as sp  # noqa: E402

# 本机中文字体为 wqy-zenhei（引擎候选表未列），前置补上，避免豆腐块
sp.FONT_CANDIDATES.insert(0, "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc")

OUT_DIR = os.path.normpath(os.path.join(HERE, "..", "配图"))
BOOK_TITLE = "润泽说 道可道之蒙求"

W, H = sp.W, sp.H


# ---------- 通用人物 / 器物 helper ----------

def person_back(d, cx, base, h, robe=(46, 50, 66), hair=(36, 28, 24),
                head_r=26, robe_lobe=44):
    """背影人物：头为发髻，衣为梯形；不画正脸。"""
    hy = base - h + 34
    d.ellipse([cx - head_r, hy - head_r, cx + head_r, hy + head_r], fill=hair + (255,))
    d.polygon([(cx - robe_lobe, base), (cx - 30, base - h + 56),
               (cx + 30, base - h + 56), (cx + robe_lobe, base)], fill=robe + (255,))


def table(d, cx, y, w, col=(64, 46, 32)):
    """案几：y 为桌面线。"""
    d.rectangle([cx - w // 2, y - 16, cx + w // 2, y], fill=col + (255,))
    d.rectangle([cx - w // 2 + 24, y, cx - w // 2 + 54, y + 80], fill=(44, 32, 24, 255))
    d.rectangle([cx + w // 2 - 54, y, cx + w // 2 - 24, y + 80], fill=(44, 32, 24, 255))


def slips_stack(d, x, y, w=120, h=70, n=5, col=(150, 120, 74)):
    """叠放的简册。"""
    for i in range(n):
        d.rectangle([x, y + i * 8, x + w, y + i * 8 + h - 14], fill=col + (235,))
    d.line([(x + 12, y), (x + 12, y + h + n * 8 - 14)], fill=(80, 58, 36, 255), width=3)
    d.line([(x + w - 12, y), (x + w - 12, y + h + n * 8 - 14)], fill=(80, 58, 36, 255), width=3)


def slip_bundle(d, cx, base, n=7, w=110, h=150, col=(150, 120, 74)):
    """成束竖置竹简（束晰竹简）。"""
    for i in range(n):
        x = cx - w // 2 + i * (w // (n - 1))
        d.rectangle([x - 5, base - h, x + 5, base], fill=col + (235,))
    d.line([(cx - w // 2 - 6, base - h // 3), (cx + w // 2 + 6, base - h // 3)],
           fill=(80, 58, 36, 255), width=5)
    d.line([(cx - w // 2 - 6, base - h * 2 // 3), (cx + w // 2 + 6, base - h * 2 // 3)],
           fill=(80, 58, 36, 255), width=5)


def parcel(d, cx, cy, w=90, h=110, col=(120, 92, 58), cord=(70, 50, 32)):
    """包扎好的函件 / 包裹，十字绳。"""
    d.rectangle([cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2], fill=col + (255,))
    d.line([(cx, cy - h // 2), (cx, cy + h // 2)], fill=cord + (255,), width=6)
    d.line([(cx - w // 2, cy), (cx + w // 2, cy)], fill=cord + (255,), width=6)


def scroll_closed(d, cx, cy, w=220, h=44, col=(176, 158, 116), cord=(96, 70, 40)):
    """合起的卷轴：横置，两端轴头，中束绳。"""
    d.rounded_rectangle([cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2],
                        radius=h // 2, fill=col + (255,))
    d.ellipse([cx - w // 2 - h // 4, cy - h // 2, cx - w // 2 + h // 4, cy + h // 2],
              fill=(150, 128, 88, 255))
    d.ellipse([cx + w // 2 - h // 4, cy - h // 2, cx + w // 2 + h // 4, cy + h // 2],
              fill=(150, 128, 88, 255))
    d.rectangle([cx - 10, cy - h // 2, cx + 10, cy + h // 2], fill=cord + (255,))


def lacquer_jar(d, cx, base, s=1.0):
    """黑漆器皿（无盐如漆之「漆」）。"""
    bw, bh = 120 * s, 110 * s
    d.ellipse([cx - bw / 2, base - bh, cx + bw / 2, base + bh * 0.2], fill=(18, 16, 18, 255))
    d.rectangle([cx - 30 * s, base - bh - 26 * s, cx + 30 * s, base - bh], fill=(14, 12, 14, 255))
    d.ellipse([cx - 30 * s, base - bh - 30 * s, cx + 30 * s, base - bh - 14 * s],
              fill=(30, 26, 28, 255))
    d.ellipse([cx - bw / 2 + 14 * s, base - bh + 10 * s, cx - bw / 4, base - bh + 34 * s],
              fill=(60, 52, 54, 120))


def ice_rock(d, cx, base, s=1.0):
    """冰清岩块（姑谢若冰之「冰」）。"""
    d.polygon([(cx - 90 * s, base), (cx - 50 * s, base - 110 * s), (cx + 10 * s, base - 150 * s),
               (cx + 70 * s, base - 96 * s), (cx + 96 * s, base)], fill=(206, 214, 216, 255))
    d.polygon([(cx - 50 * s, base - 110 * s), (cx + 10 * s, base - 150 * s),
               (cx + 20 * s, base - 40 * s)], fill=(178, 192, 196, 220))


def ping_shi(d, cx, cy, r=34):
    """萍实：圆赤浮于水，外有涟漪。"""
    sp.glow(d, cx, cy, r, layers=4, color=(206, 90, 60), a0=6, a_step=2, grow=12)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(178, 64, 48, 255))
    d.ellipse([cx - r + 8, cy - r + 6, cx - r + 20, cy - r + 16], fill=(216, 120, 96, 200))
    for rr in (r + 16, r + 34):
        d.ellipse([cx - rr, cy - rr // 2, cx + rr, cy + rr // 2],
                  outline=(190, 170, 150, 90), width=3)


def caption_backing(d, light=False):
    """亮景在题款后垫一层淡暗底，保证浅墨可读；夜景直接落墨。"""
    if light:
        d.rectangle([58, 108, 600, 330], fill=(18, 22, 30, 118))


def draw_caption(d, title):
    sp.caption(d, title, BOOK_TITLE, [])


# ---------- 071 无盐如漆（对：无盐如漆，姑谢若冰） ----------

def fig_071():
    """夜分两半：左漆黑、右冰清；二背影，不见正脸。"""
    random.seed(71)
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (10, 18, 38)), (0.52, (30, 32, 52)),
                      (0.6, (44, 40, 52)), (1.0, (14, 22, 32))])
    sp.stars(d, ymax=620, n=40, seed=71, avoid=(960, 300, 150))
    sp.moon(d, 960, 300, 80)
    horizon = 1010
    sp.ridges(d, horizon, [(880, (22, 30, 40), 40), (950, (16, 22, 31), 20)])
    sp.water(d, horizon, seed=71)
    # 岸线
    d.polygon([(0, 1180), (300, 1240), (520, 1300), (0, H)], fill=(30, 30, 34, 255))
    d.polygon([(1328, 1160), (1020, 1230), (820, 1300), (1328, H)], fill=(34, 34, 36, 255))
    # 左：黑漆器与暗袍背影
    d.polygon([(150, 1360), (360, 1360), (340, 1390), (170, 1390)], fill=(40, 36, 34, 255))
    lacquer_jar(d, 250, 1358, s=1.0)
    person_back(d, 330, 1360, h=200, robe=(34, 30, 30), head_r=24)
    # 右：冰岩与素袍背影（姑射冰清）
    ice_rock(d, 1030, 1330, s=1.05)
    person_back(d, 940, 1330, h=190, robe=(196, 196, 188), hair=(60, 52, 46), head_r=24)
    # 左壁一灯
    sp.lantern(d, 170, 1090)
    draw_caption(d, "无盐如漆")
    return img


# ---------- 072 马良白眉（对：楚昭萍实，束晰竹简） ----------

def fig_072():
    """暮江：岸上成束竹简，水中一萍实浮圆；不画人。"""
    random.seed(72)
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (30, 28, 52)), (0.5, (72, 58, 66)),
                      (0.62, (120, 84, 72)), (1.0, (28, 34, 44))])
    sp.stars(d, ymax=420, n=20, seed=72)
    horizon = 1000
    sp.ridges(d, horizon, [(820, (72, 60, 70), 40), (900, (52, 44, 54), 22)])
    sp.water(d, horizon, deep=(40, 44, 56), seed=72)
    # 右岸石台
    d.polygon([(900, 1180), (1328, 1120), (1328, H), (860, H)], fill=(46, 40, 38, 255))
    d.polygon([(960, 1180), (1260, 1180), (1230, 1216), (990, 1216)], fill=(58, 50, 44, 255))
    # 成束竹简立于石上
    slip_bundle(d, 1110, 1180, n=7, w=120, h=150)
    # 萍实浮于水中
    ping_shi(d, 420, 1280, r=34)
    sp.light_path(d, 420, horizon, color=(176, 110, 80), n=36, width0=12,
                  grow=1.0, alpha0=34, step=10)
    draw_caption(d, "马良白眉")
    return img


# ---------- 073 曼倩三冬（对：曼倩三冬，陈思七步） ----------

def fig_073():
    """冬夜雪灯：少年背影案前读书，雪落无声。"""
    random.seed(73)
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (16, 24, 42)), (0.52, (38, 44, 58)),
                      (0.62, (52, 52, 62)), (1.0, (24, 30, 38))])
    # 雪地
    d.polygon([(0, 1080), (W, 1040), (W, H), (0, H)], fill=(206, 212, 214, 255))
    d.polygon([(0, 1260), (W, 1220), (W, H), (0, H)], fill=(188, 196, 200, 255))
    # 落雪
    for _ in range(120):
        sx = random.randint(0, W)
        sy = random.randint(0, 1200)
        d.ellipse([sx, sy, sx + 4, sy + 4], fill=(236, 238, 240, random.randint(80, 170)))
    # 茅檐与灯
    sp.hut(d, 360, 1010, lamp=True)
    # 案几与书册
    table(d, 700, 1230, 460)
    slips_stack(d, 560, 1130)
    # 少年背影（侧后，读书）
    person_back(d, 700, 1230, h=190, robe=(56, 62, 78), head_r=22)
    # 手中展开的卷
    d.rectangle([664, 1136, 756, 1162], fill=(216, 200, 160, 255))
    caption_backing(d, light=True)
    draw_caption(d, "曼倩三冬")
    return img


# ---------- 074 洪乔掷水（对：洪乔掷水，陈泰挂壁） ----------

def fig_074():
    """暮江：岸上人持函背立，一函已浮于水；壁上悬包未发。"""
    random.seed(74)
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (26, 30, 50)), (0.5, (64, 56, 66)),
                      (0.62, (104, 80, 72)), (1.0, (24, 32, 40))])
    sp.stars(d, ymax=380, n=16, seed=74)
    horizon = 980
    sp.ridges(d, horizon, [(860, (60, 56, 64), 36), (940, (44, 40, 48), 18)])
    sp.water(d, horizon, deep=(30, 40, 54), seed=74)
    # 左岸
    d.polygon([(0, 1140), (420, 1180), (560, 1260), (0, H)], fill=(38, 34, 32, 255))
    # 立岸背影，怀中抱函
    person_back(d, 300, 1280, h=250, robe=(44, 48, 58), head_r=26)
    parcel(d, 300, 1150, w=86, h=104)
    # 浮水之函
    parcel(d, 560, 1350, w=76, h=64, col=(110, 86, 56))
    sp.light_path(d, 560, horizon, color=(150, 120, 90), n=30, width0=10,
                  grow=1.0, alpha0=28, step=11)
    # 右壁：悬包不发（陈泰挂壁）
    d.rectangle([960, 1000, 1288, 1240], fill=(72, 62, 54, 255))
    d.rectangle([960, 1000, 1288, 1024], fill=(88, 76, 62, 255))
    d.line([(1124, 1024), (1124, 1080)], fill=(60, 46, 34, 255), width=5)
    parcel(d, 1124, 1130, w=110, h=100)
    draw_caption(d, "洪乔掷水")
    return img


# ---------- 075 浩浩万古（收卷课：两对四句） ----------

def fig_075():
    """晨色收卷：远山一线天光，石上卷轴合起；无人，静。"""
    random.seed(75)
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (30, 36, 56)), (0.45, (92, 80, 84)),
                      (0.62, (172, 146, 112)), (1.0, (118, 108, 94))])
    horizon = 960
    sp.ridges(d, horizon, [(820, (110, 100, 96), 34), (900, (88, 82, 80), 20),
                           (960, (66, 62, 64), 12)])
    sp.water(d, horizon, deep=(78, 84, 88), seed=75)
    # 一线天光
    sp.light_path(d, 664, horizon, color=(236, 210, 160), n=70, width0=26,
                  grow=1.2, alpha0=56, step=7)
    # 前景石台
    d.polygon([(300, 1360), (1028, 1360), (1080, 1440), (248, 1440)], fill=(86, 76, 66, 255))
    d.line([(360, 1440), (360, 1540)], fill=(66, 56, 48, 255), width=16)
    d.line([(968, 1440), (968, 1540)], fill=(66, 56, 48, 255), width=16)
    # 合上的卷轴
    scroll_closed(d, 664, 1320, w=240, h=46)
    caption_backing(d, light=True)
    draw_caption(d, "浩浩万古")
    return img


PAINT = {
    71: fig_071, 72: fig_072, 73: fig_073, 74: fig_074, 75: fig_075,
}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    only = None
    if len(sys.argv) > 1:
        only = int(sys.argv[1])
    for no, fn in PAINT.items():
        if only and no != only:
            continue
        img = fn()
        path = os.path.join(OUT_DIR, f"lesson{no:03d}.png")
        sp.save(img, path)
        print(f"ok lesson{no:03d}.png {img.size} {img.mode}")


if __name__ == "__main__":
    main()
