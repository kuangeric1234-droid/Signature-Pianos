/*
 * Signature Pianos — llms.txt (/llms.txt)
 * ---------------------------------------
 * A plain-text guide for AI crawlers / answer engines: who we are, how to reach
 * us, the key pages, the pianos for sale now and the latest articles worth
 * citing. An emerging convention (like robots.txt, but for LLMs). Generated
 * from published posts and the office's stock feed (SEO audit, 26 Nov 2026:
 * the pianos and the contact facts were missing).
 */

// the articles come from lib/journal-source.js (the old tables until the move, then the office);
// the pianos from the office's stock feed, as the shop's pages show them
const { llmsArticles } = require('../lib/journal-source')
const feed = require('../lib/site/feed')
const { stock } = require('../lib/site/render')
const SITE_URL = feed.SITE

const aud = (c) => '$' + Math.round(c / 100).toLocaleString('en-AU')
const onDay = (d) => new Date(d + 'T12:00:00Z').toLocaleDateString('en-AU', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' })

/** one line per piano for sale: what it is, its price and where it is */
function pianoLines(list) {
  const F = stock(list)
  return F.forSale.map((p) => {
    const w = F.where(p)
    const what = [p.kind ? `${p.kind.toLowerCase()} piano` : 'piano', p.year, p.heightCm ? `${p.heightCm} cm` : null].filter(Boolean).join(', ')
    const where = w === 'sea' ? `on its way from Japan${p.dueOn ? `, due ${onDay(p.dueOn)}` : ''}` : w === 'room' ? 'in the Mount Waverley showroom' : 'reserved just now'
    const price = p.priceCents && w !== 'reserved' ? `${aud(p.priceCents)}, ` : ''
    return `- [${mdText(p.name)}](${SITE_URL}/pianos/${p.slug}): ${oneLine((p.classWord || 'Pre-loved') + ' ' + what)}. ${price}${where}.`
  })
}

module.exports = async (req, res) => {
  let failed = false
  const [posts, list] = await Promise.all([
    llmsArticles().catch((err) => { console.error('[llms] articles failed', err); failed = true; return [] }),
    feed.pianos().catch((err) => { console.error('[llms] pianos failed', err); return null }),
  ])
  if (!Array.isArray(list)) failed = true
  const pianos = Array.isArray(list) ? pianoLines(list) : []

  const lines = [
    '# Signature Pianos',
    '',
    '> Signature Pianos sells pre-loved Yamaha and Kawai pianos, hand-picked in Japan',
    '> and checked in Melbourne, from a showroom at 63 Blackburn Road, Mount Waverley VIC 3149.',
    '> Every piano carries the Signature Pianos 10-year warranty and its first tuning included.',
    '> White-glove delivery and a stool are quoted with each piano. Piano teachers are listed',
    '> through TeachMusic, our sister platform.',
    '',
    'Phone 0479 128 955. Open Monday to Saturday, 9 am to 5 pm, and Sunday by appointment.',
    'Signature Pianos is run by Parke Music Group Pty Ltd, ABN 94 702 480 340. Founder and director: Eric Kuang.',
    '',
    '## Key pages',
    `- [Browse pianos](${SITE_URL}/pianos/): Pre-loved Japanese upright and grand pianos in stock.`,
    `- [Yamaha U1 pianos for sale](${SITE_URL}/pianos/yamaha-u1): Every Yamaha U1 for sale, with the U1H, U1M, U1A and U10 compared.`,
    `- [Book a visit](${SITE_URL}/services/book-a-viewing.html): Play the pianos in the Mount Waverley showroom.`,
    `- [Piano hire and rental](${SITE_URL}/piano-rental): Hire a pre-loved Yamaha U1 or U3 upright in Melbourne for 3, 6 or 12 months.`,
    `- [Piano rental prices](${SITE_URL}/piano-rental/prices): Monthly rent by Yamaha model, with worked totals.`,
    `- [Short-term piano hire](${SITE_URL}/piano-rental/short-term): A pre-loved Yamaha upright for 3 months, with a fixed end date.`,
    `- [Rent a Yamaha U1 or U3](${SITE_URL}/piano-rental/yamaha-u1-u3): The rental models compared by height, age and monthly rent.`,
    `- [Delivery and warranty](${SITE_URL}/services/delivery-warranty.html): White-glove delivery and the 10-year warranty.`,
    `- [Tuning and servicing](${SITE_URL}/services/tuning-servicing.html): Tuning and care for pianos across Melbourne.`,
    `- [How old is my piano?](${SITE_URL}/serial-number-lookup.html): Yamaha and Kawai serial number lookup, from the makers' own charts.`,
    `- [Free Yamaha buyer's guide](${SITE_URL}/guide): Yamaha's U and YU uprights from Japan, 1954 to today, and its grands, model by model, with every model listed by name, and what to check before you buy.`,
    `- [Find a teacher](${SITE_URL}/teachers.html): Piano teachers across Melbourne, via TeachMusic.`,
    `- [About](${SITE_URL}/about.html): Who we are and how we help.`,
    `- [Blog](${SITE_URL}/blog): Buying advice and piano care from the showroom.`,
    '',
    ...(pianos.length ? ['## Pianos for sale now', ...pianos, ''] : []),
    '## Latest articles',
    ...posts.filter((p) => p.slug && p.title).map((p) =>
      `- [${mdText(p.title)}](${SITE_URL}/blog/${encodeURIComponent(p.slug)}): ${oneLine(p.excerpt)}`),
    '',
  ]

  res.setHeader('Content-Type', 'text/plain; charset=utf-8')
  // Without the articles or the pianos (a load failed), serve it but don't let the CDN keep it.
  res.setHeader('Cache-Control', failed ? 'no-store' : 's-maxage=3600, stale-while-revalidate=86400')
  return res.status(200).send(lines.join('\n'))
}

// One line of plain text (a stray newline would start a new Markdown block).
function oneLine(s) {
  return String(s || '').replace(/\s+/g, ' ').trim()
}

// Link text: brackets would end the [text](url) early.
function mdText(s) {
  return oneLine(s).replace(/([[\]\\])/g, '\\$1')
}
