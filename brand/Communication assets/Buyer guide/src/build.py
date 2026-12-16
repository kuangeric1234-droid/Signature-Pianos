"""Build the Signature Pianos Yamaha buyer's guide.

guide.src.html is the hand-written page. Every <!--draw:NAME--> in it is replaced with an inline
SVG from draw.py (inline, so the drawings use the page's own fonts), giving guide.html, which is
then printed to PDF with Chromium.

Run from the repo root:  python "brand/Communication assets/Buyer guide/src/build.py"
The redesign in progress:  python "brand/Communication assets/Buyer guide/src/build.py" --src guide2 --draft
(writes only src/guide2.html, src/guide2-draft.pdf and src/previews2/).
"""
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

SRC = Path(__file__).resolve().parent
OUT_PDF = SRC.parent / 'SignaturePianos_Yamaha Buyers Guide_2026.pdf'
sys.path.insert(0, str(SRC))
import draw  # noqa: E402

# Heights and lengths in mm, from the research notes in ../research/
DRAWINGS = {
    'section': lambda: draw.upright_section(),
    'u121': lambda: draw.upright(1210, 1530, 'A 121 cm Yamaha upright'),
    'u131': lambda: draw.upright(1310, 1530, 'A 131 cm Yamaha upright'),
    'grand-c3': lambda: draw.grand_plan(1860, 1490, 'A Yamaha C3 grand'),
    'lineup-yu': lambda: draw.upright_lineup([('YU1', 1210), ('YU3 · YU5', 1310)]),
    'family': lambda: draw.family_tree(),
    'u1-vintage': lambda: draw.upright(1210, 1500, 'A 1970s–90s Yamaha U1-line upright'),
    'u3-vintage': lambda: draw.upright(1310, 1540, 'A 1970s–80s Yamaha U3-line upright'),
    'lineup-all': lambda: draw.upright_lineup([('U1 · YU11', 1210), ('U3 · YU33', 1310)]),
    'u131-wide': lambda: draw.upright(1310, 1560, 'A Yamaha UX50A or UX500'),
    'grand-lineup': lambda: draw.grand_lineup([('GB1K', 1510, 1460), ('C1 · G1', 1610, 1490), ('C2', 1730, 1490), ('C3', 1860, 1490), ('C5', 2000, 1490), ('C6', 2120, 1540), ('C7', 2270, 1550)]),
}

# guide2.src.html, the redesign: drawn in page millimetres (see the guide 2 section of draw.py)
DRAWINGS.update({
    'find': lambda: draw.find_chart(),
    'scale-key': lambda: draw.scale_key(),
    'posts': lambda: draw.back_posts(),
    'agraffe': lambda: draw.agraffe_pair(),
    'hammer': lambda: draw.hammer_pair(),
    'tone-escape': lambda: draw.tone_escape(),
    'pedals': lambda: draw.pedal_pair(),
    'u1h-serial': lambda: draw.serial_ruler(width=102),
    'ux5-elev': lambda: draw.ux5_elevation(),
    'u1-timeline': lambda: draw.u1_timeline(),
})


def register(name, fn):
    DRAWINGS[name] = fn


def inline(html):
    def sub(m):
        name = m.group(1)
        if name not in DRAWINGS:
            raise KeyError(f'no drawing called {name}')
        return DRAWINGS[name]()
    return re.sub(r'<!--draw:([\w-]+)-->', sub, html)


def web_pdf():
    """The print PDF carries full-size photos (about 20 MB). The web edition resamples them to 150 dpi
    (about 2.5 MB) and is the copy the website serves and the guide email links to:
    media/guides/signature-pianos-yamaha-buyers-guide.pdf. Its cover goes in the email as a JPEG."""
    import pymupdf
    from PIL import Image
    web = OUT_PDF.with_name(OUT_PDF.stem + '_web.pdf')
    doc = pymupdf.open(OUT_PDF)
    doc.rewrite_images(dpi_threshold=160, dpi_target=150, quality=78)
    doc.save(web, garbage=4, deflate=True, deflate_fonts=True)
    site = SRC.parents[3] / 'media' / 'guides'
    site.mkdir(parents=True, exist_ok=True)
    (site / 'signature-pianos-yamaha-buyers-guide.pdf').write_bytes(web.read_bytes())
    cover = site / 'buyers-guide-cover.jpg'
    doc[0].get_pixmap(dpi=96).save(str(cover.with_suffix('.png')))
    img = Image.open(cover.with_suffix('.png')).convert('RGB')
    img.thumbnail((560, 800))
    img.save(cover, quality=84, optimize=True, progressive=True)
    cover.with_suffix('.png').unlink()
    print(f'wrote {web.name} ({web.stat().st_size / 1e6:.1f} MB) and media/guides/ for the website')


def main(pdf=True):
    html = inline((SRC / 'guide.src.html').read_text(encoding='utf-8'))
    (SRC / 'guide.html').write_text(html, encoding='utf-8')
    print('wrote guide.html')
    if not pdf:
        return
    prev = SRC / 'previews'
    prev.mkdir(exist_ok=True)
    for old in prev.glob('page-*.png'):
        old.unlink()
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(device_scale_factor=2, viewport={'width': 794, 'height': 1123})
        pg.goto((SRC / 'guide.html').as_uri())
        pg.wait_for_load_state('networkidle')
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(400)
        pg.pdf(path=str(OUT_PDF), width='210mm', height='297mm', print_background=True, prefer_css_page_size=True)
        print('wrote', OUT_PDF.name)
        web_pdf()
        # flag any page whose content runs past its bottom edge
        over = pg.evaluate(OVERFLOW_JS)
        if over:
            print('OVERFLOW (page, px past the edge):', over)
        for i, el in enumerate(pg.query_selector_all('section.page'), 1):
            el.screenshot(path=str(prev / f'page-{i:02d}.png'))
        print('previews:', i)
        b.close()


OVERFLOW_JS = '''Array.from(document.querySelectorAll('section.page')).map((s,i)=>{
    const r=s.getBoundingClientRect(); let worst=0;
    s.querySelectorAll('*').forEach(e=>{const b=e.getBoundingClientRect(); if(b.height&&getComputedStyle(e).position!=='absolute') worst=Math.max(worst,b.bottom-r.bottom);});
    return worst>1?[i+1,Math.round(worst)]:null}).filter(Boolean)'''

# Checks for the redesigned guide: anything past a page edge (absolute or not), and text set below 8.5 pt
# (11.33 CSS px), the smallest size the guide allows. SVG text is measured at its rendered size.
CHECK_JS = '''(() => {
  const out = {edges: [], small: [], overlap: []};
  const pages = Array.from(document.querySelectorAll('section.page'));
  pages.forEach((s, i) => {
    const r = s.getBoundingClientRect();
    s.querySelectorAll('*').forEach(e => {
      const b = e.getBoundingClientRect();
      if (!b.width || !b.height || e.closest('[data-bleed]')) return;
      const past = Math.max(r.left - b.left, b.right - r.right, r.top - b.top, b.bottom - r.bottom);
      if (past > 1) out.edges.push([i + 1, e.tagName.toLowerCase() + (e.className && e.className.baseVal === undefined ? '.' + e.className : ''), Math.round(past)]);
    });
    const walker = document.createTreeWalker(s, NodeFilter.SHOW_TEXT);
    let n; const seen = new Set();
    while ((n = walker.nextNode())) {
      const el = n.parentElement; if (!n.textContent.trim() || seen.has(el)) continue; seen.add(el);
      let px;
      if (el.closest('svg')) { const b = el.getBoundingClientRect(); const fs = parseFloat(getComputedStyle(el).fontSize);
        const svg = el.closest('svg'); const m = svg.getScreenCTM(); px = fs * (m ? Math.hypot(m.a, m.b) : 1); }
      else px = parseFloat(getComputedStyle(el).fontSize);
      if (px < 11.3) out.small.push([i + 1, Math.round(px / 1.3333 * 10) / 10 + 'pt', n.textContent.trim().slice(0, 40)]);
    }
    // collisions: every line of text against every other line of text, and HTML text against drawings and pictures
    const lines = [];
    const w2 = document.createTreeWalker(s, NodeFilter.SHOW_TEXT);
    while ((n = w2.nextNode())) {
      if (!n.textContent.trim()) continue;
      const rg = document.createRange(); rg.selectNodeContents(n);
      Array.from(rg.getClientRects()).forEach(r => { if (r.width < 1 || r.height < 1) return;
        const k = r.height * .22;   // the content box runs well past the letters; keep roughly cap height to baseline
        const b = {left: r.left, right: r.right, top: r.top + k, bottom: r.bottom - k};
        lines.push({b, el: n.parentElement, svg: n.parentElement.closest('svg'), t: n.textContent.trim().slice(0, 24)}); });
    }
    const hit = (a, b, pad) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > pad && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > pad;
    for (let a = 0; a < lines.length; a++) for (let c = a + 1; c < lines.length; c++) {
      const A = lines[a], C = lines[c];
      if (A.el === C.el) continue;
      if (hit(A.b, C.b, 2)) out.overlap.push([i + 1, A.t, C.t]);
    }
    s.querySelectorAll('svg, img').forEach(g => {
      const gb = g.getBoundingClientRect();
      lines.forEach(L => { if (!L.svg && !g.contains(L.el) && hit(L.b, gb, 2)) out.overlap.push([i + 1, L.t, g.tagName.toLowerCase()]); });
    });
  });
  return out;
})()'''


def draft(name):
    """Build a draft of another source file (for example guide2.src.html) without touching the published guide:
    writes <name>.html, <name>-draft.pdf and previews<suffix>/ (page PNGs at print size and phone-*.png at 390 px
    wide, the width of a phone screen) in src/ only. Never writes media/guides/ or the guide PDFs."""
    from PIL import Image
    src = SRC / f'{name}.src.html'
    html = inline(src.read_text(encoding='utf-8'))
    out_html = SRC / f'{name}.html'
    out_html.write_text(html, encoding='utf-8')
    out_pdf = SRC / f'{name}-draft.pdf'
    prev = SRC / ('previews' + name.removeprefix('guide'))
    assert prev.name != 'previews' and out_pdf != OUT_PDF, 'a draft must not overwrite the published guide'
    prev.mkdir(exist_ok=True)
    for old in list(prev.glob('page-*.png')) + list(prev.glob('phone-*.png')):
        old.unlink()
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(device_scale_factor=2, viewport={'width': 794, 'height': 1123})
        pg.goto(out_html.as_uri())
        pg.wait_for_load_state('networkidle')
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(500)
        pg.pdf(path=str(out_pdf), width='210mm', height='297mm', print_background=True, prefer_css_page_size=True)
        print('wrote', out_pdf.name)
        res = pg.evaluate(CHECK_JS)
        for kind in ('edges', 'small', 'overlap'):
            for row in res[kind][:40]:
                print(kind.upper(), row)
        pages = pg.query_selector_all('section.page')
        for i, el in enumerate(pages, 1):
            f = prev / f'page-{i:02d}.png'
            el.screenshot(path=str(f))
            im = Image.open(f)
            im.resize((390, round(im.height * 390 / im.width)), Image.LANCZOS).save(prev / f'phone-{i:02d}.png')
        print(f'previews: {len(pages)} pages in {prev.name}/')
        b.close()


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--src' in args:
        name = args[args.index('--src') + 1]
        if name != 'guide' or '--draft' in args:
            draft(name)
            sys.exit()
    main(pdf='--html' not in args)
