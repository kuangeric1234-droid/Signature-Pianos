# The Yamaha buyer's guide

A 22-page A4 booklet for customers. It covers the Yamaha uprights and grands from Japan that a family is likely to
meet, from 1970 to today: what each one is, who it suits, how it compares and what to check before buying. It
is typeset in the Signature Pianos brand and sized so it reads on a phone as well as on paper: body 11.5 pt,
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

1 cover · 2 in this guide · 3 find your piano · 4 Yamaha, dated · 5 five parts to know · 6 the action ·
7 name and age · 8 the U1 · 9 U1H · 10 the U3 · 11 U30A and U300 · 12 UX1 · 13 UX3 · 14 UX30A · 15 UX5 ·
16 YU10 and YU30 · 17 YM5 · 18 YU11 and YU33 · 19 YUS1, YUS3 and YUS5 · 20 C1X · 21 Yamaha grands ·
22 come and play.

Every page but the cover and the last carries "Come and play: book a visit · 0479 128 955" in its footer, linked.
The last page has the four buttons (book, call, email, the pianos for sale) and a maps link for the showroom.

## Rebuild

From the repo root: `python "brand/Communication assets/Buyer guide/src/build.py"`. It prints a line for anything
that fails a check: an element past a page edge, text below 9 pt, lines of text that collide with each other or
with a picture, and text within 7 mm of the footer or 4 mm of a model page's spec line. Then it lists every
internal link and the page it lands on, every web, phone and email link, and the PDF's title, language and tags.
Page numbers in the text are written by hand: if pages move, update the contents and the "page N" links.

## Keeping it true

- Production years, serials and features come from Yamaha's own model lists, serial chart and specifications,
  as recorded in `research/`. Grand lengths come only from Yamaha's own spec pages. No weights, no prices.
- The only promises are the ones on the website: the 10-year warranty, the first tuning included three to four
  weeks after delivery, and delivery and a stool quoted with the piano.
- Pictures of models are illustrations, copied and resized from the AUACP02 illustrations folder into
  `src/assets/models/`; the last page says so. Each was inspected at full size, and pictures showing features
  a model does not have were left out. The three photos (`detail-action.webp`, `grand-c3x.webp`,
  `stage-cf.webp`) come from `media/home/`, show no people, and are cropped or framed to leave out shop clutter and signs.
  None is presented as our stock.
- Yamaha is a trademark of Yamaha Corporation; the imprint says the guide is ours, not Yamaha's.
