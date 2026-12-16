"""Scale drawings for the Signature Pianos buyer's guide, written as inline SVG.

All geometry is in millimetres of the real piano, so every drawing of the same kind can share
one scale and be compared by eye. Colours are the brand palette; the hammer felt is drawn in
Hammer Felt because that is where the colour comes from.

Run from the repo root:  python "brand/Communication assets/Buyer guide/src/draw.py"
Writes src/drawings/*.svg, which build.py inlines into the guide.
"""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'drawings')
INK, INK2, IVORY, IVORY2, MIST, MIST2, FELT = '#16222E', '#3A4855', '#F3F0E9', '#E9E5DB', '#BCCEDA', '#DCE6ED', '#4A1520'

KEYBOARD = 1225   # 88 keys, mm
KEY_TOP = 745     # floor to top of the white keys on a Yamaha upright, approx.


def keys_front(x0, y0, width, depth, sw, black_at='top'):
    """A keyboard seen from slightly above: white keys with the black-key pattern.
    black_at is the edge of the strip where the black keys sit (the back of the keys)."""
    out = [f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{width:.1f}" height="{depth:.1f}" fill="#fff" stroke="{INK}" stroke-width="{sw}"/>']
    white = width / 52
    # black keys follow the 2-3 pattern; the first is the lone A# at the bass end
    pattern = [1] + [1, 1, 0, 1, 1, 1, 0] * 7 + [1, 1, 0]
    x = x0 + white
    for i, has in enumerate(pattern[:51]):
        if has and i not in (1,):
            by = y0 if black_at == 'top' else y0 + depth * 0.38
            out.append(f'<rect x="{x - white * 0.3:.1f}" y="{by:.1f}" width="{white * 0.6:.1f}" height="{depth * 0.62:.1f}" fill="{INK}"/>')
        x += white
    return ''.join(out)


def upright(height, width=1530, label=None, show_dims=True, sw=4):
    """Front elevation of an upright piano, floor at y = height."""
    H, W = height, width
    kt = H - KEY_TOP                 # y of the key tops
    cheek = 70
    kx0 = (W - KEYBOARD) / 2
    parts = []
    # top board and upper panel
    parts.append(f'<rect x="-12" y="0" width="{W + 24}" height="28" fill="{IVORY2}" stroke="{INK}" stroke-width="{sw}"/>')
    parts.append(f'<rect x="0" y="28" width="{W}" height="{kt - 150 - 28:.1f}" fill="#fff" stroke="{INK}" stroke-width="{sw}"/>')
    # a quiet inner panel line on the upper door
    parts.append(f'<rect x="90" y="70" width="{W - 180}" height="{kt - 150 - 110:.1f}" fill="none" stroke="{INK}" stroke-width="{sw * 0.5}" opacity=".5"/>')
    # fallboard, with the maker's name as a short line
    parts.append(f'<rect x="{cheek}" y="{kt - 150:.1f}" width="{W - 2 * cheek}" height="120" fill="#fff" stroke="{INK}" stroke-width="{sw}"/>')
    parts.append(f'<rect x="{W / 2 - 60:.1f}" y="{kt - 95:.1f}" width="120" height="7" fill="{INK2}"/>')
    # side arms (key cheeks)
    for x in (0, W - cheek):
        parts.append(f'<rect x="{x}" y="{kt - 150:.1f}" width="{cheek}" height="210" fill="{IVORY2}" stroke="{INK}" stroke-width="{sw}"/>')
    # keys and key slip
    parts.append(keys_front(kx0, kt - 30, KEYBOARD, 60, sw * 0.6))
    parts.append(f'<rect x="{cheek}" y="{kt + 30:.1f}" width="{W - 2 * cheek}" height="45" fill="#fff" stroke="{INK}" stroke-width="{sw}"/>')
    # legs down to the toe blocks
    for x in (18, W - 18 - 70):
        parts.append(f'<rect x="{x}" y="{kt + 75:.1f}" width="70" height="{H - kt - 75 - 70:.1f}" fill="{IVORY2}" stroke="{INK}" stroke-width="{sw}"/>')
        parts.append(f'<rect x="{x - 12}" y="{H - 70}" width="94" height="58" fill="{IVORY2}" stroke="{INK}" stroke-width="{sw}"/>')
        parts.append(f'<circle cx="{x + 35}" cy="{H - 7}" r="7" fill="{INK}"/>')
    # lower panel
    parts.append(f'<rect x="100" y="{kt + 75:.1f}" width="{W - 200}" height="{H - kt - 75 - 95:.1f}" fill="#fff" stroke="{INK}" stroke-width="{sw}"/>')
    # bottom board and three pedals
    parts.append(f'<rect x="100" y="{H - 95}" width="{W - 200}" height="55" fill="{IVORY2}" stroke="{INK}" stroke-width="{sw}"/>')
    for dx in (-110, 0, 110):
        parts.append(f'<path d="M{W / 2 + dx - 26:.1f},{H - 58} h52 l10,42 h-72 z" fill="{INK2}"/>')
    # floor
    parts.append(f'<line x1="-120" y1="{H}" x2="{W + 120}" y2="{H}" stroke="{INK}" stroke-width="{sw * 0.6}"/>')
    dims = ''
    if show_dims:
        # height dimension on the right, width underneath
        x = W + 90
        dims += (f'<g stroke="{INK2}" stroke-width="{sw * 0.6}" fill="none">'
                 f'<line x1="{x}" y1="0" x2="{x}" y2="{H}"/><line x1="{x - 25}" y1="0" x2="{x + 25}" y2="0"/><line x1="{x - 25}" y1="{H}" x2="{x + 25}" y2="{H}"/>'
                 f'<line x1="0" y1="{H + 80}" x2="{W}" y2="{H + 80}"/><line x1="0" y1="{H + 55}" x2="0" y2="{H + 105}"/><line x1="{W}" y1="{H + 55}" x2="{W}" y2="{H + 105}"/></g>'
                 f'<text x="{x + 30}" y="{H / 2}" font-family="Jost" font-size="64" fill="{INK}" transform="rotate(-90 {x + 30} {H / 2})" text-anchor="middle" dy="50">{H / 10:g} cm</text>'
                 f'<text x="{W / 2}" y="{H + 170}" font-family="Jost" font-size="64" fill="{INK}" text-anchor="middle">{W / 10:g} cm</text>')
    vb = (-140, -20, W + 330, H + (210 if show_dims else 40))
    title = f'<title>{label or "Upright piano"}, front view, {H / 10:g} cm tall</title>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}" role="img">{title}'
            + ''.join(parts) + dims + '</svg>')


def grand_plan(length, width=1490, label=None, sw=5, show_dims=True):
    """Plan view of a grand piano from above, keyboard at the top. Length includes the keys."""
    L, W = length, width
    k = 150  # depth of the keyboard in plan
    cheek = 70
    body = (f'M{cheek},{k} H{W} V{k + 0.26 * (L - k):.1f} '
            f'C{W},{k + 0.55 * (L - k):.1f} {0.62 * W:.1f},{k + 0.60 * (L - k):.1f} {0.42 * W:.1f},{k + 0.86 * (L - k):.1f} '
            f'C{0.30 * W:.1f},{L + 6:.1f} {0.02 * W:.1f},{L:.1f} 0,{k + 0.86 * (L - k):.1f} V{k} Z')
    # the rim, drawn as the outer case and a thin inner line (the plate edge)
    parts = [f'<path d="{body}" fill="#fff" stroke="{INK}" stroke-width="{sw}"/>']
    parts.append(f'<path d="{body}" fill="none" stroke="{INK}" stroke-width="{sw * 0.45}" opacity=".45" transform="translate({W * 0.5:.1f} {(k + L) * 0.5:.1f}) scale(0.9 0.93) translate({-W * 0.5:.1f} {-(k + L) * 0.5:.1f})"/>')
    # cheeks and keys
    parts.append(f'<rect x="0" y="0" width="{cheek}" height="{k}" fill="{IVORY2}" stroke="{INK}" stroke-width="{sw}"/>')
    parts.append(f'<rect x="{W - cheek}" y="0" width="{cheek}" height="{k}" fill="{IVORY2}" stroke="{INK}" stroke-width="{sw}"/>')
    parts.append(keys_front((W - KEYBOARD) / 2, 0, KEYBOARD, k, sw * 0.6, black_at='bottom'))
    # makers draw grands keyboard-down with the straight side on the left: flip top to bottom
    parts = [f'<g transform="translate(0 {L}) scale(1 -1)">' + ''.join(parts) + '</g>']
    dims = ''
    if show_dims:
        x = W + 80
        dims = (f'<g stroke="{INK2}" stroke-width="{sw * 0.6}" fill="none"><line x1="{x}" y1="0" x2="{x}" y2="{L}"/>'
                f'<line x1="{x - 25}" y1="0" x2="{x + 25}" y2="0"/><line x1="{x - 25}" y1="{L}" x2="{x + 25}" y2="{L}"/></g>'
                f'<text x="{x + 40}" y="{L / 2}" font-family="Jost" font-size="70" fill="{INK}" dominant-baseline="middle">{L / 10:g} cm</text>')
    title = f'<title>{label or "Grand piano"}, seen from above, {L / 10:g} cm long</title>'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 -20 {W + 420} {L + 50}" role="img">{title}'
            + ''.join(parts) + dims + '</svg>')


def grand_lineup(models, sw=6):
    """Several grands side by side at one scale, each with its model and length underneath."""
    Wmax, gap = 1550, 330
    cells = []
    models = [m if len(m) == 3 else (m[0], m[1], 1490) for m in models]
    maxL = max(L for _, L, _ in models)
    for i, (name, L, W) in enumerate(models):
        x = i * (Wmax + gap) + (Wmax - W) / 2
        inner = grand_plan(L, W, name, sw, show_dims=False)
        inner = inner[inner.index('>') + 1:inner.rindex('</svg>')]
        inner = inner[inner.index('</title>') + 8:]
        cells.append(f'<g transform="translate({x} 0)"><g transform="translate(0 {maxL - L})">{inner}</g>'
                     f'<text x="{W / 2}" y="{maxL + 290}" font-family="SP Display" font-weight="500" font-size="290" fill="{INK}" text-anchor="middle">{name}</text>'
                     f'<text x="{W / 2}" y="{maxL + 520}" font-family="Jost" font-size="190" fill="{INK2}" text-anchor="middle">{L / 10:g} cm</text></g>')
    total = len(models) * (Wmax + gap) - gap
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 -20 {total + 40} {maxL + 590}" role="img">'
            f'<title>Yamaha grand pianos compared at one scale: ' + ', '.join(f'{n} {L / 10:g} cm' for n, L, _ in models) + '</title>'
            + ''.join(cells) + '</svg>')


def upright_lineup(models, sw=5):
    """Uprights side by side at one scale, with a 1 m rule so height reads at a glance."""
    W, gap = 1530, 220
    cells = []
    maxH = max(H for _, H in models)
    for i, (name, H) in enumerate(models):
        x = i * (W + gap)
        inner = upright(H, W, name, show_dims=False, sw=sw)
        inner = inner[inner.index('</title>') + 8:inner.rindex('</svg>')]
        cells.append(f'<g transform="translate({x} {maxH - H})">{inner}</g>'
                     f'<text x="{x + W / 2}" y="{maxH + 150}" font-family="SP Display" font-weight="500" font-size="140" fill="{INK}" text-anchor="middle">{name}</text>'
                     f'<text x="{x + W / 2}" y="{maxH + 245}" font-family="Jost" font-size="80" fill="{INK2}" text-anchor="middle">{H / 10:g} cm tall</text>')
    total = len(models) * (W + gap) - gap
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-160 -40 {total + 320} {maxH + 320}" role="img">'
            f'<title>Upright heights compared: ' + ', '.join(f'{n} {H / 10:g} cm' for n, H in models) + '</title>'
            + ''.join(cells) + '</svg>')


def upright_section():
    """Side section of an upright, front to the right. Numbered to match the legend in the guide."""
    H, D = 1310, 650
    kt = H - KEY_TOP
    sw = 4
    p = []
    fill_wood = IVORY2
    # 14 back posts and the back frame
    p.append(f'<rect x="0" y="40" width="70" height="{H - 110}" fill="{fill_wood}" stroke="{INK}" stroke-width="{sw}"/>')
    # 13 soundboard
    p.append(f'<rect x="72" y="150" width="12" height="{H - 360}" fill="{MIST}" stroke="{INK}" stroke-width="{sw * 0.6}"/>')
    # 12 bridge
    p.append(f'<rect x="84" y="{H * 0.42:.0f}" width="16" height="{H * 0.36:.0f}" fill="{fill_wood}" stroke="{INK}" stroke-width="{sw * 0.6}"/>')
    # 11 iron frame (plate), with the pin block behind the tuning pins at the top
    p.append(f'<path d="M100,70 H150 V{H - 230} H100 Z" fill="none" stroke="{INK2}" stroke-width="{sw * 2.2}" stroke-linejoin="round"/>')
    p.append(f'<rect x="70" y="60" width="48" height="150" fill="{fill_wood}" stroke="{INK}" stroke-width="{sw}"/>')
    # 10 tuning pins
    for y in (95, 130, 165):
        p.append(f'<line x1="118" y1="{y}" x2="150" y2="{y - 6}" stroke="{INK}" stroke-width="{sw * 1.6}" stroke-linecap="round"/>')
    # 9 strings
    p.append(f'<line x1="126" y1="120" x2="104" y2="{H - 250}" stroke="{INK}" stroke-width="{sw * 0.7}"/>')
    # action: 7 hammer, 8 damper, 6 action body
    hy = kt - 250
    p.append(f'<rect x="126" y="{hy - 26}" width="34" height="52" rx="14" fill="{FELT}"/>')
    p.append(f'<line x1="160" y1="{hy}" x2="270" y2="{hy + 90}" stroke="{INK}" stroke-width="{sw * 1.2}"/>')
    p.append(f'<rect x="120" y="{hy - 130}" width="22" height="46" fill="#fff" stroke="{INK}" stroke-width="{sw * 0.8}"/>')
    p.append(f'<line x1="142" y1="{hy - 108}" x2="235" y2="{hy - 30}" stroke="{INK}" stroke-width="{sw * 0.9}"/>')
    p.append(f'<rect x="215" y="{hy + 60:.0f}" width="140" height="{kt - hy - 84:.0f}" fill="#fff" stroke="{INK}" stroke-width="{sw}"/>')
    p.append(f'<line x1="235" y1="{hy + 90:.0f}" x2="335" y2="{kt - 40:.0f}" stroke="{INK}" stroke-width="{sw * 0.7}" opacity=".6"/>')
    # 4 keys on the key bed, 5 key slip
    p.append(f'<rect x="220" y="{kt - 22:.0f}" width="{D - 220 - 25}" height="22" fill="#fff" stroke="{INK}" stroke-width="{sw}"/>')
    p.append(f'<rect x="160" y="{kt:.0f}" width="{D - 150}" height="55" fill="{fill_wood}" stroke="{INK}" stroke-width="{sw}"/>')
    p.append(f'<rect x="{D - 25}" y="{kt - 12:.0f}" width="20" height="70" fill="{fill_wood}" stroke="{INK}" stroke-width="{sw}"/>')
    # cabinet: 1 top lid, 2 music desk and upper panel, 3 fallboard
    p.append(f'<rect x="-10" y="0" width="{D - 170}" height="40" fill="{fill_wood}" stroke="{INK}" stroke-width="{sw}"/>')
    p.append(f'<rect x="{D - 230}" y="40" width="22" height="{kt - 240:.0f}" fill="{fill_wood}" stroke="{INK}" stroke-width="{sw}"/>')
    p.append(f'<path d="M{D - 208},{kt - 200:.0f} h70 v16 h-70 z" fill="{fill_wood}" stroke="{INK}" stroke-width="{sw}"/>')
    p.append(f'<path d="M{D - 230},{kt - 180:.0f} C{D - 120},{kt - 170:.0f} {D - 60},{kt - 110:.0f} {D - 40},{kt - 26:.0f}" fill="none" stroke="{INK}" stroke-width="{sw * 2}"/>')
    # 17 lower panel
    p.append(f'<rect x="{D - 245}" y="{kt + 55:.0f}" width="20" height="{H - kt - 55 - 110:.0f}" fill="{fill_wood}" stroke="{INK}" stroke-width="{sw}"/>')
    # 18 leg and toe block, 19 caster
    p.append(f'<rect x="{D - 60}" y="{kt + 55:.0f}" width="50" height="{H - kt - 55 - 60:.0f}" fill="{fill_wood}" stroke="{INK}" stroke-width="{sw}" opacity=".85"/>')
    p.append(f'<rect x="60" y="{H - 60}" width="{D - 60}" height="50" fill="{fill_wood}" stroke="{INK}" stroke-width="{sw}"/>')
    for cx in (110, D - 40):
        p.append(f'<circle cx="{cx}" cy="{H - 5}" r="9" fill="{INK}"/>')
    # 15 pedals and 16 pedal rods (trapwork)
    p.append(f'<path d="M{D - 250},{H - 80} L{D - 110},{H - 95} L{D - 106},{H - 80} L{D - 250},{H - 70} Z" fill="{INK2}"/>')
    p.append(f'<line x1="300" y1="{H - 85}" x2="300" y2="{kt + 60:.0f}" stroke="{INK}" stroke-width="{sw * 0.9}" stroke-dasharray="14 10"/>')
    p.append(f'<line x1="300" y1="{H - 85}" x2="{D - 250}" y2="{H - 78}" stroke="{INK}" stroke-width="{sw * 0.9}"/>')
    # floor
    p.append(f'<line x1="-40" y1="{H + 4}" x2="{D + 60}" y2="{H + 4}" stroke="{INK}" stroke-width="{sw * 0.6}"/>')
    # numbered markers: (number, x, y) placed on each part
    marks = [(1, 180, 20), (2, D - 170, kt - 192), (3, D - 95, kt - 110), (4, 440, kt - 11), (5, D - 15, kt + 25),
             (6, 285, hy + 150), (7, 143, hy), (8, 131, hy - 107), (9, 115, H * 0.62), (10, 150, 95),
             (11, 150, H * 0.52), (12, 92, H * 0.72), (13, 78, 260), (14, 35, H * 0.5), (15, D - 180, H - 82),
             (16, 300, kt + 250), (17, D - 235, kt + 330), (18, D - 35, kt + 200), (19, D - 40, H - 5)]
    for n, x, y in marks:
        p.append(f'<g><circle cx="{x}" cy="{y:.0f}" r="26" fill="{INK}"/><text x="{x}" y="{y:.0f}" dy="10" font-family="Jost" font-weight="500" font-size="30" fill="#fff" text-anchor="middle">{n}</text></g>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-60 -30 {D + 140} {H + 60}" role="img">'
            f'<title>Cut-away of an upright piano, seen from the side, with 19 numbered parts</title>' + ''.join(p) + '</svg>')


def write(name, svg):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + '.svg'), 'w', encoding='utf-8') as f:
        f.write(svg)
    print('wrote drawings/' + name + '.svg')


if __name__ == '__main__':
    write('upright-121', upright(1210, 1530, 'A 121 cm upright'))
    write('upright-131', upright(1310, 1530, 'A 131 cm upright'))
    write('upright-lineup', upright_lineup([('121 cm', 1210), ('131 cm', 1310)]))
    write('upright-section', upright_section())
    write('grand-c3', grand_plan(1860, 1490, 'Yamaha C3'))


# ---------------------------------------------------------------- family tree
# Production months from Yamaha Japan's model list (research/vintage-uprights.md, modern-uprights.md).
def ym(y, m):
    return y + (m - 1) / 12


NOW = 2026.9
LANES = [
    ('121 cm', [('U1F', ym(1970, 3), ym(1971, 3)), ('U1G', ym(1971, 3), ym(1972, 5)), ('U1H', ym(1972, 5), ym(1980, 9)),
                ('U1M', ym(1980, 9), ym(1982, 12)), ('U1A', ym(1982, 12), ym(1987, 3)), ('U10Bl', ym(1987, 4), ym(1989, 9)),
                ('U10A', ym(1989, 10), ym(1994, 3)), ('U100', ym(1994, 3), ym(1997, 8)), ('YU1', ym(1997, 8), ym(2001, 7)),
                ('YU10', ym(2001, 8), ym(2006, 9)), ('YU11', ym(2006, 9), NOW)]),
    ('131 cm', [('U3F', ym(1970, 3), ym(1971, 3)), ('U3G', ym(1971, 3), ym(1972, 4)), ('U3H', ym(1972, 4), ym(1980, 9)),
                ('U3M', ym(1980, 9), ym(1982, 12)), ('U3A', ym(1982, 12), ym(1987, 2)), ('U30Bl', ym(1987, 4), ym(1989, 9)),
                ('U30A', ym(1989, 10), ym(1994, 3)), ('U300', ym(1994, 3), ym(1997, 8)), ('YU3', ym(1997, 9), ym(2001, 7)),
                ('YU30', ym(2001, 8), ym(2006, 9)), ('YU33', ym(2006, 9), NOW)]),
    ('121 cm, higher', [('YUS', ym(1980, 9), ym(1982, 12)), ('UX1', ym(1982, 12), ym(1988, 3)), ('UX10Bl', ym(1988, 4), ym(1990, 3)),
                                 ('UX10A', ym(1990, 4), ym(1994, 3)), ('UX100', ym(1994, 3), ym(1997, 8)), ('YUS1', ym(2006, 9), NOW)]),
    ('131 cm, higher', [('UX', ym(1975, 5), ym(1980, 9)), ('YUX', ym(1980, 9), ym(1982, 12)), ('UX3', ym(1982, 12), ym(1988, 3)),
                                 ('UX30Bl', ym(1988, 4), ym(1990, 3)), ('UX30A', ym(1990, 4), ym(1994, 3)), ('UX300', ym(1994, 3), ym(1997, 8)),
                                 ('YUS3', ym(2006, 9), NOW)]),
    ('Top of range', [('YUA', ym(1978, 9), ym(1982, 12)), ('UX5', ym(1982, 12), ym(1988, 3)), ('UX50Bl', ym(1988, 4), ym(1990, 3)),
                          ('UX50A', ym(1990, 4), ym(1994, 3)), ('UX500', ym(1994, 3), ym(1997, 8)), ('YU5', ym(1997, 8), ym(2001, 7)),
                          ('YU50', ym(2001, 8), ym(2006, 9)), ('YUS5', ym(2006, 9), NOW)]),
]


def family_tree(width=176, height=184):
    """Every Yamaha upright of the U, UX, YU and YUS lines, 1970 to today, one lane per size and grade (units: mm)."""
    axis, top, gap = 11, 13, 1.6
    y0, y1 = 1970.0, 2027.2
    k = (height - top - 2) / (y1 - y0)
    lane_w = (width - axis - gap * (len(LANES) - 1)) / len(LANES)
    Y = lambda y: top + (y - y0) * k
    out = []
    # year grid every five years
    for yr in range(1970, 2030, 5):
        yy = Y(yr)
        out.append(f'<line x1="{axis - 1.5}" y1="{yy:.2f}" x2="{width}" y2="{yy:.2f}" stroke="{INK}" stroke-width=".12" opacity=".35"/>')
        out.append(f'<text x="0" y="{yy + 0.9:.2f}" font-family="Jost" font-size="2.3" fill="{INK2}">{yr}</text>')
    # August 1997: the Japanese uprights are renamed
    yy = Y(ym(1997, 8))
    out.append(f'<line x1="{axis - 1.5}" y1="{yy:.2f}" x2="{width}" y2="{yy:.2f}" stroke="{FELT}" stroke-width=".3" stroke-dasharray="1.2 .8"/>')
    for i, (title, models) in enumerate(LANES):
        x = axis + i * (lane_w + gap)
        out.append(f'<text x="{x}" y="4.2" font-family="Jost" font-size="2.05" letter-spacing=".45" fill="{INK2}">{title.upper()}</text>')
        out.append(f'<line x1="{x}" y1="6.4" x2="{x + lane_w}" y2="6.4" stroke="{INK}" stroke-width=".25"/>')
        for name, a, b in models:
            ya, yb = Y(a), Y(b)
            h = yb - ya - 0.35
            modern = name.startswith('Y') and a >= 1997
            fill = MIST2 if modern else '#fff'
            current = b >= NOW
            out.append(f'<rect x="{x:.2f}" y="{ya:.2f}" width="{lane_w:.2f}" height="{h:.2f}" fill="{fill}" stroke="{INK}" stroke-width=".22"/>')
            fs = 2.6 if h >= 4.2 else 2.1
            if h >= 7.5:
                end = 'today' if current else f'{int(b)}'
                out.append(f'<text x="{x + 1.8:.2f}" y="{ya + 3.6:.2f}" font-family="SP Display" font-weight="500" font-size="{fs + .6}" fill="{INK}">{name}</text>')
                out.append(f'<text x="{x + 1.8:.2f}" y="{ya + 6.4:.2f}" font-family="Jost" font-size="1.9" fill="{INK2}">{int(a)}–{end}</text>')
            else:
                out.append(f'<text x="{x + 1.8:.2f}" y="{ya + h / 2 + fs * 0.36:.2f}" font-family="SP Display" font-weight="500" font-size="{fs}" fill="{INK}">{name}</text>')
    lx = axis + 2 * (lane_w + gap) + 1.5
    out.append(f'<text x="{lx:.2f}" y="{Y(ym(1997, 8)) + 3.2:.2f}" font-family="Jost" font-size="1.9" fill="{FELT}">August 1997: Japanese</text>')
    out.append(f'<text x="{lx:.2f}" y="{Y(ym(1997, 8)) + 5.6:.2f}" font-family="Jost" font-size="1.9" fill="{FELT}">models renamed YU</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img">'
            f'<title>Family tree of Yamaha upright pianos from 1970 to today, in five lanes by size and grade</title>'
            + ''.join(out) + '</svg>')


# ================================================================ guide 2: the redesign
# Every drawing below is laid out in page millimetres: one SVG unit is one millimetre on the A4 page,
# so type sizes and line weights are the same in every drawing and match the text around them.
# Labels are Jost 9 pt; nothing is set below 8.5 pt. Felt colour marks felt, and only felt.
from functools import lru_cache
from html import escape as _esc

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
PT = 25.4 / 72                 # millimetres per point
T9 = 9 * PT                    # 3.175 mm, the label size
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


def tw(s, size=T9, face='jost'):
    """Width in mm of one line of text, from the font's own advance widths."""
    cmap, hmtx, upm = _metrics(face)
    return sum(hmtx[cmap.get(ord(c), cmap[ord('n')])][0] for c in s) / upm * size


def T(x, y, s, size=T9, anchor='start', face='jost', fill=INK, lh=None, ls=0):
    """Text at a first baseline y; '\n' breaks lines."""
    _, fam, wt = FACES[face]
    lh = lh or size * 1.3
    spans = ''.join(f'<tspan x="{x:.2f}" dy="{0 if i == 0 else lh:.2f}">{_esc(l)}</tspan>' for i, l in enumerate(s.split('\n')))
    track = f' letter-spacing="{ls}"' if ls else ''
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="{fam}" font-weight="{wt}" font-size="{size:.3f}" '
            f'fill="{fill}" text-anchor="{anchor}"{track}>{spans}</text>')


def L(pts, w=HAIR, color=INK, dash=None, dot=False, cap='butt'):
    d = 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in pts)
    da = f' stroke-dasharray="{dash}"' if dash else ''
    out = f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="{cap}"{da}/>'
    if dot:
        x, y = pts[-1]
        out += f'<circle cx="{x:.2f}" cy="{y:.2f}" r=".55" fill="{color}"/>'
    return out


def R(x, y, w, h, fill='#fff', stroke=INK, sw=LINE, extra=''):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>'


def P(d, fill='#fff', stroke=INK, sw=LINE, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{extra}/>'


def note(tx, ty, s, target, side='right', face='jost', elbow=None):
    """A leader label: text with its first baseline at (tx, ty), a hairline from the text to the target, a dot on it.
    side says which side of the text the leader leaves from."""
    lines = s.split('\n')
    width = max(tw(l, T9, face) for l in lines)
    ymid = ty - T9 * .34
    if side == 'right':
        x0, anchor = tx + width + 1.2, 'start'
    elif side == 'left':
        x0, anchor = tx - 1.2, 'start'
    else:  # leaves from below the first line
        x0, anchor = tx, 'start'
    start = (x0, ymid)
    pts = [start] + ([elbow] if elbow else []) + [target]
    return T(tx, ty, s, face=face) + L(pts, dot=True)


def svg2(w, h, body, title, defs=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} {h:g}" width="{w:g}mm" height="{h:g}mm" '
            f'role="img"><title>{_esc(title)}</title>{defs}{body}</svg>')


def hatch(pid, angle=45, gap=.7, w=.12, color=INK):
    return (f'<pattern id="{pid}" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse" patternTransform="rotate({angle})">'
            f'<line x1="0" y1="0" x2="0" y2="{gap}" stroke="{color}" stroke-width="{w}"/></pattern>')


# ---------------------------------------------------------------- small scale figures (1 mm = 10 cm)
def mini_upright(x, floor, h_cm, s=.1):
    """An upright from the front at s mm per cm; x is its left edge, floor the y of the floor."""
    W = 152 * s
    top = floor - h_cm * s
    kt = floor - 74 * s                      # top of the keys
    lw = 6 * s
    o = [R(x - 1 * s, top, W + 2 * s, 3 * s, sw=LINE2),                              # lid
         R(x, top + 3 * s, W, kt - 9 * s - top - 3 * s, sw=LINE2),                   # upper case
         R(x + 8 * s, kt - 9 * s, W - 16 * s, 6.5 * s, sw=LINE2),                     # fallboard
         R(x + 14 * s, kt - 2.5 * s, W - 28 * s, 2.5 * s, sw=HAIR),                   # keys
         R(x, kt - 9 * s, 8 * s, 14 * s, sw=LINE2), R(x + W - 8 * s, kt - 9 * s, 8 * s, 14 * s, sw=LINE2),   # arms
         R(x + 8 * s, kt, W - 16 * s, 5 * s, sw=LINE2)]                               # key bed
    for lx in (x + 1.5 * s, x + W - 1.5 * s - lw):
        o.append(R(lx, kt + 5 * s, lw, floor - kt - 5 * s, sw=LINE2))               # legs
    o.append(R(x + 8 * s + lw, kt + 5 * s, W - 16 * s - 2 * lw, floor - kt - 9 * s, sw=LINE2))   # lower panel
    o.append(L([(x + W / 2 - 10 * s, floor - 2.5 * s), (x + W / 2 + 10 * s, floor - 2.5 * s)], w=.35))  # pedals
    return ''.join(o)


def mini_grand(x, floor, l_cm, s=.1):
    """A grand seen from its long side, keyboard to the left, lid closed, at s mm per cm."""
    Lg = l_cm * s
    top = floor - 101 * s
    rim_b = floor - 62 * s                   # underside of the case
    o = [R(x, top + 2 * s, Lg, rim_b - top - 2 * s, sw=LINE2),                   # rim
         R(x - .5 * s, top, Lg + 1 * s, 2 * s, sw=LINE2),                         # lid
         R(x - 9 * s, floor - 74 * s - 3 * s, 9 * s, 6 * s, sw=LINE2)]           # keys and key bed
    for lx in (x + 4 * s, x + Lg - 12 * s):
        o.append(R(lx, rim_b, 7 * s, floor - rim_b - 3 * s, sw=LINE2))              # legs
    o.append(L([(x + 30 * s, rim_b), (x + 30 * s, floor - 4 * s)], w=LINE2))        # pedal lyre
    o.append(L([(x + 24 * s, floor - 2.5 * s), (x + 36 * s, floor - 2.5 * s)], w=.35))
    return ''.join(o)


# ---------------------------------------------------------------- page: find your piano
def ym2(y, m):
    return y + (m - 1) / 12


TODAY = 2026.95
# Production months from Yamaha Japan's model lists (research/models.json). Each row: name, segments, what sets it apart.
FIND_BANDS = [
    ('121 cm', 'uprights', [
        ('Standard', [('U1F', ym2(1970, 3), ym2(1971, 3)), ('U1G', ym2(1971, 3), ym2(1972, 5)), ('U1H', ym2(1972, 5), ym2(1980, 9)),
                      ('U1M', ym2(1980, 9), ym2(1982, 12)), ('U1A', ym2(1982, 12), ym2(1987, 4)), ('U10Bl', ym2(1987, 4), ym2(1989, 10)),
                      ('U10A', ym2(1989, 10), ym2(1994, 3)), ('U100', ym2(1994, 3), ym2(1997, 8)), ('YU1', ym2(1997, 8), ym2(2001, 8)),
                      ('YU10', ym2(2001, 8), ym2(2006, 9)), ('YU11', ym2(2006, 9), TODAY)],
         'the plain 121 cm Yamaha. The YU10 adds a tone escape; the YU11 has none.'),
        ('YM5', [('YM5', ym2(2001, 9), ym2(2011, 1))],
         'a separate 121 cm line, black only, three pedals.'),
        ('Higher grade', [('YUS', ym2(1980, 9), ym2(1982, 12)), ('UX1', ym2(1982, 12), ym2(1988, 4)), ('UX10Bl', ym2(1988, 4), ym2(1990, 4)),
                          ('UX10A', ym2(1990, 4), ym2(1994, 3)), ('UX100', ym2(1994, 3), ym2(1997, 8)), ('YUS1', ym2(2006, 9), TODAY)],
         'the UX1 line, with an X-type back post and a tone escape. YUS1 from 2006.'),
    ]),
    ('131 cm', 'uprights', [
        ('Standard', [('U3F', ym2(1970, 3), ym2(1971, 3)), ('U3G', ym2(1971, 3), ym2(1972, 4)), ('U3H', ym2(1972, 4), ym2(1980, 9)),
                      ('U3M', ym2(1980, 9), ym2(1982, 12)), ('U3A', ym2(1982, 12), ym2(1987, 3)), ('U30Bl', ym2(1987, 4), ym2(1989, 10)),
                      ('U30A', ym2(1989, 10), ym2(1994, 3)), ('U300', ym2(1994, 3), ym2(1997, 8)), ('YU3', ym2(1997, 9), ym2(2001, 8)),
                      ('YU30', ym2(2001, 8), ym2(2006, 9)), ('YU33', ym2(2006, 9), TODAY)],
         'ten centimetres taller than the U1. The YU30 adds a tone escape; the YU33 has none.'),
        ('Higher grade', [('UX', ym2(1975, 5), ym2(1980, 9)), ('YUX', ym2(1980, 9), ym2(1982, 12)), ('UX3', ym2(1982, 12), ym2(1988, 4)),
                          ('UX30Bl', ym2(1988, 4), ym2(1990, 4)), ('UX30A', ym2(1990, 4), ym2(1994, 3)), ('UX300', ym2(1994, 3), ym2(1997, 8)),
                          ('YUS3', ym2(2006, 9), TODAY)],
         'X-type back post; a tone escape from the UX3; agraffes on the UX30A and UX300. YUS3 from 2006.'),
        ('Top of the range', [('YUA', ym2(1978, 9), ym2(1982, 12)), ('UX5', ym2(1982, 12), ym2(1988, 4)), ('UX50Bl', ym2(1988, 4), ym2(1990, 4)),
                              ('UX50A', ym2(1990, 4), ym2(1994, 3)), ('UX500', ym2(1994, 3), ym2(1997, 8)), ('YU5', ym2(1997, 8), ym2(2001, 8)),
                              ('YU50', ym2(2001, 8), ym2(2006, 9)), ('YUS5', ym2(2006, 9), TODAY)],
         'agraffes from the YUA to the YU5; a sostenuto on the UX5 to UX500 and the YUS5.'),
    ]),
    ('Grands', 'the G3, the C3 and the smallest', [
        ('G series', [('G3E', ym2(1971, 1), ym2(1985, 9)), ('G3A', ym2(1985, 9), ym2(1988, 4)), ('G3B', ym2(1988, 4), ym2(1990, 10)),
                      ('G3E', ym2(1990, 10), ym2(1994, 10))],
         'the letter E appears twice, from 1971 and from 1990, so date a G3 by its serial.'),
        ('C series', [('C3', 1970.0, ym2(1971, 1)), ('C3B', ym2(1971, 1), ym2(1979, 10)), ('C3', ym2(1979, 10), ym2(1985, 1)),
                      ('C3A', ym2(1985, 1), ym2(1988, 9)), ('C3B', ym2(1988, 9), ym2(1990, 10)), ('C3E', ym2(1990, 10), ym2(1994, 10)),
                      ('C3', ym2(1994, 10), ym2(1999, 10)), ('C3L', ym2(1999, 10), ym2(2007, 6)), ('C3', ym2(2007, 6), ym2(2012, 9)),
                      ('C3X', ym2(2012, 10), TODAY)],
         'from 1967; CX from 2012. Letters are reused, so date a C by its serial.'),
        ('Smaller', [('A1', ym2(1993, 10), ym2(2011, 3)), ('GB1K', ym2(2011, 3), ym2(2026, 1))],
         'the A1, then the GB1K, which was due to end around December 2025.'),
    ]),
]


def _halo(svg_text):
    """Ivory behind text so grid lines never cut through letters."""
    return svg_text.replace('<text ', f'<text stroke="{IVORY}" stroke-width="1.1" stroke-linejoin="round" paint-order="stroke" ', 1)


def find_chart(width=178):
    """Every Yamaha line on one chart: a band per height, a row per grade, each model where Yamaha built it."""
    X0, X1 = 0.0, width - 2.4
    Y0, Y1 = 1970.0, 2027.0
    X = lambda yr: X0 + (yr - Y0) / (Y1 - Y0) * (X1 - X0)
    BAR, TIER, CODE = 5.0, 3.7, 8.6 * PT
    out, grid = [], []
    y = 4.0
    for yr in range(1970, 2030, 5):
        out.append(T(X(yr) + .6, y, str(yr), fill=QUIET))
    y += 2.2
    grid_from = y
    upr_rows = []
    for bi, (band, sub, rows) in enumerate(FIND_BANDS):
        y += 2.2 if bi else 0.6
        out.append(L([(0, y), (width, y)], w=LINE2))
        out.append(_halo(T(0, y + 6.0, band.upper(), size=13 * PT, face='disp')))
        out.append(_halo(T(tw(band.upper(), 13 * PT, 'disp') + 1.8, y + 6.0, sub, fill=QUIET)))
        y += 7.8
        for name, segs, text in rows:
            # a code too long for its cell goes on a tier above; neighbouring short cells share one label
            fits = [X(min(b, Y1)) - X(max(a, Y0)) - .9 >= tw(c, CODE, 'disp') for c, a, b in segs]
            groups, i = [], 0
            while i < len(segs):
                if fits[i]:
                    i += 1
                    continue
                j = i
                while j + 1 < len(segs) and not fits[j + 1]:
                    j += 1
                groups.append((i, j))
                i = j + 1
            tiers_end, glab = {}, []
            for i, j in groups:
                label = ' · '.join(segs[k][0] for k in range(i, j + 1))
                xa = X(max(segs[i][1], Y0))
                t = 1
                while tiers_end.get(t, -9) > xa - .8:
                    t += 1
                tiers_end[t] = xa + tw(label, CODE, 'disp') + .3
                glab.append((label, i, j, t))
            ntier = max([g[3] for g in glab] + [0])
            top = y + ntier * TIER
            if band != 'Grands':
                upr_rows.append((top, top + BAR))
            for k, (code, a, b) in enumerate(segs):
                xa, xb = X(max(a, Y0)), X(min(b, Y1))
                out.append(R(xa, top, xb - xa, BAR, fill='#fff', sw=LINE2))
                if b >= TODAY:     # still made: open to the right, with an arrow
                    out.append(R(xb - .25, top - .3, 2.8, BAR + .6, fill=IVORY, stroke='none', sw=0))
                    out.append(L([(xb - 1.2, top + BAR / 2), (xb + 1.8, top + BAR / 2)], w=LINE2))
                    out.append(L([(xb + .9, top + BAR / 2 - .9), (xb + 1.9, top + BAR / 2), (xb + .9, top + BAR / 2 + .9)], w=LINE2))
                if fits[k]:
                    out.append(T((xa + xb) / 2, top + BAR / 2 + CODE * .35, code, size=CODE, face='disp', anchor='middle'))
            for label, i, j, t in glab:
                xa, xb = X(max(segs[i][1], Y0)), X(min(segs[j][2], Y1))
                ty = top - 1.0 - (t - 1) * TIER
                out.append(_halo(T(xa + .2, ty, label, size=CODE, face='disp')))
                if i == j:
                    out.append(L([(xa + .2, ty + .7), (xa + .2, top)], w=HAIR))
                else:                       # a bracket over the shared cells, a tick at each cell edge
                    by = top - .6
                    out.append(L([(xa + .2, by), (xb, by)], w=HAIR))
                    for k in range(i, j + 2):
                        xk = X(max(segs[k][1], Y0)) if k <= j else xb
                        out.append(L([(xk if k > i else xa + .2, by), (xk if k > i else xa + .2, top)], w=HAIR))
            ny = top + BAR + 3.7
            out.append(_halo(f'<text x="0" y="{ny:.2f}" font-family="Jost" font-size="{T9:.3f}" fill="{INK}">'
                             f'<tspan font-weight="500">{_esc(name)}:</tspan><tspan font-weight="400"> {_esc(text)}</tspan></text>'))
            y = ny + 2.9
    grid_to = y - 1.4
    for yr in range(1970, 2030, 5):
        grid.append(L([(X(yr), grid_from), (X(yr), grid_to)], w=HAIR, color='rgba(22,34,46,.2)'))
    # August 1997: Japan's uprights take YU names; drawn through the upright rows only
    xr = X(ym2(1997, 8))
    for a, b in upr_rows:
        grid.append(L([(xr, a - 1.4), (xr, b + 1.4)], w=.35, color=FELT))
    out.append(_halo(T(xr + 1.0, grid_from + 6.6, 'August 1997: YU names in Japan', fill=FELT)))
    yb = grid_to + 4.2
    for age in (50, 40, 30, 20, 10):
        out.append(T(X(2026 - age), yb, f'{age} years', anchor='middle', fill=QUIET))
    out.append(T(width, yb, 'old today', anchor='end', fill=QUIET))
    title = ('Every Yamaha upright and grand line from 1970 to today, in bands by height and rows by grade, '
             'each model placed where Yamaha built it')
    return svg2(width, yb + 1.4, ''.join(grid) + ''.join(out), title)


def scale_key(width=71):
    """A 121 cm and a 131 cm upright and a grand side by side at one scale (1 mm to 7.5 cm)."""
    s = 1 / 7.5
    floor = 22.0
    o = [mini_upright(0, floor, 121, s), mini_upright(23.0, floor, 131, s), mini_grand(46.2, floor, 186, s)]
    o.append(L([(-1, floor), (width, floor)], w=LINE2))
    o.append(T(0, floor + 4.4, '121 cm'))
    o.append(T(23.0, floor + 4.4, '131 cm'))
    o.append(T(45.0, floor + 4.4, 'a grand'))
    return svg2(width, floor + 5.6, ''.join(o), 'A 121 cm and a 131 cm upright and a 186 cm grand drawn at one scale')


# ---------------------------------------------------------------- page: the parts
def _scaled(body, k, dx=0.0, dy=0.0):
    """Draw a part of a figure at k times its size, so its type stays at 9 pt."""
    return f'<g transform="translate({dx:g} {dy:g}) scale({k:g})">{body}</g>'


def _caption(x, y, head, sub):
    return T(x, y, head, face='jostm') + T(x, y + T9 * 1.3, sub, fill=QUIET)


def back_posts(width=102, height=40):
    """The back of an upright from behind: straight posts against the X-type back post of Yamaha's UX models. Schematic."""
    import math
    pw, ph, top = 38.0, 28.0, .6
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
    o.append(_caption(x0, top + ph + 4.6, 'Straight posts', 'most uprights'))
    x1 = 54.0
    o.append(R(x1, top, pw, ph, fill='#fff', sw=LINE))
    ax, ay, bx, by = x1 + 2.8, top + 2.8, x1 + pw - 2.8, top + ph - 3.4
    for (sx, sy, ex, ey) in ((ax, ay, bx, by), (bx, ay, ax, by)):
        ang = math.atan2(ey - sy, ex - sx)
        nx, ny = -math.sin(ang) * 1.4, math.cos(ang) * 1.4
        o.append(P(f'M{sx + nx:.2f},{sy + ny:.2f} L{ex + nx:.2f},{ey + ny:.2f} L{ex - nx:.2f},{ey - ny:.2f} L{sx - nx:.2f},{sy - ny:.2f} Z',
                   fill=WOOD, sw=LINE2))
    rails(x1)
    o.append(_caption(x1, top + ph + 4.6, 'X-type back post', 'Yamaha’s UX models'))
    return svg2(width, height, ''.join(o),
                'The back of an upright seen from behind: straight back posts, and the X-type back post of Yamaha’s UX models')


def agraffe_pair(width=102, height=40):
    """Where the sounding length of a string begins: under a pressure bar, or through an agraffe. Side section, front to the right."""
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
    o += [note(x0 + 21, 6.4, 'tuning pin', (x0 + 16.8, 6.2), side='left'),
          note(x0 + 21, 15.0, 'pressure bar,\none for all', (x0 + 16.3, 18.8), side='left', face='jostm'),
          note(x0 + 21, 26.0, 'sounding\nlength starts', (x0 + 11.75, 22.6), side='left'),
          note(x0 + 21, 36.4, 'iron frame', (x0 + 9.4, 34.0), side='left')]
    x1 = 54.0
    common(x1)
    o.append(R(x1 + 8.2, 20.8, 1.8, 2.6, fill='#fff', sw=HAIR))                         # threaded shank
    for k in range(4):
        o.append(L([(x1 + 8.3 + k * .45, 20.8), (x1 + 8.55 + k * .45, 23.4)], w=HAIR))
    o.append(P(f'M{x1 + 10},{19.8} h1.0 v1.0 h4.6 a1.2,1.2 0 0 1 1.2,1.2 v.6 a1.2,1.2 0 0 1 -1.2,1.2 h-4.6 v1.0 h-1.0 z',
               fill='#fff', sw=LINE2))
    o.append(f'<circle cx="{x1 + 13.9:.2f}" cy="22.1" r=".55" fill="#fff" stroke="{INK}" stroke-width="{HAIR}"/>')
    o.append(L([(x1 + 12.6, 7.8), (x1 + 13.9, 21.6), (x1 + 13.9, 40)], w=.3))
    o += [note(x1 + 21, 6.4, 'tuning pin', (x1 + 16.8, 6.2), side='left'),
          note(x1 + 21, 15.0, 'agraffe, one\nper string', (x1 + 16.6, 20.6), side='left', face='jostm'),
          note(x1 + 21, 26.0, 'the string runs\nthrough it', (x1 + 13.9, 22.1), side='left'),
          note(x1 + 21, 36.4, 'iron frame', (x1 + 9.4, 34.0), side='left')]
    return svg2(width, height, ''.join(o),
                'Side section of the top of an upright’s strings: a pressure bar holding all the strings, and an agraffe the string runs through', defs)


def _hammer(cx, cy, under, shank=12.0):
    """One upright hammer head in profile, crown to the left, striking a string."""
    o = []
    o.append(R(cx + 6.0, cy - 1.1, shank, 2.2, fill=WOOD, sw=LINE2))
    o.append(P(f'M{cx + 3.2},{cy - 13.5} C{cx - 2.5},{cy - 13.2} {cx - 9.2},{cy - 6.5} {cx - 9.2},{cy} '
               f'C{cx - 9.2},{cy + 6.5} {cx - 2.5},{cy + 13.2} {cx + 3.2},{cy + 13.5} Z', fill='#fff', sw=LINE))
    if under:
        o.append(P(f'M{cx + 3.2},{cy - 10.4} C{cx - 1.0},{cy - 10.0} {cx - 5.9},{cy - 5.0} {cx - 5.9},{cy} '
                   f'C{cx - 5.9},{cy + 5.0} {cx - 1.0},{cy + 10.0} {cx + 3.2},{cy + 10.4} Z', fill=FELT, stroke=FELT, sw=HAIR))
    o.append(P(f'M{cx + 8.6},{cy - 11.2} H{cx + 2.2} C{cx - .6},{cy - 8.0} {cx - 3.0},{cy - 3.6} {cx - 3.0},{cy} '
               f'C{cx - 3.0},{cy + 3.6} {cx - .6},{cy + 8.0} {cx + 2.2},{cy + 11.2} H{cx + 8.6} Z', fill=WOOD, sw=LINE2))
    o.append(L([(cx - 9.5, cy - 15.5), (cx - 9.5, cy + 15.5)], w=.3))
    return o


def hammer_pair(width=102, height=40):
    """Two hammer heads: one layer of felt, and felt over a harder underfelt. The labels name the second."""
    o = []
    cy = 16.0
    o += _hammer(10.6, cy, False)
    o.append(_caption(1.1, 36.0, 'One layer', 'of felt'))
    x2 = 46.0
    o += _hammer(x2, cy, True)
    o.append(_caption(x2 - 9.5, 36.0, 'With underfelt', 'two layers'))
    lx = x2 + 24.0
    o += [note(lx, 4.6, 'top felt, softer', (x2 - 3.4, cy - 11.4), side='left', elbow=(x2 + 2.0, 3.5)),
          note(lx, 12.4, 'underfelt, harder', (x2 - 4.4, cy - 6.0), side='left'),
          note(lx, 20.2, 'moulding, wood', (x2 + 5.0, cy + 6.0), side='left'),
          note(lx, 28.0, 'shank', (x2 + 15.0, cy + .6), side='left', elbow=(x2 + 18.0, 26.9))]
    return svg2(width, height, ''.join(o),
                'An upright hammer head in profile with one layer of felt, and one with a harder underfelt beneath a softer top felt')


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
    o = [_upright_top(1.6, False), _upright_top(55.6, True)]
    o.append(_caption(0, 34.6, 'Closed upper panel', 'most uprights'))
    o.append(_caption(54.0, 34.6, 'Tone escape', 'slits either side, as on the UX1'))
    return svg2(width, height, ''.join(o),
                'The top of an upright from the front: a closed upper panel, and the tone escape slits either side of the panel on a UX1')


def pedal_pair(width=102, height=40):
    """Muffler (felt lowered between hammers and strings) against sostenuto (only the dampers of keys already down stay up)."""
    o = []
    o.append(L([(4.0, 1.0), (4.0, 27.0)], w=.3))                                         # string
    o.append(P('M9.2,15.4 c-2.6,0 -3.0,5.6 0,5.6 h3 v-5.6 z', fill='#fff', sw=LINE2))    # hammer
    o.append(L([(12.2, 18.2), (20.0, 18.2)], w=.35))
    o.append(R(3.0, 2.4, 9.4, 2.4, fill=WOOD, sw=LINE2))                                 # muffler rail
    o.append(R(4.6, 4.8, 1.5, 19.0, fill=WOOD, sw=LINE2))                                # the felt, lowered
    o.append(note(23.0, 5.0, 'felt lowered\nbetween hammer\nand string', (6.1, 10.0), side='left'))
    o.append(_caption(0, 34.0, 'Muffler', 'quiet practice'))
    x0, n, pitch = 54.0, 7, 3.4
    held = {1, 2, 5}
    for i in range(n):
        x = x0 + i * pitch
        o.append(L([(x + 1.2, 1.0), (x + 1.2, 19.0)], w=.25))
        up = 2.8 if i in held else 0.0
        o.append(R(x, 6.0 - up, 2.4, 4.0, fill=WOOD if i in held else '#fff', sw=LINE2))
        o.append(R(x - .2, 21.0 + (1.0 if i in held else 0), 2.8, 5.0, fill=INK if i in held else '#fff', sw=LINE2))
    xr = x0 + n * pitch + 2.2
    o.append(note(xr, 4.4, 'dampers held up', (x0 + 5 * pitch + 2.4, 4.4), side='left'))
    o.append(note(xr, 13.6, 'the rest play\nas usual', (x0 + 6 * pitch + 2.4, 8.0), side='left'))
    o.append(note(xr, 25.4, 'keys held down', (x0 + 5 * pitch + 2.6, 24.4), side='left'))
    o.append(_caption(x0, 34.0, 'Sostenuto', 'holds only the notes already down'))
    return svg2(width, height, ''.join(o),
                'The muffler lowers felt between hammers and strings; the sostenuto keeps up only the dampers of keys already held down')


# ---------------------------------------------------------------- model pages
# Yamaha Japan's first serial number of each year (uprights and grands together), research/vintage-uprights.md
FIRST_SERIAL = {1972: 1.34, 1974: 1.74, 1976: 2.15, 1978: 2.57, 1980: 3.03, 1982: 3.48, 1984: 3.89, 1986: 4.21,
                1988: 4.56, 1990: 4.82, 1992: 5.08, 1994: 5.30}


def serial_ruler(width=112, lo=1.30, hi=3.30, band=(1.40, 3.20), split=2.0):
    """The U1H's run of serial numbers, with the year each number was reached and the change to black only."""
    X = lambda s: 1.0 + (s - lo) / (hi - lo) * (width - 2.0)
    o = []
    yb = 12.0                               # top of the band
    a, b = X(band[0]), X(band[1])
    m = X(split)
    o.append(R(a, yb, m - a, 6.0, fill='#fff', sw=LINE2))
    o.append(R(m, yb, b - m, 6.0, fill=INK, sw=LINE2))
    o.append(T(a + 1.4, yb + 4.2, 'three finishes'))
    o.append(T(m + 1.4, yb + 4.2, 'black only', fill=IVORY))
    # years above, from the first serial of each year
    for yr, s in FIRST_SERIAL.items():
        if lo <= s <= hi:
            x = X(s)
            o.append(L([(x, yb - 3.2), (x, yb)], w=HAIR))
            o.append(T(x, yb - 4.4, str(yr), anchor='middle', face='jostm'))
    # serial scale below
    ys = yb + 6.0
    s = lo
    while s <= hi + 1e-9:
        x = X(s)
        major = abs((s * 10) % 5) < 1e-6
        o.append(L([(x, ys), (x, ys + (2.0 if major else 1.0))], w=HAIR))
        if major:
            o.append(T(x, ys + 5.6, f'{s:.1f} million', anchor='middle', fill=QUIET))
        s = round(s + .1, 2)
    o.append(L([(X(lo), ys), (X(hi), ys)], w=HAIR))
    return svg2(width, ys + 7.0, ''.join(o),
                'Serial numbers of the Yamaha U1H, about 1.40 to 3.20 million, with the year each number was reached; black only from about 2.0 million')


def ux5_elevation(width=178, height=60):
    """A UX5 from the front at 1:25, large music desk up, with what sets it apart labelled beside it.
    Hidden parts are dashed: the agraffes at the top of the low and middle strings."""
    s = .5                                   # drawn at 1:20 in local units, then set at k of that size
    k = .8
    W, H = 154 * s, 131 * s
    kt = H - 74 * s
    X = lambda cm: cm * s
    o = []
    o.append(R(-.8, 0, W + 1.6, 1.6, sw=LINE))                                            # top lid
    o.append(R(0, 1.6, W, kt - 10.2 - 1.6, sw=LINE))                                      # upper case
    o.append(R(X(31), 4.6, 92 * s, 29 * s, sw=LINE))                                      # grand-style music desk, raised
    o.append(R(X(33.5), 5.8, 87 * s, 24 * s, fill='none', sw=HAIR))
    o.append(R(3.0, kt - 10.2, W - 6.0, 7.2, sw=LINE))                                    # fallboard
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
        t = T(x, y, head, face='jostm', anchor=anchor) + T(x, y + T9 * 1.32, body, fill=QUIET, anchor=anchor)
        sx = x + 1.4 if right_aligned else x - 1.4
        return t + L([(sx, y - 1.0), G(target)], dot=True)

    lx = ox - 8.0
    out.append(lab(lx, 4.4, 'Agraffes', 'dashed: low and middle strings,\nbehind the panel', (X(12), 3.4), True))
    out.append(lab(lx, 24.0, 'Grand-style music desk', 'set forward, as on a grand', (X(31), 12.0), True))
    rx = ox + W * k + 16.0
    out.append(lab(rx, 46.0, 'Sostenuto', 'the middle of the three pedals', pedal['sostenuto'], False))
    # dimensions: height on the right, width below
    top, fl = oy, oy + H * k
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
    out.append(_halo(T(ox + W * k / 2, dy + 1.1, '154 cm', anchor='middle')))
    out.append(T(rx, 4.4, 'Front view, 1 : 25', face='jostm'))
    out.append(T(rx, 4.4 + T9 * 1.32, 'hidden parts dashed', fill=QUIET))
    return svg2(width, height, ''.join(out), 'Front view of a Yamaha UX5 at 1:25 with its grand-style music desk raised, and what sets it apart')


U1_GENS = [('U1H', ym2(1972, 5), ym2(1980, 9), 1.40, 'May 1972'), ('U1M', ym2(1980, 9), ym2(1982, 12), 3.20, 'Sep 1980'),
           ('U1A', ym2(1982, 12), ym2(1987, 4), 3.65, 'Dec 1982'), ('U10Bl', ym2(1987, 4), ym2(1989, 10), 4.43, 'Apr 1987'),
           ('U10A', ym2(1989, 10), ym2(1994, 4), 4.80, 'Oct 1989')]


def u1_timeline(width=178, cols=5):
    """The five U1 generations at true length, fanning out to five equal columns below."""
    a0, a1 = U1_GENS[0][1], U1_GENS[-1][2]
    X = lambda y: .5 + (y - a0) / (a1 - a0) * (width - 1.0)
    o = []
    yb, bh = 9.0, 8.0
    pitch = width / cols
    for i, (code, a, b, ser, start) in enumerate(U1_GENS):
        xa, xb = X(a), X(b)
        o.append(R(xa, yb, xb - xa, bh, fill='#fff', sw=LINE2))
        o.append(T((xa + xb) / 2, yb + bh / 2 + 12 * PT * .36, code, size=12 * PT, face='disp', anchor='middle'))
        # serial number at the start of each generation, above; the month it began, below
        o.append(L([(xa, yb - 2.2), (xa, yb)], w=HAIR))
        o.append(T(xa + (.2 if i == 0 else 0), yb - 3.2, f'{ser:.2f} million' if i == 0 else f'{ser:.2f}', anchor='start' if i == 0 else 'middle', fill=QUIET))
        o.append(T(xa + (.2 if i == 0 else 0), yb + bh + 4.2, start, anchor='start' if i == 0 else 'middle', fill=QUIET))
    xe = X(a1)
    o.append(L([(xe, yb - 2.2), (xe, yb)], w=HAIR))
    o.append(T(xe - .2, yb - 3.2, '5.30', anchor='end', fill=QUIET))
    o.append(T(xe - .2, yb + bh + 4.2, 'Mar 1994', anchor='end', fill=QUIET))
    return svg2(width, yb + bh + 5.6, ''.join(o),
                'The five U1 generations from 1972 to 1994 drawn to their true length in years, with the serial number at the start of each')
