# The Yamaha buyer's guide

A 31-page A4 booklet for customers. It covers every U and YU upright Yamaha made for Japan that we could date and
measure from a source, 1954 to today, with the X models (UX, YUX, YUA, the 1980s YUS) and the grands: what each one
is, who it suits, how it compares and what to check before buying. Pages 4 and 5, Find your model, list every
model with its years, its height and its page. It is typeset in the Signature Pianos brand and sized so it reads on a phone as well as on paper: body 11.5 pt,
notes 9.5 pt, nothing below 9 pt.

```
SignaturePianos_Yamaha Buyers Guide_2026.pdf       the guide for print, A4 portrait, full-size pictures
SignaturePianos_Yamaha Buyers Guide_2026_web.pdf   the same guide with pictures at 150 dpi, for the website and email
src/guide.src.html                                 the pages, hand-written; edit this
src/build.py                                       inlines the drawings, prints the PDFs, checks them, writes the previews
src/draw.py                                        the drawings: piano sizes, the five parts, the UX5, the serial, the CX lengths
src/assets/                                        fonts, logo, photos, and models/ (the model pictures, resized)
src/previews/                                      page-NN.png at print size and phone-NN.png at 390 px (not committed)
research/                                          the sourced facts behind every page, with URLs
```

The build also writes the website's copies: `media/guides/signature-pianos-yamaha-buyers-guide.pdf` (the web
PDF) and `media/guides/buyers-guide-cover.jpg` (page 1 at 560 × 792).

## The pages

1 cover · 2 in this guide · 3 find your piano · 4 and 5 find your model · 6 Yamaha, dated · 7 five parts to know ·
8 the action · 9 name and age · 10 wood cases · 11 Silent pianos · 12 before 1972 · 13 the U1 · 14 U1H ·
15 the U2 and UX2 · 16 the U3 · 17 U30A and U300 · 18 U5 and U7 · 19 UX1 · 20 UX3 · 21 UX30A · 22 UX5 ·
23 YUA, UX50 and UX500 · 24 YU1, YU3, YU5 and YU50 · 25 YU10 and YU30 · 26 YM5 · 27 YU11 and YU33 ·
28 YUS1, YUS3 and YUS5 · 29 C1X · 30 Yamaha grands · 31 come and play.

Every page but the cover and the last carries "Come and play: book a visit · 0479 128 955" in its footer, linked.
The last page has the four buttons (book, call, email, the pianos for sale) and a maps link for the showroom.

## Rebuild

From the repo root: `python "brand/Communication assets/Buyer guide/src/build.py"`. It prints a line for anything
that fails a check: an element past a page edge, text below 9 pt, lines of text that collide with each other or
with a picture, and text within 7 mm of the footer or 4 mm of a model page's spec line. Then it lists every
internal link and the page it lands on, every web, phone and email link, and the PDF's title, language and tags.
Page numbers in the text are written by hand. The build checks every one against the order of the pages (each
folio, the contents, both Find pages and every "page N" link) and prints a PAGEREF line for any that is wrong.

## Keeping it true

- Production years, serials and features come from Yamaha's own model lists, serial chart and specifications,
  as recorded in `research/` (`research/models.json` holds every model in the guide, each claim with its source).
  Where two sources disagree on a year, the guide follows Yamaha's model list. A model with no source for its
  height is left out, as are the W, WX and YUS3DE wood and limited models. Grand lengths come only from Yamaha's own spec pages. No weights, no prices.
- The only promises are the ones on the website: the 10-year warranty, the first tuning included three to four
  weeks after delivery, and delivery and a stool quoted with the piano.
- Pictures of models are illustrations, copied and resized from the AUACP02 illustrations folder into
  `src/assets/models/`; the last page says so. Each was inspected at full size, and pictures showing features
  a model does not have were left out. The three photos (`detail-action.webp`, `grand-c3x.webp`,
  `stage-cf.webp`) come from `media/home/`, show no people, and are cropped or framed to leave out shop clutter and signs.
  None is presented as our stock.
- Yamaha is a trademark of Yamaha Corporation; the imprint says the guide is ours, not Yamaha's.
