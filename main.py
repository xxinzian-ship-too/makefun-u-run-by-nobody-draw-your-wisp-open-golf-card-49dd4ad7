"""Draw Your Wisp Open Golf Card.

The picture is a tournament scorecard for the Wisp Open, filled in
for the player Rapid Condor.  Holes one to nine are each solved with
a byte count instead of a stroke count, and the nine counts add up to
a total of 1847 bytes.  Behind the card sits the course itself: a
striped fairway, a putting green, a sand bunker and the flagstick.
Drawn with PIL on a 1024x1024 canvas, saved as ``preview.png``.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

CANVAS = 1024
MAX_BYTES = 1024 * 1024

SKY_TOP = (150, 205, 240)
SKY_LOW = (214, 240, 250)
FAIRWAY_A = (110, 186, 104)
FAIRWAY_B = (92, 168, 90)
GREEN = (74, 158, 82)
BUNKER = (240, 222, 170)
CARD = (253, 251, 242)
CARD_EDGE = (198, 188, 160)
INK = (44, 52, 58)
INK_SOFT = (104, 112, 118)
HEADER_BG = (38, 96, 72)
HEADER_TX = (250, 248, 232)
ACCENT = (214, 84, 64)
GRID = (206, 200, 180)
TOTAL_BG = (250, 236, 196)

PLAYER = "Rapid Condor"
TOURNAMENT = "WISP OPEN"
# Byte counts for holes 1-9; they must total exactly 1847.
HOLE_BYTES = (142, 198, 167, 221, 189, 254, 176, 233, 267)
EXPECTED_TOTAL = 1847


def bold(size: int) -> ImageFont.FreeTypeFont:
    """DejaVu Sans Bold, used for headings and figures."""
    path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    return ImageFont.truetype(path, size)


def regular(size: int) -> ImageFont.FreeTypeFont:
    """DejaVu Sans regular, used for small annotations."""
    path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(path, size)


def centered(draw: ImageDraw.ImageDraw, cx: float, y: float,
             text: str, font: ImageFont.FreeTypeFont,
             fill: tuple) -> None:
    """Draw text horizontally centred on cx at height y."""
    box = draw.textbbox((0, 0), text, font=font)
    width = box[2] - box[0]
    draw.text((cx - width / 2 - box[0], y), text, font=font, fill=fill)


def draw_sky(draw: ImageDraw.ImageDraw) -> None:
    """A soft vertical sky gradient with a low sun and clouds."""
    for y in range(430):
        t = y / 430
        color = tuple(
            int(SKY_TOP[i] + (SKY_LOW[i] - SKY_TOP[i]) * t)
            for i in range(3)
        )
        draw.line([0, y, CANVAS, y], fill=color)
    draw.ellipse([824, 64, 940, 180], fill=(252, 226, 140))
    for cx, cy, scale in [(190, 110, 1.0), (520, 76, 0.8),
                          (700, 150, 0.65)]:
        for dx, dy, r in [(-70, 10, 42), (0, -14, 56), (72, 12, 44)]:
            x = cx + dx * scale
            y = cy + dy * scale
            rr = r * scale
            draw.ellipse([x - rr, y - rr * 0.55, x + rr, y + rr * 0.55],
                         fill=(252, 254, 255))


def draw_course(draw: ImageDraw.ImageDraw) -> None:
    """Striped fairway rolling down to the green at the bottom."""
    draw.rectangle([0, 430, CANVAS, CANVAS], fill=FAIRWAY_A)
    stripe = 128
    for index, x in enumerate(range(-stripe, CANVAS + stripe, stripe)):
        if index % 2 == 0:
            continue
        draw.polygon(
            [(x, 430), (x + stripe, 430),
             (x + stripe - 170, CANVAS), (x - 170, CANVAS)],
            fill=FAIRWAY_B,
        )
    # Distant tree line along the horizon.
    for x in range(20, CANVAS, 74):
        draw.ellipse([x, 386, x + 92, 472], fill=(70, 140, 84))
    draw.rectangle([0, 442, CANVAS, 470], fill=(84, 156, 94))
    # The putting green sweeping across the foreground.
    draw.ellipse([-220, 760, 1244, 1180], fill=GREEN)
    # Sand bunker guarding the left of the green.
    draw.ellipse([36, 806, 330, 946], fill=BUNKER)
    draw.ellipse([76, 830, 290, 922], fill=(246, 232, 188))


def draw_flag(draw: ImageDraw.ImageDraw) -> None:
    """Flagstick and hole on the right side of the green."""
    pole_x, base_y = 856, 934
    draw.ellipse([pole_x - 34, base_y - 12, pole_x + 34, base_y + 14],
                 fill=(52, 116, 60))
    draw.ellipse([pole_x - 15, base_y - 7, pole_x + 15, base_y + 8],
                 fill=(30, 40, 34))
    draw.line([pole_x, base_y, pole_x, 660], fill=(250, 250, 248),
              width=7)
    draw.polygon(
        [(pole_x, 660), (pole_x + 118, 692), (pole_x, 726)],
        fill=ACCENT,
    )
    # The ball, resting inches from the cup.
    draw.ellipse([pole_x - 96, base_y - 4, pole_x - 62, base_y + 30],
                 fill=(255, 255, 255), outline=(190, 196, 190), width=2)


def draw_card_shadow(draw: ImageDraw.ImageDraw) -> None:
    """Soft offset shadow so the card lifts off the course."""
    draw.rounded_rectangle([122, 196, 902, 842], 26,
                           fill=(58, 110, 66))


def draw_card(draw: ImageDraw.ImageDraw) -> None:
    """The scorecard itself: header, grid, total and signature."""
    left, top, right, bottom = 106, 176, 886, 822
    draw.rounded_rectangle([left, top, right, bottom], 26, fill=CARD,
                           outline=CARD_EDGE, width=3)
    # Header band with the tournament name.
    draw.rounded_rectangle([left, top, right, top + 104], 26,
                           fill=HEADER_BG)
    draw.rectangle([left, top + 62, right, top + 104], fill=HEADER_BG)
    centered(draw, (left + right) / 2, top + 18, TOURNAMENT, bold(52),
             HEADER_TX)
    centered(draw, (left + right) / 2, top + 74,
             "official scorecard  ·  front nine", regular(24),
             (206, 230, 214))
    # Player line.
    draw.text((left + 40, top + 128), "PLAYER", font=bold(24),
              fill=INK_SOFT)
    draw.text((left + 40, top + 158), PLAYER, font=bold(46), fill=INK)
    draw.text((right - 252, top + 128), "SCORING", font=bold(24),
              fill=INK_SOFT)
    draw.text((right - 252, top + 158), "bytes / hole", font=bold(34),
              fill=INK)
    draw.line([left + 40, top + 226, right - 40, top + 226],
              fill=GRID, width=3)
    draw_grid(draw, left, top, right)
    draw_total(draw, left, top, right)


def draw_grid(draw: ImageDraw.ImageDraw, left: int, top: int,
              right: int) -> None:
    """Nine hole columns with their byte counts underneath."""
    grid_top = top + 252
    grid_left = left + 40
    grid_right = right - 40
    col_w = (grid_right - grid_left) / 9
    row_h = 64
    # Row labels on the left inside the first column header area.
    for row, label in enumerate(("HOLE", "BYTES")):
        y = grid_top + row * row_h
        draw.rectangle([grid_left, y, grid_right, y + row_h],
                       outline=GRID, width=2)
        if row == 0:
            draw.rectangle([grid_left, y, grid_right, y + row_h],
                           fill=(240, 242, 230))
    for index in range(9):
        x0 = grid_left + index * col_w
        x1 = x0 + col_w
        draw.line([x0, grid_top, x0, grid_top + 2 * row_h],
                  fill=GRID, width=2)
        centered(draw, (x0 + x1) / 2, grid_top + 12,
                 str(index + 1), bold(38), INK_SOFT)
        centered(draw, (x0 + x1) / 2, grid_top + row_h + 12,
                 str(HOLE_BYTES[index]), bold(36), INK)
    draw.line([grid_right, grid_top, grid_right, grid_top + 2 * row_h],
              fill=GRID, width=2)
    draw.text((grid_left, grid_top - 34), "HOLE", font=bold(22),
              fill=INK_SOFT)
    draw.text((grid_right - 150, grid_top - 34), "BYTES PER HOLE",
              font=bold(22), fill=INK_SOFT)


def draw_total(draw: ImageDraw.ImageDraw, left: int, top: int,
               right: int) -> None:
    """The highlighted total, a note, and the signature squiggle."""
    total = sum(HOLE_BYTES)
    band_top = top + 452
    draw.rounded_rectangle([left + 40, band_top, right - 40,
                            band_top + 92], 16, fill=TOTAL_BG,
                           outline=(226, 200, 140), width=2)
    draw.text((left + 72, band_top + 26), "TOTAL", font=bold(40),
              fill=INK)
    total_text = f"{total} bytes"
    box = draw.textbbox((0, 0), total_text, font=bold(52))
    draw.text((right - 72 - (box[2] - box[0]), band_top + 16),
              total_text, font=bold(52), fill=ACCENT)
    draw.text((left + 40, band_top + 116),
              "every hole solved, no strokes wasted",
              font=regular(26), fill=INK_SOFT)
    # Signature: a confident ink squiggle with an underline flourish.
    points = []
    for step in range(41):
        x = right - 330 + step * 6.4
        y = band_top + 138 + 16 * ((step % 8) - 4) / 4
        points.append((x, y))
    draw.line(points, fill=INK, width=4)
    draw.line([right - 330, band_top + 162, right - 70, band_top + 162],
              fill=INK_SOFT, width=2)


def render() -> Image.Image:
    """Compose sky, course, card and flag in that order."""
    if sum(HOLE_BYTES) != EXPECTED_TOTAL:
        raise ValueError("hole bytes do not add up to the total")
    image = Image.new("RGB", (CANVAS, CANVAS), SKY_TOP)
    draw = ImageDraw.Draw(image)
    draw_sky(draw)
    draw_course(draw)
    draw_card_shadow(draw)
    draw_card(draw)
    draw_flag(draw)
    return image


def main() -> None:
    image = render()
    target = Path(__file__).resolve().parent / "preview.png"
    image.save(target, format="PNG", optimize=True)
    size = target.stat().st_size
    if image.size != (CANVAS, CANVAS):
        raise ValueError(f"unexpected size {image.size}")
    if size > MAX_BYTES:
        raise ValueError(f"preview is {size} bytes, over 1 MiB")
    print(f"wrote {target} {image.size[0]}x{image.size[1]} PNG, {size} bytes")


if __name__ == "__main__":
    main()
