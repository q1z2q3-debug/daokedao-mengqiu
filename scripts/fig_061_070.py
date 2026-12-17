# -*- coding: utf-8 -*-
"""蒙求 061–070 配图批产脚本（分层 Pillow 代码作画）。

跑法：python3 fig_061_070.py
输出：../配图/lesson061.png … lesson070.png（1328×1776 RGB，固定 seed）。

层序：天色 → 天象 → 远山 → 水 → 岸物 → 舟车与人 → 灯火 → 题款。
课名以 scripts/data_0NN_0NN.py 的真实标题为准；人物只画背影/侧脸，不画正脸。
"""
import os, sys, math, random

SKILL = "/home/user/.doubao/agent_mode/workspace/.user_skills/runze-scene-paint/scripts"
sys.path.insert(0, SKILL)
import scenepaint as sp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "配图")
os.makedirs(OUT, exist_ok=True)

W, H = sp.W, sp.H
BOOK = "润泽说 道可道之蒙求"


# ---------- 通用 helper ----------

def day_sky(img, d):
    sp.vgrad(img, d, [(0.0, (228, 222, 202)), (0.55, (200, 192, 166)),
                      (1.0, (170, 180, 164))])

def night_sky(img, d, moon_xy=None):
    sp.vgrad(img, d, [(0.0, (12, 24, 46)), (0.52, (44, 48, 62)),
                      (0.58, (60, 54, 62)), (1.0, (14, 26, 38))])
    sp.stars(d, ymax=620, n=50, seed=7, avoid=moon_xy or (960, 300, 140))
    if moon_xy:
        sp.moon(d, moon_xy[0], moon_xy[1], moon_xy[2])

def ground(d, y0, col1=(52, 48, 44), col2=(40, 38, 36)):
    d.polygon([(0, y0), (W, y0), (W, H), (0, H)], fill=col1 + (255,))
    d.polygon([(0, y0 + 120), (420, y0 + 60), (W, y0 + 150), (W, H), (0, H)],
              fill=col2 + (255,))

def caption(d, title, night=True):
    """题款：课名四字 + 副书名；日景加淡底压字。"""
    if not night:
        d.rounded_rectangle([60, 104, 580, 286], radius=18,
                            fill=(24, 22, 26, 92))
    sp.caption(d, title, BOOK, [])

def person_back(d, x, y, robe=(58, 54, 64), skin=(196, 158, 120),
                hat=(40, 36, 34), s=1.0):
    """背影人物（绝不画正脸）。y 为脚底基准。"""
    s = float(s)
    d.ellipse([x - 16*s, y - 58*s, x + 16*s, y - 26*s], fill=skin + (255,))
    d.ellipse([x - 12*s, y - 70*s, x + 12*s, y - 54*s], fill=hat + (255,))
    d.polygon([(x - 30*s, y), (x - 22*s, y - 52*s), (x + 22*s, y - 52*s),
               (x + 30*s, y)], fill=robe + (255,))
    d.polygon([(x - 30*s, y - 40*s), (x - 46*s, y - 10*s), (x - 26*s, y - 6*s)],
              fill=robe + (235,))
    d.polygon([(x + 30*s, y - 40*s), (x + 46*s, y - 10*s), (x + 26*s, y - 6*s)],
              fill=robe + (235,))

def horse(d, x, y, s=1.0, col=(176, 176, 168)):
    """骢马：青白身、颈、头、腿、尾。"""
    s = float(s)
    d.ellipse([x - 40*s, y - 40*s, x + 40*s, y - 8*s], fill=col + (255,))
    d.line([(x + 28*s, y - 34*s), (x + 40*s, y - 66*s)], fill=col, width=int(12*s))
    d.ellipse([x + 34*s, y - 76*s, x + 54*s, y - 58*s], fill=col + (255,))
    for lx in (-28, -10, 14, 30):
        d.line([(x + lx*s, y - 10*s), (x + lx*s, y + 18*s)],
               fill=(60, 48, 38, 255), width=int(6*s))
    d.line([(x - 40*s, y - 30*s), (x - 54*s, y + 6*s)],
           fill=(60, 48, 38, 255), width=int(5*s))

def carriage(d, x, y):
    """古轺车：伞盖、车厢、双轮。"""
    d.polygon([(x - 90, y - 150), (x, y - 196), (x + 90, y - 150)], fill=(70, 54, 36, 255))
    d.line([(x, y - 196), (x, y - 120)], fill=(50, 40, 30, 255), width=5)
    d.polygon([(x - 70, y - 110), (x + 70, y - 110), (x + 80, y - 50), (x - 80, y - 50)],
              fill=(84, 58, 38, 255))
    d.ellipse([x - 78, y - 44, x - 30, y + 4], fill=(52, 38, 28, 255))
    d.ellipse([x + 30, y - 44, x + 78, y + 4], fill=(52, 38, 28, 255))
    d.line([(x - 54, y - 44), (x - 54, y + 4)], fill=(120, 92, 58, 255), width=3)
    d.line([(x + 54, y - 44), (x + 54, y + 4)], fill=(120, 92, 58, 255), width=3)

def gate(d, x, y):
    """关隘城楼：墙、檐、门洞。"""
    d.rectangle([x - 130, y - 170, x + 130, y], fill=(72, 58, 42, 255))
    d.rectangle([x - 150, y - 200, x + 150, y - 166], fill=(100, 78, 48, 255))
    d.rectangle([x - 44, y - 96, x + 44, y], fill=(18, 16, 14, 255))

def sack(d, x, y, s=1.0, col=(150, 116, 72)):
    """囊袋（粟袋/衣囊）。"""
    s = float(s)
    d.ellipse([x - 22*s, y - 26*s, x + 22*s, y + 8*s], fill=col + (255,))
    d.rectangle([x - 8*s, y - 34*s, x + 8*s, y - 24*s], fill=(110, 82, 50, 255))

def slips(d, x, y, n=6, w=14, height=120, col=(150, 116, 72)):
    """成束竹简/文书。"""
    for i in range(n):
        sx = x + i * (w + 4)
        d.rectangle([sx, y, sx + w, y + height], fill=col + (255,))
        d.line([(sx, y + height * 0.3), (sx + w, y + height * 0.3)],
               fill=(84, 60, 36, 255), width=2)
        d.line([(sx, y + height * 0.7), (sx + w, y + height * 0.7)],
               fill=(84, 60, 36, 255), width=2)

def gold_cakes(d, x, y, n=5):
    for i in range(n):
        gx = x + (i % 3) * 34 - 20
        gy = y + (i // 3) * 22
        d.ellipse([gx - 14, gy - 8, gx + 14, gy + 8], fill=(214, 168, 64, 255))
        d.ellipse([gx - 8, gy - 5, gx + 6, gy + 2], fill=(244, 206, 110, 220))


# ---------- 十课 ----------

def lesson061():
    """061 桓典避马：日景官道，骢马御史行来，路人避匿。"""
    random.seed(61)
    img, d = sp.canvas()
    day_sky(img, d)
    sp.ridges(d, 1000, [(880, (150, 158, 140), 40), (940, (128, 138, 124), 18)])
    ground(d, 1080, (150, 128, 92), (120, 102, 74))
    sp.tree(d, 170, 1250, widths=(24,),
            boughs=[(180, 1000, 280, 930, 12), (168, 1060, 80, 1000, 10)],
            leaf_cols=[(96, 110, 72, 235), (116, 128, 84, 230)],
            seed=61, per_node=14, spread=48)
    horse(d, 620, 1300, 1.0)
    person_back(d, 620, 1236, robe=(56, 52, 58), s=0.85)
    person_back(d, 300, 1290, robe=(64, 60, 56), s=0.8)
    person_back(d, 230, 1310, robe=(64, 60, 56), s=0.75)
    caption(d, "桓典避马", night=False)
    return img, "桓典避马", "官道上骢马御史行来，道旁两人敛身避匿。"

def lesson062():
    """062 魏储南馆：日景馆阁，南皮游宴，两人对坐。"""
    random.seed(62)
    img, d = sp.canvas()
    day_sky(img, d)
    sp.ridges(d, 1000, [(880, (150, 158, 140), 40), (940, (128, 138, 124), 18)])
    ground(d, 1080)
    sp.hut(d, 664, 1020)
    d.rectangle([420, 1180, 908, 1260], fill=(70, 50, 34, 255))
    for vx in (520, 664, 810):
        d.ellipse([vx - 14, 1166, vx + 14, 1184], fill=(196, 150, 80, 255))
    person_back(d, 560, 1290, robe=(70, 60, 54), s=1.0)
    person_back(d, 760, 1290, robe=(56, 62, 70), s=1.0)
    caption(d, "魏储南馆", night=False)
    return img, "魏储南馆", "南馆檐下设筵，两人对坐，记南皮旅食之游。"

def lesson063():
    """063 张堪折辕：日景行旅，折辕破车，布被一囊。"""
    random.seed(63)
    img, d = sp.canvas()
    day_sky(img, d)
    sp.ridges(d, 1000, [(880, (150, 158, 140), 40), (940, (128, 138, 124), 18)])
    ground(d, 1080, (150, 128, 92), (120, 102, 74))
    carriage(d, 580, 1310)
    # 折辕：左辕折断下垂
    d.line([(510, 1200), (466, 1292)], fill=(50, 38, 28, 255), width=6)
    sack(d, 500, 1330, 1.1)
    caption(d, "张堪折辕", night=False)
    return img, "张堪折辕", "离任之日车辕已折，行囊仅布被一囊，清俭可见。"

def lesson064():
    """064 王允千里：日景高坡，士人背影远望平野。"""
    random.seed(64)
    img, d = sp.canvas()
    day_sky(img, d)
    sp.ridges(d, 1000, [(860, (150, 158, 140), 44), (940, (128, 138, 124), 20)])
    ground(d, 1080, (120, 104, 78), (96, 84, 62))
    person_back(d, 620, 1290, robe=(58, 56, 64), s=1.2)
    caption(d, "王允千里", night=False)
    return img, "王允千里", "士人独立高坡，平野远山在前，见一日千里之器局。"

def lesson065():
    """065 汲黯开仓：日景仓廪，持节发粟赈饥。"""
    random.seed(65)
    img, d = sp.canvas()
    day_sky(img, d)
    ground(d, 1080, (132, 116, 88), (104, 92, 70))
    # 仓廪
    d.rectangle([380, 980, 948, 1200], fill=(74, 58, 40, 255))
    d.polygon([(350, 980), (664, 900), (978, 980)], fill=(96, 74, 44, 255))
    d.rectangle([604, 1060, 724, 1200], fill=(18, 16, 14, 255))
    person_back(d, 560, 1260, robe=(60, 54, 50), s=1.1)
    # 持节
    d.line([(596, 1230), (596, 1130)], fill=(120, 92, 58, 255), width=5)
    sack(d, 860, 1280, 1.0)
    sack(d, 920, 1300, 1.0)
    sack(d, 880, 1230, 0.9)
    person_back(d, 300, 1290, robe=(64, 60, 56), s=0.8)
    person_back(d, 360, 1310, robe=(64, 60, 56), s=0.75)
    caption(d, "汲黯开仓", night=False)
    return img, "汲黯开仓", "仓门大开，持节官员背影立庭中，粟袋堆旁，饥民在侧。"

def lesson066():
    """066 廉颇负荆：庭中背影，肉袒负荆请罪（保留不动）。"""
    random.seed(66)
    img, d = sp.canvas()
    day_sky(img, d)
    sp.ridges(d, 1000, [(880, (156, 160, 146), 36)])
    ground(d, 1080, (132, 124, 108), (106, 100, 88))
    d.rectangle([120, 880, 170, 1330], fill=(78, 62, 44, 255))
    d.rectangle([1158, 880, 1208, 1330], fill=(78, 62, 44, 255))
    x, y = 664, 1400
    s = 1.8
    d.polygon([(x - 34*s, y), (x - 26*s, y - 70*s), (x + 26*s, y - 70*s), (x + 34*s, y)],
              fill=(52, 46, 44, 255))
    d.ellipse([x - 18*s, y - 118*s, x + 18*s, y - 86*s], fill=(196, 158, 120, 255))
    d.polygon([(x - 26*s, y - 70*s), (x - 20*s, y - 112*s), (x + 20*s, y - 112*s),
               (x + 26*s, y - 70*s)], fill=(190, 150, 116, 255))
    # 荆条束
    col = (74, 58, 34, 255)
    for i in range(5):
        off = (i - 2) * 8 * s
        d.line([(x + off, y), (x + off + 14*s, y - 90*s)], fill=col, width=int(4*s))
        d.line([(x + off + 6*s, y - 40*s), (x + off - 4*s, y - 48*s)], fill=col, width=2)
    caption(d, "廉颇负荆", night=False)
    return img, "廉颇负荆", "庭中肉袒背影，背负荆条躬身请罪，不画面目。"

def lesson067():
    """067 郭丹约关：日景关前，策马入门，志在使者车。"""
    random.seed(67)
    img, d = sp.canvas()
    day_sky(img, d)
    sp.ridges(d, 1000, [(880, (150, 158, 140), 40), (940, (128, 138, 124), 18)])
    ground(d, 1080, (150, 128, 92), (120, 102, 74))
    gate(d, 664, 1080)
    person_back(d, 560, 1290, robe=(62, 56, 50), s=1.1)
    d.rectangle([592, 1180, 610, 1230], fill=(196, 150, 80, 255))
    caption(d, "郭丹约关", night=False)
    return img, "郭丹约关", "函谷关城楼在前，行人持符立马关下，立下乘使者车而出之志。"

def lesson068():
    """068 王阳囊衣：日景清贫居处，行囊一囊衣，布衣疏食。"""
    random.seed(68)
    img, d = sp.canvas()
    day_sky(img, d)
    sp.ridges(d, 1000, [(880, (150, 158, 140), 40)])
    ground(d, 1080, (120, 104, 78), (96, 84, 62))
    sp.hut(d, 860, 1020)
    sack(d, 520, 1310, 1.2)
    person_back(d, 620, 1290, robe=(70, 66, 60), s=1.0)
    caption(d, "王阳囊衣", night=False)
    return img, "王阳囊衣", "陋舍门前一囊旧衣，人物布衣背影，清简自处。"

def lesson069():
    """069 宗资主诺：府堂之内，太守案后画诺，功曹侍立。"""
    random.seed(69)
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (30, 26, 24)), (1.0, (18, 16, 16))])
    d.rectangle([300, 1180, 1028, 1320], fill=(64, 46, 32, 255))
    d.rectangle([300, 1180, 1028, 1196], fill=(88, 62, 40, 255))
    slips(d, 420, 1070, n=5, height=110)
    person_back(d, 664, 1160, robe=(70, 60, 52), s=1.1)
    # 执笔落诺
    d.line([(690, 1130), (716, 1160)], fill=(40, 30, 22, 255), width=4)
    person_back(d, 420, 1300, robe=(54, 56, 62), s=0.9)
    caption(d, "宗资主诺", night=True)
    return img, "宗资主诺", "府堂案后太守执笔画诺，案前功曹侍立，政务委于属吏。"

def lesson070():
    """070 二疏散金：庭中散金，与乡党宗族共飨。"""
    random.seed(70)
    img, d = sp.canvas()
    sp.vgrad(img, d, [(0.0, (44, 36, 30)), (1.0, (28, 24, 22))])
    d.rectangle([360, 1160, 968, 1260], fill=(70, 50, 34, 255))
    d.rectangle([360, 1160, 968, 1178], fill=(92, 66, 42, 255))
    gold_cakes(d, 470, 1190, n=6)
    gold_cakes(d, 664, 1190, n=6)
    gold_cakes(d, 860, 1190, n=5)
    person_back(d, 664, 1080, robe=(66, 52, 44), s=1.05)
    person_back(d, 380, 1300, robe=(54, 56, 62), s=0.9)
    person_back(d, 560, 1310, robe=(54, 56, 62), s=0.9)
    person_back(d, 880, 1300, robe=(54, 56, 62), s=0.9)
    caption(d, "二疏散金", night=True)
    return img, "二疏散金", "庭中长案分列金饼，二疏端坐其上，族人数列下首共受其赐。"


LESSONS = [lesson061, lesson062, lesson063, lesson064, lesson065,
           lesson066, lesson067, lesson068, lesson069, lesson070]


def main():
    report = []
    for i, fn in enumerate(LESSONS, start=61):
        img, title, desc = fn()
        path = os.path.join(OUT, f"lesson{i:03d}.png")
        sp.save(img, path)
        report.append((i, title, desc, path, img.size, img.mode))
        print(f"ok lesson{i:03d}.png  {title}  {img.size} {img.mode}")
    print("\n===== 图说 =====")
    for i, title, desc, path, size, mode in report:
        print(f"{i}｜{title}｜{desc}")


if __name__ == "__main__":
    main()
