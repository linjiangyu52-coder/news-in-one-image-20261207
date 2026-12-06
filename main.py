#!/usr/bin/env python3
"""The Monday Page -- one-page newspaper image of Monday 7 December 2026.

Renders a 1024x1024 front page with PIL: one lead story, three stories
dated Monday 7 December 2026, a ticker of further Monday items, and a
clearly labelled weekend-background band for the big 4-6 December stories.
Every story names its source and its date on the page.

Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
The sandbox runs it with no network; if PIL or the fonts are missing it
falls back to the pre-rendered entry.png shipped beside this file.
"""

import os
import shutil
import sys

W, H = 1024, 1024

PAPER = (248, 243, 232)      # newsprint cream
PAPER_DK = (238, 231, 214)   # slightly darker cream for bands
INK = (24, 24, 24)
GREY = (92, 88, 80)
RED = (163, 18, 18)          # masthead accent / kickers
NAVY = (31, 58, 95)          # lead illustration panel
NAVY_LT = (64, 96, 140)
GOLD = (198, 154, 66)
RULE = (120, 112, 96)

SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def load_fonts():
    from PIL import ImageFont

    def f(path, size):
        try:
            return ImageFont.truetype(path, size)
        except Exception:
            return ImageFont.load_default()

    return {
        "mast": f(SERIF_B, 62),
        "mast_sub": f(SERIF_I, 19),
        "date": f(SANS_B, 15),
        "kicker": f(SANS_B, 14),
        "lead_head": f(SERIF_B, 46),
        "head": f(SERIF_B, 24),
        "body": f(SERIF, 18),
        "body_sm": f(SERIF, 15),
        "wk_head": f(SANS_B, 15),
        "wk_body": f(SERIF, 14),
        "src": f(SANS, 12),
        "src_sm": f(SANS, 11),
        "tick": f(SANS_B, 14),
        "tick_body": f(SANS, 14),
        "label": f(SANS_B, 14),
        "foot": f(SANS, 12),
    }


def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def para(draw, xy, text, font, max_w, leading, fill=INK):
    """Draw wrapped paragraph; returns the y just below the last line."""
    x, y = xy
    for line in wrap(draw, text, font, max_w):
        draw.text((x, y), line, font=font, fill=fill)
        y += leading
    return y


def rule(draw, x0, y, x1, w=1, fill=RULE):
    draw.line([(x0, y), (x1, y)], fill=fill, width=w)


def kicker(draw, x, y, text, fonts):
    draw.text((x, y), text, font=fonts["kicker"], fill=RED)
    return y + 22


# ---------------------------------------------------------------- pictograms
def pic_clock(draw, box, fonts):
    """Knesset dome + midnight clock, drawn in the lead panel."""
    x0, y0, x1, y1 = box
    # stars
    for sx, sy, r in [(x0 + 30, y0 + 26, 2), (x0 + 90, y0 + 14, 2),
                      (x0 + 150, y0 + 34, 2), (x0 + 210, y0 + 18, 2),
                      (x0 + 250, y0 + 44, 2), (x0 + 60, y0 + 58, 1)]:
        draw.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(240, 230, 200))
    # parliament silhouette
    bx, by = x0 + 18, y1 - 78
    draw.rectangle([bx, by + 34, bx + 210, by + 78], fill=(20, 38, 66))
    draw.rectangle([bx + 8, by + 22, bx + 202, by + 36], fill=(20, 38, 66))
    draw.pieslice([bx + 78, by - 6, bx + 132, by + 40], 180, 360,
                  fill=(20, 38, 66))
    for cx in range(bx + 22, bx + 200, 26):
        draw.line([(cx, by + 40), (cx, by + 74)], fill=NAVY_LT, width=4)
    # clock: white face, both hands at 12
    cx, cy, r = x1 - 62, y0 + 62, 46
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 246, 236),
                 outline=GOLD, width=4)
    for ang in range(0, 360, 30):
        import math
        a = math.radians(ang)
        x2 = cx + int(0.86 * r * math.sin(a))
        y2 = cy - int(0.86 * r * math.cos(a))
        draw.line([(cx, cy), (x2, y2)], fill=(200, 190, 160), width=1)
    draw.line([(cx, cy), (cx, cy - r + 12)], fill=INK, width=4)
    draw.line([(cx, cy), (cx, cy - r + 20)], fill=RED, width=3)
    draw.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=INK)
    label = "MIDNIGHT"
    d_lw = draw.textlength(label, font=fonts["src_sm"])
    draw.text((cx - d_lw / 2, cy + r + 6), label, font=fonts["src_sm"],
              fill=(240, 230, 200))


def pic_bondi(draw, box):
    x0, y0, x1, y1 = box
    draw.ellipse([x1 - 46, y0 + 6, x1 - 14, y0 + 38], fill=(232, 176, 74))
    draw.rectangle([x0, y0 + 40, x1, y1 - 8], fill=(96, 148, 188))
    for wy in (42, 50):
        for wx in range(x0 + 4, x1 - 10, 26):
            draw.arc([wx, y0 + wy, wx + 22, y0 + wy + 10], 180, 360,
                     fill=(250, 246, 236), width=3)
    # umbrella on the sand strip
    draw.rectangle([x0, y1 - 8, x1, y1], fill=(226, 208, 164))
    ux, uy = x0 + 34, y1 - 26
    draw.line([(ux, uy), (ux, uy + 18)], fill=(120, 80, 40), width=3)
    draw.pieslice([ux - 24, uy - 18, ux + 24, uy + 6], 180, 360, fill=RED)
    draw.pieslice([ux - 24, uy - 18, ux + 24, uy + 6], 180, 360,
                  outline=(255, 255, 255), width=2)


def pic_rain(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y1], fill=(208, 220, 232))
    cx, cy = (x0 + x1) // 2, y0 + 24
    for ox, oy, r in [(-34, 4, 18), (0, -6, 22), (34, 4, 18), (-14, 10, 17),
                      (16, 10, 17)]:
        draw.ellipse([cx + ox - r, cy + oy - r, cx + ox + r, cy + oy + r],
                     fill=(250, 250, 250))
    for rx in range(x0 + 16, x1 - 8, 24):
        draw.line([(rx, y0 + 46), (rx - 5, y0 + 56)], fill=NAVY, width=3)


def pic_exam(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle([x0, y0, x1, y1], fill=(233, 226, 205))
    px0, py0, px1, py1 = x0 + 26, y0 + 10, x1 - 52, y1 - 10
    draw.rectangle([px0, py0, px1, py1], fill=(255, 255, 255),
                   outline=GREY, width=2)
    for ly in range(py0 + 16, py1 - 8, 14):
        draw.line([(px0 + 8, ly), (px1 - 8, ly)], fill=(180, 175, 160), width=2)
    draw.line([(px0 + 8, py0 + 16), (px1 - 8, py0 + 16)], fill=RED, width=2)
    # pencil, diagonal
    draw.line([(px1 + 8, py1 - 6), (px1 + 30, py0 + 16)], fill=(232, 176, 74),
              width=7)
    draw.polygon([(px1 + 30, py0 + 16), (px1 + 38, py0 + 26),
                  (px1 + 26, py0 + 28)], fill=(240, 220, 190))


def mini_icon(draw, kind, box):
    """Tiny 34x34 pictogram for a weekend-background item."""
    x0, y0, x1, y1 = box
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    if kind == "scales":  # execution / justice
        draw.line([(cx, y0 + 4), (cx, y1 - 6)], fill=NAVY, width=3)
        draw.line([(x0 + 4, y0 + 8), (x1 - 4, y0 + 8)], fill=NAVY, width=3)
        for sx in (x0 + 8, x1 - 8):
            draw.line([(sx, y0 + 8), (sx, y0 + 18)], fill=NAVY, width=2)
            draw.arc([sx - 8, y0 + 16, sx + 8, y0 + 28], 0, 180, fill=NAVY,
                     width=2)
        draw.rectangle([cx - 8, y1 - 6, cx + 8, y1 - 2], fill=NAVY)
    elif kind == "drum":  # Gambia marble vote
        draw.ellipse([x0 + 6, y0 + 12, x1 - 6, y0 + 26], fill=(120, 90, 60))
        draw.rectangle([x0 + 6, y0 + 18, x1 - 6, y1 - 6], fill=(150, 116, 78))
        draw.ellipse([cx - 5, y0 + 2, cx + 5, y0 + 12], fill=RED)
        draw.ellipse([cx - 12, y0 + 6, cx - 4, y0 + 14], fill=NAVY)
    elif kind == "pin":  # Gaza strike
        draw.ellipse([cx - 9, y0 + 4, cx + 9, y0 + 22], fill=RED)
        draw.polygon([(cx - 9, y0 + 18), (cx + 9, y0 + 18), (cx, y1 - 4)],
                     fill=RED)
        draw.ellipse([cx - 3, y0 + 10, cx + 3, y0 + 16], fill=PAPER)
    elif kind == "tanker":  # Hormuz
        draw.rectangle([x0 + 4, y0 + 16, x1 - 4, y0 + 26], fill=(90, 60, 50))
        draw.rectangle([x0 + 12, y0 + 8, x0 + 22, y0 + 16], fill=(90, 60, 50))
        for wx in range(x0 + 2, x1 - 4, 12):
            draw.arc([wx, y0 + 26, wx + 10, y0 + 32], 180, 360,
                     fill=NAVY, width=2)
    elif kind == "columns":  # Rome
        for px in (x0 + 8, cx - 2, x1 - 12):
            draw.rectangle([px, y0 + 10, px + 4, y1 - 6], fill=NAVY)
        draw.rectangle([x0 + 4, y0 + 4, x1 - 4, y0 + 10], fill=NAVY)
        draw.rectangle([x0 + 4, y1 - 6, x1 - 4, y1 - 2], fill=NAVY)
    elif kind == "radar":  # MI6
        draw.ellipse([x0 + 4, y0 + 6, x1 - 4, y1 - 6], outline=NAVY, width=2)
        draw.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], outline=NAVY, width=2)
        draw.line([(cx, cy), (x1 - 6, y0 + 8)], fill=RED, width=2)
        draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=RED)


# ------------------------------------------------------------------- content
LEAD = {
    "kicker": "ISRAEL  ·  THE CLOCK RUNS OUT AT MIDNIGHT",
    "headline": "Midnight decides\nNetanyahu's fate",
    "body": ("Opposition leader Gadi Eisenkot has until midnight tonight \u2014 "
             "the first minute of Monday \u2014 to tell President Isaac Herzog "
             "he has a coalition, or ask for two more weeks. At midday on "
             "Sunday he was still short of the 61 Knesset seats a majority "
             "needs, after 28 days of talks since the 27 October election."),
    "source": "Sources: AP · Reuters, 6 Dec 2026 \u2014 deadline 00:00 Mon 7 Dec, Israel time",
}

MONDAY = [
    {
        "kicker": "AUSTRALIA  ·  SYDNEY",
        "headline": "Arrest at Bondi before shooting anniversary",
        "body": ("Police arrested a man at Bondi Beach ahead of an event "
                 "marking the shooting's anniversary, almost a year on."),
        "source": "Australian police reports \u2014 7 Dec 2026",
        "pic": pic_bondi,
    },
    {
        "kicker": "JAPAN  ·  WEATHER",
        "headline": "Heavy rain soaks western Japan",
        "body": ("Unusually heavy rain hit western Japan, with unstable "
                 "conditions likely to continue, forecasters said."),
        "source": "Japan Meteorological Agency \u2014 7 Dec 2026",
        "pic": pic_rain,
    },
    {
        "kicker": "MALAYSIA  ·  IPOH",
        "headline": "Three teachers charged over exam leak",
        "body": ("Three teachers are to be charged in Ipoh today over the "
                 "2026 SPM paper leak; re-sits run 11\u201318 Jan 2027."),
        "source": "Malaysian court reports \u2014 7 Dec 2026",
        "pic": pic_exam,
    },
]

TICKER = ("ALSO TODAY  ·  New Zealand: Labour wins a second election "
          "recount as government talks drag on; acting PM Luxon takes the "
          "finance portfolio from 9 Dec  ·  Gambia: count nearly done "
          "\u2014 official result expected overnight")

WEEKEND = [
    ("scales", "First US military execution in 65 years",
     "The Army executed Fort Hood gunman Nidal Hasan by firing squad; "
     "dead at 1:17 p.m.",
     "US Army · CNN \u2014 5 Dec 2026"),
    ("drum", "Barrow closes on a third term",
     "Barrow led with half the vote as the Gambia count passed "
     "two-thirds; no winner yet.",
     "IEC · Alkamba Times \u2014 6 Dec 2026"),
    ("pin", "Israel says Gaza strike killed Hamas chief",
     "Israel said a 6 Dec Gaza City strike killed Hamas military chief "
     "Nafez Sabih.",
     "AP \u2014 6 Dec 2026"),
    ("tanker", "Iran claims five tankers burned in Hormuz",
     "Iran's Guard navy said five tankers caught fire in the Strait of "
     "Hormuz on 5 Dec.",
     "IRGC reports \u2014 5 Dec 2026"),
    ("columns", "Le Pen meets Meloni in Rome",
     "Le Pen met Meloni in Rome on Sunday and addressed the Brothers of "
     "Italy festival.",
     "Reuters \u2014 6 Dec 2026"),
    ("radar", "MI6 chief: Russia has lost 600,000 troops",
     "MI6 chief Metreweli told the Doha Forum Russia has lost 600,000+ "
     "troops in Ukraine.",
     "Doha Forum \u2014 5\u20136 Dec 2026"),
]


# ------------------------------------------------------------------- render
def render():
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    F = load_fonts()

    # outer double border
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=2)
    d.rectangle([16, 16, W - 17, H - 17], outline=RULE, width=1)

    # ---- masthead
    title = "THE MONDAY PAGE"
    tw = d.textlength(title, font=F["mast"])
    d.text(((W - tw) / 2, 22), title, font=F["mast"], fill=INK)
    sub = "The world in one page"
    sw = d.textlength(sub, font=F["mast_sub"])
    d.text(((W - sw) / 2, 92), sub, font=F["mast_sub"], fill=GREY)
    rule(d, 28, 122, W - 28, 2, INK)
    d.text((28, 130), "MONDAY, 7 DECEMBER 2026", font=F["date"], fill=INK)
    right = "ONE PAGE  ·  ONE DAY  ·  MORNING EDITION"
    d.text((W - 28 - d.textlength(right, font=F["date"]), 130), right,
           font=F["date"], fill=INK)
    rule(d, 28, 152, W - 28, 1)

    # ---- lead story
    lx, ly, lw = 28, 162, 640
    y = kicker(d, lx, ly + 4, LEAD["kicker"], F)
    y = para(d, (lx, y), LEAD["headline"], F["lead_head"], lw, 50)
    y = para(d, (lx, y + 6), LEAD["body"], F["body"], lw, 24)
    d.text((lx, y + 8), LEAD["source"], font=F["src"], fill=GREY)
    # lead illustration panel
    px0, py0, px1, py1 = 692, 162, 996, 398
    d.rectangle([px0, py0, px1, py1], fill=NAVY)
    d.rectangle([px0, py0, px1, py1], outline=INK, width=2)
    pic_clock(d, (px0, py0, px1, py1), F)
    d.text((px0 + 14, py1 - 30), "THE KNESSET AT MIDNIGHT",
           font=F["label"], fill=(240, 230, 200))
    rule(d, 28, 412, W - 28, 2, INK)

    # ---- ticker (wrapped to two lines so it never runs off the page)
    d.rectangle([28, 420, W - 28, 464], fill=PAPER_DK)
    ty = 426
    for line in wrap(d, TICKER, F["tick_body"], W - 72):
        d.text((36, ty), line, font=F["tick_body"], fill=INK)
        ty += 18
    rule(d, 28, 472, W - 28, 1)

    # ---- Monday row: three cards
    cy0, cy1 = 474, 694
    cw = (W - 56 - 2 * 16) // 3
    for i, story in enumerate(MONDAY):
        x0 = 28 + i * (cw + 16)
        x1 = x0 + cw
        d.rectangle([x0, cy0, x1, cy1], outline=RULE, width=1)
        # pictogram band
        story["pic"](d, (x0 + 1, cy0 + 1, x1 - 1, cy0 + 60))
        d.line([(x0, cy0 + 60), (x1, cy0 + 60)], fill=RULE, width=1)
        y = kicker(d, x0 + 12, cy0 + 68, story["kicker"], F)
        y = para(d, (x0 + 12, y), story["headline"], F["head"],
                 cw - 24, 27)
        y = para(d, (x0 + 12, y + 4), story["body"], F["body_sm"],
                 cw - 24, 18)
        d.text((x0 + 12, cy1 - 16), story["source"], font=F["src_sm"],
               fill=GREY)

    # ---- weekend background band
    by0 = 702
    d.rectangle([28, by0, W - 28, by0 + 26], fill=INK)
    d.text((38, by0 + 5),
           "THE WEEKEND  ·  BACKGROUND \u2014 FIRST REPORTED 4\u20136 DECEMBER 2026",
           font=F["label"], fill=PAPER)
    wy0, wy1 = by0 + 38, 950
    cell_w = (W - 56 - 2 * 16) // 3
    cell_h = (wy1 - wy0 - 12) // 2
    for i, (kind, head, body, src) in enumerate(WEEKEND):
        cx0 = 28 + (i % 3) * (cell_w + 16)
        cy = wy0 + (i // 3) * (cell_h + 12)
        d.rectangle([cx0, cy, cx0 + cell_w, cy + cell_h], outline=RULE, width=1)
        mini_icon(d, kind, (cx0 + cell_w - 46, cy + 8, cx0 + cell_w - 12, cy + 42))
        y = para(d, (cx0 + 10, cy + 8), head, F["wk_head"], cell_w - 56, 18)
        para(d, (cx0 + 10, cy + 46), body, F["wk_body"], cell_w - 20, 17)
        d.text((cx0 + 10, cy + cell_h - 18), src, font=F["src_sm"], fill=GREY)

    # ---- footer
    rule(d, 28, 960, W - 28, 1)
    foot = ("All stories sourced and dated on this page  ·  Made Monday "
            "7 Dec 2026 (00:30 CST)  ·  The Monday Page")
    fw = d.textlength(foot, font=F["foot"])
    d.text(((W - fw) / 2, 970), foot, font=F["foot"], fill=GREY)
    return img


def fallback_copy(out_path):
    """No PIL/fonts: ship the pre-rendered page instead."""
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.exists(src):
        raise RuntimeError("PIL unavailable and no bundled entry.png")
    shutil.copyfile(src, out_path)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.png")
    try:
        img = render()
    except Exception as exc:  # sandbox without PIL/fonts
        print("render failed (%s); using bundled entry.png" % exc,
              file=sys.stderr)
        fallback_copy(out_path)
    else:
        img.save(out_path, "PNG", optimize=True)
    size = os.path.getsize(out_path)
    print("wrote %s (%d bytes)" % (out_path, size))
    assert size <= 1048576, "entry.png over the 1 MiB cap"
    return 0


if __name__ == "__main__":
    sys.exit(main())
