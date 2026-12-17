#!/usr/bin/env python3
"""Generate assets/print.png and assets/demo.gif (PIL) mirroring the UI:
dark premium dashboard, silver-blue palette, circular film cans as hero."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from arquivo_cinema.core import analyze, demo_films

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(__file__), "..")
BG = (7, 12, 22)
PANEL = (22, 35, 58)
LINE = (80, 110, 155)
INK = (234, 242, 255)
MUT = (147, 167, 196)
SILVER = (199, 214, 238)
BLUE = (87, 200, 255)
COLORS = {"critical": (255, 93, 115), "high": (255, 180, 84),
          "moderate": (87, 200, 255), "low": (110, 231, 200)}


def font(size, bold=False):
    names = ["DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for base in ["/usr/share/fonts/truetype/dejavu/", "/usr/share/fonts/"]:
        for name in names:
            path = base + name
            if os.path.exists(path):
                return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def draw_can(d, cx, cy, r, label=None, label_color=(10, 20, 36)):
    for i in range(24):  # brushed-silver segments
        shade = 150 + int(70 * abs(((i % 12) - 6) / 6))
        d.pieslice([cx - r, cy - r, cx + r, cy + r], i * 15, i * 15 + 15,
                   fill=(shade - 30, shade - 8, shade + 22))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(10, 16, 29), width=3)
    d.ellipse([cx - r * 0.62, cy - r * 0.62, cx + r * 0.62, cy + r * 0.62],
              outline=(95, 120, 158), width=2)
    hole = r * 0.30
    d.ellipse([cx - hole, cy - hole, cx + hole, cy + hole],
              fill=(10, 16, 29), outline=(143, 180, 232), width=2)
    if label:
        f = font(max(13, int(r * 0.42)), bold=True)
        d.text((cx, cy), label, font=f, fill=INK, anchor="mm")


def frame(summary, highlight=None, width=1280, height=800):
    img = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(img)
    d.ellipse([width - 560, -320, width + 220, 300], fill=(24, 48, 84))
    draw_can(d, 78, 72, 34)
    d.text((132, 46), "ARA 1342 · Classic Cinema Archive", font=font(34, True), fill=INK)
    d.text((132, 90), "Preservation risk, completeness and duplicates — fully local",
           font=font(17), fill=MUT)
    for i, lang in enumerate(["EN", "PT", "ES"]):
        x = width - 250 + i * 72
        d.rounded_rectangle([x, 44, x + 60, 84], 20,
                            fill=SILVER if lang == "EN" else PANEL, outline=LINE)
        d.text((x + 30, 64), lang, font=font(16, True),
               fill=(10, 20, 36) if lang == "EN" else MUT, anchor="mm")
    stats = [(str(summary["count"]), "films in the archive"),
             (str(summary["avg_risk"]), "average preservation risk"),
             (f"{summary['avg_completeness_pct']}%", "metadata completeness"),
             (f"{summary['digitized_pct']}%", "digitized prints")]
    for i, (value, label) in enumerate(stats):
        x = 44 + i * 302
        d.rounded_rectangle([x, 140, x + 282, 238], 20, fill=PANEL, outline=LINE)
        d.text((x + 22, 156), value, font=font(42, True), fill=SILVER)
        d.text((x + 22, 210), label, font=font(15), fill=MUT)
    d.text((44, 262), "The shelf — film cans by risk", font=font(21, True), fill=INK)
    for i, film in enumerate(summary["films"]):
        col, row = i % 4, i // 4
        x, y = 44 + col * 302, 300 + row * 238
        outline = BLUE if highlight == i else LINE
        d.rounded_rectangle([x, y, x + 282, y + 218], 22, fill=PANEL,
                            outline=outline, width=3 if highlight == i else 1)
        draw_can(d, x + 141, y + 66, 46, label=str(film["risk"]))
        d.text((x + 141, y + 128), film["title"], font=font(17, True),
               fill=INK, anchor="mm")
        d.text((x + 141, y + 152),
               f"{film['year']} · {film['format']} · {film['condition']}",
               font=font(14), fill=MUT, anchor="mm")
        color = COLORS[film["risk_level"]]
        d.rounded_rectangle([x + 66, y + 168, x + 216, y + 196], 14, outline=color)
        d.text((x + 141, y + 182), f"risk {film['risk']} · {film['risk_level']}",
               font=font(13, True), fill=color, anchor="mm")
    return img


def main():
    summary = analyze(demo_films())
    assets = os.path.join(ROOT, "assets")
    os.makedirs(assets, exist_ok=True)
    frame(summary).save(os.path.join(assets, "print.png"))
    frames = [frame(summary, highlight=i % len(summary["films"]))
              .resize((960, 600)) for i in range(12)]
    frames[0].save(os.path.join(assets, "demo.gif"), save_all=True,
                   append_images=frames[1:], duration=420, loop=0)
    print("wrote assets/print.png and assets/demo.gif")


if __name__ == "__main__":
    main()
