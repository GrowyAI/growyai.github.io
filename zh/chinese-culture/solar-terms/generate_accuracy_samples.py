"""Generate round-2 accuracy samples via Cloudflare Workers AI.

Reads prompts straight from image-prompts.json so the tested prompt is exactly
the prompt that will be used in production. Targets: 青团 (baseline, user
approved description) and 春联 (text exception, antithetical couplet).

Credentials are read from Windows user env (registry) or process env.
Secrets are never printed. Output: image-samples/accuracy/*.jpg + index.html.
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
OUT = ROOT / "image-samples" / "accuracy"
PROMPTS = ROOT / "image-prompts.json"

ACCOUNT = "https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/"
MODEL = "@cf/black-forest-labs/flux-1-schnell"

# (id, subject_zh, output slug)
TARGETS = [
    ("qingming", "青团", "qingming-qingtuan"),
    ("xiaohan", "春联", "xiaohan-chunlian"),
]
STYLES = [("flat", "极简平涂"), ("pastel", "扁平淡彩")]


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
    if "," in image[:40] and image.startswith("data:"):
        image = image.split(",", 1)[1]
    return base64.b64decode(image)


def main():
    items = json.loads(PROMPTS.read_text(encoding="utf-8"))
    index = {(x["id"], x["subject_zh"]): x for x in items}
    OUT.mkdir(parents=True, exist_ok=True)

    rows = []
    for term_id, subject_zh, slug in TARGETS:
        item = index[(term_id, subject_zh)]
        for style, label in STYLES:
            prompt = item["prompt_" + style]
            path = OUT / (slug + "-" + style + ".jpg")
            if not path.exists():
                print("generating", slug, style, flush=True)
                path.write_bytes(generate(prompt))
            rows.append((label, term_id, subject_zh, prompt, path))
            print("ready", path.name, path.stat().st_size, "bytes", flush=True)

    parts = [
        "<!doctype html><html lang='zh'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>节气配图 · 准确度复测</title>",
        "<style>",
        "body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;",
        "max-width:1100px;margin:0 auto;padding:24px;background:#faf9f6;color:#333}",
        "h1{font-size:22px;margin:0 0 6px}.sub{color:#777;font-size:14px;margin:0 0 20px}",
        ".grid{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}",
        ".card{background:#fff;border:1px solid #e8e6e0;border-radius:10px;padding:12px}",
        ".card h2{font-size:16px;margin:0 0 8px}",
        "img{width:100%;aspect-ratio:1;object-fit:cover;border-radius:6px;background:#f0eee9}",
        "code{display:block;font-size:11px;color:#666;line-height:1.5;margin-top:8px;",
        "word-break:break-word;white-space:pre-wrap;font-family:ui-monospace,monospace}",
        "@media(max-width:700px){.grid{grid-template-columns:1fr}}",
        "</style></head><body>",
        "<h1>节气配图 · 准确度复测</h1>",
        "<p class='sub'>青团（容器+桌面基准）· 春联（文字例外） × 2 种风格 · Cloudflare flux-1-schnell · 1024×1024 · 4 steps</p>",
        "<div class='grid'>",
    ]
    for label, term_id, subject_zh, prompt, path in rows:
        parts.append(
            "<div class='card'><h2>%s · %s %s</h2><img src='%s' alt='%s'><code>%s</code></div>"
            % (html.escape(term_id), html.escape(subject_zh), html.escape(label),
               path.name, html.escape(subject_zh + " " + label), html.escape(prompt))
        )
    parts.append("</div></body></html>")
    (OUT / "index.html").write_text("".join(parts), encoding="utf-8")
    print("wrote", OUT / "index.html")


if __name__ == "__main__":
    main()
