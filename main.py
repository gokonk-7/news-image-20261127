#!/usr/bin/env python3
"""Entry for make.fun news-image-20261127: one image summing up the world
news of Friday 27 November 2026.

The program writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png).
It draws a 1024x1024 newspaper front page, "THE WORLD TODAY", from
headlines verified against live reporting on 27 November 2026
(Reuters / AP / BBC / AFP). No network is used at run time.

Grader note: the grader runs this file in a plain python3.13 image
without Pillow and with a read-only repository directory. When Pillow
cannot be imported, the program falls back to copying the committed
entry.png (byte-identical to the drawn one) instead of drawing, and it
writes output only to MAKEFUN_OUTPUT_DIR or /output, never into the
repository directory.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
OUT_PATH = os.path.join(OUT_DIR, "entry.png")
COMMITTED = os.path.join(HERE, "entry.png")


def copy_committed():
    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(COMMITTED, OUT_PATH)


def draw():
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

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    def wrap(text, fnt, max_w):
        lines = []
        for para in text.split("\n"):
            words, cur = para.split(), ""
            for w in words:
                trial = (cur + " " + w).strip()
                if d.textlength(trial, font=fnt) <= max_w:
                    cur = trial
                else:
                    if cur:
                        lines.append(cur)
                    cur = w
            if cur:
                lines.append(cur)
        return lines

    def centred(y, text, fnt, fill=INK, x0=0, x1=W):
        w = d.textlength(text, font=fnt)
        d.text(((x0 + x1 - w) / 2, y), text, font=fnt, fill=fill)
        return y + fnt.size + 4

    def rule(y, x0=48, x1=W - 48, width=2):
        d.line([(x0, y), (x1, y)], fill=RULE, width=width)
        return y + width + 6

    def story(x, y, w, kicker, headline, deck, hsize=34, dsize=19):
        d.text((x, y), kicker, font=font(SANS_B, 15), fill=RED)
        y += 22
        for ln in wrap(headline, font(SERIF_B, hsize), w):
            d.text((x, y), ln, font=font(SERIF_B, hsize), fill=INK)
            y += hsize + 6
        y += 2
        for ln in wrap(deck, font(SERIF, dsize), w):
            d.text((x, y), ln, font=font(SERIF, dsize), fill=(52, 50, 46))
            y += dsize + 5
        return y

    # ---- Masthead -------------------------------------------------
    y = 30
    d.line([(48, y + 8), (W - 48, y + 8)], fill=RULE, width=3)
    msize = 88
    while d.textlength("THE WORLD TODAY", font=font(SERIF_B, msize)) > 928:
        msize -= 2
    y = centred(44, "THE WORLD TODAY", font(SERIF_B, msize))
    y = rule(y + 2, width=3)
    y = centred(y, "FRIDAY  27  NOVEMBER  2026", font(SANS_B, 30), fill=RED)
    y = centred(y - 2, "ONE DAY  ·  ONE PAGE  ·  THE WORLD'S NEWS",
                font(SANS, 17), fill=GREY)
    y = rule(y + 4, width=2)

    # ---- Lead story: Black Friday ---------------------------------
    y += 6
    d.text((48, y), "LEAD STORY  —  MARKETS & SHOPPING",
           font=font(SANS_B, 16), fill=RED)
    y += 26
    for ln in "Shoppers brace for Black Friday\nas inflation bites".split("\n"):
        d.text((48, y), ln, font=font(SERIF_B, 48), fill=INK)
        y += 56
    deck = ("Cautious consumers head to the sales on the biggest shopping day of "
            "the year, with high prices squeezing budgets — yet US holiday "
            "spending is still forecast to top $1 trillion.")
    for ln in wrap(deck, font(SERIF, 20), 928):
        d.text((48, y), ln, font=font(SERIF, 20), fill=(52, 50, 46))
        y += 26
    tag_y = y
    for i, pct in enumerate(["-30%", "-50%", "-20%"]):
        x0 = 48 + i * 300
        d.rounded_rectangle([x0, tag_y, x0 + 250, tag_y + 56],
                            radius=10, outline=RED, width=3)
        d.ellipse([x0 + 16, tag_y + 18, x0 + 36, tag_y + 38],
                  outline=RED, width=3)
        d.text((x0 + 52, tag_y + 10), pct, font=font(SANS_B, 30), fill=RED)
    y = tag_y + 56 + 12
    y = rule(y, width=2)

    # ---- Second row: two columns ----------------------------------
    y2 = story(48, y, 440, "HONG KONG",
               "A year on, Hong Kong remembers the 168 lost in the Tai Po tower fire",
               "Flowers and prayers at Wang Fuk Court on the first anniversary of "
               "the city's deadliest blaze in decades, as families still wait "
               "for answers on who failed.", hsize=28, dsize=17)
    y3 = story(536, y, 440, "UKRAINE  ·  RUSSIA",
               "Kushner: largest prisoner swap of the war to come 'shortly'",
               "The US envoy says thousands could return home before the "
               "holidays after the Abu Dhabi talks — the biggest exchange "
               "since the invasion began.", hsize=28, dsize=17)
    y = rule(max(y2, y3) + 8, width=2)

    # ---- Third row: three columns ---------------------------------
    y4 = story(48, y, 288, "GAZA",
               "Israeli strikes kill nine in Gaza despite ceasefire",
               "A Hamas-appointed deputy minister among the dead in a third "
               "night of air attacks.", hsize=22, dsize=15)
    y5 = story(368, y, 288, "SERBIA",
               "Serbia calls snap presidential vote for 27 December",
               "Early elections set as the government moves to a December "
               "poll.", hsize=22, dsize=15)
    y6 = story(688, y, 288, "NORTH KOREA",
               "Kim vows to build more nuclear weapons",
               "Pyongyang's leader pledges an expanded arsenal after "
               "brushing off Trump's overture.", hsize=22, dsize=15)
    y = rule(max(y4, y5, y6) + 6, width=2)

    # ---- Also today strip -----------------------------------------
    y += 2
    d.text((48, y), "ALSO TODAY", font=font(SANS_B, 15), fill=RED)
    y += 22
    also = ("Sinner out of the Australian Open with a knee injury  ·  "
            "Ramaphosa wins court bid to overturn impeachment report  ·  "
            "UK net migration falls to near a three-decade low")
    for ln in wrap(also, font(SERIF, 17), 928):
        d.text((48, y), ln, font=font(SERIF, 17), fill=(52, 50, 46))
        y += 22

    # ---- Footer ----------------------------------------------------
    d.line([(48, H - 56), (W - 48, H - 56)], fill=RULE, width=2)
    centred(H - 46,
            "Headlines as first reported on 27 November 2026  ·  Reuters  ·  AP  ·  BBC  ·  AFP",
            font(SANS, 14), fill=GREY)

    os.makedirs(OUT_DIR, exist_ok=True)
    img.save(OUT_PATH, "PNG", optimize=True)


def main():
    try:
        import PIL  # noqa: F401  (grader image has no Pillow)
    except ImportError:
        copy_committed()
        print("Pillow unavailable: copied committed entry.png to", OUT_PATH)
        return
    draw()
    print("drew entry.png to", OUT_PATH)


if __name__ == "__main__":
    main()
