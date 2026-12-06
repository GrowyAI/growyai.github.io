"""Generate first-round image style samples via Cloudflare Workers AI.

Same scene (lichun: spring pancakes and fried spring rolls) x 4 styles.
Prompts are intentionally short for the first round.

Credentials are read from Windows user env (registry) or process env.
Secrets are never printed. Output: image-samples/*.jpg + index.html.
"""

import base64
import html
import json
import os
import winreg
from pathlib import Path

import requests

OUT = Path(__file__).resolve().parent / "image-samples"

ACCOUNT = "https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/"
MODEL = "@cf/black-forest-labs/flux-1-schnell"

SCENE = "spring pancakes and fried spring rolls on a plate"

STYLES = [
    ("flat", "极简平涂插画",
     "Minimalist flat illustration of %s, cream background, no text." % SCENE),
    ("ink", "水墨淡彩",
     "Ink wash illustration with soft color of %s, no text." % SCENE),
    ("line", "极简线描",
     "Minimalist line drawing of %s, cream background, no text." % SCENE),
    ("pastel", "扁平淡彩",
     "Flat illustration in soft pastel colors of %s, no text." % SCENE),
]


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
    resp.raise_for_status()
    payload = resp.json()
    if not payload.get("success"):
        raise RuntimeError(str(payload.get("errors"))[:300])
    return base64.b64decode(payload["result"]["image"])


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for slug, label, prompt in STYLES:
        path = OUT / (slug + ".jpg")
        if not path.exists():
            print("generating", slug, flush=True)
            path.write_bytes(generate(prompt))
        rows.append((slug, label, prompt, path))
        print("ready", slug, path.stat().st_size, "bytes", flush=True)

    parts = [
        "<!doctype html><html lang='zh'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width,initial-scale=1'>",
        "<title>节气配图 · 第一轮风格样图</title>",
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
        "<h1>节气配图 · 第一轮风格样图</h1>",
        "<p class='sub'>同一场景（立春·春饼春卷）× 4 种风格 · Cloudflare flux-1-schnell · 1024×1024 · 4 steps</p>",
        "<div class='grid'>",
    ]
    for slug, label, prompt, path in rows:
        parts.append(
            "<div class='card'><h2>%s</h2><img src='%s' alt='%s'><code>%s</code></div>"
            % (html.escape(label), slug + ".jpg", html.escape(label), html.escape(prompt))
        )
    parts.append("</div></body></html>")
    (OUT / "index.html").write_text("".join(parts), encoding="utf-8")
    print("wrote", OUT / "index.html")


if __name__ == "__main__":
    main()
