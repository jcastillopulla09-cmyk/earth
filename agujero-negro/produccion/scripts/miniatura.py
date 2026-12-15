import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, out = sys.argv[1], sys.argv[2]
im = Image.open(src).convert("RGB")
W0, H0 = im.size
cw, ch = int(W0 / 1.15), int(W0 / 1.15 * 16 / 9)
x0, y0 = (W0 - cw) // 2, 150
im = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((1080, 1920), Image.LANCZOS)
# Degradado oscuro arriba para la tipografía.
grad = Image.new("L", (1, 1920))
for y in range(1920):
    a = max(0.0, 1 - y / 640) ** 1.4 * 200
    grad.putpixel((0, y), int(a))
dark = Image.new("RGB", (1080, 1920), (2, 3, 5))
im = Image.composite(dark, im, grad.resize((1080, 1920)))
fb = "/root/.fonts/Montserrat-ExtraBold.ttf"
fs = "/root/.fonts/Montserrat-SemiBold.ttf"
layer = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
d = ImageDraw.Draw(layer)
def centered(text, y, size, fill, font=fb, spacing=0):
    f = ImageFont.truetype(font, size)
    w = d.textlength(text, font=f) + spacing * (len(text) - 1)
    x = (1080 - w) / 2
    if spacing:
        for ch_ in text:
            d.text((x, y), ch_, font=f, fill=fill)
            x += d.textlength(ch_, font=f) + spacing
    else:
        d.text((x, y), text, font=f, fill=fill)
centered("EVENTO CERO · EP. 01", 150, 34, (245, 248, 255, 210), fs, spacing=6)
centered("YA NO PUEDES", 215, 118, (245, 248, 255, 255))
centered("VOLVER", 345, 190, (255, 213, 74, 255))
# Sombra suave bajo el texto.
shadow = layer.split()[3].filter(ImageFilter.GaussianBlur(14))
sh = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0)); sh.putalpha(shadow.point(lambda v: int(v * 0.85)))
im = im.convert("RGBA")
im.alpha_composite(sh)
im.alpha_composite(layer)
im.convert("RGB").save(out, quality=95)
