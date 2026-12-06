"""按 v6 原始长宽比生成撑满画布的春联 SVG。

原始几何取自 batch-01/chunlian-white.html（v6 定版）：
  横批 212x62、竖联 62x304、字 scale 0.034、strokes 加粗 60。
本次只把横批宽度、竖联长度拉到最大，各自保持 v6 的长宽比不改变。
笔画数据来自 hanzi-writer-data，APL 授权，见 ARPHICPL.TXT。
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STROKES = HERE.parent / "batch-01" / "chunlian-strokes.json"

data = json.loads(STROKES.read_text(encoding="utf-8"))["chars"]

xs, ys = [], []
for item in data.values():
    for stroke in item["medians"]:
        for px, py in stroke:
            xs.append(px)
            ys.append(py)
CX, CY = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2

# v6 部件的宽高比
H_RATIO = 212 / 62   # 3.419
V_RATIO = 304 / 62   # 4.903

# 版面参数：横批宽度、竖联长度拉到最大，间距与边距压到最小
HX, HY, HW = 16, 8, 480
HH = HW / H_RATIO          # 140.4
VGAP = 12
VY0, VL = HY + HH + VGAP, 344
VW = VL / V_RATIO          # 70.2
VB = VY0 + VL
LX = 70
RX = 512 - 70 - VW

# 字形缩放：横批按横批高度，竖联按竖联宽度，保持 v6 的字/纸比例
KH = (HH / 62) * 0.034
KV = (VW / 62) * 0.034
SW = 60  # 笔画数据单位；视觉粗细随 K 自动等比，与 v6 一致


def row_rect(x, y, w, h, inner=4):
    return [
        '  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="4" fill="#C4453B"/>'
        % (x, y, w, h),
        '  <rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" rx="3" fill="none" stroke="#A8352D" stroke-width="2"/>'
        % (x + inner, y + inner, w - 2 * inner, h - 2 * inner),
    ]


def glyph(ch, gx, gy, k, cls):
    tx = gx - CX * k
    ty = gy - (1024 - CY) * k
    paths = "".join('<path d="%s"/>' % p for p in data[ch]["strokes"])
    return (
        '  <g class="%s" transform="translate(%.2f,%.2f) scale(%.4f,-%.4f) translate(0,-1024)">%s</g>'
        % (cls, tx, ty, k, k, paths)
    )


o = [
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="桌上一副春联：横批万事如意，上联天增岁月人增寿，下联春满乾坤福满门">',
    "  <!-- 文字为 hanzi-writer-data 笔画轮廓烘焙的路径，APL 授权，见 ARPHICPL.TXT -->",
    "  <defs>",
    "    <style>",
    "      .vtext path, .htext path { fill: #2B2B2B; stroke: #2B2B2B; stroke-width: %s; stroke-linecap: round; stroke-linejoin: round; }" % SW,
    "    </style>",
    "  </defs>",
    "",
    "  <!-- 桌面投影 -->",
    '  <ellipse cx="256" cy="504" rx="220" ry="8" fill="#E7DED0" opacity="0.55"/>',
    "",
    "  <!-- 横批：万事如意（左起） -->",
]
o += row_rect(HX, HY, HW, HH)
H_CENTERS = [HX + HW * (i + 0.5) / 4 for i in range(4)]
for ch, gx in zip("万事如意", H_CENTERS):
    o.append(glyph(ch, gx, HY + HH * 0.44, KH, "htext"))

o += ["", "  <!-- 上联（左）：天增岁月人增寿 -->"]
o += row_rect(LX, VY0, VW, VL)
VY = [VY0 + VL * (i + 0.5) / 7 for i in range(7)]
for ch, gy in zip("天增岁月人增寿", VY):
    o.append(glyph(ch, LX + VW / 2, gy, KV, "vtext"))

o += ["", "  <!-- 下联（右）：春满乾坤福满门 -->"]
o += row_rect(RX, VY0, VW, VL)
for ch, gy in zip("春满乾坤福满门", VY):
    o.append(glyph(ch, RX + VW / 2, gy, KV, "vtext"))

o.append("</svg>")
(HERE / "chunlian.svg").write_text("\n".join(o) + "\n", encoding="utf-8")
print(
    "wrote chunlian.svg  横批 %.1fx%.1f (%.3f:1)  竖联 %.1fx%.1f (1:%.3f)  stroke=%s"
    % (HW, HH, H_RATIO, VW, VL, V_RATIO, SW)
)
