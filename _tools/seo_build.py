# Builds the long-tail SEO pages for supremeflagship.com and adds SEO text + FAQ
# to the existing category pages. Safe to run again: prices are re-read from the
# product pages, and blocks between <!--seo--> markers are replaced, not doubled.
# Run:  python3 build.py /home/claude/supremeflagship-files
import json, os, re, sys, html
from datetime import date

SITE = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/supremeflagship-files'
os.chdir(SITE)
BASE = 'https://supremeflagship.com'
E = html.escape

# ---------------------------------------------------------------- data
def page_text(t):
    t = re.sub(r'<script.*?</script>|<style.*?</style>', '', t, flags=re.S)
    return html.unescape(re.sub(r'\s+', ' ', re.sub('<[^>]+>', ' | ', t)))

P = {}
for d in sorted(os.listdir('products')):
    t = open(f'products/{d}/index.html', encoding='utf-8').read()
    cr = re.search(r'class="crumbs"[^>]*>(.*?)</nav>', t, re.S)
    cr = html.unescape(re.sub('<[^>]+>', '', cr.group(1))) if cr else ''
    cat = cr.split('›')[1].strip() if cr.count('›') >= 2 else ''
    m = re.search(r'\{"n":.*?"v":\[\[.*?\]\]\}', t)
    v = json.loads(m.group(0)) if m else None
    txt = page_text(t)
    opts = []
    i = txt.find('All options and prices')
    if i > 0:
        j = txt.find('Specifications', i)
        seg = re.sub(r'(\|\s*)+', '|', txt[i:j]).split('|')
        for a, b in zip(seg, seg[1:]):
            if re.fullmatch(r'\s*Rs [\d,]+\s*', b) and a.strip() and a.strip() not in ('Price',):
                opts.append((a.strip(), int(re.sub(r'\D', '', b))))
    P[d] = dict(slug=d, cat=cat, v=v, opts=opts, txt=txt)

C = {}
for root, ds, fs in os.walk('.'):
    if root.startswith('./products') or '.git' in root or 'index.html' not in fs:
        continue
    t = open(os.path.join(root, 'index.html'), encoding='utf-8').read()
    for m in re.finditer(r'<a class="card" href="(?:\.\./)+products/([^/]+)/"[^>]*>.*?<img[^>]*src="(?:\.\./)+(images/[^"]+)"[^>]*>.*?<span class="br">([^<]*)</span><h3>([^<]*)</h3><div class="pr">(.*?)</div>', t, re.S):
        s = m.group(1)
        pr = re.search(r'Rs ([\d,]+)', m.group(5))
        C.setdefault(s, dict(thumb=m.group(2), brand=html.unescape(m.group(3)), name=html.unescape(m.group(4)),
                             price=int(pr.group(1).replace(',', '')) if pr else None))

def members(page):
    t = open(page + '/index.html', encoding='utf-8').read()
    out = []
    for s in re.findall(r'<a class="card" href="(?:\.\./)+products/([^/]+)/"', t):
        if s not in out:
            out.append(s)
    return out

FOAM = members('mattresses')
SPRING = members('dolcevita-spring-mattresses')
MATS = FOAM + SPRING
SIZES = [('Single', 'Single 78×42'), ('Queen 1', 'Queen 1 78×60'), ('Queen 2', 'Queen 2 78×66'), ('King', 'King 78×72')]

def size_min(s, label):
    v = P[s]['v']
    if not v:
        return None
    ps = [x[2] for x in v['v'] if x[0].startswith(label)]
    return min(ps) if ps else None

def thick_for(s, label, price):
    v = P[s]['v']
    for x in v['v']:
        if x[0].startswith(label) and x[2] == price and x[1]:
            return x[1]
    return ''

def rs(n):
    return 'Rs ' + format(n, ',')

def kind(s):
    return 'Foam' if s in FOAM else 'Pocket spring'

def nm(s):
    return C[s]['name']

def link(s, text=None):
    return f'<a href="../products/{s}/">{E(text or nm(s))}</a>'

def opt_min(s, word):
    ps = [p for a, p in P[s]['opts'] if word.lower() in a.lower()]
    return min(ps) if ps else None

# ---------------------------------------------------------------- html bits
CSS = ('<style id="seo-css">.seo{max-width:860px}.seo h2{font:600 clamp(22px,3vw,28px)/1.25 Jost,sans-serif;color:#0b1f44;margin:28px 0 10px}'
       '.seo h2:first-child{margin-top:0}.seo p,.seo li{font-size:16.5px;line-height:1.7;color:#24324d}.seo ul{padding-left:22px}.seo li{margin:6px 0}'
       '.seo a{color:#0b3d91;font-weight:600}.seo-lead{color:var(--mut);max-width:72ch;margin-top:-6px}'
       '.tw{overflow-x:auto;-webkit-overflow-scrolling:touch}.ptab{width:100%;border-collapse:collapse;font-size:15px;margin:8px 0 6px;background:#fff}'
       '.ptab th,.ptab td{padding:9px 10px;border-bottom:1px solid #e3e8f2;text-align:left;vertical-align:top}.ptab th{background:#f3f6fb;color:#0b1f44;font-weight:600}'
       '.ptab .r{text-align:right;white-space:nowrap}@media(max-width:560px){.ptab .k{display:none}.ptab th,.ptab td{padding:8px 7px;font-size:14.5px}}.seo-note{font-size:14px!important;color:#6b7a95!important}'
       '.faq details{border:1px solid #e3e8f2;border-radius:14px;padding:12px 16px;margin:10px 0;background:#fff}'
       '.faq summary{font:600 17px/1.4 Jost,sans-serif;color:#0b1f44;cursor:pointer}.faq details p{margin:8px 0 2px}'
       '.seo-links{display:flex;flex-wrap:wrap;gap:8px;padding:0!important;list-style:none;margin:8px 0 0}.seo-links li{margin:0}'
       '.seo-links a{display:inline-block;border:1px solid #d6deec;border-radius:999px;padding:7px 14px;text-decoration:none;font-size:15px;background:#fff}</style>')

POPULAR = [('orthopedic-mattress-price-in-lahore', 'Orthopedic mattress price'),
           ('memory-foam-mattress-price-in-lahore', 'Memory foam mattress price'),
           ('king-size-mattress-price-in-lahore', 'King size mattress price'),
           ('queen-size-mattress-price-in-lahore', 'Queen size mattress price'),
           ('single-bed-mattress-price-in-lahore', 'Single bed mattress price'),
           ('dolcevita-spring-mattresses', 'Spring mattress price'),
           ('mattresses', 'Foam mattress price'),
           ('furniture/bed-sets', 'Bed set price'),
           ('sofa-cum-beds', 'Sofa cum bed price'),
           ('recliners', 'Recliner price')]

def popular(prefix, skip=''):
    items = ''.join(f'<li><a href="{prefix}{u}/">{E(t)} in Lahore</a></li>' for u, t in POPULAR if u != skip)
    return f'<h2>Popular searches</h2><ul class="seo-links">{items}</ul>'

def table(head, rows):
    th = ''.join(f'<th class="r">{E(h)}</th>' if i >= 2 or h.endswith('from') else (f'<th class="k">{E(h)}</th>' if h == 'Type' else f'<th>{E(h)}</th>') for i, h in enumerate(head))
    trs = ''
    for r in rows:
        tds = ''
        for i, c in enumerate(r):
            cls = ' class="r"' if (isinstance(c, str) and c.startswith('Rs ')) or c == '–' else (' class="k"' if i == 1 and head[1] == 'Type' else '')
            tds += f'<td{cls}>{c}</td>'
        trs += f'<tr>{tds}</tr>'
    return f'<div class="tw"><table class="ptab"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'

def faq_html(faq):
    return '<h2>Frequently asked questions</h2><div class="faq">' + ''.join(
        f'<details{" open" if i == 0 else ""}><summary>{E(q)}</summary><p>{a}</p></details>' for i, (q, a) in enumerate(faq)) + '</div>'

def faq_ld(faq):
    return {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(re.sub('<[^>]+>', '', a))}} for q, a in faq]}

def ld(obj, key):
    return f'<script type="application/ld+json" id="{key}">' + json.dumps(obj, ensure_ascii=False) + '</script>'

def card(s, label, price, prefix='../'):
    c = C[s]
    ds = E((c['name'] + ' ' + c['brand'] + ' ' + kind(s) + ' mattress').lower())
    return (f'<a class="card" href="{prefix}products/{s}/" data-s="{ds}"><div class="im"><img loading="lazy" src="{prefix}{c["thumb"]}" alt="{E(c["name"])}" width="600" height="600"></div>'
            f'<div class="tx"><span class="br">{E(c["brand"])}</span><h3>{E(c["name"])}</h3><div class="pr"><i>{E(label)}</i><b>{rs(price)}</b></div></div></a>')

WHY = ('<h2>Why buy from the Diamond SupremeFoam Flagship Store?</h2><ul>'
       '<li><b>Official franchise showroom</b> of Diamond SupremeFoam and DolceVita, at 16/1-A Jail Road, near MCB Head Office, Lahore.</li>'
       '<li><b>Official company prices</b> and the company warranty on every mattress.</li>'
       '<li><b>Free delivery all over Pakistan.</b></li>'
       '<li><b>Try before you buy:</b> lie down on every model in our showroom, or ask for <a href="../try-at-home/">Try at Home</a> and we bring up to 5 mattresses to your home.</li>'
       '<li><b>Open every day</b>, 10 AM to 10 PM. Call or WhatsApp <a href="tel:+923290088671">0329 0088671</a>.</li></ul>')

DELIVERY_Q = ('Do you deliver outside Lahore?',
              'Yes. We offer free delivery all over Pakistan. Call or WhatsApp us at <a href="tel:+923290088671">0329 0088671</a> to order, or visit the showroom at 16/1-A Jail Road, Lahore.')
TRY_Q = ('Can I try the mattress before I buy?',
         'Yes. Every model is on display at our Jail Road showroom, open every day from 10 AM to 10 PM. You can also book <a href="../try-at-home/">Try at Home</a>, where we bring up to 5 mattresses to your home to try.')
PRICE_NOTE_F = '<p class="seo-note">Prices are as listed on this website and can change. Each product page shows every option with its price.</p>'
PRICE_NOTE = '<p class="seo-note">Prices are the official Diamond SupremeFoam and DolceVita company prices shown on this website. They can change. Each product page shows every size and thickness with its price.</p>'

# ---------------------------------------------------------------- template from the mattresses page
TPL = open('mattresses/index.html', encoding='utf-8').read()
HEAD_END = TPL.index('</head>')
BODY_START = TPL.index('<body>')
HEADER = TPL[BODY_START:TPL.index('<main>')]
FOOTER = TPL[TPL.index('</main>'):]
VISIT = re.search(r'<section class="band soft" id="visit">.*?</section>', TPL, re.S).group(0)

def head(title, desc, url, img):
    return ('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{E(title)}</title><meta name="description" content="{E(desc)}"><link rel="canonical" href="{url}">'
            '<meta property="og:type" content="website"><meta property="og:site_name" content="Diamond SupremeFoam Flagship Store">'
            f'<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:url" content="{url}">'
            f'<meta property="og:image" content="{BASE}/{img}"><meta name="twitter:card" content="summary_large_image">'
            '<link rel="icon" href="../assets/logo.svg"><link rel="preconnect" href="https://fonts.googleapis.com">'
            '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Jost:wght@500;600&display=swap" rel="stylesheet">'
            '<link rel="stylesheet" href="../assets/site.css?v30">' + CSS)

NEW = []

def new_page(slug, title, desc, h1, crumb, lead, cards, count_word, body, faq, img):
    url = f'{BASE}/{slug}/'
    bc = {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': BASE + '/'},
        {'@type': 'ListItem', 'position': 2, 'name': 'Mattresses', 'item': BASE + '/mattresses/'},
        {'@type': 'ListItem', 'position': 3, 'name': crumb, 'item': url}]}
    out = (head(title, desc, url, img) + ld(faq_ld(faq), 'seo-faq') + ld(bc, 'seo-bc') + '</head>' + HEADER +
           '<main><section class="band"><div class="wrap">'
           f'<nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a> › <a href="../mattresses/">Mattresses</a> › {E(crumb)}</nav>'
           f'<div class="sh"><h1>{E(h1)}</h1><p id="cnt">{len(cards)} {count_word}</p></div><p class="seo-lead">{lead}</p>'
           f'<div class="grid">{"".join(cards)}</div></div></section>'
           f'<!--seo--><section class="band seo-band"><div class="wrap seo">{body}{faq_html(faq)}{popular("../", slug)}</div></section><!--/seo-->'
           + VISIT + FOOTER)
    os.makedirs(slug, exist_ok=True)
    open(f'{slug}/index.html', 'w', encoding='utf-8').write(out)
    NEW.append(slug)
    words = len(re.sub('<[^>]+>', ' ', body + faq_html(faq)).split())
    print(f'new  /{slug}/  cards={len(cards)} words={words}')

# ================================================================ 1. orthopedic
ORTHO = ['mattress-in-a-box', 'supreme-ortica-mattress', 'supreme-ortica-gelcool-mattress', 'supreme-ortica-gelcool-memory-mattress',
         'dreamer1000-support-mattress', 'spine-tonic-mattress', 'activato-mattress', 'plush-soft-mattress', 'factor-z-mattress']
o_rows = sorted(ORTHO, key=lambda s: size_min(s, 'Single'))
cheap = o_rows[0]
o_body = ('<h2>Orthopedic mattress prices in Lahore</h2>' +
          table(['Mattress', 'Type', 'Single from', 'King from'],
                [[link(s), kind(s), rs(size_min(s, 'Single')), rs(size_min(s, 'King'))] for s in o_rows]) + PRICE_NOTE +
          '<h2>What is an orthopedic (medicated) mattress?</h2>'
          '<p>An orthopedic mattress has a firm, high-density support core. It stops the middle of your body from sinking, so your spine stays in a straight line while you sleep. '
          'In Pakistan many people call these <b>medicated mattresses</b>. The word does not mean there is medicine in the mattress. It means the mattress is made for back support.</p>'
          '<h2>Foam or spring: which orthopedic mattress should you choose?</h2><ul>'
          f'<li><b>Orthopedic foam (SupremeFoam):</b> {link("supreme-ortica-mattress")} combines Contourpedic Health Foam with high-density Energy Foam. '
          f'The {link("supreme-ortica-gelcool-mattress", "GelCool")} versions add a cooling gel layer, which helps in hot Lahore summers. {link("mattress-in-a-box")} is made with high-density orthopedic foam and is the lowest-priced option.</li>'
          f'<li><b>Orthopedic pocket spring (DolceVita):</b> {link("dreamer1000-support-mattress")} is extra-firm, with 1,000 pocket springs. '
          f'{link("spine-tonic-mattress")} and {link("activato-mattress")} are firm orthopedic spring mattresses with a 12-year limited warranty.</li>'
          f'<li><b>Support with a softer top:</b> {link("plush-soft-mattress")} and {link("factor-z-mattress")} give orthopedic support under a plush, cushioned top, for people who find firm mattresses too hard.</li></ul>'
          '<h2>Firm is not always better</h2>'
          '<p>A mattress that is too hard presses on your shoulders and hips and leaves a gap under your waist. Most people with back pain sleep best on a medium-firm to firm mattress, '
          'and side sleepers usually need a little more softness on top. The easiest way to know is to lie down on them. Read our guide to the '
          '<a href="../sleep-guide/best-mattress-for-back-pain/">best mattress for back pain</a>, or come to the showroom and try every model side by side.</p>' + WHY)
o_faq = [
    ('What is the price of an orthopedic mattress in Lahore?',
     f'At our Jail Road store, orthopedic mattresses start from {rs(size_min(cheap, "Single"))} for a single size ({link(cheap)}). '
     f'SupremeFoam {link("supreme-ortica-mattress", "Supreme Ortica")} starts from {rs(size_min("supreme-ortica-mattress", "Single"))}, and DolceVita '
     f'{link("spine-tonic-mattress", "Spine Tonic")} starts from {rs(size_min("spine-tonic-mattress", "Single"))}. King sizes cost more. The table above shows every model.'),
    ('Is a medicated mattress the same as an orthopedic mattress?',
     'Yes. In Pakistan, "medicated mattress" is the common name for an orthopedic, firm-support mattress. It does not contain medicine. It is made to support your back and keep your spine straight.'),
    ('Which mattress is best for back pain?',
     'Most people with back pain do well on a medium-firm to firm mattress, such as Supreme Ortica, Dreamer1000 Support or Spine Tonic. Every body is different, so we recommend trying them at our showroom. If your pain continues, please see a doctor.'),
    ('Do orthopedic mattresses come with a warranty?',
     'Yes, every mattress comes with the company warranty. Spine Tonic, Activato, Factor Z, Dreamer1000 Support, Supreme Ortica GelCool and Supreme Ortica GelCool Memory have a 12-year warranty. Each product page shows the warranty for that model.'),
    DELIVERY_Q]
new_page('orthopedic-mattress-price-in-lahore',
         'Orthopedic Mattress Price in Lahore | Medicated Mattress | Diamond SupremeFoam',
         f'Orthopedic (medicated) mattress prices in Lahore: SupremeFoam Ortica and DolceVita Spine Tonic, Activato, Dreamer1000 Support, from {rs(size_min(cheap, "Single"))}. Official showroom, Jail Road. Free delivery all over Pakistan.',
         'Orthopedic Mattress Price in Lahore', 'Orthopedic mattresses',
         'Orthopedic mattresses, often called medicated mattresses, are made to keep your back straight and supported. Here are all the orthopedic and firm-support mattresses from Diamond SupremeFoam and DolceVita, at official company prices, at our Jail Road showroom in Lahore.',
         [card(s, 'from', size_min(s, 'Single')) for s in o_rows], 'mattresses', o_body, o_faq, C['spine-tonic-mattress']['thumb'].split('?')[0])

# ================================================================ 2. memory foam
MEM = ['supreme-gelcool-memory-mattress', 'dreamer1000-memory-mattress', 'supreme-ortica-gelcool-memory-mattress', 'supreme-memory-mattress',
       'fresco-o2-pro-mattress', 'la-grande-memory-euro-top-mattress', 'arietta-mattress', 'plush-soft-mattress', 'wonder-back-e-gel-mattress']
m_rows = sorted(MEM, key=lambda s: size_min(s, 'Single'))
mc = m_rows[0]
m_body = ('<h2>Memory foam mattress prices in Lahore</h2>' +
          table(['Mattress', 'Type', 'Single from', 'King from'],
                [[link(s), 'Memory foam' if s in FOAM else 'Memory foam + pocket spring', rs(size_min(s, 'Single')), rs(size_min(s, 'King'))] for s in m_rows]) + PRICE_NOTE +
          '<h2>What does memory foam do?</h2>'
          '<p>Memory foam reacts to your body heat and weight. It softens where you press on it and shapes itself around your shoulders, back and hips, then slowly returns to its shape when you get up. '
          'This spreads your weight evenly and takes pressure off sore points. Because it soaks up movement, you feel less of your partner turning at night.</p>'
          '<h2>Which memory foam mattress is right for you?</h2><ul>'
          f'<li><b>All-foam memory mattresses (SupremeFoam):</b> {link("supreme-memory-mattress")} gives a close, body-hugging feel. {link("supreme-gelcool-memory-mattress")} adds cooling gel and is reversible. '
          f'{link("supreme-ortica-gelcool-memory-mattress")} combines memory foam and cooling gel with a steady orthopedic foundation.</li>'
          f'<li><b>Memory foam with pocket springs (DolceVita):</b> {link("dreamer1000-memory-mattress")} is the lowest-priced hybrid, with 1,000 pocket springs. '
          f'{link("arietta-mattress")}, {link("la-grande-memory-euro-top-mattress")} and {link("fresco-o2-pro-mattress")} add thicker comfort layers. '
          f'{link("plush-soft-mattress")} and {link("wonder-back-e-gel-mattress")} are the top of the range.</li></ul>'
          '<h2>Does memory foam get hot?</h2>'
          '<p>Plain memory foam can feel warm in summer. If you sleep hot, choose a model with gel: the GelCool Memory mattresses have a cooling gel layer, Fresco O2 Pro uses dual gel-infused memory foam, '
          'and Wonder Back E-Gel uses E-Gel infused memory foam with a cool knitted fabric. Read more in our guide to the <a href="../sleep-guide/best-mattress-for-hot-summers/">best mattress for hot Lahore summers</a>.</p>' + WHY)
m_faq = [
    ('What is the price of a memory foam mattress in Lahore?',
     f'At our store, memory foam mattresses start from {rs(size_min(mc, "Single"))} for a single size ({link(mc)}). '
     f'DolceVita memory foam hybrids start from {rs(size_min("dreamer1000-memory-mattress", "Single"))} ({link("dreamer1000-memory-mattress")}). See the table above for single and king prices of every model.'),
    ('Is memory foam good for back pain?',
     'Memory foam spreads your weight evenly and eases pressure points, which many people with back pain like. If you need firm support as well, choose a model with a support core, such as Supreme Ortica GelCool Memory. If your pain continues, please see a doctor.'),
    ('Is memory foam soft or firm?',
     'Memory foam feels soft at first touch and then supports you as it shapes to your body. The overall feel depends on the layers under it. The best way to choose is to try the mattresses at our Jail Road showroom.'),
    TRY_Q, DELIVERY_Q]
new_page('memory-foam-mattress-price-in-lahore',
         'Memory Foam Mattress Price in Lahore | Diamond SupremeFoam & DolceVita',
         f'Memory foam mattress prices in Lahore: Supreme Memory, GelCool Memory, Dreamer1000 Memory and more, from {rs(size_min(mc, "Single"))}. Official Diamond showroom, Jail Road. Free delivery all over Pakistan.',
         'Memory Foam Mattress Price in Lahore', 'Memory foam mattresses',
         'Memory foam shapes itself to your body and takes pressure off your shoulders and hips. Here are all the memory foam mattresses from Diamond SupremeFoam and DolceVita, at official company prices, at our Jail Road showroom in Lahore.',
         [card(s, 'from', size_min(s, 'Single')) for s in m_rows], 'mattresses', m_body, m_faq, C['supreme-memory-mattress']['thumb'].split('?')[0])

# ================================================================ 3-5. size pages
def by_size(label):
    return sorted([s for s in MATS if size_min(s, label)], key=lambda s: size_min(s, label))

SIZE_TABLE_INTRO = '<h2>Mattress sizes in Pakistan</h2><ul><li><b>Single:</b> 78 × 42 inches (6.5 × 3.5 feet)</li><li><b>Queen 1:</b> 78 × 60 inches (6.5 × 5 feet)</li><li><b>Queen 2:</b> 78 × 66 inches (6.5 × 5.5 feet)</li><li><b>King:</b> 78 × 72 inches (6.5 × 6 feet)</li></ul><p>Measure the inside of your bed frame, from wood to wood, before you order. Choose the size that matches, or is up to 1 inch smaller. Our guide to <a href="../sleep-guide/mattress-sizes-in-pakistan/">mattress sizes in Pakistan</a> explains more, or send your bed size on <a href="https://wa.me/923290088671">WhatsApp</a> and we will tell you which size fits.</p>'

def cheapest(label, group):
    s = min([x for x in group if size_min(x, label)], key=lambda x: size_min(x, label))
    p = size_min(s, label)
    th = thick_for(s, label, p)
    return s, p, th

# King
k = by_size('King')
fk, fp, fth = cheapest('King', FOAM)
sk, sp, _ = cheapest('King', SPRING)
k_body = ('<h2>King size mattress prices in Lahore</h2>' +
          table(['Mattress', 'Type', 'King from'], [[link(s), kind(s), rs(size_min(s, 'King'))] for s in k]) + PRICE_NOTE + SIZE_TABLE_INTRO +
          '<h2>Foam or pocket spring for a king size bed?</h2>'
          f'<p><b>Foam (SupremeFoam)</b> is the lower-cost choice: a king size {link(fk)} starts from {rs(fp)}{" (" + E(fth) + ")" if fth else ""}. Foam is quiet and gives even, steady support. '
          f'<b>Pocket spring (DolceVita)</b> mattresses have 1,000 separate springs, so when one person turns over the other feels less of it. That makes them a favourite for couples and wedding bedrooms. '
          f'The lowest-priced king size spring mattress is {link(sk)}, from {rs(sp)}.</p>' + WHY)
k_faq = [
    ('What is the size of a king size mattress in Pakistan?',
     'A king size mattress in Pakistan is 78 × 72 inches, about 6.5 feet long and 6 feet wide. It is the biggest standard size.'),
    ('What is the price of a king size mattress in Lahore?',
     f'At our store, king size mattresses start from {rs(fp)} ({link(fk)}{", " + E(fth) if fth else ""}). DolceVita pocket spring king sizes start from {rs(sp)} ({link(sk)}). The table above shows the king size price of every model.'),
    ('Which king size mattress is best for couples?',
     'Many couples choose a pocket spring mattress, because each spring moves on its own and you feel less of your partner moving. Memory foam also soaks up movement well. Try both at our showroom to feel the difference.'),
    ('Which mattress size is best for a wedding bed?',
     'Many wedding beds take a king size (78 × 72 inches) mattress, and some take a Queen 2 (78 × 66 inches). Measure the inside of the bed frame first, or send us the size on WhatsApp and we will tell you which mattress fits.'),
    DELIVERY_Q]
new_page('king-size-mattress-price-in-lahore',
         'King Size Mattress Price in Lahore (78×72) | Diamond SupremeFoam Flagship',
         f'King size mattress prices in Lahore for every Diamond SupremeFoam and DolceVita model, from {rs(fp)}. Size 78 × 72 inches. Official showroom on Jail Road. Free delivery all over Pakistan.',
         'King Size Mattress Price in Lahore', 'King size mattresses',
         'A king size mattress (78 × 72 inches) is the biggest standard size in Pakistan, and the favourite for couples and wedding bedrooms. Here are the king size prices of every Diamond SupremeFoam and DolceVita mattress at our Jail Road showroom.',
         [card(s, 'King from', size_min(s, 'King')) for s in k], 'mattresses', k_body, k_faq, C['dreamer1000-mattress']['thumb'].split('?')[0])

# Queen
q = by_size('Queen 2')
fq, fqp, fqth = cheapest('Queen 1', FOAM)
sq, sqp, _ = cheapest('Queen 1', SPRING)
q_body = ('<h2>Queen size mattress prices in Lahore</h2>' +
          table(['Mattress', 'Type', 'Queen 1 from', 'Queen 2 from'],
                [[link(s), kind(s), rs(size_min(s, 'Queen 1')) if size_min(s, 'Queen 1') else '–', rs(size_min(s, 'Queen 2'))] for s in q]) + PRICE_NOTE + SIZE_TABLE_INTRO +
          '<h2>Queen 1 or Queen 2?</h2>'
          '<p>Both queen sizes are 78 inches long. <b>Queen 1</b> is 60 inches wide and suits a couple in a smaller room. <b>Queen 2</b> is 66 inches wide, gives a little more space, and is one of the most popular sizes in Pakistan. '
          'If your bed is wider than 66 inches, you probably need a <a href="../king-size-mattress-price-in-lahore/">king size mattress</a>.</p>'
          '<h2>Foam or pocket spring?</h2>'
          f'<p>SupremeFoam foam mattresses are the lower-cost choice: a Queen 1 {link(fq)} starts from {rs(fqp)}{" (" + E(fqth) + ")" if fqth else ""}. '
          f'DolceVita pocket spring mattresses give more bounce and less partner disturbance: a Queen 1 {link(sq)} starts from {rs(sqp)}.</p>' + WHY)
q_faq = [
    ('What is the size of a queen size mattress in Pakistan?',
     'There are two queen sizes in Pakistan. Queen 1 is 78 × 60 inches (6.5 × 5 feet) and Queen 2 is 78 × 66 inches (6.5 × 5.5 feet).'),
    ('What is the price of a queen size mattress in Lahore?',
     f'At our store, queen size mattresses start from {rs(fqp)} for Queen 1 ({link(fq)}{", " + E(fqth) if fqth else ""}). DolceVita pocket spring queen sizes start from {rs(sqp)} ({link(sq)}). The table above shows Queen 1 and Queen 2 prices of every model.'),
    ('Which is more popular, Queen 1 or Queen 2?',
     'Queen 2 (78 × 66 inches) is a very popular size because it gives a couple more room. Always measure your bed frame first, because the mattress must fit the frame.'),
    TRY_Q, DELIVERY_Q]
new_page('queen-size-mattress-price-in-lahore',
         'Queen Size Mattress Price in Lahore (78×60, 78×66) | Diamond SupremeFoam',
         f'Queen size mattress prices in Lahore, Queen 1 (78×60) and Queen 2 (78×66), for every Diamond SupremeFoam and DolceVita model, from {rs(fqp)}. Official showroom, Jail Road. Free delivery all over Pakistan.',
         'Queen Size Mattress Price in Lahore', 'Queen size mattresses',
         'Queen size mattresses come in two widths in Pakistan: Queen 1 (78 × 60 inches) and Queen 2 (78 × 66 inches). Here are the queen size prices of every Diamond SupremeFoam and DolceVita mattress at our Jail Road showroom.',
         [card(s, 'Queen 2 from', size_min(s, 'Queen 2')) for s in q], 'mattresses', q_body, q_faq, C['supreme-ortica-mattress']['thumb'].split('?')[0])

# Single
sgl = by_size('Single')
fs_, fsp, fsth = cheapest('Single', FOAM)
ss_, ssp, _ = cheapest('Single', SPRING)
s_body = ('<h2>Single bed mattress prices in Lahore</h2>' +
          table(['Mattress', 'Type', 'Single from'], [[link(s), kind(s), rs(size_min(s, 'Single'))] for s in sgl]) + PRICE_NOTE + SIZE_TABLE_INTRO +
          '<h2>Who is a single mattress for?</h2>'
          '<p>A single mattress (78 × 42 inches) is made for one person. It is the right choice for children\'s rooms, students, hostels, guest rooms and single beds. '
          'For a growing child, a supportive foam mattress is a good value choice. For an adult who sleeps alone and wants more comfort, a pocket spring or memory foam single gives extra support.</p>'
          '<h2>Which thickness should you choose?</h2>'
          '<p>SupremeFoam foam mattresses come in different thicknesses, and the price changes with thickness. Thinner mattresses suit children and guest beds. Thicker ones give adults more comfort and deeper support. '
          'Each product page lists every thickness with its price.</p>' + WHY)
s_faq = [
    ('What is the size of a single mattress in Pakistan?',
     'A single mattress in Pakistan is 78 × 42 inches, about 6.5 feet long and 3.5 feet wide.'),
    ('What is the price of a single bed mattress in Lahore?',
     f'At our store, single mattresses start from {rs(fsp)} ({link(fs_)}{", " + E(fsth) if fsth else ""}). DolceVita pocket spring singles start from {rs(ssp)} ({link(ss_)}). The table above shows the single price of every model.'),
    ('Which single mattress is best for children?',
     f'For children, a supportive foam mattress such as {link("supreme-foam-mattress")} or {link("supreme-ortica-mattress")} is a good value choice. Come to the showroom and we will help you choose.'),
    TRY_Q, DELIVERY_Q]
new_page('single-bed-mattress-price-in-lahore',
         'Single Bed Mattress Price in Lahore (78×42) | Diamond SupremeFoam Flagship',
         f'Single bed mattress prices in Lahore for every Diamond SupremeFoam and DolceVita model, from {rs(fsp)}. Size 78 × 42 inches. Official showroom, Jail Road. Free delivery all over Pakistan.',
         'Single Bed Mattress Price in Lahore', 'Single mattresses',
         'A single mattress (78 × 42 inches) is made for one person: children\'s rooms, students, hostels and guest rooms. Here are the single size prices of every Diamond SupremeFoam and DolceVita mattress at our Jail Road showroom.',
         [card(s, 'Single from', size_min(s, 'Single')) for s in sgl], 'mattresses', s_body, s_faq, C['supreme-foam-mattress']['thumb'].split('?')[0])

# ================================================================ existing category pages
def patch(page, h1, body, faq, prefix='../'):
    f = page + '/index.html'
    t = open(f, encoding='utf-8').read()
    t = re.sub(r'<style id="seo-css">.*?</style>', '', t, flags=re.S)
    t = re.sub(r'<script type="application/ld\+json" id="seo-faq">.*?</script>', '', t, flags=re.S)
    t = re.sub(r'<!--seo-->.*?<!--/seo-->', '', t, flags=re.S)
    t = t.replace('</head>', CSS + ld(faq_ld(faq), 'seo-faq') + '</head>', 1)
    t = re.sub(r'<h1>[^<]*</h1>', f'<h1>{E(h1)}</h1>', t, count=1)
    block = f'<!--seo--><section class="band seo-band"><div class="wrap seo">{body}{faq_html(faq)}{popular("../")}</div></section><!--/seo-->'
    if prefix == '../../':
        block = block.replace('href="../', 'href="../../')
        faq_json = ld(faq_ld(faq), 'seo-faq')
    if '<section class="band soft" id="visit">' in t:
        t = t.replace('<section class="band soft" id="visit">', block + '<section class="band soft" id="visit">', 1)
    else:
        t = t.replace('</main>', block + '</main>', 1)
    open(f, 'w', encoding='utf-8').write(t)
    words = len(re.sub('<[^>]+>', ' ', body + faq_html(faq)).split())
    print(f'edit /{page}/  h1="{h1}" words={words}')

def th_range(group):
    ts = set()
    for s in group:
        v = P[s]['v']
        if v and v['o'][1] == 'Thickness':
            for x in v['v']:
                m = re.match(r'(\d+)', x[1] or '')
                if m:
                    ts.add(int(m.group(1)))
    return min(ts), max(ts)

# Foam mattresses
f_rows = sorted(FOAM, key=lambda s: size_min(s, 'Single'))
tmin, tmax = th_range(FOAM)
patch('mattresses', 'Foam Mattress Price in Lahore',
      '<h2>SupremeFoam mattress prices in Lahore</h2>' +
      table(['Mattress', 'Single from', 'King from'], [[link(s), rs(size_min(s, 'Single')), rs(size_min(s, 'King'))] for s in f_rows]) + PRICE_NOTE +
      '<p>SupremeFoam is Diamond\'s foam mattress range. There is a foam mattress for every need: everyday medium-firm support (Supreme Foam), '
      f'orthopedic support (Supreme Ortica), body-hugging memory foam (Supreme Memory), cooling gel for hot summers (GelCool) and a reversible two-sided mattress (Knitted Ultra 2-in-1). '
      f'Every model comes in single (78 × 42), Queen 1 (78 × 60), Queen 2 (78 × 66) and king (78 × 72) sizes, in thicknesses from {tmin} to {tmax} inches depending on the model.</p>',
      [('What is the price of a Diamond foam mattress in Lahore?',
        f'SupremeFoam mattresses start from {rs(size_min(f_rows[0], "Single"))} for a single size ({link(f_rows[0])}). King sizes start from {rs(min(size_min(s, "King") for s in FOAM))}. The table above shows every model.'),
       ('Which SupremeFoam mattress is best for back pain?',
        f'For back support, choose an orthopedic model such as {link("supreme-ortica-mattress")} or {link("supreme-ortica-gelcool-memory-mattress")}. See all <a href="../orthopedic-mattress-price-in-lahore/">orthopedic mattress prices</a>.'),
       ('Which thickness should I choose?',
        'As a simple guide, thinner mattresses suit children and guest beds, and thicker mattresses give adults more comfort and deeper support. The price changes with thickness, and each product page lists every thickness.'),
       ('Is this an official Diamond store?',
        'Yes. The Diamond SupremeFoam Flagship Store at 16/1-A Jail Road, Lahore is an official franchise showroom of Diamond SupremeFoam and DolceVita, with official company prices and company warranty.'),
       DELIVERY_Q])

# DolceVita spring
d_rows = sorted(SPRING, key=lambda s: size_min(s, 'Single'))
patch('dolcevita-spring-mattresses', 'DolceVita Spring Mattress Price in Lahore',
      '<h2>DolceVita spring mattress prices in Lahore</h2>' +
      table(['Mattress', 'Single from', 'King from'], [[link(s), rs(size_min(s, 'Single')), rs(size_min(s, 'King'))] for s in d_rows]) + PRICE_NOTE +
      '<p>DolceVita is Diamond\'s luxury spring mattress brand. Most models use 1,000 independent pocket springs. Each spring sits in its own pocket and moves on its own, '
      'so the mattress supports every part of your body and you feel less movement from your partner. The Dreamer1000 range is the lowest-priced way to get a pocket spring mattress, '
      'while models like Plush Soft, Factor Z and Wonder Back E-Gel add thick layers of memory foam, gel and latex.</p>',
      [('What is the price of a spring mattress in Lahore?',
        f'At our store, DolceVita pocket spring mattresses start from {rs(size_min(d_rows[0], "Single"))} for a single size ({link(d_rows[0])}). The table above shows single and king prices of every model.'),
       ('What is the difference between Dreamer1000, Dreamer1000 Support and Dreamer1000 Memory?',
        'All three have 1,000 pocket springs. Dreamer1000 is the standard model, Dreamer1000 Support is extra-firm for people who want more back support, and Dreamer1000 Memory adds a memory foam comfort layer.'),
       ('Is a spring mattress better than foam?',
        'Neither is better for everyone. Pocket springs give more bounce, airflow and less partner disturbance. Foam is quieter and usually costs less. Read our guide to <a href="../sleep-guide/foam-vs-spring-mattress/">foam vs spring mattresses</a>.'),
       ('What warranty do DolceVita mattresses have?',
        'Many DolceVita models, such as Dreamer1000, Spine Tonic, Activato and La Grande, have a 12-year limited warranty. Each product page shows the warranty for that model.'),
       DELIVERY_Q])

# Recliners
r_rows = sorted(members('recliners'), key=lambda s: C[s]['price'])
patch('recliners', 'Recliner Price in Lahore',
      '<h2>Recliner prices in Lahore</h2>' +
      table(['Recliner', 'Manual from', 'Motorized from'],
            [[link(s), rs(opt_min(s, 'manual')) if opt_min(s, 'manual') else rs(C[s]['price']), rs(opt_min(s, 'motor')) if opt_min(s, 'motor') else '–'] for s in r_rows]) + PRICE_NOTE_F +
      '<p>Our recliners are glider recliners. Most models come in two versions: <b>manual</b>, where you recline with a lever, and <b>motorized</b>, where you recline at the press of a button. '
      'They come in leatherite, velvet and jute fabrics, with a strong commercial ply and kikar wood structure. Each product page shows the size, fabric and both prices.</p>',
      [('What is the price of a recliner in Lahore?',
        f'At our store, recliners start from {rs(C[r_rows[0]]["price"])} ({link(r_rows[0])}). The table above shows manual and motorized prices for every model.'),
       ('What is the difference between a manual and a motorized recliner?',
        'A manual recliner reclines with a lever or by leaning back. A motorized recliner reclines with a button and needs a power socket nearby. Motorized models cost more.'),
       ('Can I choose the colour of my recliner?',
        'Yes. Send us a message on <a href="https://wa.me/923290088671">WhatsApp</a> and we will show you the colours available for the model you like.'),
       ('Can I see the recliners before I buy?',
        'Yes. Visit the Diamond SupremeFoam Flagship Store at 16/1-A Jail Road, Lahore, open every day from 10 AM to 10 PM, and try them in person.'),
       DELIVERY_Q])

# Sofa cum beds
sc = sorted(members('sofa-cum-beds'), key=lambda s: C[s]['price'])
patch('sofa-cum-beds', 'Sofa Cum Bed Price in Lahore',
      '<h2>Sofa cum bed prices in Lahore</h2>' +
      table(['Sofa cum bed', 'Price from'], [[link(s), rs(C[s]['price'])] for s in sc]) + PRICE_NOTE_F +
      '<p>A sofa cum bed is a sofa by day and a bed by night. It is the smart choice for small flats, guest rooms and TV lounges, where you need extra sleeping space without a second bed. '
      'Our sofa cum beds are 3-seaters in velvet and other fabrics, with commercial ply and kikar wood structures. Each product page shows the size, the fabric and the price.</p>',
      [('What is the price of a sofa cum bed in Lahore?',
        f'At our store, sofa cum beds start from {rs(C[sc[0]]["price"])} ({link(sc[0])}). The table above shows the price of every model.'),
       ('Is a sofa cum bed comfortable for sleeping every night?',
        'A sofa cum bed is best for guests and occasional use. If someone will sleep on it every night, choose a model with a thicker seat, and try it at our showroom first.'),
       ('Can I choose the colour and fabric?',
        'Yes. Send us a message on <a href="https://wa.me/923290088671">WhatsApp</a> and we will show you the colours available for the model you like.'),
       ('Where can I see sofa cum beds in Lahore?',
        'Visit the Diamond SupremeFoam Flagship Store at 16/1-A Jail Road, near MCB Head Office, Lahore. We are open every day from 10 AM to 10 PM.'),
       DELIVERY_Q])

# Bed sets
bs = members('furniture/bed-sets')
def set_price(s):
    p = opt_min(s, 'complete set')
    if p:
        return p
    v = P[s]['v']
    if v:
        ps = [x[2] for x in v['v'] if x[0].strip() == 'Complete Set']
        return min(ps) if ps else None
    return None
def bed_only(s):
    p = opt_min(s, 'bed only')
    if p:
        return p
    v = P[s]['v']
    if v:
        ps = [x[2] for x in v['v'] if x[0].strip() == 'Bed']
        return min(ps) if ps else None
    return None
bs = sorted(bs, key=lambda s: set_price(s) or 10**9)
bmin = min(set_price(s) for s in bs if set_price(s))
bmin_s = [s for s in bs if set_price(s) == bmin][0]
patch('furniture/bed-sets', 'Bed Set Price in Lahore',
      '<h2>Bed set prices in Lahore</h2>' +
      table(['Bed set', 'Complete set', 'Bed only'],
            [[link(s), rs(set_price(s)) if set_price(s) else '–', rs(bed_only(s)) if bed_only(s) else '–'] for s in bs]) + PRICE_NOTE_F +
      '<p>A complete bed set includes a bed, two side tables, a dresser and a mirror, in one matching design. You can also buy any part on its own, for example only the bed. '
      'Most of our beds are made for a king size mattress (78 × 72 inches), so do not forget to add a <a href="../king-size-mattress-price-in-lahore/">king size mattress</a>. '
      'Bed sets are one of the most popular choices for wedding bedrooms, and you can see them all at our Jail Road showroom.</p>',
      [('What is the price of a bed set in Lahore?',
        f'At our store, complete bed sets start from {rs(bmin)} ({link(bmin_s)}). The table above shows the complete set and bed-only price of every model.'),
       ('What comes in a complete bed set?',
        'A complete bed set has a bed, two side tables, a dresser and a mirror. Each product page lists the size of every piece.'),
       ('Can I buy only the bed?',
        'Yes. Every part of a bed set can be bought on its own. Each product page shows the price of the bed, side table, dresser and mirror separately.'),
       ('Which mattress size fits these beds?',
        'Most of our beds are made for a king size mattress, 78 × 72 inches. Each product page shows the bed size. See all <a href="../king-size-mattress-price-in-lahore/">king size mattress prices</a>.'),
       ('Do you deliver outside Lahore?',
        'Yes. We offer free delivery all over Pakistan. Call or WhatsApp us at <a href="tel:+923290088671">0329 0088671</a> to order, or visit the showroom at 16/1-A Jail Road, Lahore.')],
      prefix='../../')

# Sofa sets
ss = members('furniture/sofa-sets')
ss = sorted(ss, key=lambda s: opt_min(s, 'complete set') or 10**9)
ssmin_s = ss[0]
patch('furniture/sofa-sets', 'Sofa Set Price in Lahore',
      '<h2>Sofa set prices in Lahore</h2>' +
      table(['Sofa set', 'Complete set (3+2+1)', 'Single seater from'],
            [[link(s), rs(opt_min(s, 'complete set')) if opt_min(s, 'complete set') else '–', rs(C[s]['price'])] for s in ss]) + PRICE_NOTE_F +
      '<p>Our sofa sets come as a complete 3+2+1 seater set, or you can buy each sofa on its own. They are made in velvet, jute and suede fabrics with strong kikar, sheesham and commercial ply structures. '
      'Each product page shows the size of every seater, the fabric and the price of each piece.</p>',
      [('What is the price of a sofa set in Lahore?',
        f'At our store, a complete 3+2+1 sofa set starts from {rs(opt_min(ssmin_s, "complete set"))} ({link(ssmin_s)}). The table above shows the price of every model.'),
       ('Can I buy one sofa instead of the full set?',
        'Yes. The 3 seater, 2 seater and 1 seater can each be bought on their own. Each product page lists every price.'),
       ('Can I choose the colour?',
        'Yes. Send us a message on <a href="https://wa.me/923290088671">WhatsApp</a> and we will show you the colours available for the model you like.'),
       ('Do you deliver outside Lahore?',
        'Yes. We offer free delivery all over Pakistan. Call or WhatsApp us at <a href="tel:+923290088671">0329 0088671</a> to order, or visit the showroom at 16/1-A Jail Road, Lahore.')],
      prefix='../../')

# Furniture hub
patch('furniture', 'Furniture Price List in Lahore',
      '<h2>Furniture at the Diamond SupremeFoam Flagship Store</h2>'
      '<p>Our furniture price list covers everything for the bedroom and living room: complete <a href="../furniture/bed-sets/">bed sets</a>, <a href="../furniture/sofa-sets/">sofa sets</a>, '
      '<a href="../furniture/sectional-sofas/">sectional sofas</a>, <a href="../furniture/chairs/">accent chairs</a>, <a href="../furniture/consoles/">console tables</a>, <a href="../furniture/center-tables/">center and coffee tables</a>, <a href="../furniture/end-tables/">end tables</a>, <a href="../furniture/headboards/">headboards</a> and <a href="../furniture/bed-bases/">bed bases</a>. <a href="../sofa-cum-beds/">Sofa cum beds</a> and <a href="../recliners/">recliners</a> have their own pages. '
      'Most sets can be bought complete or one piece at a time, and every product page shows the size, fabric, structure and price of each piece.</p>',
      [('Where can I see this furniture in Lahore?',
        'Visit the Diamond SupremeFoam Flagship Store at 16/1-A Jail Road, near MCB Head Office, Lahore. We are open every day from 10 AM to 10 PM.'),
       ('Can I buy one piece instead of the full set?',
        'Yes. Bed sets and sofa sets can be bought complete or one piece at a time. Each product page lists the price of every piece.'),
       ('Can I choose the colour?',
        'Yes. Send us a message on <a href="https://wa.me/923290088671">WhatsApp</a> and we will show you the colours available for the model you like.'),
       DELIVERY_Q])

# Pillows
pl = sorted(members('pillows'), key=lambda s: C[s]['price'])
patch('pillows', 'Pillow Price in Lahore',
      '<h2>Pillow prices in Lahore</h2>' +
      table(['Pillow', 'Price'], [[link(s), rs(C[s]['price'])] for s in pl]) + PRICE_NOTE_F +
      '<p>A good pillow keeps your neck in line with your back. Fiber pillows are soft and light, memory foam pillows shape to your head and neck, and contour and cervical pillows give extra neck support. '
      'Our DolceVita pillows add latex, jelly foam, E-Gel and duck down feather. Not sure which one to choose? Try our <a href="../find-your-pillow/">Pillow Finder</a>.</p>',
      [('What is the price of a pillow in Lahore?',
        f'At our store, pillows start from {rs(C[pl[0]]["price"])} ({link(pl[0])}). Memory foam pillows start from {rs(min(C[s]["price"] for s in pl if "memory" in s))}. The table above shows every pillow.'),
       ('Which pillow is best for neck pain?',
        'Many people with neck pain like a memory foam contour or cervical pillow, because it supports the curve of the neck. If your pain continues, please see a doctor.'),
       ('Can I try the pillows in the showroom?',
        'Yes. Every pillow is on display at our Jail Road showroom, open every day from 10 AM to 10 PM.'),
       DELIVERY_Q])

# Accessories
ac = sorted(members('accessories'), key=lambda s: C[s]['price'])
patch('accessories', 'Mattress Toppers & Accessories in Lahore',
      '<h2>Accessories price list</h2>' +
      table(['Product', 'Price from'], [[link(s), rs(C[s]['price'])] for s in ac]) + PRICE_NOTE_F +
      '<p>Our accessories make every day a little more comfortable: memory foam and plush <b>mattress toppers</b> to refresh an old mattress, a waterproof <b>mattress protector</b>, '
      'support cushions for the back, knees, feet and tailbone, a memory foam prayer mat, a folding mattress for guests and a pet bed.</p>',
      [('What is a mattress topper?',
        'A mattress topper is a thin layer of foam that you put on top of your mattress to make it softer or more comfortable. It is a low-cost way to refresh a mattress.'),
       ('Do you sell mattress protectors?',
        f'Yes. The {link("protect-a-bed-premium-mattress-protector")} keeps your mattress clean and protected.'),
       ('Can I see the accessories in the showroom?',
        'Yes. Visit the Diamond SupremeFoam Flagship Store at 16/1-A Jail Road, Lahore, open every day from 10 AM to 10 PM.'),
       DELIVERY_Q])


# Smaller furniture categories (added 21 Dec 2026)
FURN = [
    ('furniture/sectional-sofas', 'Sectional Sofa Price in Lahore', 'sectional sofa', 'Sectional sofa',
     'A sectional sofa is a large sofa made of joined sections. It fits along a long wall or into a corner and seats the whole family, which makes it a good choice for a family lounge or TV room.'),
    ('furniture/chairs', 'Accent Chair Price in Lahore', 'accent chair', 'Chair',
     'An accent chair adds an extra seat and a touch of style to a bedroom, lounge or drawing room. It also works well as a reading chair next to a window or a lamp.'),
    ('furniture/consoles', 'Console Table Price in Lahore', 'console table', 'Console table',
     'A console table is a slim table for an entrance, a hallway or the wall behind a sofa. It gives you space for a lamp, keys, frames and decoration without taking much floor space.'),
    ('furniture/center-tables', 'Center Table Price in Lahore', 'center or coffee table', 'Table',
     'A center table, also called a coffee table, sits in front of the sofa and holds tea, snacks, books and decoration. Choose one that matches the size of your sofa set and the space you need to walk around it.'),
    ('furniture/end-tables', 'End Table Price in Lahore', 'end table', 'Table',
     'An end table, or side table, sits next to a sofa, chair or bed. It keeps a lamp, a phone or a cup within easy reach, and a pair of end tables makes a living room look balanced.'),
    ('furniture/headboards', 'Headboard Price in Lahore', 'headboard', 'Headboard',
     'A headboard is fixed at the head of the bed. It gives your back support when you sit up in bed, protects the wall and gives an old bed a new look. The product pages show the price for each bed size.'),
    ('furniture/bed-bases', 'Bed Base Price in Lahore', 'bed base', 'Bed base',
     'A bed base is the firm, flat platform your mattress rests on. A proper base helps your mattress last longer, and the Diamond Supreme Foam warranty asks for the mattress to be used on a proper, firm bed base.'),
]
for page, h1, word, col, intro in FURN:
    ms = sorted(members(page), key=lambda s: C[s]['price'] or 10**9)
    if not ms:
        continue
    lo = ms[0]
    patch(page, h1,
          f'<h2>{E(word[0].upper() + word[1:])} prices in Lahore</h2>' +
          table([col, 'Price from'], [[link(s), rs(C[s]['price'])] for s in ms]) + PRICE_NOTE_F +
          f'<p>{intro}</p><p>We have {len(ms)} designs at the Diamond SupremeFoam Flagship Store. Each product page shows the size, material and price of every option.</p>',
          [(f'What is the price of a {word} in Lahore?',
            f'At our store, a {word} starts from {rs(C[lo]["price"])} ({link(lo)}). The table above shows the price of every design.'),
           ('Where can I see this furniture in Lahore?',
            'Visit the Diamond SupremeFoam Flagship Store at 16/1-A Jail Road, near MCB Head Office, Lahore, open every day from 10 AM to 10 PM. You can also send us a message on <a href="https://wa.me/923290088671">WhatsApp</a> to ask about any design.'),
           DELIVERY_Q],
          prefix='../../')

json.dump(NEW, open('/home/claude/seo/new_pages.json', 'w'))
