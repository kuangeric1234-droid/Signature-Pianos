#!/usr/bin/env node
/*
 * Signature Pianos · npm run check
 * --------------------------------
 * Fast checks that need no network and no secrets:
 *   1. every script parses (node --check on js/, api/, lib/, tools/, server.js)
 *   2. vercel.json is valid JSON
 *   3. the static pages carry the current header and footer (tools/site-chrome.js --check)
 *   4. the redesigned pages, rendered from a made-up feed that has a piano in every state, keep the rules:
 *      one H1; a title of 60 characters or fewer and a description of 160 or fewer; a canonical address;
 *      structured data that parses, with no illustration in a Product's images; no em dash; no free
 *      or included delivery (the first tuning is included, Eric 5 Nov 2026); every price is the piano's own;
 *      a sold piano offers no visit
 *   5. no Mist blue in the new stylesheets (charcoal in its place, Eric 5 Nov 2026)
 * Exit 1 on any failure.
 */
const fs = require('fs')
const path = require('path')
const { execFileSync } = require('child_process')

const ROOT = path.join(__dirname, '..')
let failed = 0
const fail = (msg) => { failed++; console.log('FAIL ' + msg) }
const ok = (msg) => console.log('ok   ' + msg)

/* 1. scripts parse */
const dirs = ['js', 'api', 'lib', 'tools']
const files = ['server.js']
for (const d of dirs) {
  const walk = (dir) => fs.readdirSync(dir, { withFileTypes: true }).forEach((e) => {
    const p = path.join(dir, e.name)
    if (e.isDirectory()) { if (e.name !== 'node_modules' && e.name !== 'v') walk(p) } else if (/\.(c?js)$/.test(e.name)) files.push(path.relative(ROOT, p))
  })
  walk(path.join(ROOT, d))
}
let bad = 0
for (const f of files) {
  try { execFileSync(process.execPath, ['--check', path.join(ROOT, f)], { stdio: 'pipe' }) } catch (e) { bad++; fail(`${f} does not parse: ${String(e.stderr).split('\n').slice(0, 4).join(' ')}`) }
}
if (!bad) ok(`${files.length} scripts parse`)

/* 2. vercel.json */
try { JSON.parse(fs.readFileSync(path.join(ROOT, 'vercel.json'), 'utf8')); ok('vercel.json is valid JSON') } catch (e) { fail('vercel.json: ' + e.message) }

/* 3. the static pages' header and footer */
try { execFileSync(process.execPath, [path.join(ROOT, 'tools', 'site-chrome.js'), '--check'], { stdio: 'pipe', cwd: ROOT }); ok('static pages carry the current header and footer') } catch (e) { fail('static pages are out of date: run node tools/site-chrome.js\n' + String(e.stdout)) }

/* 4. the redesigned pages */
const { shape } = require('../lib/site/feed')
const render = require('../lib/site/render')
const O = 'https://portal.signaturepianos.com.au'
const ph = (k, ill) => ({ url: `${O}/public/shown?key=${k}`, illustration: !!ill, caption: ill ? 'Illustration of this model. Real photos when it arrives.' : null })
const base = { brand: 'Yamaha', kind: 'Upright', height_cm: 131, story: 'A pre-loved upright. It is quiet and even.', finish: 'Black', class: 'Pre-loved', origin: 'Japan', defects_told: null, deposit_terms: 'The deposit is refundable if you change your mind.' }
const FIXTURE = [
  { ...base, slug: 'yamaha-u3h-1234567', model: 'U3H', year: 1981, price_cents: 549000, deposit_cents: 54900, status: 'For sale', arriving: false, due_on: null, photos: [ph('a1'), ph('a2')] },
  { ...base, slug: 'yamaha-yus5-2345678', model: 'YUS5', year: 2008, price_cents: 1489000, deposit_cents: 148900, status: 'For sale', arriving: true, due_on: '2030-12-05', photos: [ph('b1', 1), ph('b2', 1)] },
  { ...base, slug: 'yamaha-u1h-3456789', model: 'U1H', year: 1979, price_cents: 429000, deposit_cents: null, status: 'For sale', arriving: false, due_on: null, defects_told: 'A small mark on the lid.', photos: [] },
  { ...base, slug: 'yamaha-ux3-4567890', model: 'UX3', year: 1984, price_cents: 659000, deposit_cents: null, status: 'Reserved', arriving: false, due_on: null, photos: [ph('d1')] },
  { ...base, slug: 'kawai-gl30-5678901', brand: 'Kawai', model: 'GL30', kind: 'Grand', height_cm: null, year: 2012, price_cents: null, deposit_cents: null, status: 'Sold', arriving: true, due_on: '2030-12-05', photos: [ph('e1', 1)] },
  // the first U3H's twin: the same model, year and price, only the serial differs
  { ...base, slug: 'yamaha-u3h-7654321', model: 'U3H', year: 1981, price_cents: 549000, deposit_cents: 54900, status: 'For sale', arriving: false, due_on: null, photos: [ph('f1')] },
  { ...base, slug: 'yamaha-u10a-8765432', model: 'U10A', height_cm: 121, year: 1993, price_cents: 549000, deposit_cents: 54900, status: 'For sale', arriving: false, due_on: null, photos: [ph('g1')] },
].map(shape)
const F = render.stock(FIXTURE)
const pages = [
  ['home', render.home(F)],
  ['collection', render.collection(F, '')],
  ...['uprights', 'grands', 'yamaha', 'kawai'].map((c) => ['collection/' + c, render.collection(F, c)]),
  ...FIXTURE.map((p) => ['piano/' + p.slug, render.piano(F, p)]),
  ['model/yamaha-u1', render.u1(F)],
  ['model/yamaha-u1, none for sale', render.u1(render.stock([]))],
  ['404', render.notFound(F)],
  ['404 static', render.notFound(render.stock([]))],
]
const strip = (h) => h.replace(/<script[\s\S]*?<\/script>/g, ' ').replace(/<style[\s\S]*?<\/style>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/&#39;/g, "'").replace(/&amp;/g, '&').replace(/\s+/g, ' ')
const PROMISE = /free delivery|delivery (is )?included|free tuning|complimentary/i
for (const [name, html] of pages) {
  const errs = []
  const h1 = (html.match(/<h1[\s>]/g) || []).length
  if (h1 !== 1) errs.push(`${h1} H1s`)
  const title = (html.match(/<title>([^<]*)<\/title>/) || [])[1] || ''
  const t = title.replace(/&amp;/g, '&').replace(/&#39;/g, "'")
  if (!t || t.length > 60) errs.push(`title ${t.length}: ${t}`)
  const desc = ((html.match(/<meta name="description" content="([^"]*)"/) || [])[1] || '').replace(/&amp;/g, '&').replace(/&#39;/g, "'")
  if (!desc || desc.length > 160) errs.push(`description ${desc.length}`)
  if (!name.startsWith('404') && !/<link rel="canonical"/.test(html)) errs.push('no canonical')
  if (/—/.test(html)) errs.push('an em dash')
  if (PROMISE.test(strip(html))) errs.push('free or included delivery: ' + strip(html).match(PROMISE)[0])
  if (name.startsWith('piano/') && !/Sold/.test(name) && FIXTURE.find((x) => 'piano/' + x.slug === name).status !== 'Sold' && !/first tuning/i.test(strip(html))) errs.push('the included first tuning is not said')
  for (const m of html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)) {
    let o; try { o = JSON.parse(m[1]) } catch (e) { errs.push('structured data does not parse'); continue }
    if (o['@type'] === 'Product') {
      const p = FIXTURE.find((x) => x.slug === o.sku)
      const ill = p.photos.filter((_, i) => p.notes[i])
      if ((o.image || []).some((u) => ill.includes(u))) errs.push('an illustration in Product images')
      if (p.priceCents && o.offers && o.offers.price !== (p.priceCents / 100).toFixed(2)) errs.push('Offer price is not the piano\'s')
      // Google's merchant listings (Search Console, 26 Nov 2026): a photo, a price, an availability it accepts
      if (!Array.isArray(o.image) || !o.image.length) errs.push('a Product with no image')
      if (!o.offers || !o.offers.price || !/\/(InStock|PreOrder)$/.test(o.offers.availability || '')) errs.push('a Product whose Offer Google cannot list')
      if (o.offers && (o.offers.shippingDetails || o.offers.hasMerchantReturnPolicy) || o.aggregateRating || o.review) errs.push('a Product claiming shipping, returns or reviews nobody has published')
    }
  }
  if (name.startsWith('piano/')) {
    const p = FIXTURE.find((x) => 'piano/' + x.slug === name)
    const main = (html.match(/<main[\s\S]*?<\/main>/) || [''])[0]
    // a Product exactly when Google could list it: for sale, priced, with a real photo
    const listable = p.status === 'For sale' && !!p.priceCents && p.photos.some((_, i) => !p.notes[i])
    const product = /"@type":"Product"/.test(html)
    if (product !== listable) errs.push(listable ? 'no Product for a piano Google could list' : 'a Product for a piano with no real photo, no price, or not for sale')
    if (!/Read<\/span><\/span><\/span> <span class="s"><span class="mk"><span>before you buy/.test(html) || !/href="\/blog\/[a-z0-9-]+"/.test(main)) errs.push('no guides from the Journal')
    if (p.status === 'Sold' && /book-a-viewing|data-open-act/.test(main)) errs.push('a sold piano offers a visit')
    if ((p.status !== 'For sale' || p.arriving) && /data-form="visit"[^>]*data-piano-slug/.test(html)) errs.push('a visit to see a piano that is not in the showroom')
    if (p.notes.some(Boolean) && !html.includes('Illustration of this model. Real photos when it arrives.')) errs.push("an illustration without the office's words")
    if (p.defects && !html.includes(p.defects)) errs.push('the defects every buyer is told of are missing')
  }
  // a heading in two faces reads as words: "Yamaha pianos in Mount Waverley", never "pianosin"
  if (/<\/span><\/span><\/span><span class="s">/.test(html)) errs.push('a heading whose two parts run together')
  // the Yamaha page answers what a buyer asks, with the feed's own prices
  if (name === 'collection/yamaha') {
    const main = strip((html.match(/<main[\s\S]*?<\/main>/) || [''])[0])
    if (!/Ours run from \$4,290 for a 1979 U1H to \$14,890 for a 2008 YUS5/.test(main)) errs.push('the Yamahas\' prices are not the feed\'s')
    if ((html.match(/<section class="qa/g) || []).length < 7) errs.push('its answers are missing')
    if (!/href="\/pianos\/yamaha-u1"/.test(main.length ? html : '')) errs.push('no way to the U1\'s own page')
  } else if (name.startsWith('collection') && /Which Yamaha/.test(html)) errs.push('the Yamaha answers on another page')
  // a piano bought online: the deposit or the full price, each what the feed says, only where the office takes a deposit
  if (name.startsWith('piano/')) {
    const p = FIXTURE.find((x) => 'piano/' + x.slug === name)
    const open = p.status === 'For sale' && !!p.priceCents && !!p.depositCents
    const ways = (html.match(/<input type="radio" name="pay" value="(deposit|full)"/g) || []).length
    if (ways !== (open ? 2 : 0)) errs.push(`${ways} ways to pay online`)
    const cash = (c) => '$' + (c / 100).toLocaleString('en-AU')
    const form = strip((html.match(/<form class="form act-panel" data-form="reserve"[\s\S]*?<\/form>/) || [''])[0])
    if (open && !(form.includes(`Hold it for ${cash(p.depositCents)}`) && form.includes(`the other ${cash(p.priceCents - p.depositCents)} before delivery`) && form.includes(`Pay ${cash(p.priceCents)} and it is yours`))) errs.push('the amounts to pay online are not the piano\'s')
    // the refund rules are on /terms alone (Eric, 13 Dec 2026): never in the panel, and the way to them always beside the payment
    if (/refund/i.test(form)) errs.push('a refund rule in the panel')
    if (open && !/By paying you agree to our <a class="ul" href="\/terms">/.test(html)) errs.push('no way to the terms beside the payment')
  }
  if (name === 'model/yamaha-u1') {
    const main = strip((html.match(/<main[\s\S]*?<\/main>/) || [''])[0])
    if (!/Two pre-loved Yamaha U1 uprights/.test(main)) errs.push('the U1s are miscounted')
    if (!/from \$4,290 for a 1979 U1H to \$5,490 for a 1993 U10A/.test(main)) errs.push('the U1s\' prices are not the feed\'s')
    if (/href="\/pianos\/yamaha-(u3h|ux3|yus5)/.test((html.match(/<ul class="kgrid">[\s\S]*?<\/ul>/) || [''])[0])) errs.push('a piano that is no U1 among the U1s')
    if (!/<link rel="canonical" href="https:\/\/signaturepianos\.com\.au\/pianos\/yamaha-u1"/.test(html)) errs.push('the wrong canonical address')
  }
  if (errs.length) fail(`${name}: ${errs.join('; ')}`); else ok(`${name}: ${t.length}-character title, ${desc.length}-character description`)
}
{ // each piano's page has a title and description of its own, twins included
  const twins = pages.filter(([n]) => n.startsWith('piano/')).map(([, h]) => [(h.match(/<title>([^<]*)<\/title>/) || [])[1], (h.match(/<meta name="description" content="([^"]*)"/) || [])[1]])
  const same = (k) => twins.length - new Set(twins.map((x) => x[k])).size
  if (same(0) || same(1)) fail(`pianos share ${same(0)} titles and ${same(1)} descriptions`); else ok(`${twins.length} pianos, each with its own title and description`)
}

/* 4b. the terms (Eric, 13 Dec 2026): a deposit's 7 days, or 14 from a piano's arrival; nothing for a change of mind once
   paid in full; and the rights nobody can take away. "No refunds" by itself is against the ACL (ss 29(1)(m), 64) */
{
  const said = fs.readFileSync(path.join(ROOT, 'terms.html'), 'utf8').replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ')
  const errs = []
  for (const w of ['you have 14 days from then to change your mind', 'refundable within 7 days of paying it', 'we do not refund a change of mind', 'guarantees that cannot be excluded under the Australian Consumer Law. You are entitled to a replacement or refund for a major failure and compensation for any other reasonably foreseeable loss or damage.', 'If we cannot supply your piano, we refund everything you have paid for it.', 'we collect it at our cost']) {
    if (!said.includes(w)) errs.push(`the page no longer says "${w.slice(0, 60)}"`)
  }
  const blanket = /\b(no|non|never)[- ]refund(s|able)?\b(?! (for|on|of) (a )?change)|\ball sales (are )?final\b/i
  for (const [n, h] of [...pages, ['terms', said]]) if (blanket.test(h.replace(/<[^>]+>/g, ' '))) errs.push(`${n} says no refunds at all`)
  if (errs.length) fail('terms: ' + errs.join('; ')); else ok('terms: the refund rule, and the rights beside it')
}

/* 5. no Mist blue in the new stylesheets */
for (const css of ['css/site.css', 'css/chrome.css', 'css/book.css']) {
  const s = fs.readFileSync(path.join(ROOT, css), 'utf8')
  if (/#BCCEDA|#DCE6ED|var\(--mist\)|var\(--mist-l\)/i.test(s)) fail(`${css} still has Mist blue`)
  else ok(`${css}: no Mist blue`)
}

/* 6. the office editor's preview of a post (api/blog-preview.js, the office's S7.9) */
{
  const { answer, previewPage, MOST } = require('../lib/blog-preview')
  const { renderPost } = require('../lib/blog-render')
  const { shaped } = require('../lib/journal-source')
  const OFFICE = 'https://portal.signaturepianos.com.au'
  const post = {
    slug: 'which-upright-for-a-small-room', title: 'Which upright suits a small room?', excerpt: 'A plain answer.',
    tags: ['Buying guide'], author: 'Eric Kuang', published_at: null, updated_at: null, meta_description: 'How to choose.',
    keywords: ['small room piano'], cover: { url: OFFICE + '/public/shown?f=abc123' },
    body_html: '<h2>Measure first</h2><p>Allow <strong>1.5 m</strong>, and see <a href="/pianos/">the pianos</a>.</p><!-- VERIFY: the width -->',
    faq: [{ question: 'Is a U1 too tall?', answer: 'Not for most rooms.' }],
  }
  const ask = (o) => answer({ method: 'POST', origin: OFFICE, contentType: 'application/json', raw: JSON.stringify(post), ...o })
  const errs = []
  const a = ask({})
  const html = a.json && a.json.html
  if (a.status !== 200 || typeof html !== 'string') errs.push(`a draft answered ${a.status}`)
  else {
    if (!html.includes('<base href="https://signaturepianos.com.au/" target="_blank">')) errs.push('no base address')
    if (!/<meta name="robots" content="noindex, nofollow">/.test(html)) errs.push('not kept from search')
    if (/analytics\.js|googletagmanager/i.test(html)) errs.push("the website's analytics are in it")
    if (!/<h1[^>]*>[\s\S]*Which upright suits a small room\?/.test(html)) errs.push('its title is not the H1')
    if (!html.includes('<h2>Measure first</h2>') || !html.includes('<strong>1.5 m</strong>')) errs.push('its body is not drawn')
    if (!html.includes('Is a U1 too tall?')) errs.push('its questions are not drawn')
    if (!html.includes('/public/shown?f=abc123')) errs.push('its cover is not drawn')
    if (!html.includes(String(new Date().getFullYear()))) errs.push("a draft does not show today's date")
  }
  if (a.headers['Access-Control-Allow-Origin'] !== OFFICE || a.headers['Cache-Control'] !== 'no-store' || !/noindex/.test(a.headers['X-Robots-Tag'] || '')) errs.push('headers: ' + JSON.stringify(a.headers))
  // a post on the website is drawn exactly as its page, the preview's three changes apart
  const live = { ...post, published_at: '2026-10-01T00:00:00.000Z', updated_at: '2026-10-02T00:00:00.000Z' }
  const page = renderPost(shaped(live, true), [])
  const b = ask({ raw: JSON.stringify(live) })
  if (!b.json || b.json.html !== previewPage(page)) errs.push('a published post is not drawn as its page')
  if (!/\/js\/analytics\.js/.test(page)) errs.push("the page itself has no analytics (the comparison would prove nothing)")
  const refused = [
    ['another address', ask({ origin: 'https://example.com' }), 403],
    ['no address', ask({ origin: undefined }), 403],
    ['GET', ask({ method: 'GET' }), 405],
    ['not JSON', ask({ contentType: 'text/plain' }), 415],
    ['a form', ask({ contentType: 'application/x-www-form-urlencoded' }), 415],
    ['too large', ask({ raw: JSON.stringify({ ...post, body_html: 'x'.repeat(MOST) }) }), 413],
    ['cut off at its limit', ask({ raw: null }), 413],
    ['broken JSON', ask({ raw: '{"title":' }), 400],
    ['a list', ask({ raw: '[]' }), 400],
    ['no title', ask({ raw: JSON.stringify({ ...post, title: ' ' }) }), 400],
  ]
  for (const [what, r, want] of refused) {
    if (r.status !== want || !r.json || typeof r.json.error !== 'string' || r.json.html) errs.push(`${what}: ${r.status}, want ${want}`)
    if (want === 403 && r.headers['Access-Control-Allow-Origin']) errs.push(`${what}: allowed across origins`)
  }
  // a crafted body near the limit is drawn quickly: before 10 Nov 2026 the renderer's tag and comment searches took
  // tens of seconds on these (the preview's security review), on a door anyone can knock on
  for (const unit of ['<a ', '<p><a ', '<!--', '<a b="<p x']) {
    const body = unit.repeat(Math.floor((MOST - 2000) / (JSON.stringify(unit).length - 2)))
    const t = Date.now()
    const r = ask({ raw: JSON.stringify({ ...post, body_html: body }) })
    const ms = Date.now() - t
    if (r.status !== 200 || ms > 1500) errs.push(`a crafted body of ${JSON.stringify(unit)} answered ${r.status} in ${ms} ms`)
  }
  const pre = answer({ method: 'OPTIONS', origin: OFFICE })
  if (pre.status !== 204 || pre.headers['Access-Control-Allow-Methods'] !== 'POST' || pre.json) errs.push('the preflight: ' + pre.status)
  if (answer({ method: 'OPTIONS', origin: 'https://example.com' }).status !== 403) errs.push("another address's preflight is not refused")
  const was = process.env.PREVIEW_ORIGINS
  process.env.PREVIEW_ORIGINS = 'http://127.0.0.1:6293, http://localhost:6293/'
  if (ask({ origin: 'http://localhost:6293' }).status !== 200) errs.push('a local office named in PREVIEW_ORIGINS is refused')
  if (was === undefined) delete process.env.PREVIEW_ORIGINS; else process.env.PREVIEW_ORIGINS = was
  const vj = JSON.parse(fs.readFileSync(path.join(ROOT, 'vercel.json'), 'utf8'))
  const fonts = (vj.headers || []).find((h) => h.source === '/media/fonts/(.*)')
  if (!fonts || !fonts.headers.some((h) => h.key === 'Access-Control-Allow-Origin' && h.value === '*')) errs.push("the site's fonts can't be read by the preview's frame")
  const fn = (vj.functions || {})['api/blog-preview.js']
  if (!fn || !(fn.maxDuration <= 10)) errs.push('the preview has no short time limit of its own')
  if (errs.length) fail(`the office's preview: ${errs.join('; ')}`)
  else ok(`the office's preview: a draft drawn as its page (${html.length} characters), kept from search, no analytics; ${refused.length + 1} refusals`)
}

console.log(failed ? `\n${failed} check(s) failed` : '\nall checks passed')
process.exit(failed ? 1 : 0)
