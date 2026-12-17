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
    corpus_files = [
        ("primary", "poems.json"),
        ("prose", "poems_primary_prose.json"),
        ("junior", "poems_junior.json"),
        ("juniorProse", "poems_junior_prose.json"),
        ("senior", "poems_senior.json"),
        ("seniorProse", "poems_senior_prose.json"),
    ]
    corpora = []
    for key, name in corpus_files:
        data = read(os.path.join(ROOT, "data", name))
        json.loads(data)  # 校验
        corpora.append('"' + key + '":' + data)
    audio_path = os.path.join(ROOT, "data", "audio_manifest.json")
    audio = read(audio_path) if os.path.exists(audio_path) else "{}"
    json.loads(audio)  # 校验
    hidden_path = os.path.join(ROOT, "data", "hidden_ids.json")
    hidden = read(hidden_path) if os.path.exists(hidden_path) else "[]"
    json.loads(hidden)  # 校验
    images_path = os.path.join(ROOT, "data", "poem_images.json")
    images = read(images_path) if os.path.exists(images_path) else "{}"
    json.loads(images)  # 校验

    out = tpl.replace("/*__CSS__*/", css)
    out = out.replace("/*__CORPORA__*/", "{" + ",".join(corpora) + "}")
    out = out.replace("/*__AUDIO__*/", audio)
    out = out.replace("/*__HIDDEN__*/", hidden)
    out = out.replace("/*__IMAGES__*/", images)
    out = out.replace("/*__JS__*/", js)
    out = out.replace('<div id="empty" class="empty-main">从左侧选一篇古诗文开始</div>', "")
    out = out.replace('<div id="content" style="display:none">', '<div id="content">')

    path = os.path.join(ROOT, "index.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write(out)
    print("built", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()
