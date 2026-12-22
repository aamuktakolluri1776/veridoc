"""
Draws one sample degree certificate for every record in records.json.

The university, the people and all the numbers are made up.
Every certificate also says that it is only a sample.

Run:  python samples/generate_certificates.py
"""
import json
import math
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
OUTPUT = HERE / "clean"

WIDTH, HEIGHT = 2339, 1654          # A4 paper, landscape, at 200 dots per inch
PAPER = (253, 250, 240)
INK = (30, 30, 40)
NAVY = (25, 45, 95)
GOLD = (170, 130, 50)
WATERMARK = (243, 239, 226)         # only slightly darker than the paper


def font(size, style="Regular"):
    return ImageFont.truetype(HERE / "fonts" / f"LiberationSerif-{style}.ttf", size)


def centred(draw, y, text, size, style="Regular", colour=INK):
    draw.text((WIDTH / 2, y), text, font=font(size, style), fill=colour, anchor="mm")


def nice_date(iso_date):
    """2003-08-14 becomes 14 August 2003."""
    d = date.fromisoformat(iso_date)
    return f"{d.day} {d:%B %Y}"


def draw_watermark(page):
    """Large, pale SAMPLE written across the page."""
    layer = Image.new("L", page.size, 0)
    ImageDraw.Draw(layer).text((WIDTH / 2, HEIGHT / 2), "SAMPLE",
                               font=font(520, "Bold"), fill=255, anchor="mm")
    page.paste(WATERMARK, mask=layer.rotate(25))


def draw_seal(draw, x, y, radius):
    """A simple made-up seal: a sunburst edge, two rings and the letters MU."""
    points = []
    for i in range(72):
        r = radius if i % 2 == 0 else radius - 12
        angle = math.radians(i * 5)
        points.append((x + r * math.cos(angle), y + r * math.sin(angle)))
    draw.polygon(points, fill=GOLD)
    for r, colour in ((radius - 22, PAPER), (radius - 28, NAVY), (radius - 52, PAPER)):
        draw.ellipse((x - r, y - r, x + r, y + r), fill=colour)
    draw.text((x, y), "MU", font=font(int(radius * 0.5), "Bold"), fill=NAVY, anchor="mm")


def draw_certificate(record):
    page = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
    draw_watermark(page)
    draw = ImageDraw.Draw(page)

    # double border
    draw.rectangle((60, 60, WIDTH - 60, HEIGHT - 60), outline=NAVY, width=10)
    draw.rectangle((84, 84, WIDTH - 84, HEIGHT - 84), outline=GOLD, width=4)

    # heading
    draw_seal(draw, WIDTH / 2, 225, 105)
    centred(draw, 395, record["university"].upper(), 92, "Bold", NAVY)
    centred(draw, 475, "Meghavaram, India", 40, "Italic")
    centred(draw, 565, "DEGREE CERTIFICATE", 58, "Bold", GOLD)

    # the main sentence
    centred(draw, 660, "This is to certify that", 44, "Italic")
    centred(draw, 745, record["name"], 82, "Bold")
    centred(draw, 830, "has been awarded the degree of", 44, "Italic")
    centred(draw, 910, record["degree"], 62, "Bold", NAVY)
    centred(draw, 985, f"in {record['branch']}", 50)

    # details in two columns
    left = [("Registration No", record["registration_no"]),
            ("Date of Birth", nice_date(record["date_of_birth"])),
            ("Year of Passing", record["year_of_passing"])]
    right = [("Certificate No", record["certificate_no"]),
             ("CGPA", record["cgpa"]),
             ("Class", record["class_awarded"])]
    for x, column in ((260, left), (1230, right)):
        for row, (label, value) in enumerate(column):
            y = 1100 + row * 68
            draw.text((x, y), f"{label}:", font=font(42), fill=INK, anchor="lm")
            draw.text((x + 330, y), value, font=font(42, "Bold"), fill=INK, anchor="lm")

    # date and signature line
    draw.text((260, 1440), f"Date of Issue: {nice_date(record['issue_date'])}",
              font=font(40), fill=INK, anchor="lm")
    draw.line((1640, 1410, 2060, 1410), fill=INK, width=3)
    draw.text((1850, 1440), "Controller of Examinations", font=font(36), fill=INK, anchor="mm")

    centred(draw, 1530, "SAMPLE FOR A COLLEGE PROJECT - NOT A REAL CERTIFICATE",
            36, "Bold", (170, 40, 40))
    return page


def main():
    OUTPUT.mkdir(exist_ok=True)
    records = json.loads((HERE / "records.json").read_text(encoding="utf-8"))
    for record in records:
        path = OUTPUT / f"{record['registration_no']}.png"
        draw_certificate(record).save(path, dpi=(200, 200))
        print("made", path.name)


if __name__ == "__main__":
    main()
