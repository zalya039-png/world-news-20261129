#!/usr/bin/env python3
"""Draw the news-image-20261129 entry: one 1024x1024 newspaper-style
infographic summing up the world news of Sunday 29 November 2026.

Everything is drawn with plain PIL shapes (no photos, no network):
a masthead, a date line, ten story panels in a 2x5 grid, each with a
small flat icon, a location label, a bold headline and a one-line
summary, and a footer strip with three more items. With ten stories
the panels are a little shallower than a four-row day's: the icon and
location sit on one header line and the text runs the panel's full
width, and each row is exactly as tall as its taller panel needs.
Run:  python3 draw.py  ->  entry.png
"""

import math

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

# Palette: deep newspaper navy, warm gold rules, soft paper-white text.
BG = (10, 24, 43)
PANEL = (19, 40, 66)
PANEL_EDGE = (52, 84, 122)
GOLD = (232, 184, 75)
PAPER = (242, 245, 248)
MUTED = (159, 179, 200)
SOFT = (188, 202, 218)
RED = (214, 84, 74)
TEAL = (84, 178, 166)
SKY = (96, 150, 205)


def font(name, size):
    return ImageFont.truetype(f"{FONT_DIR}/{name}", size)


F_MASTHEAD = font("DejaVuSans-Bold.ttf", 58)
F_DATE = font("DejaVuSans-Bold.ttf", 30)
F_LOC = font("DejaVuSans-Bold.ttf", 20)
F_HEAD = font("DejaVuSans-Bold.ttf", 20)
F_SUM = font("DejaVuSans.ttf", 18)
F_FOOT = font("DejaVuSans.ttf", 19)
F_FOOT_B = font("DejaVuSans-Bold.ttf", 19)

HEAD_LH = 24   # headline line height
SUM_LH = 22    # summary line height
ICON = 40      # icon box side in the panel header


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap against pixel width."""
    lines, cur = [], ""
    for word in text.split():
        trial = word if not cur else cur + " " + word
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- icons
# Each icon draws inside the box (x, y, s): top-left corner and side length.

def icon_ballot(d, x, y, s):
    """A ballot box with a paper slip going into the slot."""
    d.rectangle([x + 11, y + 2, x + s - 11, y + 13], fill=PAPER)
    d.rectangle([x + 5, y + 13, x + s - 5, y + s - 4], fill=(178, 120, 88))
    d.rectangle([x + 10, y + 16, x + s - 10, y + 20], fill=(38, 50, 68))
    d.line([x + 12, y + 27, x + 17, y + 32, x + 28, y + 21], fill=TEAL, width=4, joint="curve")


def icon_scales(d, x, y, s):
    """Scales of justice: post, beam, and two hanging pans."""
    cx = x + s // 2
    d.line([cx, y + 6, cx, y + s - 8], fill=PAPER, width=3)
    d.line([x + 5, y + 9, x + s - 5, y + 9], fill=PAPER, width=3)
    d.ellipse([cx - 3, y + 2, cx + 3, y + 8], fill=GOLD)
    for px in (x + 9, x + s - 9):
        d.line([px, y + 9, px - 5, y + 24], fill=MUTED, width=2)
        d.line([px, y + 9, px + 5, y + 24], fill=MUTED, width=2)
        d.arc([px - 8, y + 17, px + 8, y + 31], 0, 180, fill=GOLD, width=3)
    d.line([x + 10, y + s - 6, x + s - 10, y + s - 6], fill=PAPER, width=3)


def icon_mine(d, x, y, s):
    """A spiked naval mine riding on waves."""
    cx, cy, r = x + s // 2, y + 15, 9
    for a in range(0, 360, 45):
        dx, dy = math.cos(math.radians(a)), math.sin(math.radians(a))
        d.line([cx + dx * (r - 2), cy + dy * (r - 2), cx + dx * (r + 5), cy + dy * (r + 5)],
               fill=(150, 96, 74), width=3)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(178, 120, 88))
    d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=(38, 50, 68))
    for wx in (x + 2, x + s // 2 - 2):
        d.arc([wx, y + s - 13, wx + 18, y + s - 3], 0, 180, fill=SKY, width=3)


def icon_podiums(d, x, y, s):
    """Two lecterns facing each other across a gold line: a unity deal."""
    for px, col in ((x + 2, SKY), (x + s - 16, TEAL)):
        # slanted desk top, tapered body, microphone stem with a round head
        d.polygon([(px, y + 15), (px + 14, y + 11), (px + 14, y + 17), (px, y + 21)], fill=col)
        d.polygon([(px + 3, y + 21), (px + 11, y + 21), (px + 9, y + s - 3), (px + 5, y + s - 3)], fill=col)
        d.line([px + 7, y + 13, px + 7, y + 5], fill=PAPER, width=2)
        d.ellipse([px + 5, y + 2, px + 9, y + 6], fill=PAPER)
    d.line([x + 15, y + 26, x + s - 15, y + 26], fill=GOLD, width=3)


def icon_soldiers(d, x, y, s):
    """Two helmeted soldiers in profile rows: a deployment."""
    for hx, col in ((x + 12, (120, 134, 152)), (x + 27, GOLD)):
        d.pieslice([hx - 9, y + 6, hx + 9, y + 24], 180, 360, fill=col)          # helmet dome
        d.rectangle([hx - 10, y + 14, hx + 10, y + 17], fill=col)               # helmet brim
        d.ellipse([hx - 6, y + 16, hx + 6, y + 28], fill=(196, 205, 214))       # face
        d.pieslice([hx - 10, y + 26, hx + 10, y + 44], 180, 360, fill=col)      # shoulders


def icon_jet(d, x, y, s):
    """A jet silhouette in side view, two bombs falling clear below it."""
    # fuselage with a pointed nose, swept wing and tail fin
    d.polygon([(x + 2, y + 13), (x + 10, y + 9), (x + 26, y + 8), (x + 38, y + 12),
               (x + 38, y + 15), (x + 24, y + 16), (x + 10, y + 16)], fill=PAPER)
    d.polygon([(x + 16, y + 15), (x + 24, y + 15), (x + 20, y + 21)], fill=PAPER)
    d.polygon([(x + 4, y + 10), (x + 9, y + 9), (x + 7, y + 4)], fill=PAPER)
    # two bombs, well clear of the wing, fins up
    for bx, by in ((x + 14, y + 27), (x + 27, y + 31)):
        d.ellipse([bx - 3, by - 5, bx + 3, by + 5], fill=RED)
        d.polygon([(bx - 4, by - 8), (bx + 4, by - 8), (bx + 2, by - 4), (bx - 2, by - 4)],
                  fill=RED)


def icon_globe(d, x, y, s):
    """A globe: circle, two meridian ellipses and the equator."""
    d.ellipse([x + 4, y + 3, x + s - 4, y + s - 3], outline=TEAL, width=3)
    d.ellipse([x + s // 2 - 6, y + 3, x + s // 2 + 6, y + s - 3], outline=TEAL, width=2)
    d.ellipse([x + s // 2 - 12, y + 3, x + s // 2 + 12, y + s - 3], outline=TEAL, width=2)
    d.line([x + 5, y + s // 2, x + s - 5, y + s // 2], fill=TEAL, width=2)


def icon_atom(d, x, y, s):
    """An atom: nucleus and three orbit ellipses."""
    cx, cy = x + s // 2, y + s // 2
    for ang in (0, 60, 120):
        pts = []
        for t in range(0, 361, 10):
            px = 16 * math.cos(math.radians(t))
            py = 6 * math.sin(math.radians(t))
            rx = px * math.cos(math.radians(ang)) - py * math.sin(math.radians(ang))
            ry = px * math.sin(math.radians(ang)) + py * math.cos(math.radians(ang))
            pts.append((cx + rx, cy + ry))
        d.line(pts, fill=SKY, width=2)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=GOLD)


def icon_phone(d, x, y, s):
    """A telephone handset: a curved band with a knob at each end."""
    # the band is a quadratic bezier sagging in the middle, drawn thick
    p0, p1, p2 = (x + 6, y + 10), (x + s // 2, y + 30), (x + s - 6, y + 10)
    pts = []
    for i in range(21):
        t = i / 20
        pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1]))
    d.line(pts, fill=PAPER, width=7, joint="curve")
    for ex, ey in (p0, p2):
        d.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=PAPER)
    # two small signal arcs rising off the middle: a call coming in
    for r in (6, 11):
        d.arc([x + s // 2 - r, y + 4 - r // 2, x + s // 2 + r, y + 4 + r], 200, 340,
              fill=GOLD, width=2)


def icon_note(d, x, y, s):
    """A musical note over surf waves: the California sound."""
    d.ellipse([x + 8, y + 24, x + 20, y + 34], fill=GOLD)
    d.line([x + 19, y + 27, x + 19, y + 6], fill=GOLD, width=3)
    d.polygon([(x + 19, y + 6), (x + 30, y + 10), (x + 19, y + 14)], fill=GOLD)
    for wx in (x + 3, x + 20):
        d.arc([wx, y + s - 9, wx + 15, y + s - 1], 0, 180, fill=SKY, width=3)


STORIES = [
    ("SPAIN", "Spain votes in snap election",
     "Polls point to the conservative People's Party finishing first, likely needing "
     "the far-right Vox to govern; 38.6 million voters, 350 seats at stake.", icon_ballot),
    ("THE HAGUE", "Duterte's ICC trial begins",
     "The former Philippine president's trial opens at the International Criminal "
     "Court in The Hague.", icon_scales),
    ("STRAIT OF HORMUZ", "Tankers hit mines in Hormuz",
     "Iran says two oil tankers struck naval mines in the Strait of Hormuz as the "
     "US blockade continues.", icon_mine),
    ("ISRAEL", "Netanyahu, Eisenkot talk unity",
     "Israel's caretaker PM meets his rival to discuss a rotating premiership in "
     "a unity government.", icon_podiums),
    ("PAKISTAN", "Pakistan sends troops to Saudi Arabia",
     "Deployment follows Houthi missile attacks on the kingdom; a send-off "
     "ceremony was held Saturday.", icon_soldiers),
    ("MYANMAR", "Myanmar airstrikes kill more than 60",
     "Military air raids reported by opposition groups, including at a wedding "
     "gathering.", icon_jet),
    ("ANTALYA", "COP31 ends without fossil-fuel words",
     "The final Antalya text never mentions fossil fuels; Denmark, Vanuatu and "
     "Tuvalu launch their own exit plans.", icon_globe),
    ("TAIWAN", "Taiwan votes to reopen nuclear door",
     "Voters end the 'nuclear-free homeland' policy in a referendum on nuclear "
     "power.", icon_atom),
    ("MEXICO", "US cartel tip line angers Mexico",
     "Mexico's president blasts the DEA's new anonymous tip hotline as "
     "interference.", icon_phone),
    ("CALIFORNIA", "Beach Boys' Mike Love dies at 85",
     "The co-founder and 'California Girls' singer is mourned worldwide.", icon_note),
]

FOOTER = ("Tbilisi rallies for a pro-EU path, two years on  ·  "
          "Uganda begins Africa's first mRNA Ebola vaccine trial  ·  "
          "Tribunal votes 18–3 against Argentina's bid to halt Falklands drilling")


def panel_height(head_lines, sum_lines):
    return 10 + ICON + 6 + head_lines * HEAD_LH + 3 + sum_lines * SUM_LH + 10


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # Masthead
    d.line([36, 26, W - 36, 26], fill=GOLD, width=3)
    title = "THE WORLD IN A DAY"
    tw = d.textlength(title, font=F_MASTHEAD)
    d.text(((W - tw) / 2, 38), title, font=F_MASTHEAD, fill=PAPER)
    d.line([36, 118, W - 36, 118], fill=GOLD, width=3)
    date = "SUNDAY · 29 NOVEMBER 2026"
    dw = d.textlength(date, font=F_DATE)
    d.text(((W - dw) / 2, 128), date, font=F_DATE, fill=GOLD)

    # Panels: 2 columns x 5 rows, each row as tall as its taller panel
    margin, gap_x, gap_y = 22, 14, 9
    top = 176
    pw = (W - 2 * margin - gap_x) // 2
    text_w = pw - 28
    wrapped = [(loc, head, icon, wrap(d, head, F_HEAD, text_w), wrap(d, summ, F_SUM, text_w))
               for loc, head, summ, icon in STORIES]
    y = top
    for r in range(5):
        pair = wrapped[2 * r:2 * r + 2]
        ph = max(panel_height(len(h), len(s)) for _, _, _, h, s in pair)
        for c, (loc, head, icon, hlines, slines) in enumerate(pair):
            x0 = margin + c * (pw + gap_x)
            x1 = x0 + pw
            d.rounded_rectangle([x0, y, x1, y + ph], radius=10, fill=PANEL,
                                outline=PANEL_EDGE, width=2)
            icon(d, x0 + 14, y + 10, ICON)
            d.text((x0 + 66, y + 19), loc, font=F_LOC, fill=GOLD)
            ly = y + 10 + ICON + 6
            for line in hlines:
                d.text((x0 + 14, ly), line, font=F_HEAD, fill=PAPER)
                ly += HEAD_LH
            ly += 3
            for line in slines:
                d.text((x0 + 14, ly), line, font=F_SUM, fill=SOFT)
                ly += SUM_LH
        y += ph + gap_y

    # Footer strip
    fy = y - gap_y + 16
    d.line([36, fy, W - 36, fy], fill=GOLD, width=2)
    d.text((36, fy + 12), "ALSO:", font=F_FOOT_B, fill=GOLD)
    fx = 36 + d.textlength("ALSO: ", font=F_FOOT_B)
    ty = fy + 12
    for line in wrap(d, FOOTER, F_FOOT, W - fx - 36):
        d.text((fx, ty), line, font=F_FOOT, fill=MUTED)
        ty += 25
        fx = 36
    print(f"panels end at {y - gap_y}, footer text ends at {ty}")

    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
