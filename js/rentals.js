/* Signature Pianos · the piano-rental pages' behaviour
   The header's dropdowns (each older page keeps these inline); on /piano-rental the fleet, a grid of the pianos we
   rent with a filter bar over it; on /piano-rental/prices the rent-by-model tables; and /piano-rental/start, a
   piano's own page with its booking card, whose form hands the customer to the office's own signing page.

   Every figure comes from the office: this file works out only the last day it shows beside a start date ("From 18
   December 2026 to 17 March 2027"), for display, the way the office counts a rental's months. Where rentals are
   offered, the pianos and their plans are the office's offer; where they are not (or the office can't be read), the
   pianos are the public stock feed's, at the page's own rent for each model, and renting is a phone call; with
   neither, the page's own two models and the phone number stand. */
(function () {
  'use strict';

  /* ---------- the header ---------- */
  var nav = document.getElementById('nav');
  if (nav) {
    var onScroll = function () { nav.classList.toggle('scrolled', window.scrollY > 60); };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }
  var items = document.querySelectorAll('.nav-item--dropdown');
  var TRIGGER = '.nav-link-trigger, .nav-account-trigger';
  function closeAll(except) {
    items.forEach(function (it) {
      if (it === except) return;
      it.classList.remove('nav-item--open');
      var t = it.querySelector(TRIGGER);
      if (t) t.setAttribute('aria-expanded', 'false');
    });
  }
  items.forEach(function (item) {
    var trigger = item.querySelector(TRIGGER);
    if (!trigger) return;
    function open() { item.classList.add('nav-item--open'); trigger.setAttribute('aria-expanded', 'true'); closeAll(item); }
    function close() { item.classList.remove('nav-item--open'); trigger.setAttribute('aria-expanded', 'false'); }
    item.addEventListener('mouseenter', open);
    item.addEventListener('mouseleave', close);
    trigger.addEventListener('click', function (e) {
      e.stopPropagation();
      if (item.classList.contains('nav-item--open')) close(); else open();
    });
  });
  document.addEventListener('click', function () { closeAll(null); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeAll(null); });

  /* ---------- the office ---------- */
  var office = window.SPOffice;
  var live = !!(office && office.on);
  var money = live ? office.money : function () { return ''; };

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  /* the site's arrow */
  function arrow() {
    var NS = 'http://www.w3.org/2000/svg';
    var s = document.createElementNS(NS, 'svg');
    s.setAttribute('class', 'rp-ic');
    s.setAttribute('viewBox', '0 0 24 24');
    s.setAttribute('aria-hidden', 'true');
    var d = document.createElementNS(NS, 'path');
    d.setAttribute('d', 'M4 12h15M13 6l6 6-6 6');
    s.appendChild(d);
    return s;
  }
  /* a phone number to tap, inside words */
  function phoneLink() {
    var a = el('a', null, '0479 128 955');
    a.href = 'tel:+61479128955';
    return a;
  }
  function pianoName(p) { return [p.brand, p.model].filter(Boolean).join(' '); }
  function kindWord(p) { return p.kind ? p.kind.toLowerCase() + ' piano' : 'piano'; }
  function finishWord(p) { return p.finish ? p.finish.toLowerCase() : null; }
  /* as the brand names a piano: maker, model, year, finish ("Yamaha U3M, 1982, black") */
  function fullName(p) { return [pianoName(p), p.year, finishWord(p)].filter(Boolean).join(', '); }
  function lowestRent(plans) {
    return (plans || []).reduce(function (low, plan) { return low == null || plan.rent_cents < low ? plan.rent_cents : low; }, null);
  }
  /* U1 or U3, from the model's name */
  function modelOf(p) {
    var m = /^U([13])/i.exec(p.model || '');
    return m ? 'U' + m[1] : null;
  }
  /* the pianos we rent (E201, Eric 11 Dec 2026): Yamaha U1 and U3 made 1979 to 1986, the H, M and A series, for sale */
  var FLEET = /^U[13][HMA]$/i;
  function inFleet(s) {
    return !!s && /^yamaha$/i.test(s.brand || '') && FLEET.test(s.model || '') && typeof s.year === 'number' && s.year <= 1986 && s.status === 'For sale';
  }

  /* One shape for a piano, from either door. The offer (office.rentalOffers / rentalOffer) gives its plans; the public
     stock feed (office.pianos / piano) gives its story, what we tell every buyer, its origin and whether it is still
     on its way from Japan. */
  function fromOffer(p) {
    return {
      slug: p.slug, brand: p.brand, model: p.model, kind: p.kind, year: p.year, finish: p.finish,
      heightCm: typeof p.height_cm === 'number' ? Math.round(p.height_cm) : null,
      photos: p.photos || [], plans: p.plans || [], rent: lowestRent(p.plans),
      story: null, defects: null, origin: null, classWord: null, arriving: false, stocked: false
    };
  }
  function fromStock(s) {
    return {
      slug: s.slug, brand: s.brand, model: s.model, kind: s.kind, year: s.year, finish: s.finish, heightCm: s.heightCm,
      photos: s.photos.map(function (u, i) { return { url: u, note: s.photoNotes[i] || null }; }), plans: [], rent: null,
      story: s.story, defects: s.defects, origin: s.origin, classWord: s.classWord, arriving: !!s.arrivingSaid, stocked: true
    };
  }
  function addStock(v, s) {
    if (!s || s.slug !== v.slug) return v;
    v.story = s.story; v.defects = s.defects; v.origin = s.origin; v.classWord = s.classWord;
    v.arriving = !!s.arrivingSaid; v.stocked = true;
    if (!v.heightCm) v.heightCm = s.heightCm;
    return v;
  }
  /* where it is, as the collection says it */
  function whereWords(v) { return v.arriving ? 'On its way from Japan' : v.stocked ? 'In the showroom' : null; }

  /* An office photo at the width it is shown, through Vercel's image service as the redesigned pages send them
     (vercel.json "images"); a photo of this site's own passes as it is. An illustration says so: in its alt, and on it. */
  function isOffice(u) { return live && typeof u === 'string' && u.indexOf(office.origin + '/public/') === 0; }
  function sized(u, w) { return isOffice(u) ? '/_vercel/image?url=' + encodeURIComponent(u) + '&w=' + w + '&q=82' : u; }
  function photoOf(v, i, widths, sizes, eager) {
    var ph = v.photos[i];
    var img = el('img');
    img.src = sized(ph.url, widths[1] || widths[0]);
    if (isOffice(ph.url)) {
      img.srcset = widths.map(function (w) { return sized(ph.url, w) + ' ' + w + 'w'; }).join(', ');
      img.sizes = sizes;
    }
    img.alt = ph.note ? 'Illustration of a ' + pianoName(v) + ' ' + kindWord(v) : pianoName(v) + ' ' + kindWord(v) + ', photo ' + (i + 1);
    img.width = 1200;
    img.height = 900;
    img.loading = eager ? 'eager' : 'lazy';
    img.decoding = 'async';
    return img;
  }
  function tagIn(box, v, i) {
    if (!v.photos[i] || !v.photos[i].note) return;
    var t = el('span', 'sp-illustration', 'Illustration');
    t.setAttribute('aria-hidden', 'true');
    box.appendChild(t);
  }

  /* the U1 and the U3 as the page says them (its "U1 or U3?" strip): their names, words and rents live there alone */
  function modelWords(key) {
    var box = key && document.querySelector('[data-rp-model="' + key + '"]');
    if (!box) return null;
    var h = box.querySelector('h3'), about = box.querySelector('[data-rp-about]'), rent = box.querySelector('[data-rp-rent]');
    return { name: h ? h.textContent : '', about: about ? about.textContent : '', rent: rent ? rent.textContent : '' };
  }

  /* ---------- /piano-rental/prices: the rent-by-model tables, from what is free to rent now ----------
     Pianos aren't static: one sold, held for a buyer or out on rent leaves the office's offer at once, so every
     rent-by-model table is drawn from it. With the office off or rentals not offered, the page's own table stands
     with its phone number. */
  var modelTables = document.querySelectorAll('table[data-rp-models]');
  var modelNotes = document.querySelectorAll('[data-rp-models-note]');
  function sayInNotes(words, withPhone) {
    modelNotes.forEach(function (note) {
      note.textContent = words;
      if (!withPhone) return;
      note.appendChild(document.createTextNode(' Call '));
      note.appendChild(phoneLink());
      note.appendChild(document.createTextNode(' to hear when the next one is free.'));
    });
  }
  /* a range as the guide says one: "1979 to 1986", or one value alone */
  function span(low, high, say) { return low === high ? say(low) : say(low) + ' to ' + say(high); }
  /* each cell carries its column's name, so a phone can show the table as rows of label and value */
  function labelCells(table, tr) {
    var head = table.tHead && table.tHead.rows[0];
    if (!head) return;
    [].forEach.call(tr.cells, function (cell, i) {
      if (cell.tagName === 'TD' && head.cells[i]) cell.setAttribute('data-label', head.cells[i].textContent);
    });
  }
  function drawModels(pianos) {
    if (!modelTables.length) return;
    var byModel = {};
    pianos.forEach(function (p) {
      var name = pianoName(p);
      var rent = lowestRent(p.plans);
      if (!name || rent == null) return;
      var m = byModel[name] || (byModel[name] = { name: name, rents: [], years: [], heights: [] });
      m.rents.push(rent);
      if (p.year) m.years.push(p.year);
      if (p.height_cm) m.heights.push(Math.round(p.height_cm));
    });
    var models = Object.keys(byModel).map(function (k) { return byModel[k]; });
    models.sort(function (a, b) { return Math.min.apply(null, a.rents) - Math.min.apply(null, b.rents) || (a.name < b.name ? -1 : 1); });
    var lowOf = function (xs) { return Math.min.apply(null, xs); };
    var highOf = function (xs) { return Math.max.apply(null, xs); };
    modelTables.forEach(function (table) {
      var body = table.tBodies[0];
      if (!body) return;
      while (body.firstChild) body.removeChild(body.firstChild);
      models.forEach(function (m) {
        var tr = el('tr');
        var th = el('th', null, m.name);
        th.setAttribute('scope', 'row');
        tr.appendChild(th);
        tr.appendChild(el('td', null, m.heights.length ? span(lowOf(m.heights), highOf(m.heights), function (h) { return h; }) + ' cm' : ''));
        tr.appendChild(el('td', null, m.years.length ? span(lowOf(m.years), highOf(m.years), String) : ''));
        tr.appendChild(el('td', 'rp-num', span(lowOf(m.rents), highOf(m.rents), money)));
        labelCells(table, tr);
        body.appendChild(tr);
      });
    });
    sayInNotes(pianos.length === 1
      ? 'GST is included. This is the one piano free to rent now, and it changes as pianos sell or go out on rent.'
      : 'GST is included. These are the models free to rent now, ' + pianos.length + ' pianos in all, and they change as pianos sell or go out on rent.', false);
  }
  function noneFreeInTables() {
    modelTables.forEach(function (table) {
      var wrap = table.closest('.rp-table-wrap') || table;
      wrap.hidden = true;
    });
    sayInNotes('No rental piano is free to rent online just now.', true);
  }

  /* ---------- /piano-rental: the fleet ---------- */
  var fleetBox = document.getElementById('rp-fleet');
  var sayBox = document.getElementById('rp-say');

  if (live && (fleetBox || modelTables.length)) {
    office.rentalOffers().then(function (out) {
      if (!out.offered) { fleetFromStock(); return; }
      if (!out.pianos.length) { noneFreeInTables(); fleetNoneFree(); return; }
      drawModels(out.pianos);
      if (!fleetBox) return;
      // what the offer doesn't say of each (still on its way from Japan?), from the public stock feed; unread, the offer alone
      office.pianos().then(null, function () { return []; }).then(function (list) {
        var bySlug = {};
        list.forEach(function (s) { bySlug[s.slug] = s; });
        drawFleet(out.pianos.map(function (p) { return addStock(fromOffer(p), bySlug[p.slug]); }), out.terms);
      });
    }, fleetFromStock);
  }

  /* rentals not offered online (or the offer unread): the pianos we rent from the public stock feed, each at its
     model's rent, to ask about; the feed unread too, the page's two models and the phone number stand */
  function fleetFromStock() {
    if (!fleetBox) return;
    office.pianos().then(function (list) {
      var fleet = list.filter(inFleet).map(fromStock);
      if (fleet.length) drawFleet(fleet, null);
    }, function () { /* neither door answered: the page as it is */ });
  }
  /* offered, and none free to rent online now: the pianos we rent from the stock feed, to ask about (still on their way
     from Japan, say), else the words and the phone; never "out on rent or sold" of a piano still at sea */
  function fleetNoneFree() {
    if (!sayBox) return;
    function say(words, after) {
      sayBox.textContent = words + ' Call ';
      sayBox.appendChild(phoneLink());
      sayBox.appendChild(document.createTextNode(after));
      sayBox.hidden = false;
    }
    office.pianos().then(function (list) { return list.filter(inFleet).map(fromStock); }, function () { return []; }).then(function (fleet) {
      if (fleet.length && fleetBox) {
        drawFleet(fleet, null);
        say('None of these can be rented online just now.', ' to ask about the one you like.');
      } else {
        say('No rental piano is free to rent just now.', ' to hear when the next one is free.');
      }
    });
  }

  function planFor(v, months) {
    return v.plans.filter(function (p) { return p.months === months && p.key !== 'rent_to_buy'; })[0] || null;
  }
  function monthsWords(n) { return n === 1 ? '1 month' : n + ' months'; }

  function drawFleet(pianos, terms) {
    var offered = !!terms;
    var ORDER = { U1: 0, U3: 1 };
    pianos.sort(function (a, b) {
      return (ORDER[modelOf(a)] || 0) - (ORDER[modelOf(b)] || 0) || (a.rent || 0) - (b.rent || 0) || (a.year || 0) - (b.year || 0) || (a.slug < b.slug ? -1 : 1);
    });
    var cards = [];
    pianos.forEach(function (v) {
      var key = modelOf(v);
      var words = modelWords(key);
      if (!offered && !(words && words.rent)) return;
      var href = '/piano-rental/start?piano=' + encodeURIComponent(v.slug);
      var a = el('a', 'rp-card');
      a.href = href;
      var ph = el('span', 'rp-card-ph');
      if (v.photos.length) {
        ph.appendChild(photoOf(v, 0, [384, 640, 960], '(max-width: 699px) 92vw, (max-width: 1180px) 46vw, 31vw', false));
        tagIn(ph, v, 0);
      }
      a.appendChild(ph);
      var tx = el('span', 'rp-card-tx');
      var where = whereWords(v);
      if (where) tx.appendChild(el('span', 'rp-card-st' + (v.arriving ? '' : ' is-room'), where));
      tx.appendChild(el('h3', 'rp-card-nm', fullName(v)));
      if (v.heightCm) tx.appendChild(el('span', 'rp-card-fx', v.heightCm + ' cm tall'));
      var pr = el('span', 'rp-card-pr');
      pr.appendChild(el('b', null, offered ? money(v.rent) : words.rent));
      pr.appendChild(document.createTextNode('a month'));
      tx.appendChild(pr);
      var tot = null;
      if (offered) { tot = el('span', 'rp-card-tot'); tx.appendChild(tot); }
      var go = el('span', 'rp-card-go', offered ? 'Rent this piano' : 'Ask to rent this piano');
      go.appendChild(arrow());
      tx.appendChild(go);
      a.appendChild(tx);
      fleetBox.appendChild(a);
      cards.push({ a: a, v: v, model: key, href: href, tot: tot });
    });
    if (!cards.length) return;

    /* the filter bar: the model, and (where rentals are offered) how long, which shows each piano's total for it and
       carries the choice to the piano's page */
    var choice = { model: '', months: null };
    var filter = document.getElementById('rp-filter');
    var byModel = document.getElementById('rp-by-model');
    var byTerm = document.getElementById('rp-by-term');
    var count = document.getElementById('rp-count');
    var modelChips = byModel ? byModel.querySelectorAll('[data-model]') : [];
    modelChips.forEach(function (b) {
      var m = b.getAttribute('data-model');
      var n = cards.filter(function (c) { return !m || c.model === m; }).length;
      var small = b.querySelector('small');
      if (small) small.textContent = String(n);
      b.hidden = !n;
      b.addEventListener('click', function () { choice.model = m; apply(); });
    });
    var termChips = [];
    if (offered && byTerm) {
      var months = (Array.isArray(terms.months) ? terms.months : []).filter(function (m) {
        return cards.some(function (c) { return planFor(c.v, m); });
      });
      months.forEach(function (m) {
        var b = el('button', 'rp-chip', monthsWords(m));
        b.type = 'button';
        b.setAttribute('data-months', String(m));
        b.addEventListener('click', function () { choice.months = m; apply(); });
        byTerm.appendChild(b);
        termChips.push(b);
      });
      if (months.length) { choice.months = months[0]; byTerm.hidden = false; }
    }
    function apply() {
      var shown = 0;
      cards.forEach(function (c) {
        var plan = offered && choice.months ? planFor(c.v, choice.months) : null;
        var ok = (!choice.model || c.model === choice.model) && (!offered || !choice.months || !!plan);
        c.a.hidden = !ok;
        if (ok) shown++;
        if (offered) {
          c.a.href = c.href + (plan ? '&plan=' + encodeURIComponent(plan.key) : '');
          c.tot.textContent = plan ? monthsWords(plan.months) + ': ' + money(plan.total_cents) + ' all in' : '';
        }
      });
      modelChips.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-model') === choice.model)); });
      termChips.forEach(function (b) { b.setAttribute('aria-pressed', String(Number(b.getAttribute('data-months')) === choice.months)); });
      if (count) { count.textContent = shown + (shown === 1 ? ' piano' : ' pianos'); count.hidden = false; }
    }
    apply();
    fleetBox.hidden = false;
    if (filter) filter.hidden = false;
    if (sayBox) sayBox.hidden = true;
    var wrap = document.getElementById('rp-models-wrap');
    var models = document.getElementById('rp-models');
    if (wrap) wrap.classList.remove('is-alone');
    if (models) models.classList.remove('rp-models--big');
  }

  /* ---------- /piano-rental/start: a piano's own page and its booking card ---------- */
  var form = document.getElementById('rp-form');
  if (!form) return;

  var off = document.getElementById('rp-start-off');
  var lead = document.getElementById('rp-start-lead');
  var book = document.getElementById('rp-book');
  var gallery = document.getElementById('rp-summary');
  var plansBox = document.getElementById('rp-plans');
  var errorBox = document.getElementById('rp-error');
  var go = document.getElementById('rp-go');
  var state = { terms: null, piano: null, plan: null };
  var check = null;
  var shownSlug = null;

  var wanted = new URLSearchParams(location.search).get('piano');
  var slug = live && wanted && office.isSlug(wanted) ? wanted : null;
  /* the piano asked for, from the public stock feed: its own description, in either state (read once, at the start) */
  var stockRead = slug ? office.piano(slug).then(null, function () { return null; }) : Promise.resolve(null);

  /* the piano's side of the page: its photos, name, facts and description */
  function drawGallery(v) {
    gallery.textContent = '';
    if (!v.photos.length) { gallery.hidden = true; return; }
    var main = el('div', 'rp-gallery-main');
    main.appendChild(photoOf(v, 0, [960, 1280, 1920], '(max-width: 899px) 100vw, 58vw', true));
    tagIn(main, v, 0);
    gallery.appendChild(main);
    var note = el('p', 'rp-photo-note', v.photos[0].note || '');
    note.hidden = !v.photos[0].note;
    if (v.photos.length > 1) {
      var thumbs = el('div', 'rp-thumbs');
      v.photos.forEach(function (ph, i) {
        var b = el('button');
        b.type = 'button';
        b.setAttribute('aria-pressed', String(i === 0));
        b.setAttribute('aria-label', 'Show photo ' + (i + 1));
        var t = photoOf(v, i, [384, 640], '(max-width: 899px) 34vw, 20vw', false);
        t.alt = '';
        b.appendChild(t);
        b.addEventListener('click', function () {
          main.textContent = '';
          main.appendChild(photoOf(v, i, [960, 1280, 1920], '(max-width: 899px) 100vw, 58vw', true));
          tagIn(main, v, i);
          note.textContent = ph.note || '';
          note.hidden = !ph.note;
          thumbs.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        });
        thumbs.appendChild(b);
      });
      gallery.appendChild(thumbs);
    }
    gallery.appendChild(note);
    gallery.hidden = false;
  }
  function show(id, words) {
    var n = document.getElementById(id);
    if (!n) return;
    n.textContent = words || '';
    var box = n.closest('[id$="-box"]') || n;
    box.hidden = !words;
  }
  function drawPiano(v) {
    if (shownSlug !== v.slug) drawGallery(v);
    shownSlug = v.slug;
    document.getElementById('rp-none').hidden = true;
    document.getElementById('rp-crumb').textContent = [pianoName(v), v.year].filter(Boolean).join(' ');
    document.getElementById('rp-start-title').textContent = pianoName(v) || 'Rent a piano';
    var cls = v.classWord || 'Pre-loved';
    var sub = document.getElementById('rp-start-sub');
    sub.textContent = [cls.charAt(0).toUpperCase() + cls.slice(1).toLowerCase() + ' ' + kindWord(v), v.year, finishWord(v)].filter(Boolean).join(', ');
    sub.hidden = false;
    var st = document.getElementById('rp-start-kind');
    var where = whereWords(v);
    st.textContent = where || '';
    st.className = 'rp-st' + (v.arriving ? ' is-sea' : '');
    st.hidden = !where;
    var meta = document.getElementById('rp-start-meta');
    meta.textContent = '';
    [['Height', v.heightCm ? v.heightCm + ' cm' : null], ['Year', v.year], ['Finish', v.finish], ['Origin', v.origin]].forEach(function (m) {
      if (!m[1]) return;
      var d = el('div');
      d.appendChild(el('dt', null, m[0]));
      d.appendChild(el('dd', null, String(m[1])));
      meta.appendChild(d);
    });
    meta.hidden = !meta.firstChild;
    // its description is the office's own (its story); never one made up here. Then its model, as the strip says it
    show('rp-story', v.story);
    show('rp-defects', v.defects);
    var words = modelWords(modelOf(v));
    document.getElementById('rp-model-name').textContent = words ? words.name : '';
    show('rp-model-about', words ? words.about : '');
    document.getElementById('rp-about').hidden = false;
  }
  /* no piano asked for, or none we rent at that address: the two models */
  function drawNone() {
    document.getElementById('rp-none').hidden = false;
    gallery.hidden = true;
  }

  /* ---------- rentals not offered online: the piano, and how to rent it ---------- */
  var wentOff = false;
  function showOff() {
    if (wentOff) return;
    wentOff = true;
    document.getElementById('rp-start').classList.add('rp-start--off');
    off.hidden = false;
    form.hidden = true;
    if (lead) lead.hidden = true;
    document.getElementById('rp-book-price').hidden = true;
    book.hidden = false;
    stockRead.then(function (s) {
      if (s && inFleet(s)) {
        drawPiano(fromStock(s));
        var words = modelWords(modelOf(s));
        if (words && words.rent) document.getElementById('rp-off-rent').textContent = words.rent;
        document.getElementById('rp-off-which').textContent = 'this piano';
      } else drawNone();
      fitStick();
    });
  }

  /* ---------- rentals offered: the booking card ---------- */
  function planOf(key) {
    return state.piano ? state.piano.plans.filter(function (p) { return p.key === key; })[0] || null : null;
  }
  function planNote(plan) {
    if (plan.key === 'rent_to_buy') {
      return money(plan.rent_cents) + ' a month for up to ' + plan.months + ' months. ' + money(plan.total_cents) + ' and it is yours.';
    }
    return money(plan.rent_cents) + ' a month for ' + plan.months + ' months. ' + money(plan.total_cents) + ' all in.';
  }

  /* the last day of a rental of `months` from `iso`, as the office counts it (modules/rentals/rent.ts addMonths,
     kept to the month's last day where it is shorter; the day before the same day `months` on). For display only */
  function addMonths(iso, n) {
    var y = Number(iso.slice(0, 4)), m = Number(iso.slice(5, 7)), d = Number(iso.slice(8, 10));
    var total = m - 1 + n;
    var y2 = y + Math.floor(total / 12), m2 = ((total % 12) + 12) % 12;
    var last = new Date(Date.UTC(y2, m2 + 1, 0)).getUTCDate();
    return new Date(Date.UTC(y2, m2, Math.min(d, last))).toISOString().slice(0, 10);
  }
  function addDays(iso, n) {
    var t = new Date(iso + 'T12:00:00Z');
    t.setUTCDate(t.getUTCDate() + n);
    return t.toISOString().slice(0, 10);
  }
  /* a day as the brand writes it: 17 March 2031 */
  function dayWords(iso) {
    return new Date(iso + 'T12:00:00Z').toLocaleDateString('en-AU', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
  }
  function drawSpan() {
    var box = document.getElementById('rp-span');
    var on = document.getElementById('rp-start-on').value;
    var plan = state.plan;
    if (!plan || !/^\d{4}-\d{2}-\d{2}$/.test(on) || isNaN(Date.parse(on + 'T12:00:00Z'))) { box.hidden = true; return; }
    box.textContent = (plan.key === 'rent_to_buy' ? 'Up to ' : '') + monthsWords(plan.months) + ', from ' + dayWords(on) + ' to ' + dayWords(addDays(addMonths(on, plan.months), -1));
    box.hidden = false;
  }

  /* what the chosen plan comes to: the first month, the delivery fee, the bond, the first day, and the whole term */
  function drawMoney() {
    var dl = document.getElementById('rp-money');
    var note = document.getElementById('rp-money-note');
    dl.textContent = '';
    var plan = state.plan, t = state.terms;
    if (!plan || !t) { note.hidden = true; return; }
    var row = function (k, v, cls) {
      var d = el('div', cls);
      d.appendChild(el('dt', null, k));
      d.appendChild(el('dd', null, v));
      dl.appendChild(d);
    };
    row('First month', money(plan.rent_cents));
    row('Delivery', money(t.delivery_cents));
    row('Bond, returned', money(t.bond_cents));
    row('First day', money(plan.today_cents), 'rp-today');
    if (plan.key === 'rent_to_buy') row('In all', money(plan.total_cents), 'rp-all');
    else row('All in over ' + monthsWords(plan.months), money(plan.total_cents), 'rp-all');
    note.hidden = plan.key === 'rent_to_buy';
  }

  function choosePlan(key) {
    state.plan = planOf(key);
    var own = !!(state.plan && state.plan.key === 'rent_to_buy');
    var dob = document.getElementById('rp-dob-field');
    dob.hidden = !own;
    document.getElementById('rp-dob').required = own;
    drawMoney();
    drawSpan();
  }

  function drawPlans() {
    plansBox.textContent = '';
    state.plan = null;
    var wantedPlan = new URLSearchParams(location.search).get('plan');
    state.piano.plans.forEach(function (plan, i) {
      var label = el('label', 'rp-plan');
      var input = el('input');
      input.type = 'radio';
      input.name = 'plan';
      input.value = plan.key;
      input.addEventListener('change', function () { choosePlan(plan.key); });
      label.appendChild(input);
      label.appendChild(el('b', null, plan.key === 'rent_to_buy' ? plan.name : plan.name + ', ' + monthsWords(plan.months)));
      var em = el('em');
      em.appendChild(el('strong', null, money(plan.total_cents)));
      em.appendChild(document.createTextNode(plan.key === 'rent_to_buy' ? 'and it is yours' : 'all in'));
      label.appendChild(em);
      label.appendChild(el('small', null, plan.key === 'rent_to_buy' ? planNote(plan) : money(plan.rent_cents) + ' a month'));
      plansBox.appendChild(label);
      if (wantedPlan ? wantedPlan === plan.key : i === 0) { input.checked = true; choosePlan(plan.key); }
    });
    if (!state.plan && state.piano.plans[0]) {
      plansBox.querySelector('input').checked = true;
      choosePlan(state.piano.plans[0].key);
    }
  }

  function usePiano(piano, terms) {
    state.piano = piano;
    state.terms = terms;
    var v = fromOffer(piano);
    drawPiano(v);
    // what the offer doesn't carry (its story, what we tell every renter, where it is), from the public stock feed
    var details = piano.slug === slug ? stockRead : office.piano(piano.slug).then(null, function () { return null; });
    details.then(function (s) { if (s && state.piano === piano) { drawPiano(addStock(v, s)); fitStick(); } });
    var price = document.getElementById('rp-book-price');
    price.textContent = '';
    price.appendChild(el('b', null, money(lowestRent(piano.plans))));
    price.appendChild(document.createTextNode('a month'));
    price.hidden = false;
    var on = document.getElementById('rp-start-on');
    on.min = terms.earliest_start;
    if (terms.latest_start) on.max = terms.latest_start;
    if (!on.value || on.value < terms.earliest_start) on.value = terms.earliest_start;
    drawPlans();
    form.hidden = false;
    book.hidden = false;
    if (!check) check = office.challenge(document.getElementById('rp-check'));
    fitStick();
  }

  function drawPicker(pianos, terms) {
    var box = document.getElementById('rp-piano-pick');
    var list = document.getElementById('rp-piano-list');
    pianos.forEach(function (p, i) {
      var v = fromOffer(p);
      var label = el('label', 'rp-plan');
      var input = el('input');
      input.type = 'radio';
      input.name = 'piano';
      input.value = p.slug;
      input.addEventListener('change', function () { usePiano(p, terms); });
      label.appendChild(input);
      label.appendChild(el('b', null, fullName(v)));
      var em = el('em');
      em.appendChild(el('strong', null, money(lowestRent(p.plans))));
      em.appendChild(document.createTextNode('a month'));
      label.appendChild(em);
      label.appendChild(el('small', null, v.heightCm ? v.heightCm + ' cm tall' : ''));
      list.appendChild(label);
      if (i === 0) { input.checked = true; usePiano(p, terms); }
    });
    box.hidden = false;
    // a piano asked for that is not on offer now: said, and the others offered
    document.getElementById('rp-not-free').hidden = !slug;
  }

  /* the booking card stays in view as the page scrolls; a card taller than the window scrolls with the page until its
     end is in view, then holds */
  function fitStick() {
    if (!book) return;
    var top = (window.innerWidth >= 900 ? 80 : 60) + 24;
    var room = window.innerHeight - book.offsetHeight - 24;
    book.style.setProperty('--rp-stick', Math.min(top, room) + 'px');
  }
  window.addEventListener('resize', fitStick);
  if (typeof ResizeObserver === 'function') new ResizeObserver(fitStick).observe(book);

  var startOn = document.getElementById('rp-start-on');
  startOn.addEventListener('input', drawSpan);
  startOn.addEventListener('change', drawSpan);

  if (!live) { showOff(); return; }

  if (slug) {
    office.rentalOffer(slug).then(function (out) {
      if (!out || !out.offered || !out.piano || !out.piano.plans.length) return showAll();
      usePiano(out.piano, out.terms);
    }, showOff);
  } else {
    showAll();
  }
  function showAll() {
    office.rentalOffers().then(function (out) {
      if (!out.offered || !out.pianos.length) return showOff();
      drawPicker(out.pianos, out.terms);
    }, showOff);
  }

  /* the way in: more than 4 steps is a phone call, never a form */
  var stepsBox = document.getElementById('rp-steps');
  var stepsStop = document.getElementById('rp-steps-stop');

  function value(id) { return document.getElementById(id).value.trim(); }
  function bad(id, words) {
    var field = document.getElementById(id);
    var wrap = field && field.closest('.rp-field');
    if (wrap) wrap.classList.add('is-bad');
    errorBox.textContent = words;
    errorBox.hidden = false;
    if (field && field.focus) field.focus();
  }
  var FIELD_IDS = { name: 'rp-name', email: 'rp-email', phone: 'rp-phone', street: 'rp-street', suburb: 'rp-suburb', postcode: 'rp-postcode', start_on: 'rp-start-on', date_of_birth: 'rp-dob' };

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    errorBox.hidden = true;
    form.querySelectorAll('.is-bad').forEach(function (n) { n.classList.remove('is-bad'); });
    stepsStop.hidden = true;

    var need = [['rp-name', 'Your full name, please.'], ['rp-email', 'Your email, please.'], ['rp-phone', 'Your mobile, please.'], ['rp-street', 'The street address, please.'], ['rp-suburb', 'The suburb, please.'], ['rp-postcode', 'The postcode, please.'], ['rp-start-on', 'A start date, please.']];
    if (!state.piano || !state.plan) { errorBox.textContent = 'Choose a piano and how long first.'; errorBox.hidden = false; return; }
    if (state.plan.key === 'rent_to_buy') need.push(['rp-dob', 'Your date of birth, please. Rent-to-buy needs it.']);
    for (var i = 0; i < need.length; i++) {
      if (!value(need[i][0])) return bad(need[i][0], need[i][1]);
    }
    if (!stepsBox.checked) { stepsStop.hidden = false; return; }
    if (!document.getElementById('rp-adult').checked) { errorBox.textContent = 'You need to be over 18 to rent a piano.'; errorBox.hidden = false; return; }
    if (!document.getElementById('rp-terms').checked) { errorBox.textContent = 'Please read the rental terms and tick the box.'; errorBox.hidden = false; return; }

    go.disabled = true;
    go.textContent = 'One moment';
    var fields = {
      slug: state.piano.slug, plan: state.plan.key, start_on: value('rp-start-on'),
      name: value('rp-name'), email: value('rp-email'), phone: value('rp-phone'),
      street: value('rp-street'), suburb: value('rp-suburb'), postcode: value('rp-postcode'),
      over_18: true, steps_ok: true, terms_version: state.terms.version,
      sp_check: office.honeypot(document.getElementById('rp-honey'))
    };
    if (state.plan.key === 'rent_to_buy') fields.date_of_birth = value('rp-dob');

    office.startRental(fields, check).then(function (out) {
      if (!out.sign_url) throw new office.Refused(0, null);
      location.href = out.sign_url;
    }).catch(function (err) {
      go.disabled = false;
      go.textContent = 'Continue to sign';
      var words = err && err.words ? err.words : office.WORDS.failed;
      if (err && err.field && FIELD_IDS[err.field]) bad(FIELD_IDS[err.field], words);
      else { errorBox.textContent = words; errorBox.hidden = false; }
    });
  });
})();
