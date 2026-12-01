# -*- coding: utf-8 -*-
"""扫描疑似多音字，供人工校对。"""
import json

SUSPECTS = set("少长重还斜见衰发传播行种得为乐空尽朝数教系华血曲弹场觉眠散藏宁似应禁将和落著8456")


def main():
    poems = json.load(open("poems.json", encoding="utf-8"))
    rows = []
    for p in poems:
        for ln in p["lines"]:
            for c, v in zip(ln["text"], ln["pinyin"]):
                if v and c in SUSPECTS:
                    rows.append(f"{p['title']:<16}{c} {v:<8}| {ln['text'][:44]}")
    print("\n".join(rows))
    print("TOTAL", len(rows))


if __name__ == "__main__":
    main()
