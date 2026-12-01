# -*- coding: utf-8 -*-
"""把模板 + 样式 + 逻辑 + 数据合成单文件 index.html（file:// 双击可用）。"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def main():
    tpl = read(os.path.join(HERE, "index.template.html"))
    css = read(os.path.join(HERE, "style.css"))
    js = read(os.path.join(HERE, "app.js"))
    data = read(os.path.join(ROOT, "data", "poems.json"))
    json.loads(data)  # 校验

    out = tpl.replace("/*__CSS__*/", css)
    out = out.replace("/*__DATA__*/", data)
    out = out.replace("/*__JS__*/", js)
    out = out.replace('<div id="empty" class="empty-main">从左侧选一篇古诗文开始</div>', "")
    out = out.replace('<div id="content" style="display:none">', '<div id="content">')

    path = os.path.join(ROOT, "index.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(out)
    print("built", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
