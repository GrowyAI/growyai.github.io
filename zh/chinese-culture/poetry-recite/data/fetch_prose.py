# -*- coding: utf-8 -*-
"""从 hantang/yuwen 仓库抓取统编版初中/高中「其他课文」原文（一次性脚本）。

来源按教材分册组织，text/*.md 为简体课文原文，frontmatter 含 title/author。
输出 raw_junior_prose.json / raw_senior_prose.json。
"""
import base64
import json
import re
import time
import requests

API = "https://api.github.com/repos/hantang/yuwen/contents"
H = {"User-Agent": "Mozilla/5.0"}
JUNIOR = ["07a-七年级上册", "07b-七年级下册", "08a-八年级上册",
          "08b-八年级下册", "09a-九年级上册", "09b-九年级下册"]
SENIOR = ["10a-高中必修上册", "10b-高中必修下册", "11a-高中选择性必修上册",
          "11b-高中选择性必修中册", "11c-高中选择性必修下册"]


def get(url):
    r = requests.get(url, headers=H, timeout=25)
    r.raise_for_status()
    return r.json()


def read_text(url):
    j = get(url)
    return base64.b64decode(j["content"]).decode("utf-8")


def parse_md(raw):
    # 去 frontmatter
    body = raw
    if body.startswith("---"):
        parts = body.split("---", 2)
        if len(parts) >= 3:
            body = parts[2]
    title = ""
    author = ""
    m = re.search(r'^title:\s*"([^"]*)"', raw, re.M)
    if m:
        title = m.group(1)
    m = re.search(r'^author:\s*"([^"]*)"', raw, re.M)
    if m:
        author = m.group(1)
    # 去掉脚注定义行（〔注释〕、选自...、作者生平等）
    body = re.sub(r"^\[\^[^\]]+\]:[\s\S]*?(?=^\[\^|\Z)", "", body, flags=re.M)
    # 去掉脚注标记
    body = re.sub(r"\[\^[^\]]+\]", "", body)
    lines = []
    for ln in body.split("\n"):
        ln = re.sub(r"\s+", " ", ln).strip()
        if not ln:
            continue
        if ln.startswith(("◎", "单元测试", "单元导语")):
            continue
        lines.append(ln)
    return {"title": title, "author": author, "lines": lines}


def stage_of(folder):
    m = re.match(r"(\d+)([abx])-(.+)", folder)
    code, letter, name = m.groups()
    return name


def fetch_folder(folder):
    out = []
    try:
        units = get(f"{API}/{folder}/text")
    except Exception as e:
        print("FAIL FOLDER", folder, e)
        return out
    for unit in units:
        if unit["type"] != "dir":
            continue
        try:
            files = get(unit["url"])
        except Exception as e:
            print("FAIL UNIT", folder, unit["name"], e)
            continue
        for x in files:
            if not x["name"].endswith(".md"):
                continue
            try:
                raw = read_text(x["url"])
                item = parse_md(raw)
                if not item["lines"]:
                    continue
                item["stage"] = stage_of(folder)
                item["unit"] = unit["name"]
                item["url"] = "https://github.com/hantang/yuwen/blob/main/" + folder + "/text/" + unit["name"] + "/" + x["name"]
                out.append(item)
                print(folder, unit["name"], item["title"], "|", item["author"], len(item["lines"]))
            except Exception as e:
                print("FAIL FILE", x["name"], e)
            time.sleep(0.05)
    return out


def main():
    junior = []
    for f in JUNIOR:
        junior.extend(fetch_folder(f))
    with open("raw_junior_prose.json", "w", encoding="utf-8") as fh:
        json.dump(junior, fh, ensure_ascii=False, indent=2)
    print("wrote raw_junior_prose.json", len(junior))

    senior = []
    for f in SENIOR:
        senior.extend(fetch_folder(f))
    with open("raw_senior_prose.json", "w", encoding="utf-8") as fh:
        json.dump(senior, fh, ensure_ascii=False, indent=2)
    print("wrote raw_senior_prose.json", len(senior))


if __name__ == "__main__":
    main()
