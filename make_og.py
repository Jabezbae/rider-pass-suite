#!/usr/bin/env python3
"""Compose the 1200x630 Open Graph cover for the rider-pass 5-app showcase."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = Path(__file__).resolve().parent
FONT_DIR = "/workspace/work/traffic-fault-analyzer-og-assets/fonts/"
THUMBS = HERE / "thumbs"
OUT = THUMBS / "og-cover.png"

W, H = 1200, 630
S = 2  # supersampling
SW, SH = W * S, H * S


def F(weight, size):
    return ImageFont.truetype(f"{FONT_DIR}Pretendard-{weight}.otf", int(round(size * S)))


def sc(v):
    return int(round(v * S))


# ── background ────────────────────────────────────────────────
def make_bg():
    bg = Image.new("RGB", (SW, SH), (7, 13, 27))
    d = ImageDraw.Draw(bg)
    top = (10, 18, 38)
    bot = (5, 10, 21)
    for y in range(SH):
        t = y / max(1, SH - 1)
        c = tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (SW, y)], fill=c)

    glow = Image.new("RGB", (SW, SH), (0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([sc(-260), sc(-320), sc(560), sc(300)], fill=(47, 107, 255))
    gd.ellipse([sc(780), sc(-260), sc(1520), sc(330)], fill=(16, 185, 129))
    gd.ellipse([sc(520), sc(380), sc(1300), sc(920)], fill=(30, 64, 175))
    glow = glow.filter(ImageFilter.GaussianBlur(sc(130)))
    bg = Image.blend(bg, Image.blend(bg, glow, 0.55), 0.42)
    return bg


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, size[0] - 1, size[1] - 1], radius=radius, fill=255)
    return m


bg = make_bg()
canvas = bg.convert("RGBA")

# ── header text ───────────────────────────────────────────────
d = ImageDraw.Draw(canvas)

# eyebrow
eyebrow = "RIDER PASS & DELIVERY SUITE  ·  RELATIONSHIP SAMPLE DEMO"
d.text((sc(64), sc(34)), eyebrow, font=F("SemiBold", 14), fill=(126, 151, 191))

# title line 1
title1 = "라이더 패스 & 배달 플랫폼"
d.text((sc(62), sc(56)), title1, font=F("ExtraBold", 54), fill=(255, 255, 255))

# title line 2 with gradient (blue -> teal)
title2 = "5종 시연 세트"
t2_font = F("Black", 56)
t2_w = int(d.textlength(title2, font=t2_font)) + sc(8)
t2_h = sc(84)
mask = Image.new("L", (t2_w, t2_h), 0)
ImageDraw.Draw(mask).text((0, 0), title2, font=t2_font, fill=255)
grad = Image.new("RGB", (t2_w, t2_h), (0, 0, 0))
gp = grad.load()
for x in range(t2_w):
    t = x / max(1, t2_w - 1)
    r = int(127 + (94 - 127) * t)
    g = int(178 + (234 - 178) * t)
    b = int(255 + (212 - 255) * t)
    for y in range(t2_h):
        gp[x, y] = (r, g, b)
canvas.paste(grad, (sc(62), sc(120)), mask)
d = ImageDraw.Draw(canvas)

# subtitle
subtitle = "자격·조직 관리 3종 + 배달·배차 2종  ·  ‘운행 적격’일 때만 출근·콜 수락·배차가 켜지는 구조"
d.text((sc(64), sc(204)), subtitle, font=F("Medium", 21), fill=(183, 198, 222))

# badge chip (top-right)
chip_txt = "관계자 샘플 체험용 · 가상 시연 데이터"
cf = F("Bold", 15)
tw = int(d.textlength(chip_txt, font=cf))
cw = tw + sc(42)
ch = sc(34)
cx = sc(1136) - cw
cy = sc(38)
chip = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
cd = ImageDraw.Draw(chip)
cd.rounded_rectangle([0, 0, cw - 1, ch - 1], radius=ch // 2, fill=(16, 185, 129, 40), outline=(52, 211, 153, 120), width=sc(1.4))
cd.ellipse([sc(14), ch // 2 - sc(4), sc(22), ch // 2 + sc(4)], fill=(52, 211, 153, 255))
cd.text((sc(30), ch // 2 - sc(10)), chip_txt, font=cf, fill=(140, 240, 200, 255))
canvas.alpha_composite(chip, (cx, cy))
d = ImageDraw.Draw(canvas)

# ── 5 thumbnails ──────────────────────────────────────────────
names = [
    "01-rider-pass-rider.png",
    "02-rider-pass-admin.png",
    "03-rider-pass-branch.png",
    "04-delivery-rider.png",
    "05-delivery-dispatch.png",
]
card_w = 190
card_h = round(card_w * 760 / 430)  # 336
gap = (1136 - 64 - 5 * card_w) / 4  # 30.5
card_y = 242
pad = 6
badge_colors = [(11, 95, 255), (11, 95, 255), (11, 95, 255), (217, 119, 6), (217, 119, 6)]

# shadow layer
shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
sd = ImageDraw.Draw(shadow)
for i in range(5):
    x = 64 + i * (card_w + gap)
    sd.rounded_rectangle([sc(x + 2), sc(card_y + 12), sc(x + card_w - 2), sc(card_y + card_h + 12)], radius=sc(18), fill=(0, 0, 0, 165))
shadow = shadow.filter(ImageFilter.GaussianBlur(sc(12)))
canvas = Image.alpha_composite(canvas, shadow)
d = ImageDraw.Draw(canvas)

for i, name in enumerate(names):
    x = 64 + i * (card_w + gap)
    # white card
    d.rounded_rectangle(
        [sc(x), sc(card_y), sc(x + card_w), sc(card_y + card_h)],
        radius=sc(16), fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=sc(1),
    )
    # thumbnail with rounded corners
    th = Image.open(THUMBS / name).convert("RGB")
    tw_px, th_px = sc(card_w - pad * 2), sc(card_h - pad * 2)
    th = th.resize((tw_px, th_px), Image.LANCZOS)
    m = rounded_mask((tw_px, th_px), sc(12))
    canvas.paste(th, (sc(x + pad), sc(card_y + pad)), m)
    d = ImageDraw.Draw(canvas)
    # number badge
    bw = sc(34)
    bx = sc(x + 12)
    by = sc(card_y + 12)
    col = badge_colors[i]
    d.rounded_rectangle([bx, by, bx + bw, by + bw], radius=sc(9), fill=col + (255,))
    num = f"{i+1:02d}"
    nf = F("ExtraBold", 14)
    nw = d.textlength(num, font=nf)
    d.text((bx + (bw - nw) / 2, by + sc(7)), num, font=nf, fill=(255, 255, 255, 255))

# ── footer legend ─────────────────────────────────────────────
fy = sc(590)
d = ImageDraw.Draw(canvas)
ff = F("Bold", 14)
d.ellipse([sc(64), fy + sc(5), sc(74), fy + sc(15)], fill=(47, 107, 255, 255))
d.text((sc(82), fy), "01–03  트랙 A · 자격·조직 관리 3종 (라이더 · 시·군 지사장 · 시·도 지회장)", font=ff, fill=(167, 186, 214, 255))
d.ellipse([sc(683), fy + sc(5), sc(693), fy + sc(15)], fill=(245, 158, 11, 255))
d.text((sc(701), fy), "04–05  트랙 B · 배달·배차 2종", font=ff, fill=(167, 186, 214, 255))
url = "jabezbae.github.io/rider-pass-suite"
uf = F("SemiBold", 14)
uw = d.textlength(url, font=uf)
d.text((sc(1136) - uw, fy), url, font=uf, fill=(126, 151, 191, 255))

out = canvas.convert("RGB").resize((W, H), Image.LANCZOS)
out.save(OUT, optimize=True)
print("saved", OUT, out.size)
