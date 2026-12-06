"""Round-2 flat-pastel samples after prompt fixes.

Only re-tests the 5 prompt-fixable scenes from the user's strict review:
  spring rolls (plate + uniform size), dumplings (half-moon shape),
  peach blossom (stylized flat), cicada (trunk + dark brown),
  fireflies (field, not pile), kite (with string).
High-risk foods (five-color rice, grass jelly) are dropped per user verdict.

Reads prompt_pastel from image-prompts.json. Output: image-samples/pastel-v2/.
"""

import base64
import html
import json
import os
import time
import winreg
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "image-samples" / "pastel-v2"
PROMPTS = ROOT / "image-prompts.json"

ACCOUNT = "https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/"
MODEL = "@cf/black-forest-labs/flux-1-schnell"

TARGETS = [
    ("lichun",   "春饼春卷",       "spring-rolls",   "几何食物 · 加盘子+大小一致"),
    ("lidong",   "一盘饺子",       "dumplings",      "几何食物 · 改半月形褶边"),
    ("jingzhe",  "桃始华",         "peach-blossom",  "花卉 · 加扁平风格约束"),
    ("xiazhi",   "蝉始鸣",         "cicada",         "动物 · 改树干+深褐色"),
    ("dashu",    "枯草中的萤火虫", "fireflies",      "复杂自然 · 改满地枯草"),
    ("qingming", "风筝",           "kite",           "几何非食物 · 加风筝线"),
]
RETRIES = 3
DELAY = 2.0


def cred(name):
    val = os.environ.get(name)
    if val:
        return val
    try:
        k = winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment")
        return winreg.QueryValueEx(k, name)[0]
    except FileNotFoundError:
        raise RuntimeError("missing credential: %s" % name)


def generate(prompt):
    account_id = cred("CF_ACCOUNT_ID")
    token = cred("CF_API_TOKEN")
    url = ACCOUNT.format(account=account_id) + MODEL
    resp = requests.post(
        url,
        headers={"Authorization": "Bearer " + token,
                 "Content-Type": "application/json"},
        data=json.dumps({"prompt": prompt, "steps": 4}),
        timeout=120,
    )
    if not resp.ok:
        raise RuntimeError("HTTP %s: %s" % (resp.status_code, resp.text[:300]))
    payload = resp.json()
    if not payload.get("success"):
        raise RuntimeError(str(payload.get("errors"))[:300])
    image = payload["result"]["image"]
    if image.startswith("data:"):
        image = image.split(",", 1)[1]
    return base64.b64decode(image)


def generate_with_retry(prompt):
    last = None
    for attempt in range(1, RETRIES + 1):
        try:
            return generate(prompt)
        except Exception as e:
            last = e
            print("  attempt %d failed: %s" % (attempt, str(e)[:120]), flush=True)
            if attempt < RETRIES:
                time.sleep(DELAY * attempt)
    raise last


def main():
    items = json.loads(PROMPTS.read_text(encoding="utf-8"))
    index = {(x["id"], x["subject_zh"]): x for x in items}
    OUT.mkdir(parents=True, exist_ok=True)

    rows = []
    for term_id, subject_zh, slug, note in TARGETS:
        prompt = index[(term_id, subject_zh)]["prompt_pastel"]
        path = OUT / (slug + ".jpg")
        if not path.exists():
            print("generating", slug, flush=True)
            try:
                path.write_bytes(generate_with_retry(prompt))
            except Exception as e:
                print("SKIP", slug, str(e)[:120], flush=True)
                continue
            time.sleep(DELAY)
        print("ready", path.name, path.stat().st_size, "bytes", flush=True)
        rows.append((term_id, subject_zh, note, prompt, path))

    parts = [
        "<!doctype html><html lang='zh'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>扁平淡彩 · 第二轮（prompt 修正后）</title>",
        "<style>",
        "body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;",
        "max-width:1200px;margin:0 auto;padding:24px;background:#faf9f6;color:#333}",
        "h1{font-size:22px;margin:0 0 6px}.sub{color:#777;font-size:14px;margin:0 0 20px}",
        ".grid{display:grid;grid-template-columns:repeat(3,1fr);gap:14px}",
        ".card{background:#fff;border:1px solid #e8e6e0;border-radius:10px;padding:10px}",
        ".card h2{font-size:14px;margin:0 0 2px}.tag{font-size:11px;color:#888;margin:0 0 6px}",
        "img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:6px;background:#f0eee9}",
        "code{display:block;font-size:10px;color:#666;line-height:1.4;margin-top:6px;",
        "word-break:break-word;white-space:pre-wrap;font-family:ui-monospace,monospace}",
        "@media(max-width:900px){.grid{grid-template-columns:repeat(2,1fr)}}",
        "@media(max-width:600px){.grid{grid-template-columns:1fr}}",
        "</style></head><body>",
        "<h1>扁平淡彩 · 第二轮（prompt 修正后）</h1>",
        "<p class='sub'>只测 5 个 prompt 可修场景 · 用户判定的高风险食物已剔除 · 直接读 image-prompts.json</p>",
        "<div class='grid'>",
    ]
    for term_id, subject_zh, note, prompt, path in rows:
        parts.append(
            "<div class='card'><h2>%s · %s</h2><p class='tag'>%s</p>"
            "<a href='%s'><img src='%s' alt='%s'></a><code>%s</code></div>"
            % (html.escape(term_id), html.escape(subject_zh), html.escape(note),
               path.name, path.name, html.escape(subject_zh), html.escape(prompt))
        )
    parts.append("</div></body></html>")
    (OUT / "index.html").write_text("".join(parts), encoding="utf-8")
    print("wrote", OUT / "index.html", "with", len(rows), "images")


if __name__ == "__main__":
    main()
