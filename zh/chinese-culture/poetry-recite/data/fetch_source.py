# -*- coding: utf-8 -*-
"""从古文岛（原古诗文网）抓取统编版小学古诗文的篇目清单与原文。
仅用于生成数据，不是网页运行时依赖。原文为公有领域，抓取后需人工校对。
"""
import re
import json
import time
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE = "https://www.guwendao.net"
INDEX = BASE + "/gushi/xiaoxue.aspx"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def fetch(url):
    r = requests.get(url, headers=HEADERS, timeout=25)
    r.raise_for_status()
    r.encoding = "utf-8"
    return r.text


def parse_index(html):
    soup = BeautifulSoup(html, "html.parser")
    items = []
    for block in soup.select("div.typecont"):
        head = block.select_one("div.bookMl strong")
        if not head:
            continue
        label = head.get_text(strip=True)
        m = re.match(r"([一二三四五六])年级([上下])册(?:\((.+?)\))?", label)
        if not m:
            continue
        cn_grade, term, source = m.groups()
        grade = "一二三四五六".index(cn_grade) + 1
        source = source or "课文"
        for a in block.select("span a[href]"):
            items.append({
                "title": a.get_text(strip=True),
                "url": urljoin(BASE, a["href"]),
                "grade": grade,
                "term": term,
                "stage": f"{cn_grade}年级{term}",
                "source": source,
            })
    return items


def parse_detail(html):
    soup = BeautifulSoup(html, "html.parser")
    cont = soup.select_one("div.contson")
    if not cont:
        return None
    for br in cont.select("br"):
        br.replace_with("\n")
    text = cont.get_text("\n")
    # 去掉网站附加的校勘注记与出处注，如「(阴 一作：荫)」「(那 通：哪)」「(《论语》)」「(宋·朱熹)」
    text = re.sub(r"[（(][^）)]*(?:一作|通：|同：|《[^》]+》|宋·|唐·|汉·)[^）)]*[）)]", "", text)
    lines = [re.sub(r"\s+", " ", ln).strip() for ln in text.split("\n")]
    lines = [ln for ln in lines if ln]
    article = soup.select_one("div[id^='zhengwen']")
    h1 = article.select_one("h1") if article else soup.select_one("h1")
    title = h1.get_text(strip=True) if h1 else ""
    src = article.select_one("p.source") if article else None
    author, dynasty = "", ""
    if src:
        links = src.select("a")
        if links:
            author = links[0].get_text(strip=True)
        for a in links:
            m = re.match(r"〔(.+?)〕", a.get_text(strip=True))
            if m:
                dynasty = m.group(1)
    return {"title": title, "dynasty": dynasty, "author": author, "lines": lines}


def main():
    items = parse_index(fetch(INDEX))
    print(f"index items: {len(items)}")
    seen = set()
    out = []
    for it in items:
        key = it["url"]
        if key in seen:
            continue
        seen.add(key)
        try:
            detail = parse_detail(fetch(it["url"]))
        except Exception as e:
            print("FAIL", it["title"], e)
            continue
        if not detail:
            print("NO CONTENT", it["title"], it["url"])
            continue
        it.update(detail)
        out.append(it)
        print(it["grade"], it["term"], it["title"], len(it["lines"]))
        time.sleep(0.15)
    with open("raw_source.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print("saved", len(out))


if __name__ == "__main__":
    main()
