"""Build the Signature Pianos Yamaha buyer's guide.

guide.src.html is the hand-written page. Every <!--draw:NAME--> in it is replaced with an inline SVG
from draw.py (inline, so the drawings use the page's own fonts), giving guide.html, which is then
printed to a tagged PDF with Chromium.

Run from the repo root:  python "brand/Communication assets/Buyer guide/src/build.py"
That writes the print PDF and its web edition next to this folder, the website's copy and cover image in
media/guides/, page previews in src/previews/ (page-NN.png at print size, phone-NN.png at 390 px wide),
and reports any page number that does not match its page, anything past a page edge, text under 9 pt,
colliding text, and every link in the PDF.

A draft of another source (for example a redesign in guide3.src.html) never touches the published files:
  python ".../build.py" --src guide3      writes src/guide3.html, src/guide3-draft.pdf and src/previews3/ only.
"""
import re
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

SRC = Path(__file__).resolve().parent
OUT_PDF = SRC.parent / 'SignaturePianos_Yamaha Buyers Guide_2026.pdf'
SITE = SRC.parents[3] / 'media' / 'guides'
TITLE = "The Yamaha buyer's guide · Signature Pianos"
sys.path.insert(0, str(SRC))
import draw  # noqa: E402

DRAWINGS = {
    'fig-121': lambda: draw.height_figure('upright', 121),
    'fig-131': lambda: draw.height_figure('upright', 131),
    'fig-grand': lambda: draw.height_figure('grand', 161),
    'posts': lambda: draw.back_posts(),
    'agraffe': lambda: draw.agraffe_pair(),
    'hammer': lambda: draw.hammer_pair(),
    'tone-escape': lambda: draw.tone_escape(),
    'pedals': lambda: draw.pedal_pair(),
    'serial': lambda: draw.serial_where(),
    'ux5-elev': lambda: draw.ux5_elevation(),
    'cx-lengths': lambda: draw.cx_lengths(),
}


def inline(html):
    def sub(m):
        name = m.group(1)
        if name not in DRAWINGS:
            raise KeyError(f'no drawing called {name}')
        return DRAWINGS[name]()
    return re.sub(r'<!--draw:([\w-]+)-->', sub, html)


def set_metadata(doc):
    """Title, author and language, so a phone or screen reader names the guide properly."""
    doc.set_metadata({'title': TITLE, 'author': 'Signature Pianos', 'subject': "A buyer's guide to Yamaha's U and YU uprights from Japan, 1954 to today, and its grands",
                      'keywords': 'Yamaha, piano, upright, grand, U1, U2, U3, UX, YU, YUS, buyer guide, Melbourne', 'creator': 'Signature Pianos', 'producer': ''})
    doc.xref_set_key(doc.pdf_catalog(), 'Lang', '(en-AU)')
    doc.xref_set_key(doc.pdf_catalog(), 'ViewerPreferences', '<</DisplayDocTitle true>>')


def web_pdf():
    """The print PDF carries full-size pictures. The web edition resamples them to 150 dpi and is the copy the
    website serves and the guide email links to: media/guides/signature-pianos-yamaha-buyers-guide.pdf.
    Its cover goes in the email and on the website as a JPEG."""
    import pymupdf
    from PIL import Image
    doc = pymupdf.open(OUT_PDF)
    set_metadata(doc)
    doc.saveIncr()
    web = OUT_PDF.with_name(OUT_PDF.stem + '_web.pdf')
    doc.rewrite_images(dpi_threshold=160, dpi_target=150, quality=78)
    doc.save(web, garbage=4, deflate=True, deflate_fonts=True)
    SITE.mkdir(parents=True, exist_ok=True)
    (SITE / 'signature-pianos-yamaha-buyers-guide.pdf').write_bytes(web.read_bytes())
    cover = SITE / 'buyers-guide-cover.jpg'
    doc[0].get_pixmap(dpi=96).save(str(cover.with_suffix('.png')))
    img = Image.open(cover.with_suffix('.png')).convert('RGB')
    img.thumbnail((560, 800))
    img.save(cover, quality=84, optimize=True, progressive=True)
    cover.with_suffix('.png').unlink()
    print(f'wrote {OUT_PDF.name} ({OUT_PDF.stat().st_size / 1e6:.1f} MB), {web.name} ({web.stat().st_size / 1e6:.2f} MB) '
          f'and media/guides/ for the website ({img.size[0]}x{img.size[1]} cover)')


def report_links(pdf):
    """Every link in the finished PDF: where each internal link lands, and every web, phone and email address."""
    import pymupdf
    doc = pymupdf.open(pdf)
    names = doc.resolve_names() if hasattr(doc, 'resolve_names') else {}
    goto, uris = {}, {}
    for i, page in enumerate(doc, 1):
        for ln in page.get_links():
            if ln['kind'] == pymupdf.LINK_GOTO:
                goto.setdefault(i, []).append(ln['page'] + 1)
            elif ln['kind'] == pymupdf.LINK_NAMED:
                dest = names.get(ln.get('nameddest') or ln.get('name') or '', {})
                goto.setdefault(i, []).append(dest.get('page', -2) + 1 if dest else '?')
            elif ln['kind'] == pymupdf.LINK_URI:
                uris.setdefault(ln['uri'], []).append(i)
    for i, targets in sorted(goto.items()):
        print(f'LINKS page {i} -> pages {targets}')
    for u, pages in sorted(uris.items()):
        print(f'LINK {u} (pages {pages})')
    lang = doc.xref_get_key(doc.pdf_catalog(), 'Lang')[1]
    marked = doc.xref_get_key(doc.pdf_catalog(), 'MarkInfo')[1]
    print(f'PDF: {doc.page_count} pages, title "{doc.metadata.get("title")}", language {lang}, tagged {marked}, '
          f'outline entries {len(doc.get_toc())}')
    return goto, uris


def check_pages(html):
    """Page numbers are written by hand in the source. Each must match the order of the sections: every folio,
    every contents line, every page in Find your model and Find your piano, and every "page N" link."""
    order = {k: i for i, k in enumerate(re.findall(r'<section class="page" id="([^"]+)">', html), 1)}
    bad = []
    for m in re.finditer(r'<section class="page" id="([^"]+)">(.*?)</section>', html, re.S):
        for pn in re.findall(r'<span class="pn">([^<]*)</span>', m.group(2)):
            if pn != str(order[m.group(1)]):
                bad.append(f'folio of {m.group(1)} says {pn}, is page {order[m.group(1)]}')
    pats = [r'<div class="pg"><a href="#([^"]+)">([^<]*)</a>', r'<a href="#([^"]+)"><span>[^<]*</span><b>([^<]*)</b>',
            r'<a class="ln" href="#([^"]+)">page&nbsp;([^<]*)</a>', r'href="#([^"]+)">[^<]*</a> on page (\d+)',
            r'<a class="ln" href="#([^"]+)">pages (\d+)&nbsp;to']
    refs = 0
    for pat in pats:
        for target, num in re.findall(pat, html):
            refs += 1
            if target not in order or num != str(order[target]):
                bad.append(f'#{target} is given as page {num}, is page {order.get(target)}')
    for b in bad:
        print('PAGEREF', b)
    print(f'page numbers: {refs} references and {len(order)} pages checked, {len(bad)} wrong')


def render(html_path, pdf_path, prev):
    """Print html_path to pdf_path, run the checks and write page and phone previews into prev."""
    from PIL import Image
    prev.mkdir(exist_ok=True)
    for old in list(prev.glob('page-*.png')) + list(prev.glob('phone-*.png')):
        old.unlink()
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(device_scale_factor=2, viewport={'width': 794, 'height': 1123})
        pg.goto(html_path.as_uri())
        pg.wait_for_load_state('networkidle')
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(500)
        pg.pdf(path=str(pdf_path), width='210mm', height='297mm', print_background=True, prefer_css_page_size=True,
               tagged=True, outline=True)
        res = pg.evaluate(CHECK_JS)
        for kind in ('edges', 'small', 'overlap', 'crowd'):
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


def main():
    html = inline((SRC / 'guide.src.html').read_text(encoding='utf-8'))
    check_pages(html)
    (SRC / 'guide.html').write_text(html, encoding='utf-8')
    render(SRC / 'guide.html', OUT_PDF, SRC / 'previews')
    web_pdf()
    report_links(SITE / 'signature-pianos-yamaha-buyers-guide.pdf')


def draft(name):
    """Build a draft of another source file without touching the published guide: writes <name>.html,
    <name>-draft.pdf and previews<suffix>/ in src/ only. Never writes media/guides/ or the guide PDFs."""
    out_html = SRC / f'{name}.html'
    out_pdf = SRC / f'{name}-draft.pdf'
    prev = SRC / ('previews' + name.removeprefix('guide'))
    assert name != 'guide' and prev.name != 'previews' and out_pdf != OUT_PDF, 'a draft must not overwrite the published guide'
    html = inline((SRC / f'{name}.src.html').read_text(encoding='utf-8'))
    check_pages(html)
    out_html.write_text(html, encoding='utf-8')
    render(out_html, out_pdf, prev)
    report_links(out_pdf)


# Checks: anything past a page edge (outside elements marked data-bleed); text set below 9 pt (12 CSS px), the
# smallest size the guide allows, with SVG text measured at its rendered size; and lines of text that collide with
# each other or with a drawing or picture.
CHECK_JS = '''(() => {
  const out = {edges: [], small: [], overlap: [], crowd: []};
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
      if (el.closest('svg')) { const fs = parseFloat(getComputedStyle(el).fontSize);
        const svg = el.closest('svg'); const m = svg.getScreenCTM(); px = fs * (m ? Math.hypot(m.a, m.b) : 1); }
      else px = parseFloat(getComputedStyle(el).fontSize);
      if (px < 11.9) out.small.push([i + 1, Math.round(px / 1.3333 * 10) / 10 + 'pt', n.textContent.trim().slice(0, 40)]);
    }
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
    // nothing may come within 7 mm of the folio, or 4 mm of the spec line on a model page
    const mm = r.height / 297;
    [['.folio', 7], ['.spec', 4]].forEach(([sel, gap]) => {
      const f = s.querySelector(sel); if (!f) return;
      const top = f.getBoundingClientRect().top - gap * mm;
      lines.forEach(L => { if (!f.contains(L.el) && !L.el.closest('.spec, .folio, [data-bleed]') && L.b.bottom > top && L.b.top < f.getBoundingClientRect().bottom)
        out.crowd.push([i + 1, sel, L.t]); });
    });
    s.querySelectorAll('svg, img').forEach(g => {
      const gb = g.getBoundingClientRect();
      lines.forEach(L => { if (!L.svg && !g.contains(L.el) && hit(L.b, gb, 2)) out.overlap.push([i + 1, L.t, g.tagName.toLowerCase()]); });
    });
  });
  return out;
})()'''


if __name__ == '__main__':
    args = sys.argv[1:]
    if '--src' in args and args[args.index('--src') + 1] != 'guide':
        draft(args[args.index('--src') + 1])
    else:
        main()
