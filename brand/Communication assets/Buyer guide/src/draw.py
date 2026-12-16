"""Drawings for the Signature Pianos Yamaha buyer's guide, written as inline SVG.

build.py replaces every <!--draw:NAME--> in guide.src.html with one of these, inline, so the drawings
use the page's own fonts. Every drawing is laid out in page millimetres: one SVG unit is one millimetre
on the A4 page, so type sizes and line weights are the same in every drawing and match the text around
them. Labels are Jost 10 pt; nothing is set below 9 pt. Hammer Felt marks felt, and only felt.
"""
import math
import os
from functools import lru_cache
from html import escape as _esc

INK, IVORY, FELT = '#16222E', '#F3F0E9', '#4A1520'
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
PT = 25.4 / 72                 # millimetres per point
TL = 10 * PT                   # the label size, 10 pt
QUIET = '#4D555D'              # Ink at three quarters on Key Ivory, for secondary labels
WOOD = '#E9E5DB'               # timber in section
LINE, LINE2, HAIR = .3, .2, .14
FACES = {'jost': ('Jost-Regular.woff2', 'Jost', 400), 'jostm': ('Jost-Medium.woff2', 'Jost', 500),
         'disp': ('NotoSerifDisplay-ExtraCondensedMedium.woff2', 'SP Display', 500)}


@lru_cache(None)
def _metrics(face):
    from fontTools.ttLib import TTFont
    f = TTFont(os.path.join(ASSETS, FACES[face][0]))
    return f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm


def tw(s, size=TL, face='jost'):
    """Width in mm of one line of text, from the font's own advance widths."""
    cmap, hmtx, upm = _metrics(face)
    return sum(hmtx[cmap.get(ord(c), cmap[ord('n')])][0] for c in s) / upm * size


def T(x, y, s, size=TL, anchor='start', face='jost', fill=INK, lh=None):
    """Text at a first baseline y; '\n' breaks lines."""
    _, fam, wt = FACES[face]
    lh = lh or size * 1.3
    spans = ''.join(f'<tspan x="{x:.2f}" dy="{0 if i == 0 else lh:.2f}">{_esc(l)}</tspan>' for i, l in enumerate(s.split('\n')))
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="{fam}" font-weight="{wt}" font-size="{size:.3f}" '
            f'fill="{fill}" text-anchor="{anchor}">{spans}</text>')


def L(pts, w=HAIR, color=INK, dash=None, dot=False):
    d = 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ''
    out = f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}"{da}/>'
    if dot:
        x, y = pts[-1]
        out += f'<circle cx="{x:.2f}" cy="{y:.2f}" r=".55" fill="{color}"/>'
    return out


def R(x, y, w, h, fill='#fff', stroke=INK, sw=LINE):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'


def P(d, fill='#fff', stroke=INK, sw=LINE):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'


def note(tx, ty, s, target, face='jost', elbow=None):
    """A leader label: text with its first baseline at (tx, ty), a hairline from just left of the text to the target, a dot on it."""
    start = (tx - 1.2, ty - TL * .34)
    return T(tx, ty, s, face=face) + L([start] + ([elbow] if elbow else []) + [target], dot=True)


def svg2(w, h, body, title, defs=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}mm" height="{h:g}mm" '
            f'role="img"><title>{_esc(title)}</title>{defs}{body}</svg>')


def hatch(pid, angle=45, gap=.7, w=.12, color=INK):
    return (f'<pattern id="{pid}" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse" patternTransform="rotate({angle})">'
            f'<line x1="0" y1="0" x2="0" y2="{gap}" stroke="{color}" stroke-width="{w}"/></pattern>')


def _halo(svg_text):
    """Ivory behind text so lines never cut through letters."""
    return svg_text.replace('<text ', f'<text stroke="{IVORY}" stroke-width="1.1" stroke-linejoin="round" paint-order="stroke" ', 1)


def _scaled(body, k, dx=0.0, dy=0.0):
    """Draw a figure at k times its size; its labels are set outside the group so they stay at 10 pt."""
    return f'<g transform="translate({dx:g} {dy:g}) scale({k:g})">{body}</g>'


def _caption(x, y, head, sub):
    return T(x, y, head, face='jostm') + T(x, y + TL * 1.3, sub, fill=QUIET)


# ---------------------------------------------------------------- find your piano: the three sizes
def _rects(rs, x0, floor, s, fill=INK):
    """Rectangles given in centimetres from the floor (x, y, w, h), drawn at s mm to the cm."""
    return ''.join(f'<rect x="{x0 + x * s:.2f}" y="{floor - (y + h) * s:.2f}" width="{w * s:.2f}" height="{h * s:.2f}" '
                   f'fill="{fill}"/>' for x, y, w, h in rs)


def height_figure(kind, cm, width=44, height=33):
    """One piano at 1:50 as a solid shape. An upright from the front, standing on a floor line, of the given
    height; a grand from above, keys at the foot, of the given length."""
    s = .2
    foot = height - .5
    if kind == 'grand':
        Lg, W = cm, 149
        x0 = 1.0
        X = lambda x: x0 + x * s
        Y = lambda y: foot - y * s
        d = (f'M{X(0):.2f},{Y(0):.2f} L{X(W):.2f},{Y(0):.2f} L{X(W):.2f},{Y(45):.2f} '
             f'C{X(W):.2f},{Y(.60 * Lg):.2f} {X(.55 * W):.2f},{Y(.58 * Lg):.2f} {X(.47 * W):.2f},{Y(.80 * Lg):.2f} '
             f'C{X(.42 * W):.2f},{Y(.95 * Lg):.2f} {X(.30 * W):.2f},{Y(Lg):.2f} {X(.12 * W):.2f},{Y(Lg):.2f} '
             f'Q{X(0):.2f},{Y(Lg):.2f} {X(0):.2f},{Y(Lg - 12):.2f} Z')
        body = f'<path d="{d}" fill="{INK}"/>' + _rects([(7, 3, W - 14, 14)], x0, foot, s, fill=IVORY)
        return svg2(width, height, body, f'A grand piano {cm} cm long, seen from above, at 1:50')
    H = cm
    W = 150 if cm < 125 else 153
    x0 = 1.0
    solid = [(-1, H - 3, W + 2, 3), (0, 75, W, H - 78), (0, 64, W, 11),          # top, case, keybed
             (10, 9, W - 20, 55), (0, 9, 7, 55), (W - 7, 9, 7, 55),             # lower panel, legs
             (-2, 0, 13, 9), (W - 11, 0, 13, 9),                                # toe blocks
             (W / 2 - 15, 2, 6, 4), (W / 2 - 3, 2, 6, 4), (W / 2 + 9, 2, 6, 4)]  # pedals
    keys = [(6, 70, W - 12, 4.5)]
    body = _rects(solid, x0, foot, s) + _rects(keys, x0, foot, s, fill=IVORY)
    body += L([(0, foot + .25), (width - 4, foot + .25)], w=LINE2)
    return svg2(width, height, body, f'An upright piano {cm} cm tall, from the front, at 1:50')


# ---------------------------------------------------------------- five parts to know
def back_posts(width=102, height=40):
    """The back of an upright from behind: straight posts against the X-type back post of Yamaha's UX models. Schematic."""
    pw, ph, top = 38.0, 27.0, .6
    o = []

    def rails(x0):
        o.append(R(x0, top, pw, 2.8, fill=WOOD, sw=LINE2))
        o.append(R(x0, top + ph - 3.4, pw, 3.4, fill=WOOD, sw=LINE2))
        for sx in (x0, x0 + pw - 2.8):
            o.append(R(sx, top, 2.8, ph, fill=WOOD, sw=LINE2))

    x0 = 0.0
    o.append(R(x0, top, pw, ph, fill='#fff', sw=LINE))
    for f in (.28, .5, .72):
        o.append(R(x0 + pw * f - 1.4, top + 2.8, 2.8, ph - 6.2, fill=WOOD, sw=LINE2))
    rails(x0)
    o.append(_caption(x0, top + ph + 4.8, 'Straight posts', 'most uprights'))
    x1 = 54.0
    o.append(R(x1, top, pw, ph, fill='#fff', sw=LINE))
    ax, ay, bx, by = x1 + 2.8, top + 2.8, x1 + pw - 2.8, top + ph - 3.4
    for (sx, sy, ex, ey) in ((ax, ay, bx, by), (bx, ay, ax, by)):
        ang = math.atan2(ey - sy, ex - sx)
        nx, ny = -math.sin(ang) * 1.4, math.cos(ang) * 1.4
        o.append(P(f'M{sx + nx:.2f},{sy + ny:.2f} L{ex + nx:.2f},{ey + ny:.2f} L{ex - nx:.2f},{ey - ny:.2f} L{sx - nx:.2f},{sy - ny:.2f} Z',
                   fill=WOOD, sw=LINE2))
    rails(x1)
    o.append(_caption(x1, top + ph + 4.8, 'X-type back post', 'Yamaha’s UX models'))
    return svg2(width, height, ''.join(o),
                'The back of an upright seen from behind: straight back posts, and the X-type back post of Yamaha’s UX models')


def agraffe_pair(width=102, height=40):
    """Where a string starts to sound: under one pressure bar, or through its own agraffe. Side section, front to the right."""
    defs = hatch('ag-iron', 45, .75, .12) + hatch('ag-wood', 90, 1.6, .1, QUIET)
    o = []

    def common(x0):
        o.append(R(x0, 1, 7, 21, fill=WOOD, sw=LINE2))                               # pin block
        o.append(R(x0, 1, 7, 21, fill='url(#ag-wood)', stroke='none', sw=0))
        o.append(R(x0 + 7, 1, 3, 37, fill='#fff', sw=LINE2))                         # iron frame
        o.append(R(x0 + 7, 1, 3, 37, fill='url(#ag-iron)', stroke='none', sw=0))
        o.append(R(x0 + 2, 5.2, 14, 2.0, fill='#fff', sw=LINE2))                      # tuning pin
        o.append(R(x0 + 15, 4.8, 2.6, 2.8, fill='#fff', sw=LINE2))
        for k in range(4):
            cx = x0 + 11.4 + k * .75
            o.append(L([(cx, 4.6), (cx + .35, 7.8)], w=.22))

    x0 = 0.0
    common(x0)
    o.append(P(f'M{x0 + 10},{21.4} l1.6,1.2 l-1.6,1.2 z', fill='#fff', sw=LINE2))     # bearing on the frame
    o.append(L([(x0 + 12.4, 7.8), (x0 + 11.75, 22.6), (x0 + 11.75, 40)], w=.3))         # string
    o.append(R(x0 + 12.1, 17.8, 4.2, 3.6, fill='#fff', sw=LINE2))                       # the bar
    o.append(L([(x0 + 8.0, 19.6), (x0 + 16.3, 19.6)], w=HAIR, dash='.5 .4'))
    o += [note(x0 + 21, 6.6, 'tuning pin', (x0 + 17.8, 6.2)),
          note(x0 + 21, 17.4, 'pressure bar:\none for all', (x0 + 16.3, 18.8), face='jostm'),
          note(x0 + 21, 35.6, 'iron frame', (x0 + 9.4, 33.0))]
    x1 = 54.0
    common(x1)
    o.append(R(x1 + 8.2, 20.8, 1.8, 2.6, fill='#fff', sw=HAIR))                         # threaded shank
    for k in range(4):
        o.append(L([(x1 + 8.3 + k * .45, 20.8), (x1 + 8.55 + k * .45, 23.4)], w=HAIR))
    o.append(P(f'M{x1 + 10},{19.8} h1.0 v1.0 h4.6 a1.2,1.2 0 0 1 1.2,1.2 v.6 a1.2,1.2 0 0 1 -1.2,1.2 h-4.6 v1.0 h-1.0 z',
               fill='#fff', sw=LINE2))
    o.append(f'<circle cx="{x1 + 13.9:.2f}" cy="22.1" r=".55" fill="#fff" stroke="{INK}" stroke-width="{HAIR}"/>')
    o.append(L([(x1 + 12.6, 7.8), (x1 + 13.9, 21.6), (x1 + 13.9, 40)], w=.3))
    o += [note(x1 + 21, 6.6, 'tuning pin', (x1 + 17.8, 6.2)),
          note(x1 + 21, 17.4, 'agraffe:\none per string', (x1 + 16.6, 20.6), face='jostm'),
          note(x1 + 21, 35.6, 'iron frame', (x1 + 9.4, 33.0))]
    return svg2(width, height, ''.join(o),
                'Side section of the top of an upright’s strings: one pressure bar holding all the strings, and an agraffe for each string', defs)


def _hammer(cx, cy, under, shank=12.0):
    """One upright hammer head in profile, crown to the left, striking a string."""
    o = [R(cx + 6.0, cy - 1.1, shank, 2.2, fill=WOOD, sw=LINE2),
         P(f'M{cx + 3.2},{cy - 13.5} C{cx - 2.5},{cy - 13.2} {cx - 9.2},{cy - 6.5} {cx - 9.2},{cy} '
           f'C{cx - 9.2},{cy + 6.5} {cx - 2.5},{cy + 13.2} {cx + 3.2},{cy + 13.5} Z', fill='#fff', sw=LINE)]
    if under:
        o.append(P(f'M{cx + 3.2},{cy - 10.4} C{cx - 1.0},{cy - 10.0} {cx - 5.9},{cy - 5.0} {cx - 5.9},{cy} '
                   f'C{cx - 5.9},{cy + 5.0} {cx - 1.0},{cy + 10.0} {cx + 3.2},{cy + 10.4} Z', fill=FELT, stroke=FELT, sw=HAIR))
    o.append(P(f'M{cx + 8.6},{cy - 11.2} H{cx + 2.2} C{cx - .6},{cy - 8.0} {cx - 3.0},{cy - 3.6} {cx - 3.0},{cy} '
               f'C{cx - 3.0},{cy + 3.6} {cx - .6},{cy + 8.0} {cx + 2.2},{cy + 11.2} H{cx + 8.6} Z', fill=WOOD, sw=LINE2))
    o.append(L([(cx - 9.5, cy - 15.5), (cx - 9.5, cy + 15.5)], w=.3))
    return o


def hammer_pair(width=102, height=40):
    """Two hammer heads: one layer of felt, and a soft top felt over a harder underfelt."""
    o = []
    cy = 15.6
    o += _hammer(10.6, cy, False)
    o.append(_caption(1.1, 35.6, 'One layer', 'of felt'))
    x2 = 46.0
    o += _hammer(x2, cy, True)
    o.append(_caption(x2 - 9.5, 35.6, 'Underfelt', 'two layers'))
    lx = x2 + 25.0
    o += [note(lx, 6.0, 'soft top felt', (x2 - 3.4, cy - 11.4), elbow=(x2 + 2.0, 4.9)),
          note(lx, 15.0, 'hard underfelt', (x2 - 4.4, cy - 6.0), elbow=(x2 + 4.0, 13.9))]
    return svg2(width, height, ''.join(o),
                'An upright hammer head in profile with one layer of felt, and one with a hard underfelt beneath a soft top felt')


def _upright_top(x0, slits):
    """The top half of an upright from the front: lid, upper panel, fallboard, keys. With slits, the UX1's tone escape."""
    W = 42.0
    o = [R(x0 - .6, 0, W + 1.2, 1.6, fill=WOOD, sw=LINE2),                  # lid
         R(x0, 1.6, W, 18.4, fill='#fff', sw=LINE),                        # upper panel
         R(x0 + 6.0, 4.0, W - 12.0, 13.4, fill='none', sw=HAIR),            # its moulding
         R(x0 + 13.0, 14.6, W - 26.0, 1.4, fill=WOOD, sw=LINE2),            # music rest
         R(x0 - 1.6, 20.0, 3.2, 9.6, fill='#fff', sw=LINE2),                # arms
         R(x0 + W - 1.6, 20.0, 3.2, 9.6, fill='#fff', sw=LINE2),
         R(x0 + 1.6, 20.0, W - 3.2, 4.6, fill='#fff', sw=LINE2),            # fallboard, open
         R(x0 + 1.6, 24.6, W - 3.2, 2.4, fill='#fff', sw=LINE2),            # keys
         R(x0 + 1.6, 27.0, W - 3.2, 2.0, fill='#fff', sw=LINE2)]            # key slip
    for i in range(1, 36):
        xk = x0 + 1.6 + i * (W - 3.2) / 36
        o.append(L([(xk, 24.6), (xk, 27.0)], w=.06))
    if slits:
        for sx in (x0 + 2.0, x0 + W - 4.4):
            for j in range(3):
                o.append(R(sx + j * .9, 4.0, .45, 13.4, fill=INK, stroke='none', sw=0))
    return ''.join(o)


def tone_escape(width=102, height=40):
    """The top of an upright from the front, closed and with the UX1's tone escape: slits either side of the upper panel."""
    o = [_upright_top(1.6, False), _upright_top(55.6, True),
         _caption(0, 35.0, 'Closed panel', 'most uprights'),
         _caption(54.0, 35.0, 'Tone escape', 'slits, as on the UX1')]
    return svg2(width, height, ''.join(o),
                'The top of an upright from the front: a closed upper panel, and the tone escape slits either side of the panel on a UX1')


def pedal_pair(width=102, height=40):
    """Muffler (felt lowered between hammers and strings) against sostenuto (only the dampers of keys already down stay up)."""
    o = [L([(4.0, 1.0), (4.0, 27.0)], w=.3),                                             # string
         P('M9.2,15.4 c-2.6,0 -3.0,5.6 0,5.6 h3 v-5.6 z', fill='#fff', sw=LINE2),        # hammer
         L([(12.2, 18.2), (20.0, 18.2)], w=.35),
         R(3.0, 2.4, 9.4, 2.4, fill=WOOD, sw=LINE2),                                     # muffler rail
         R(4.6, 4.8, 1.5, 19.0, fill=WOOD, sw=LINE2),                                    # the felt, lowered
         note(22.0, 8.6, 'felt between\nhammer and\nstring', (6.1, 10.0)),
         _caption(0, 35.0, 'Muffler', 'for quiet practice')]
    x0, n, pitch = 54.0, 7, 3.4
    held = {1, 2, 5}
    for i in range(n):
        x = x0 + i * pitch
        o.append(L([(x + 1.2, 1.0), (x + 1.2, 19.0)], w=.25))
        up = 2.8 if i in held else 0.0
        o.append(R(x, 6.0 - up, 2.4, 4.0, fill=WOOD if i in held else '#fff', sw=LINE2))
        o.append(R(x - .2, 21.0 + (1.0 if i in held else 0), 2.8, 5.0, fill=INK if i in held else '#fff', sw=LINE2))
    xr = x0 + n * pitch + 2.6
    o.append(note(xr, 5.0, 'dampers up', (x0 + 5 * pitch + 2.4, 4.4)))
    o.append(note(xr, 25.6, 'keys held', (x0 + 5 * pitch + 2.6, 24.4)))
    o.append(_caption(x0, 35.0, 'Sostenuto', 'only held notes ring on'))
    return svg2(width, height, ''.join(o),
                'The muffler lowers felt between hammers and strings; the sostenuto keeps up only the dampers of keys already held down')


# ---------------------------------------------------------------- name, serial and age
def serial_where(width=83, height=50):
    """Where to find the name and serial: an upright from the front with its top lid lifted, and the top of
    its iron frame drawn larger, with the model name and serial stamped below the tuning pins. Schematic."""
    dy = 9.0
    o = [f'<g transform="translate(0 {dy:g})">{_upright_top(1.6, False)}</g>']
    o.append(P(f'M1.0,{dy:.2f} L44.2,{dy:.2f} L41.6,{dy - 6.0:.2f} L3.6,{dy - 6.0:.2f} Z', fill=WOOD, sw=LINE2))   # the lid, lifted
    o.append(T(22.8, dy - 1.6, 'top lid', anchor='middle'))
    fx, fy, fw, fh = 50.0, 3.0, 32.4, 38.0
    o.append(L([(40.0, dy + 1.2), (fx, fy)], w=HAIR, dash='.6 .6'))
    o.append(L([(40.0, dy + 1.2), (fx, fy + fh)], w=HAIR, dash='.6 .6'))
    o.append(R(fx, fy, fw, fh, fill='#fff', sw=LINE))
    for row in range(3):
        for k in range(14):
            o.append(f'<circle cx="{fx + 3.4 + k * 1.95 + (row % 2) * .97:.2f}" cy="{fy + 3.4 + row * 2.1:.2f}" r=".5" fill="{INK}"/>')
    o.append(T(fx + 3.0, fy + 17.0, 'U1A', size=13 * PT, face='disp'))
    o.append(T(fx + 3.0, fy + 21.6, 'model name', fill=QUIET))
    o.append(T(fx + 3.0, fy + 29.4, '3500000', face='jostm'))
    o.append(T(fx + 3.0, fy + 34.0, 'serial number', fill=QUIET))
    o.append(T(fx + fw, fy + fh + 5.4, 'the top of the iron frame, drawn larger', anchor='end', fill=QUIET))
    return svg2(width, height, ''.join(o),
                'An upright with its top lid lifted, and the top of its iron frame, where the model name and serial number are stamped')


# ---------------------------------------------------------------- the UX5
def ux5_elevation(width=178, height=60):
    """A UX5 from the front at 1:25, large music desk up, with what sets it apart labelled beside it.
    Hidden parts are dashed: the agraffes at the top of the low and middle strings."""
    s, k = .5, .8                            # drawn at 1:20 in local units, then set at k of that size
    W, H = 154 * s, 131 * s
    kt = H - 74 * s
    X = lambda cm: cm * s
    o = [R(-.8, 0, W + 1.6, 1.6, sw=LINE),                                                # top lid
         R(0, 1.6, W, kt - 10.2 - 1.6, sw=LINE),                                          # upper case
         R(X(31), 4.6, 92 * s, 29 * s, sw=LINE),                                          # grand-style music desk, raised
         R(X(33.5), 5.8, 87 * s, 24 * s, fill='none', sw=HAIR),
         R(3.0, kt - 10.2, W - 6.0, 7.2, sw=LINE)]                                        # fallboard
    for ax in (-.8, W - 3.4):                                                             # arms
        o.append(R(ax, kt - 10.2, 4.2, 13.4, sw=LINE))
    kx = (W - 122.5 * s) / 2
    o.append(R(kx, kt - 3.0, 122.5 * s, 3.0, sw=LINE2))                                   # keys
    for i in range(1, 52):
        o.append(L([(kx + i * 122.5 * s / 52, kt - 3.0), (kx + i * 122.5 * s / 52, kt)], w=.05))
    o.append(R(3.4, kt, W - 6.8, 2.6, sw=LINE))                                            # key slip
    for lx in (2.6, W - 6.4):                                                             # legs and toe blocks
        o.append(R(lx, kt + 2.6, 3.8, H - kt - 6.2, sw=LINE))
        o.append(R(lx - 1.0, H - 3.6, 5.8, 3.4, sw=LINE))
    o.append(R(9.0, kt + 2.6, W - 18.0, H - kt - 6.8, sw=LINE))                           # lower panel
    o.append(L([(-5, H), (W + 4, H)], w=LINE2))
    px = W / 2
    pedal = {}
    for name, dx in (('soft', -4.6), ('sostenuto', 0), ('sustain', 4.6)):
        o.append(P(f'M{px + dx - 1.2:.2f},{H - 3.6:.2f} h2.4 l.5,2.6 h-3.4 z', fill=INK, sw=HAIR))
        pedal[name] = (px + dx, H - 3.6)
    o.append(L([(X(12), 3.4), (X(96), 3.4)], w=.35 / k, dash='.9 .6'))                     # hidden agraffes
    ox, oy = (width - W * k) / 2, 1.0
    G = lambda pt: (ox + pt[0] * k, oy + pt[1] * k)
    out = [_scaled(''.join(o), k, ox, oy)]

    def lab(x, y, head, body, target, right_aligned):
        anchor = 'end' if right_aligned else 'start'
        t = T(x, y, head, face='jostm', anchor=anchor) + T(x, y + TL * 1.32, body, fill=QUIET, anchor=anchor)
        sx = x + 1.4 if right_aligned else x - 1.4
        return t + L([(sx, y - 1.1), G(target)], dot=True)

    lx = ox - 8.0
    out.append(lab(lx, 4.6, 'Agraffes', 'hidden, so dashed', (X(12), 3.4), True))
    out.append(lab(lx, 24.0, 'Grand-style music desk', 'set forward', (X(31), 12.0), True))
    rx = ox + W * k + 16.0
    out.append(lab(rx, 46.0, 'Sostenuto', 'the middle pedal', pedal['sostenuto'], False))
    top, fl = oy, oy + H * k                                                              # dimensions
    dx = ox + W * k + 4.0
    out.append(L([(ox + W * k + 1.0, top), (dx + 1.5, top)], w=HAIR))
    out.append(L([(dx, top), (dx, fl)], w=HAIR))
    for yy in (top, fl):
        out.append(L([(dx - .8, yy + .8), (dx + .8, yy - .8)], w=.25))
    out.append(_halo(T(dx + 1.8, (top + fl) / 2 - 4.0, '131 cm')))
    dy = fl + 4.0
    for xx in (ox, ox + W * k):
        out.append(L([(xx, fl + 1.0), (xx, dy + 1.5)], w=HAIR))
        out.append(L([(xx - .8, dy + .8), (xx + .8, dy - .8)], w=.25))
    out.append(L([(ox, dy), (ox + W * k, dy)], w=HAIR))
    out.append(_halo(T(ox + W * k / 2, dy + 1.2, '154 cm', anchor='middle')))
    out.append(T(rx, 4.6, 'Front view, 1 : 25', face='jostm'))
    return svg2(width, height, ''.join(out), 'Front view of a Yamaha UX5 at 1:25 with its grand-style music desk raised, and what sets it apart')


# ---------------------------------------------------------------- the grands
# Lengths from Yamaha Japan's CX series specification page (jp.yamaha.com, opened 16 Dec 2026).
CX_LENGTHS = [('C1X', 161), ('C2X', 173), ('C3X', 186), ('C5X', 200), ('C6X', 212), ('C7X', 227)]


def cx_lengths(width=178):
    """The six CX grands as bars of their length at one scale, shortest first."""
    s = .56                                  # mm on the page per cm of piano
    x0, pitch, bh = 19.0, 9.6, 5.6
    o = []
    for i, (code, cm) in enumerate(CX_LENGTHS):
        y = 2.0 + i * pitch
        o.append(T(0, y + 5.6, code, size=18 * PT, face='disp'))
        o.append(R(x0, y + .6, cm * s, bh, fill=INK if code == 'C1X' else '#fff', sw=LINE2))
        o.append(T(x0 + cm * s + 2.6, y + 5.0, f'{cm} cm', size=11 * PT))
    y_axis = 2.0 + len(CX_LENGTHS) * pitch + .6
    o.append(L([(x0, 1.0), (x0, y_axis - 2.4)], w=LINE2))
    return svg2(width, y_axis, ''.join(o), 'The lengths of Yamaha’s six CX grands drawn to one scale, from the 161 cm C1X to the 227 cm C7X')
