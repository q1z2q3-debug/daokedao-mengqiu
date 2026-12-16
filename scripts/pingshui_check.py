# -*- coding: utf-8 -*-
"""平水韵核字器（开发自检用，不入站）。

用法：python3 scripts/pingshui_check.py 草 倒 宝 好
输出每字的韵目，并给出全体共有的韵目（一韵到底即交集非空）。

数据源：pip 包 pingshui_rhyme 内的 organized_ping_ze_rhyme_dict.json
（Wikisource 平水韵全字表，繁体）。简体字先经 opencc t2s/s2t 归一。
"""
import glob, json, sys

_JSON = glob.glob("/home/user/.local/lib/python3.12/site-packages/pingshui_rhyme/data/*.json")
if not _JSON:
    sys.exit("未装 pingshui-rhyme：pip3 install pingshui-rhyme")

_D = json.load(open(_JSON[0], encoding="utf-8"))
IDX = {}
for _tone, groups in [(k, v) for k, v in _D.items()]:
    for _grp, books in groups.items():          # 上平聲部 / 下平聲部 / 上聲部 ...
        for _book, chars in books.items():      # 上平聲一東 ...
            for _s in chars:                    # 每项为一整串字
                for _c in _s:
                    IDX.setdefault(_c, []).append(_book)

try:
    from opencc import OpenCC
    _t2s, _s2t = OpenCC("t2s"), OpenCC("s2t")
except Exception:                                # 无 opencc 时退回原字直查
    _t2s = _s2t = None


def lookup(ch):
    out = list(IDX.get(ch, []))
    if not out and _s2t is not None:
        for t in _s2t.convert(ch):               # 简 -> 繁（可能多对一）
            out += IDX.get(t, [])
    if _t2s is not None:
        for s in _t2s.convert(ch):
            out += IDX.get(s, [])
    return sorted(set(out))


def main(argv):
    if not argv:
        print(__doc__); return
    hits = {}
    for ch in argv:
        r = lookup(ch)
        hits[ch] = r
        print(f"{ch}\t{'／'.join(r) if r else '（表中无此字）'}")
    common = set.intersection(*[set(v) for v in hits.values()]) if hits else set()
    print("共有韵目：", "／".join(sorted(common)) if common else "（无交集，非同韵）")


if __name__ == "__main__":
    main(sys.argv[1:])
