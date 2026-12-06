"""用 hanzi-writer-data 的 strokes 轮廓生成春联 SVG。

数据来源：hanzi-writer-data (chanind/hanzi-writer-data)，衍生自 Make Me a Hanzi，
最初提取自 Arphic Technology 字体。许可：Arphic Public License (APL)。
本目录 ARPHICPL.TXT 为许可原文；本脚本与输出 SVG 均为衍生作品，坐标未改动，
仅做缩放、翻转、排版与同色描边加粗。
"""
import json
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
URL = "https://cdn.jsdelivr.net/npm/hanzi-writer-data@2.0.1/{}.json"
CHARS = "万事如意天增岁月人增寿春满乾坤福满门"
UNIQUE = "".join(dict.fromkeys(CHARS))

data = {}
for ch in UNIQUE:
    with urllib.request.urlopen(URL.format(urllib.parse.quote(ch))) as resp:
        data[ch] = json.load(resp)

out = {
    "_source": "hanzi-writer-data (https://github.com/chanind/hanzi-writer-data)",
    "_license": "Arphic Public License (APL), see ARPHICPL.TXT in this directory",
    "_modification": "2026-12-05: fetched strokes/medians for 12 characters; coordinates unmodified",
    "chars": data,
}
(HERE / "chunlian-strokes.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8"
)

xs, ys = [], []
for ch, d in data.items():
    for stroke in d["medians"]:
        for x, y in stroke:
            xs.append(x)
            ys.append(y)
cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2

K = 0.050          # 1024 数据单位 -> SVG 像素；字形高约 45px
BOLD = 18          # 同色描边宽度（数据单位），约 0.9px 视觉加粗（轻量）
HX = [106, 206, 306, 406]                    # 横批四字中心 x（撑满横批）
HY = 60                                      # 横批字中心 y
VY = [156, 204, 252, 300, 348, 396, 444]     # 竖联七字中心 y（末字离纸底留 52px）
CENTER_Y_OFFSET = (1024 - cy) * K


def glyph(ch, center_x, center_y, cls="vtext"):
    tx = center_x - cx * K
    ty = center_y - CENTER_Y_OFFSET
    paths = "".join('<path d="%s"/>' % p for p in data[ch]["strokes"])
    return (
        '  <g class="%s" transform="translate(%.2f,%.2f) scale(%.4f,-%.4f) translate(0,-1024)">%s</g>'
        % (cls, tx, ty, K, K, paths)
    )


lines = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="桌上一副春联：横批万事如意，上联天增岁月人增寿，下联春满乾坤福满门">',
    "  <!-- 文字为 hanzi-writer-data 笔画轮廓烘焙的路径，APL 授权，见 ARPHICPL.TXT -->",
    "  <defs>",
    "    <style>",
    "      .vtext path, .htext path { fill: #2B2B2B; stroke: #2B2B2B; stroke-width: %d; stroke-linecap: round; stroke-linejoin: round; }" % BOLD,
    "    </style>",
    "  </defs>",
    "",
    "  <!-- 桌面投影：三纸平放，主体撑满画布 -->",
    '  <ellipse cx="256" cy="486" rx="220" ry="20" fill="#E7DED0" opacity="0.55"/>',
    "",
    "  <!-- 横批：万事如意（左起） -->",
    '  <rect x="24" y="16" width="464" height="88" rx="4" fill="#C4453B"/>',
    '  <rect x="29" y="21" width="454" height="78" rx="3" fill="none" stroke="#A8352D" stroke-width="2"/>',
]
for ch, x in zip("万事如意", HX):
    lines.append(glyph(ch, x, HY, "htext"))

lines += [
    "",
    "  <!-- 上联（左）：天增岁月人增寿。横批左起，故上联在左 -->",
    '  <rect x="24" y="120" width="120" height="376" rx="4" fill="#C4453B"/>',
    '  <rect x="29" y="125" width="110" height="366" rx="3" fill="none" stroke="#A8352D" stroke-width="2"/>',
]
for ch, y in zip("天增岁月人增寿", VY):
    lines.append(glyph(ch, 84, y))

lines += [
    "",
    "  <!-- 下联（右）：春满乾坤福满门 -->",
    '  <rect x="368" y="120" width="120" height="376" rx="4" fill="#C4453B"/>',
    '  <rect x="373" y="125" width="110" height="366" rx="3" fill="none" stroke="#A8352D" stroke-width="2"/>',
]
for ch, y in zip("春满乾坤福满门", VY):
    lines.append(glyph(ch, 428, y))

lines.append("</svg>")
(HERE / "chunlian.svg").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("wrote chunlian.svg, glyph center", round(cx), round(cy))
