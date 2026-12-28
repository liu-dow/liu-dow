"""Weaves the README cards. Each one is an SVG that carries its own CSS.

GitHub strips CSS from Markdown but runs it inside an SVG image, so all the
styling and motion lives here. Every card has a wide and a narrow version.
"""
import colorsys
import math
import os
from html import escape

from weave import BLUE, CREAM, GOLD, LEAF, PETAL, bloom, defs

SERIF = "Georgia,'Iowan Old Style','Noto Serif','Songti SC',SimSun,serif"
SANS = "-apple-system,'Segoe UI','Noto Sans',Helvetica,'PingFang SC','Microsoft YaHei',sans-serif"

# The resting state is always fully visible; animation only ever adds to it.
CSS = """<style>
.h{font-family:%s;fill:%s}.p{font-family:%s;fill:%s;fill-opacity:.84}
.sway{animation:sway 7s ease-in-out infinite}
.strand{animation:strand 3.5s ease-in-out infinite}
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 5s ease-in-out infinite}
.lift{animation:lift 6s ease-in-out infinite}
.shade{transform-box:fill-box;transform-origin:center;animation:shade 6s ease-in-out infinite}
.scan{animation:scan 6s ease-in-out infinite}
.blink{animation:blink 3s ease-in-out infinite}
.drop{animation:drop .9s cubic-bezier(.2,1.3,.4,1) backwards}
.draw{stroke-dasharray:1;animation:draw 2.4s ease-out backwards}
@keyframes sway{0%%,100%%{transform:rotate(-2.2deg)}50%%{transform:rotate(2.2deg)}}
@keyframes strand{0%%,100%%{transform:rotate(-1.6deg)}50%%{transform:rotate(1.6deg)}}
@keyframes pulse{0%%,70%%,100%%{transform:scale(1)}35%%{transform:scale(1.28)}}
@keyframes lift{0%%,100%%{transform:translateY(0)}50%%{transform:translateY(-9px)}}
@keyframes shade{0%%,100%%{transform:scale(1)}50%%{transform:scale(.8)}}
@keyframes scan{0%%,100%%{transform:translateY(0)}50%%{transform:translateY(118px)}}
@keyframes blink{0%%,100%%{opacity:1}50%%{opacity:.45}}
@keyframes drop{from{opacity:0;transform:translateY(-26px)}}
@keyframes draw{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style>""" % (SERIF, CREAM, SANS, CREAM)


def use(x, y, c, extra=""):
    return '<use href="#b" x="%g" y="%g" color="%s"%s/>' % (round(x, 1), round(y, 1), c, extra)


def earring(cx, top, ramp, accent, delay):
    """Brick-stitch triangle with a fringe; every strand swings by itself."""
    s, n, out = 11, 9, []
    out.append('<path d="M%g %gv-14a8 8 0 1 1 9 8" fill="none" stroke="%s" stroke-width="2" '
               'stroke-linecap="round"/>' % (cx, top, GOLD[2]))
    for r in range(n):
        for k in range(r + 1):
            d = abs(k - r / 2)
            c = accent if r % 4 == 3 and d < 1 else ramp[int(r - d) % len(ramp)]
            out.append(use(cx + (k - r / 2 - .5) * s, top + r * s, c))
    y0 = top + n * s
    for k in range(n):
        d = abs(k - (n - 1) / 2)
        x = cx + (k - (n - 1) / 2) * s
        length = int(11 - d * .8)
        beads = "".join(
            use(x - s / 2, y0 + j * s, accent if j >= length - 2 else ramp[min(len(ramp) - 1, j // 2)])
            for j in range(length))
        out.append('<g class="strand" style="transform-origin:%gpx %gpx;animation-delay:-%.2fs">%s</g>'
                   % (x, y0, k * .28 + delay, beads))
    return ('<g class="sway" style="transform-origin:%gpx %gpx;animation-delay:-%.1fs">%s</g>'
            % (cx, top - 16, delay, "".join(out)))


def art_atelier():
    return (defs(10.2, 3) + earring(-62, -98, PETAL[1:], GOLD[2], 0)
            + earring(62, -98, BLUE[:3] + LEAF[1:2], CREAM, 2.6))


def art_library():
    """206 beads on a sunflower spiral: matte in the middle, metallic outside."""
    out = ['<defs><radialGradient id="m" cx=".34" cy=".28" r=".75"><stop offset="0" stop-color="#fff" '
           'stop-opacity=".95"/><stop offset=".3" stop-color="#fff" stop-opacity=".18"/>'
           '<stop offset="1" stop-color="#000" stop-opacity=".5"/></radialGradient></defs>']
    for n in range(206):
        a, r = n * math.pi * (3 - math.sqrt(5)), 7.7 * math.sqrt(n + .6)
        t = n / 205
        rgb = colorsys.hls_to_rgb((a / math.tau) % 1, .70 - .14 * t, .40 + .32 * t)
        c = "#%02x%02x%02x" % tuple(round(v * 255) for v in rgb)
        x, y = r * math.cos(a), r * math.sin(a)
        dot = '<circle cx="%.1f" cy="%.1f" r="5.4" fill="%s"/>'
        out.append('<g class="pulse" style="animation-delay:%.2fs">' % (r / 111 * 3 - 5)
                   + dot % (x, y, c) + (dot % (x, y, "url(#m)") if t > .4 else "") + "</g>")
    return "".join(out)


def art_lidou():
    """A beaded flower standing up out of a phone."""
    s, N, out = 9, 17, []
    out.append('<defs><linearGradient id="s" x2="0" y2="1"><stop offset="0" stop-color="#2b5f9e"/>'
               '<stop offset="1" stop-color="#0d2629"/></linearGradient>'
               '<clipPath id="k"><rect x="-59" y="-102" width="118" height="212" rx="13"/></clipPath></defs>')
    out.append('<rect x="-66" y="-110" width="132" height="228" rx="20" fill="#0a1420" '
               'stroke="#9cc9ee" stroke-opacity=".55" stroke-width="2"/>'
               '<rect x="-59" y="-102" width="118" height="212" rx="13" fill="url(#s)"/>')
    # the table, as seen by the camera
    floor = "".join('<path d="M%g 48L%g 110"/>' % (k * 11, k * 30) for k in range(-6, 7))
    floor += "".join('<path d="M-60 %gH60"/>' % y for y in (48, 55, 65, 79, 98))
    out.append('<g clip-path="url(#k)" stroke="#9cc9ee" stroke-opacity=".4" fill="none">%s</g>' % floor)
    out.append('<ellipse class="shade" cx="0" cy="84" rx="38" ry="8" fill="#000" fill-opacity=".45"/>')
    flower = [use(-s / 2, 25 + j * s, LEAF[1]) for j in range(6)]
    for k, y in ((1, 61), (2, 52), (3, 52), (2, 61)):
        flower.append(use(-s / 2 + k * s, y, LEAF[2]))
        flower.append(use(-s / 2 - k * s, y - s, LEAF[1]))
    for i in range(N):
        for j in range(N):
            c = bloom(i - 8, j - 8, 8.6, PETAL, 5, math.pi / 2)
            if c:
                flower.append(use((i - 8.5) * s, (j - 8.5) * s - 34, c))
    out.append(defs(8.2, 2.4) + '<g class="lift">%s</g>' % "".join(flower))
    corner = "".join('<path d="M%g %gv%gh%g"/>' % (x * 96, y * 112 - y * 20, y * 20, -x * 20)
                     for x in (-1, 1) for y in (-1, 1))
    out.append('<g class="blink" fill="none" stroke="%s" stroke-width="3" stroke-linecap="round" '
               'stroke-linejoin="round">%s</g>' % (GOLD[2], corner))
    out.append('<path class="scan" d="M-86 -72H86" stroke="%s" stroke-width="1.5" stroke-opacity=".7"/>' % GOLD[2])
    return "".join(out)


def svg(name, w, h, label, body, bg):
    with open("assets/%s.svg" % name, "w", encoding="utf-8", newline="\n") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
                'role="img" aria-label="%s">' % (w, h, w, h, escape(label, quote=True)) + CSS
                + '<defs><radialGradient id="bg" cx="%s" cy=".45" r=".9"><stop offset="0" stop-color="%s"/>'
                  '<stop offset="1" stop-color="%s"/></radialGradient></defs>' % bg
                + '<rect width="100%" height="100%" rx="14" fill="url(#bg)"/>' + body + "</svg>")


def text(x, y, size, lines, cls, lead=1.5):
    return "".join('<text class="%s" x="%g" y="%g" font-size="%g">%s</text>'
                   % (cls, x, y + i * size * lead, size, escape(s)) for i, s in enumerate(lines))


def project(name, title, wide, narrow, art, light, dark, thread, flip=False):
    label = title + ". " + " ".join(wide)
    ax, tx = (710, 52) if flip else (180, 372)
    rule = ('<path class="draw" pathLength="1" d="M%g %gq28 -9 56 0t56 0" fill="none" stroke="%s" '
            'stroke-width="2.5" stroke-linecap="round"/>')
    svg(name, 880, 290, label,
        '<g transform="translate(%d 145)">%s</g>' % (ax, art)
        + text(tx, 116, 38, [title], "h") + rule % (tx, 142, thread)
        + text(tx, 180, 17.5, wide, "p"), ("%.2f" % (ax / 880), light, dark))
    svg(name + "-narrow", 440, 362 + 27 * len(narrow), label,
        '<g transform="translate(220 145)">%s</g>' % art
        + text(30, 308, 33, [title], "h") + rule % (30, 328, thread)
        + text(30, 360, 18, narrow, "p"), (".5", light, dark))


def motto(name, w, h, size, lines, y):
    """The opening line, set down piece by piece."""
    out = []
    for i, line in enumerate(lines):
        out.append('<text class="h drop" text-anchor="middle" x="%g" y="%g" font-size="%g" font-style="italic" '
                   'style="animation-delay:%.1fs">%s</text>' % (w / 2, y + i * size * 1.32, size, i * .45, escape(line)))
    colours = PETAL[1:] + GOLD[1:] + BLUE[1:3] + LEAF[1:]
    count = w // 22
    for k in range(count):
        x = (w - count * 20) / 2 + k * 20
        yy = h - 38 + 9 * math.sin(k / count * math.tau)
        out.append(use(x + 3, yy, colours[k * 5 % len(colours)],
                       ' class="drop" style="animation-delay:%.2fs"' % (.9 + k * .035)))
    svg(name, w, h, " ".join(lines), defs(13, 4) + "".join(out), (".5", "#1a4a4d", "#0a2023"))


def strand(name, w, h, rows):
    """Tools as long glass beads threaded on a slack line."""
    paints = [(PETAL[1], CREAM), (GOLD[2], "#3a1026"), (BLUE[0], CREAM),
              (LEAF[0], CREAM), (PETAL[5], "#3a1026"), (BLUE[2], "#0d2629")]
    out, n, gap = [], 0, h / len(rows)
    for i, row in enumerate(rows):
        mid, sag = gap * (i + .5), 26 if len(rows) == 1 else 10

        def curve(x):
            return mid - sag / 2 + sag * (1 - (2 * x / w - 1) ** 2)

        out.append('<path d="M0 %gQ%g %g %d %g" fill="none" stroke="%s" stroke-opacity=".7" stroke-width="1.5"/>'
                   % (curve(0), w / 2, 2 * curve(w / 2) - curve(0), w, curve(0), GOLD[3]))
        widths = [len(t) * 8.7 + 28 for t in row]
        x = (w - sum(widths) - 20 * (len(row) + 1)) / 2
        for k in range(len(row) + 1):
            out.append('<g class="lift" style="animation-delay:-%.1fs">%s</g>'
                       % (n * .7, use(x + 3.5, curve(x + 10) - 6.5, GOLD[1 + k % 3])))
            x += 20
            if k == len(row):
                break
            fill, ink = paints[n % 6]
            y, bw = curve(x + widths[k] / 2), widths[k]
            box = '<rect x="%.1f" y="%.1f" width="%.1f" height="38" rx="12" fill="%s"/>'
            out.append('<g class="lift" style="animation-delay:-%.1fs">' % (n * .7 + .35)
                       + box % (x, y - 19, bw, fill) + box % (x, y - 19, bw, "url(#g)")
                       + '<text x="%.1f" y="%.1f" text-anchor="middle" font-size="16" font-weight="600" '
                         'font-family="%s" fill="%s">%s</text></g>' % (x + bw / 2, y + 5.5, SANS, ink, row[k]))
            x += bw
            n += 1
    svg(name, w, h, ", ".join(t for r in rows for t in r), defs(13, 4) + "".join(out),
        (".5", "#173f42", "#0a2023"))


if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    motto("motto", 880, 190, 34, ["I write code the way beadwork is made:", "small pieces, placed on purpose."], 66)
    motto("motto-narrow", 440, 236, 29,
          ["I write code the way", "beadwork is made:", "small pieces,", "placed on purpose."], 50)
    project("atelier", "Bead Atelier",
            ["A free seed bead pattern maker. Draw a bracelet,", "earring or charm in the browser, check it in 3D,",
             "then export a PDF chart and bead list."],
            ["A free seed bead pattern maker. Draw a", "bracelet, earring or charm in the browser,",
             "check it in 3D, then export a PDF chart", "and bead list."],
            art_atelier(), "#1b5155", "#0a2225", PETAL[3])
    project("library", "Bead Colour Library",
            ["206 beading colours, sorted by finish before hue,", "because a matte blue and a metallic blue",
             "are not the same blue."],
            ["206 beading colours, sorted by finish", "before hue, because a matte blue and a",
             "metallic blue are not the same blue."],
            art_library(), "#4a1a38", "#1d0a18", GOLD[2], flip=True)
    project("lidou", "Lidou 立豆",
            ["A mobile app for making artwork, with AR preview.", "The link goes to its support and privacy pages."],
            ["A mobile app for making artwork, with AR", "preview. The link goes to its support and",
             "privacy pages."],
            art_lidou(), "#234a80", "#0c1a30", BLUE[2])
    strand("tools", 880, 130, [["TypeScript", "React", "Three.js", "Tailwind CSS", "Supabase", "Cloudflare Workers"]])
    strand("tools-narrow", 440, 230,
           [["TypeScript", "React", "Three.js"], ["Tailwind CSS", "Supabase"], ["Cloudflare Workers"]])
