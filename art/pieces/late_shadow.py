"""A teapot whose rabbit shadow is running a little late. Best with --gray."""
from PIL import Image, ImageChops, ImageDraw, ImageFilter

from art.draw import canvas, disc, place, smooth

TITLE = "The late shadow"
GRAY = True


def render(width, height):
    s = min(width / 1872, height / 1404)
    table = height * 0.76
    wall = Image.linear_gradient("L").rotate(90).resize((width, height)).point(lambda v: 150 + v * 95 // 255)
    glow = Image.radial_gradient("L").resize((round(width * 1.3), round(height * 1.5))).crop((0, 0, width, height))
    image = ImageChops.subtract(wall, glow.point(lambda v: v // 3))
    x, y = width * 0.66, table + 40 * s

    # Rabbit shadows, the latest one darkest and nearest
    for k, tone in ((4, 0.90), (3, 0.80), (2, 0.68), (1, 0.54), (0, 0.36)):
        mask, m = canvas(width, height)
        ox, oy = x - (330 + k * 135) * s, table + 10 * s
        lift = k * 26
        size = 1.28 * s
        body = smooth([(-190, 0), (-215, -130), (-120, -250), (40, -262), (150, -170), (170, 0)])
        head = smooth([(20, -250), (50, -350), (140, -385), (225, -335), (240, -270), (150, -215)])
        m.polygon(place(body, ox, oy, size), fill=255)
        m.polygon(place(head, ox, oy, size), fill=255)
        for ear in ([(75, -350), (10, -470 + lift), (-20, -590 + lift * 2), (40, -585 + lift * 2), (105, -460 + lift), (125, -365)],
                    [(125, -360), (110, -490 + lift), (125, -620 + lift * 2), (180, -600 + lift * 2), (190, -470 + lift), (172, -360)]):
            m.polygon(place(smooth(ear), ox, oy, size), fill=255)
        disc(m, *place([(-215, -70)], ox, oy, size)[0], 52 * size, fill=255)
        mask = mask.filter(ImageFilter.GaussianBlur((5 + k * 3) * s))
        image.paste(image.point(lambda v, t=tone: round(v * t)), (0, 0), mask)

    d = ImageDraw.Draw(image)
    for yy in range(round(table), height):  # table top
        d.line((0, yy, width, yy), fill=round(70 + 60 * (yy - table) / (height - table)))
    d.line((0, table, width, table), fill=40, width=round(5 * s))
    contact, c = canvas(width, height)
    c.ellipse((x - 520 * s, y - 40 * s, x + 250 * s, y + 60 * s), fill=170)
    contact = contact.filter(ImageFilter.GaussianBlur(26 * s))
    image.paste(20, (0, 0), contact)

    # Teapot, shaded by a blurred highlight clipped to its outline
    shape, m = canvas(width, height)
    body = smooth([(-215, 0), (-262, -150), (-200, -300), (0, -350), (200, -300), (262, -150), (215, 0), (0, 14)])
    spout = smooth([(205, -90), (300, -140), (345, -260), (420, -300), (408, -250), (372, -120), (240, -20)])
    m.polygon(place(spout, x, y, s), fill=255)
    handle = place(smooth([(-215, -285), (-350, -310), (-395, -190), (-330, -80), (-225, -60)], closed=False), x, y, s)
    m.line(handle, fill=255, width=round(44 * s), joint="curve")
    m.polygon(place(body, x, y, s), fill=255)
    m.chord((x - 118 * s, y - 415 * s, x + 118 * s, y - 270 * s), 180, 360, fill=255)
    disc(m, x, y - 430 * s, 32 * s, fill=255)
    shade, h = canvas(width, height, 62)
    h.ellipse((x - 40 * s, y - 330 * s, x + 235 * s, y - 60 * s), fill=235)
    h.ellipse((x + 300 * s, y - 300 * s, x + 420 * s, y - 130 * s), fill=190)
    h.ellipse((x - 20 * s, y - 465 * s, x + 50 * s, y - 400 * s), fill=230)
    shade = shade.filter(ImageFilter.GaussianBlur(62 * s))
    h = ImageDraw.Draw(shade)
    h.arc((x - 124 * s, y - 372 * s, x + 124 * s, y - 296 * s), 10, 170, fill=20, width=round(7 * s))
    h.ellipse((x + 92 * s, y - 268 * s, x + 140 * s, y - 190 * s), fill=255)
    image.paste(shade, (0, 0), shape.filter(ImageFilter.GaussianBlur(1.2)))

    # Steam in soft loops
    steam, m = canvas(width, height)
    curl = smooth([(420, -310), (462, -390), (420, -470), (372, -550), (415, -640), (478, -725), (440, -820)], closed=False)
    points = place(curl, x, y, s)
    for i in range(len(points) - 1):
        m.line((points[i], points[i + 1]), fill=235 - 150 * i // len(points), width=round((10 + 22 * i / len(points)) * s))
    image.paste(255, (0, 0), steam.filter(ImageFilter.GaussianBlur(7 * s)))
    yield image, 1000
