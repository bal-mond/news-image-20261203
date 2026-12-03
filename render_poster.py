#!/usr/bin/env python3
"""Render the 3 December 2026 world-news poster (1024x1024 PNG).

Deterministic: fixed layout, fixed strings, no time/random/network input.
Only dependency is Pillow (PIL) at build time.
"""

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)
INK = (17, 17, 17)
RED = (176, 30, 36)
GRAY = (85, 85, 85)
LIGHT = (225, 219, 203)

SERIF_B = "/usr/share/fonts/truetype/noto/NotoSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/noto/NotoSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS_R = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap using real font metrics; returns list of lines."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, x, y, fnt, fill, spacing=4):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += fnt.size + spacing
    return y


def icon_globe(d, x, y, s):
    d.ellipse([x, y, x + s, y + s], outline=INK, width=3)
    d.ellipse([x + s * 0.28, y, x + s * 0.72, y + s], outline=INK, width=2)
    d.line([x, y + s * 0.5, x + s, y + s * 0.5], fill=INK, width=2)
    d.arc([x - s * 0.25, y + s * 0.18, x + s * 1.25, y + s * 0.82],
          start=300, end=60, fill=INK, width=2)


def icon_ship(d, x, y, s):
    d.polygon([(x, y + s * 0.55), (x + s, y + s * 0.55),
               (x + s * 0.85, y + s * 0.9), (x + s * 0.15, y + s * 0.9)],
              outline=INK, width=3)
    d.line([x + s * 0.5, y + s * 0.05, x + s * 0.5, y + s * 0.55],
           fill=INK, width=3)
    d.polygon([(x + s * 0.5, y + s * 0.08), (x + s * 0.85, y + s * 0.35),
               (x + s * 0.5, y + s * 0.35)], fill=RED)


def icon_columns(d, x, y, s):
    d.rectangle([x, y + s * 0.1, x + s, y + s * 0.22], fill=INK)
    for i in range(3):
        cx = x + s * (0.12 + i * 0.32)
        d.rectangle([cx, y + s * 0.3, cx + s * 0.14, y + s * 0.78], fill=INK)
    d.rectangle([x, y + s * 0.82, x + s, y + s * 0.94], fill=INK)


def icon_bars(d, x, y, s):
    for i, h in enumerate([0.35, 0.6, 0.85]):
        bx = x + s * (0.08 + i * 0.3)
        d.rectangle([bx, y + s * (1 - h), bx + s * 0.2, y + s * 0.95],
                    fill=RED if i == 2 else INK)


def icon_ballot(d, x, y, s):
    d.rectangle([x + s * 0.1, y + s * 0.3, x + s * 0.9, y + s * 0.95],
                outline=INK, width=3)
    d.line([x + s * 0.3, y + s * 0.3, x + s * 0.7, y + s * 0.3],
           fill=INK, width=3)
    d.polygon([(x + s * 0.42, y + s * 0.02), (x + s * 0.58, y + s * 0.02),
               (x + s * 0.58, y + s * 0.28), (x + s * 0.42, y + s * 0.28)],
              fill=RED)
    d.line([x + s * 0.3, y + s * 0.65, x + s * 0.45, y + s * 0.8,
            x + s * 0.75, y + s * 0.45], fill=INK, width=3)


def icon_shield(d, x, y, s):
    d.polygon([(x + s * 0.5, y), (x + s, y + s * 0.2), (x + s * 0.9, y + s * 0.7),
               (x + s * 0.5, y + s), (x + s * 0.1, y + s * 0.7),
               (x, y + s * 0.2)], outline=INK, width=3)
    d.line([x + s * 0.5, y + s * 0.25, x + s * 0.5, y + s * 0.75],
           fill=RED, width=3)
    d.line([x + s * 0.3, y + s * 0.45, x + s * 0.7, y + s * 0.45],
           fill=RED, width=3)


def icon_chess(d, x, y, s):
    cell = s / 4.0
    for r in range(4):
        for c in range(4):
            if (r + c) % 2 == 0:
                d.rectangle([x + c * cell, y + r * cell,
                             x + (c + 1) * cell, y + (r + 1) * cell],
                            fill=INK)
    d.rectangle([x, y, x + s, y + s], outline=INK, width=3)


ICONS = {
    "globe": icon_globe,
    "ship": icon_ship,
    "columns": icon_columns,
    "bars": icon_bars,
    "ballot": icon_ballot,
    "shield": icon_shield,
    "chess": icon_chess,
}

STORIES = [
    ("globe",
     "Xi welcomes Kim to Beijing",
     "China's president pledges stronger economic and diplomatic "
     "ties as the North Korean leader ends his visit."),
    ("ship",
     "Hundreds feared dead off Mauritania",
     "At least 50 migrants dead and dozens missing after a boat "
     "capsized off the coast."),
    ("columns",
     "Epstein files bill heads to Trump's desk",
     "The U.S. Senate passes the bill forcing release of more "
     "Epstein files; the House had approved it."),
    ("bars",
     "Trump seeks $1.5 trillion defence budget",
     "The president urges Congress to pass the huge budget, citing "
     "China's record military spending."),
    ("ballot",
     "India's Delimitation Bill passes Lok Sabha",
     "Passed by 363 votes to 166; the Rajya Sabha adjourns till 11 a.m."),
    ("shield",
     "Strikes on Kyiv damage British envoy's home",
     "Russian missile and drone attacks damage the residence of "
     "the British ambassador."),
    ("chess",
     "Gukesh halts losing streak at World Chess Championship",
     "Game 7 ends in a draw; Sindarov keeps a two-point lead."),
]

LEAD_HEAD = "World pays tribute to Warren Buffett, 96"
LEAD_SUM = ("The legendary investor died on Tuesday; leaders and investors "
            "around the world paid tribute on Thursday.")

TICKER = ("Also: Pentagon confirms China tested a space weapon \u00b7 "
          "U.S. Supreme Court weighs bans on assault-style rifles \u00b7 "
          "International Day of Persons with Disabilities")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 40  # side margin

    # Masthead
    f_mast = font(SERIF_B, 46)
    d.text((W // 2, 34), "THE WORLD IN ONE DAY", font=f_mast, fill=INK,
           anchor="ma")
    d.rectangle([mx, 96, W - mx, 100], fill=RED)
    f_date = font(SANS_B, 40)
    d.text((W // 2, 112), "THURSDAY, 3 DECEMBER 2026", font=f_date,
           fill=INK, anchor="ma")
    d.rectangle([mx, 168, W - mx, 171], fill=INK)

    # Lead story with abstract geometric portrait motif
    px, py, ps = W - mx - 150, 196, 140
    d.rectangle([px, py, px + ps, py + ps], outline=INK, width=3)
    d.ellipse([px + 48, py + 18, px + 102, py + 72], fill=INK)
    d.polygon([(px + 28, py + ps - 6), (px + 48, py + 84),
               (px + 102, py + 84), (px + 122, py + ps - 6)], fill=RED)
    d.rectangle([px + 18, py + ps - 14, px + ps - 18, py + ps - 6], fill=INK)
    f_lead = font(SERIF_B, 44)
    lead_w = px - 24 - mx
    lead_lines = wrap(d, LEAD_HEAD, f_lead, lead_w)
    y = 196
    y = draw_lines(d, lead_lines, mx, y, f_lead, INK, spacing=2)
    f_sum = font(SANS_R, 22)
    sum_lines = wrap(d, LEAD_SUM, f_sum, lead_w)
    draw_lines(d, sum_lines, mx, y + 8, f_sum, INK, spacing=4)

    d.rectangle([mx, 352, W - mx, 355], fill=INK)

    # 2-column grid, 6 stories + chess story = 7 grid items total
    # (grid holds stories 2-7 plus sport; lead is separate above)
    grid = STORIES  # 7 items -> 4 rows would overflow; use 3 rows x 2 cols
    # Layout: 6 items in 3 rows; the 7th (chess) goes in a full-width strip.
    rows = grid[:6]
    col_w = (W - 2 * mx - 24) // 2
    cell_h = 148
    gy = 372
    f_head = font(SERIF_B, 24)
    f_body = font(SANS_R, 19)
    for i, (icon, head, summ) in enumerate(rows):
        r, c = divmod(i, 2)
        cx = mx + c * (col_w + 24)
        cy = gy + r * cell_h
        ICONS[icon](d, cx, cy + 6, 56)
        tx = cx + 72
        tw = col_w - 72
        hl = wrap(d, head, f_head, tw)
        yy = draw_lines(d, hl[:2], tx, cy, f_head, INK, spacing=1)
        sl = wrap(d, summ, f_body, tw)
        draw_lines(d, sl[:3], tx, yy + 4, f_body, GRAY, spacing=2)
        if c == 0:
            d.line([cx + col_w + 12, cy + 4, cx + col_w + 12,
                    cy + cell_h - 16], fill=LIGHT, width=2)
        if r < 2:
            d.line([cx, cy + cell_h - 6, cx + col_w,
                    cy + cell_h - 6], fill=LIGHT, width=2)

    # Sport strip (full width)
    sy = gy + 3 * cell_h + 4
    d.rectangle([mx, sy, W - mx, sy + 3], fill=RED)
    icon, head, summ = grid[6]
    ICONS[icon](d, mx, sy + 14, 56)
    tx = mx + 72
    tw = W - 2 * mx - 72
    f_sport = font(SERIF_B, 25)
    hl = wrap(d, "SPORT \u2014 " + head, f_sport, tw)
    yy = draw_lines(d, hl[:2], tx, sy + 12, f_sport, INK, spacing=1)
    sl = wrap(d, summ, f_body, tw)
    draw_lines(d, sl[:2], tx, yy + 4, f_body, GRAY, spacing=2)

    # Footer ticker
    ty = sy + 108
    d.rectangle([mx, ty, W - mx, ty + 3], fill=INK)
    f_tick = font(SANS_B, 19)
    tl = wrap(d, TICKER, f_tick, W - 2 * mx)
    draw_lines(d, tl, mx, ty + 14, f_tick, RED, spacing=4)

    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
