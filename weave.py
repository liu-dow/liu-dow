"""Weaves the avatar and banner, one bead at a time. No dependencies."""
import math
import os
import random

GROUND = ["#0f2b2e", "#113135", "#0d2629", "#143a3d"]
PETAL = ["#7d1836", "#b3243f", "#dd3f45", "#f2694f", "#f99a72", "#fdc7a2"]
HEART = ["#3a1026", "#f4b62f", "#ffd866"]
LEAF = ["#1f6b54", "#2f8f68", "#63b985"]
BLUE = ["#2b5f9e", "#4d8fd0", "#9cc9ee", "#d9ecfa"]
GOLD = ["#c98a1c", "#f4b62f", "#ffd866", "#ffe9a8"]
CREAM = "#fff1dc"


def bloom(dx, dy, R, ramp, petals=5, rot=0.0, heart=HEART):
    """Colour of a flower at offset (dx, dy), or None outside it."""
    r = math.hypot(dx, dy) / R
    a = math.atan2(dy, dx) + rot
    if r < .11:
        return heart[0]
    if r < .25:
        return heart[1 + (int((a + 9) * 14 / math.pi) + int(r * 30)) % 2]
    n = len(ramp) - 1
    # a small inner ring of petals sits on top of a larger outer ring
    rings = ((.62, math.pi / petals, .14), (1.0, 0, -.04))
    for size, off, lift in rings if R > 5 else rings[1:]:
        c = abs(math.cos((a + off) * petals / 2))
        edge = size * (.58 + .42 * c ** .55)
        if r <= edge:
            if c < .24:
                return ramp[0]  # seam between petals
            t = (r - .2) / (edge - .2)
            v = .12 + .84 * t + lift - (.18 if c < .5 else 0)
            return ramp[max(0, min(n, round(v * n)))]
        if size < 1 and r <= edge + .085:
            return ramp[0 if c > .5 else 1]  # shadow under the inner ring
    return None


def defs(size, radius):
    box = '<rect width="%g" height="%g" rx="%g" fill="' % (size, size, radius)
    return ('<defs><linearGradient id="g" x2="0" y2="1">'
            '<stop offset="0" stop-color="#fff" stop-opacity=".12"/>'
            '<stop offset=".22" stop-color="#fff" stop-opacity=".4"/>'
            '<stop offset=".45" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#000" stop-opacity=".36"/></linearGradient>'
            '<g id="b">' + box + 'currentColor"/>' + box + 'url(#g)"/></g></defs>')


def bead(x, y, c, extra=""):
    return '<use href="#b" x="%g" y="%g" color="%s"%s/>' % (round(x, 1), round(y, 1), c, extra)


def avatar(path, N=27, S=1024):
    """Peyote stitch: every other column drops by half a bead."""
    rnd = random.Random(7)
    w, mid, R = S / N, (N - 1) / 2, N * .435
    out = []
    for i in range(N):
        for j in range(-1, N + 1):
            row = j + (.5 if i % 2 else 0)
            dx, dy = i - mid, row - mid
            c = bloom(dx, dy, R, PETAL, 5, math.pi / 2)
            if c is None:
                c = rnd.choice(GROUND)
                # leaves tucked between the petals
                k = abs(math.sin((math.atan2(dy, dx) + math.pi / 2) * 2.5))
                if math.hypot(dx, dy) / R < .97 and k > .90:
                    c = LEAF[2] if k > .985 else LEAF[1]
            out.append(bead(i * w + 1, row * w + 1, c))
    with open(path, "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (S, S, S, S)
                + defs(round(w - 2, 1), round(w * .24, 1))
                + '<rect width="100%" height="100%" fill="#071a1c"/>' + "".join(out) + "</svg>")


FONT = {
    "l": ["110", "010", "010", "010", "010", "010", "111"],
    "i": ["010", "000", "110", "010", "010", "010", "111"],
    "u": ["00000", "00000", "10001", "10001", "10001", "10011", "01101"],
    "-": ["0000", "0000", "0000", "1111", "0000", "0000", "0000"],
    "d": ["00001", "00001", "01101", "10011", "10001", "10011", "01101"],
    "o": ["00000", "00000", "01110", "10001", "10001", "10001", "01110"],
    "w": ["00000", "00000", "10001", "10001", "10101", "10101", "01010"],
}

CSS = """<style>.t{fill:#fff;opacity:0;animation:t 6s ease-in-out infinite}
@keyframes t{0%,84%,100%{opacity:0}92%{opacity:.55}}
.f0,.f1,.f2{animation:a 9s ease-in-out infinite}.f1{animation-name:b}.f2{animation-name:c}
@keyframes a{50%{transform:translate(5px,-9px)}}
@keyframes b{50%{transform:translate(-4px,8px)}}
@keyframes c{50%{transform:translate(8px,4px)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>"""


def banner(path, C=92, R=30, w=14):
    """Loom weave on the left, coming loose into single beads on the right."""
    rnd = random.Random(21)
    grid = {(i, j): rnd.choice(GROUND) for i in range(C) for j in range(R)}

    def put(cx, cy, rad, ramp, petals, rot=0, heart=HEART):
        for i, j in grid:
            c = bloom(i - cx, j - cy, rad, ramp, petals, rot, heart)
            if c:
                grid[i, j] = c

    def stem(x, top, sway):
        for j in range(top, R):
            i = round(x + sway * math.sin((j - top) / 7))
            grid[i, j] = LEAF[1]
            if (j - top) % 6 == 3:
                side = 1 if (j // 6) % 2 else -1
                for k in range(1, 5):
                    for z in ((0, 1) if 1 < k < 4 else (0,)):
                        p = (i + side * k, j - k // 2 + z)
                        if p in grid:
                            grid[p] = LEAF[0 if z else 2]

    for s in ((14, 18, 1.5), (30, 23, -1), (68, 24, 1), (80, 15, -2), (44, 25, 1), (56, 26, -1)):
        stem(*s)
    put(14, 12.5, 11.4, PETAL, 5, math.pi / 2)
    put(30, 22, 4.8, BLUE, 5, math.pi / 2)
    put(80, 11, 7.6, BLUE, 6, .2)
    put(68, 23.5, 4.6, PETAL[1:], 5, math.pi / 2)
    put(44, 23.5, 3.9, GOLD, 5, math.pi / 2, ["#3a1026", "#7d1836", "#b3243f"])
    put(56, 25, 3.3, PETAL[2:], 5, math.pi / 2)

    x = 30
    for ch in "liu-dow":
        for r, line in enumerate(FONT[ch]):
            for k, bit in enumerate(line):
                if bit == "1":
                    grid[x + k, 7 + r] = CREAM
        x += len(FONT[ch][0]) + 1

    fixed, loose = [], []
    for (i, j), c in sorted(grid.items()):
        X, Y = i * w + .7, j * w + .7
        p = max(0, (i - 74 + (j - 15) * .22) / 18) ** 1.5
        if rnd.random() < p:
            if c in GROUND or rnd.random() < .08:
                continue  # thread left bare
            X = min(X + rnd.uniform(-4, 150) * p, C * w - 26)
            Y += rnd.uniform(-30, 46) * p
            loose.append(bead(X, Y, c, ' class="f%d" style="animation-delay:-%.1fs"'
                              % (rnd.randrange(3), rnd.random() * 9)))
        else:
            fixed.append(bead(X, Y, c))
            if c not in GROUND and rnd.random() < .05:
                fixed.append('<rect class="t" x="%g" y="%g" width="12.6" height="12.6" rx="3.4" '
                             'style="animation-delay:-%.1fs"/>' % (round(X, 1), round(Y, 1), rnd.random() * 6))
    W, H = C * w, R * w
    warp = "".join('<path d="M0 %gH%d"/>' % (j * w + w / 2, W) for j in range(R))
    with open(path, "w") as f:
        f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
                'role="img" aria-label="liu-dow, woven in seed beads among flowers">' % (W, H, W, H)
                + CSS + defs(12.6, 3.4)
                + '<rect width="100%" height="100%" rx="14" fill="#071a1c"/>'
                + '<g stroke="#2a5552">' + warp + "</g>" + "".join(fixed) + "".join(loose) + "</svg>")


if __name__ == "__main__":
    os.makedirs("assets", exist_ok=True)
    avatar("assets/avatar.svg")
    banner("assets/banner.svg")
