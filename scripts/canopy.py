#!/usr/bin/env python3
"""Draw the canopy of public/index.html and public/404.html as an inline SVG on stdout.

Usage: canopy.py > canopy.svg, then paste the <svg> element into both pages.
       canopy.py leaves prints the four single crowns of "How a change gets in" (index.html).
A forest canopy seen from below: tree crowns grow close and never touch; one is highlighted.
The seed is fixed, so the same Python gives the same drawing. Standard library only.
"""
import math
import random
import sys

SIZE = 1000       # viewBox is SIZE x SIZE
SPACING = 138     # smallest distance between two trunks
REACH = 115       # largest crown radius
GAP = 5.5         # half of the sky between two crowns
STEPS = 48        # outline points per crown
TURN = 2 * math.pi


def trunks():
    """Random points that keep their distance."""
    pts, tries = [], 0
    while len(pts) < 64 and tries < 40000:
        tries += 1
        p = (random.uniform(-120, SIZE + 120), random.uniform(-120, SIZE + 120))
        if all(math.dist(p, q) > SPACING for q in pts):
            pts.append(p)
    return pts


def clip(poly, a, b):
    """Keep the part of poly nearer to trunk a than to trunk b, minus the gap."""
    mx, my, d = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.dist(a, b)
    nx, ny = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        fp = (p[0] - mx) * nx + (p[1] - my) * ny + GAP
        fq = (q[0] - mx) * nx + (q[1] - my) * ny + GAP
        if fp <= 0:
            out.append(p)
        if fp * fq < 0:
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def ray(poly, a, angle):
    """Distance from trunk a to the edge of poly in one direction."""
    dx, dy, best = math.cos(angle), math.sin(angle), 1e9
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        ex, ey = q[0] - p[0], q[1] - p[1]
        den = dx * ey - dy * ex
        if abs(den) < 1e-9:
            continue
        r = ((p[0] - a[0]) * ey - (p[1] - a[1]) * ex) / den
        u = ((p[0] - a[0]) * dy - (p[1] - a[1]) * dx) / den
        if r > 0 and -1e-6 <= u <= 1 + 1e-6:
            best = min(best, r)
    return best


def radii(a, pts):
    """Crown radius per direction: the free space, corners rounded, lobes cut inwards."""
    poly = [(a[0] + REACH * math.cos(k * math.pi / 12), a[1] + REACH * math.sin(k * math.pi / 12))
            for k in range(24)]
    for b in pts:
        if b is not a:
            poly = clip(poly, a, b)
    phase = [random.uniform(0, 6.3) for _ in range(3)]
    out = []
    for k in range(STEPS):
        t = TURN * k / STEPS
        r = min(ray(poly, a, t), sum(ray(poly, a, t + s) for s in (-.35, -.17, .17, .35)) / 4)
        out.append(r * (0.965 - 0.035 * math.sin(9 * t + phase[0])
                        - 0.022 * math.sin(17 * t + phase[1])))
    return out


def outline(points):
    """Smooth closed path through the midpoints."""
    def mid(p, q):
        return (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
    m = mid(points[-1], points[0])
    d = f"M{m[0]:.0f} {m[1]:.0f}"
    for i, p in enumerate(points):
        m = mid(p, points[(i + 1) % len(points)])
        d += f"Q{p[0]:.0f} {p[1]:.0f} {m[0]:.0f} {m[1]:.0f}"
    return d + "Z"


def twigs(a, rad):
    """Five to seven branches from the trunk, each with two side twigs."""
    def at(r, angle):
        return a[0] + r * math.cos(angle), a[1] + r * math.sin(angle)

    def radius(angle):
        return rad[int((angle % TURN) / TURN * STEPS) % STEPS]

    d, count, start = "", random.randint(5, 7), random.uniform(0, 6.3)
    for j in range(count):
        t = start + TURN * j / count + random.uniform(-.2, .2)
        r, bend = radius(t), random.uniform(-.25, .25)
        q, z, fork = at(r * .45, t + bend), at(r * .86, t), at(r * .5, t + bend * .6)
        d += f"M{a[0]:.0f} {a[1]:.0f}Q{q[0]:.0f} {q[1]:.0f} {z[0]:.0f} {z[1]:.0f}"
        for s in (-.32, .32):
            y = at(min(.8 * r, .84 * radius(t + s)), t + s)
            d += f"M{fork[0]:.0f} {fork[1]:.0f}L{y[0]:.0f} {y[1]:.0f}"
    return d


def leaf(seed, kind):
    """One round crown on its own, for a step of a list."""
    random.seed(seed)
    a = (0, 0)
    rad = radii(a, [a])
    points = [(r * math.cos(TURN * k / STEPS), r * math.sin(TURN * k / STEPS))
              for k, r in enumerate(rad)]
    line = "own-b" if kind == "own" else "b"
    return ('<svg class="leaf" viewBox="-120 -120 240 240" aria-hidden="true" focusable="false">'
            f'<path class="{kind}" d="{outline(points)}"/>'
            f'<path class="{line}" d="{twigs(a, rad)}"/></svg>')


def main():
    random.seed(11)
    pts = trunks()
    own = min(pts, key=lambda p: math.dist(p, (560, 470)))
    crowns, branches = [], []
    for a in pts:
        # The clearing for the text: no crowns towards the lower left and the bottom.
        if a is not own and a[0] + (SIZE - a[1]) * 0.75 < 330 + 60 * math.sin(a[1] / 90):
            continue
        if a is not own and a[1] - a[0] * 0.25 > 760:
            continue
        rad = radii(a, pts)
        points = [(a[0] + r * math.cos(TURN * k / STEPS), a[1] + r * math.sin(TURN * k / STEPS))
                  for k, r in enumerate(rad)]
        if max(y for _, y in points) > SIZE - 4:
            continue
        # .edge crowns leave the picture on the left; style.css hides them on wide screens.
        edge = " edge" if min(x for x, _ in points) < 0 else ""
        crown = "own" if a is own else f"c{random.randrange(1, 4)}"
        crowns.append(f'<path class="{crown}{edge}" d="{outline(points)}"/>')
        branches.append(f'<path class="{"own-b" if a is own else "b"}{edge}" d="{twigs(a, rad)}"/>')
    print(f'<svg class="canopy" viewBox="0 0 {SIZE} {SIZE}" aria-hidden="true" focusable="false">')
    print("\n".join(crowns + branches))
    print("</svg>")


if __name__ == "__main__":
    if sys.argv[1:] == ["leaves"]:
        for seed, kind in ((3, "c1"), (5, "c2"), (8, "c3"), (13, "own")):
            print(leaf(seed, kind))
    else:
        main()
