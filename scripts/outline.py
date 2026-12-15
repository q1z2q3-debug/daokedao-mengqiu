# -*- coding: utf-8 -*-
"""《蒙求》课骨架：五百九十六句、二百九十八对，八句一韵一课；卷上三十五课、卷下三十九课，末附收卷四句，凡七十五课。

分课依原书韵例：蒙求八句一韵，故以八句（四对）为课，不跨卷、不破韵。
末四句「浩浩万古……尔曹勉旃」为全篇收语，单列第七十五课。
"""
from mengqiu_source import PAIRS

PER = 4          # 每课四对（八句）
VOL_SPLIT = 140  # 卷上止于第一百四十对（緑珠坠樓、文君當壚）

CN = "〇一二三四五六七八九"
def cn(n):
    if n < 10: return CN[n]
    t, u = divmod(n, 10)
    return ("" if t == 1 else CN[t]) + "十" + ("" if u == 0 else CN[u])

def build():
    out=[]; no=0
    for vol, (a,b) in (("卷上",(0,VOL_SPLIT)), ("卷下",(VOL_SPLIT,len(PAIRS)))):
        i=a
        while i < b:
            chunk=PAIRS[i:i+PER]
            if not chunk: break
            no+=1
            out.append(dict(no=no, vol=vol, tag=f"{vol}{cn(no if vol=='卷上' else no-35)}",
                idx0=i+1, idx1=i+len(chunk),
                title=chunk[0]['s1'],
                lines=[f"{p['s1']}，{p['s2']}。" for p in chunk],
                pairs=chunk))
            i+=len(chunk)
    return out

OUTLINE = build()

if __name__ == "__main__":
    print("课数", len(OUTLINE), "对数", sum(len(o["pairs"]) for o in OUTLINE), "句数", sum(2*len(o["pairs"]) for o in OUTLINE))
    for o in OUTLINE[:3]+OUTLINE[34:37]+OUTLINE[-2:]:
        print(o["no"], o["vol"], o["tag"], o["title"], len(o["pairs"]))
