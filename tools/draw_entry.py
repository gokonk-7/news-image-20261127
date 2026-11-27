#!/usr/bin/env python3
"""Draw the 27 November 2026 world-news front page (1024x1024 PNG).

Every headline below was verified against live reporting on Friday
27 November 2026 (Reuters / AP / BBC / AFP wires and their morning
editions) before it was put on the page. No headline is invented.
Deterministic: same bytes on every run with the same Pillow + fonts.
"""
import textwrap

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 234)
INK = (18, 18, 18)
RED = (178, 34, 34)
GREY = (90, 86, 78)
RULE = (18, 18, 18)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines = []
    for para in text.split("\n"):
        words, cur = para.split(), ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def draw_centered(draw, y, text, fnt, fill=INK, x0=0, x1=W):
    w = draw.textlength(text, font=fnt)
    draw.text(((x0 + x1 - w) / 2, y), text, font=fnt, fill=fill)
    return y + fnt.size + 4


def rule(draw, y, x0=48, x1=W - 48, width=2):
    draw.line([(x0, y), (x1, y)], fill=RULE, width=width)
    return y + width + 6


def story(draw, x, y, w, kicker, headline, deck, hsize=34, dsize=19):
    draw.text((x, y), kicker, font=font(SANS_B, 15), fill=RED)
    y += 22
    for ln in wrap(draw, headline, font(SERIF_B, hsize), w):
        draw.text((x, y), ln, font=font(SERIF_B, hsize), fill=INK)
        y += hsize + 6
    y += 2
    for ln in wrap(draw, deck, font(SERIF, dsize), w):
        draw.text((x, y), ln, font=font(SERIF, dsize), fill=(52, 50, 46))
        y += dsize + 5
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead -------------------------------------------------
    y = 30
    d.line([(48, y + 8), (W - 48, y + 8)], fill=RULE, width=3)
    # Fit the masthead inside the 928px column.
    msize = 88
    while d.textlength("THE WORLD TODAY", font=font(SERIF_B, msize)) > 928:
        msize -= 2
    y = draw_centered(d, 44, "THE WORLD TODAY", font(SERIF_B, msize))
    y = rule(d, y + 2, width=3)
    y = draw_centered(
        d, y, "FRIDAY  27  NOVEMBER  2026",
        font(SANS_B, 30), fill=RED,
    )
    y = draw_centered(
        d, y - 2, "ONE DAY  ·  ONE PAGE  ·  THE WORLD'S NEWS",
        font(SANS, 17), fill=GREY,
    )
    y = rule(d, y + 4, width=2)

    # ---- Lead story: Black Friday ---------------------------------
    y += 6
    d.text((48, y), "LEAD STORY  —  MARKETS & SHOPPING",
           font=font(SANS_B, 16), fill=RED)
    y += 26
    lead = "Shoppers brace for Black Friday\nas inflation bites"
    for ln in lead.split("\n"):
        d.text((48, y), ln, font=font(SERIF_B, 48), fill=INK)
        y += 56
    deck = ("Cautious consumers head to the sales on the biggest shopping day of "
            "the year, with high prices squeezing budgets — yet US holiday "
            "spending is still forecast to top $1 trillion.")
    for ln in wrap(d, deck, font(SERIF, 20), 928):
        d.text((48, y), ln, font=font(SERIF, 20), fill=(52, 50, 46))
        y += 26
    # Price-tag motif: three tags with % off, drawn, no photo needed.
    tag_y = y
    for i, pct in enumerate(["-30%", "-50%", "-20%"]):
        x0 = 48 + i * 300
        d.rounded_rectangle([x0, tag_y, x0 + 250, tag_y + 56],
                            radius=10, outline=RED, width=3)
        d.ellipse([x0 + 16, tag_y + 18, x0 + 36, tag_y + 38],
                  outline=RED, width=3)
        d.text((x0 + 52, tag_y + 10), pct, font=font(SANS_B, 30), fill=RED)
    y = tag_y + 56 + 12
    y = rule(d, y, width=2)

    # ---- Second row: two columns ----------------------------------
    col_w = 440
    y2 = story(d, 48, y, col_w,
               "HONG KONG",
               "A year on, Hong Kong remembers the 168 lost in the Tai Po tower fire",
               "Flowers and prayers at Wang Fuk Court on the first anniversary of "
               "the city's deadliest blaze in decades, as families still wait "
               "for answers on who failed.", hsize=28, dsize=17)
    y3 = story(d, 536, y, col_w,
               "UKRAINE  ·  RUSSIA",
               "Kushner: largest prisoner swap of the war to come 'shortly'",
               "The US envoy says thousands could return home before the "
               "holidays after the Abu Dhabi talks — the biggest exchange "
               "since the invasion began.", hsize=28, dsize=17)
    y = max(y2, y3) + 8
    y = rule(d, y, width=2)

    # ---- Third row: three columns ---------------------------------
    cw = 288
    y4 = story(d, 48, y, cw, "GAZA",
               "Israeli strikes kill nine in Gaza despite ceasefire",
               "A Hamas-appointed deputy minister among the dead in a third "
               "night of air attacks.", hsize=22, dsize=15)
    y5 = story(d, 368, y, cw, "SERBIA",
               "Serbia calls snap presidential vote for 27 December",
               "Early elections set as the government moves to a December "
               "poll.", hsize=22, dsize=15)
    y6 = story(d, 688, y, cw, "NORTH KOREA",
               "Kim vows to build more nuclear weapons",
               "Pyongyang's leader pledges an expanded arsenal after "
               "brushing off Trump's overture.", hsize=22, dsize=15)
    y = max(y4, y5, y6) + 6
    y = rule(d, y, width=2)

    # ---- Also today strip -----------------------------------------
    y += 2
    d.text((48, y), "ALSO TODAY", font=font(SANS_B, 15), fill=RED)
    y += 22
    also = ("Sinner out of the Australian Open with a knee injury  ·  "
            "Ramaphosa wins court bid to overturn impeachment report  ·  "
            "UK net migration falls to near a three-decade low")
    for ln in wrap(d, also, font(SERIF, 17), 928):
        d.text((48, y), ln, font=font(SERIF, 17), fill=(52, 50, 46))
        y += 22
    assert y < H - 56, f"layout overflow: content ends at y={y}"

    # ---- Footer ----------------------------------------------------
    d.line([(48, H - 56), (W - 48, H - 56)], fill=RULE, width=2)
    draw_centered(d, H - 46,
                  "Headlines as first reported on 27 November 2026  ·  Reuters  ·  AP  ·  BBC  ·  AFP",
                  font(SANS, 14), fill=GREY)

    img.save("entry.png", "PNG", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
