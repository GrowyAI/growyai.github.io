"""Generate flat-pastel images for a small batch of B-tier items.

Reads prompt_pastel straight from image-prompts.json (tier=B).
Credentials from Windows user env or process env. Secrets never printed.
Retry + delay so one transient error does not abort the batch.

Usage: python generate_tier_batch.py lichun::春饼春卷 xiazhi::蝉始鸣
"""

import base64
import json
import os
import sys
import time
import winreg
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "image-samples" / "batch-01"
PROMPTS = ROOT / "image-prompts.json"

ACCOUNT = "https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/"
MODEL = "@cf/black-forest-labs/flux-1-schnell"
RETRIES = 3
DELAY = 2.0

SLUG = {
    "饱满麦穗": "wheat-ears",
    "白露茶": "bailu-tea",
}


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


def main():
    keys = sys.argv[1:]
    if not keys:
        print("usage: python generate_tier_batch.py <id::subject> ...")
        return
    items = json.loads(PROMPTS.read_text(encoding="utf-8"))
    OUT.mkdir(parents=True, exist_ok=True)
    for key in keys:
        tid, _, subject = key.partition("::")
        item = next((x for x in items if x["id"] == tid and x["subject_zh"] == subject), None)
        if not item:
            print("SKIP not found:", key)
            continue
        if item["tier"] != "B":
            print("SKIP not tier B:", key)
            continue
        slug = SLUG.get(subject, subject)
        dest = OUT / ("%s-model.jpg" % slug)
        if dest.exists():
            print("SKIP exists:", dest.name)
            continue
        for attempt in range(1, RETRIES + 1):
            try:
                data = generate(item["prompt_pastel"])
                dest.write_bytes(data)
                print("OK", dest.name, len(data))
                break
            except Exception as e:
                print("RETRY %d/%d" % (attempt, RETRIES), type(e).__name__, str(e)[:200])
                if attempt < RETRIES:
                    time.sleep(DELAY * attempt)
        else:
            print("FAIL", key)
        time.sleep(DELAY)


if __name__ == "__main__":
    main()
