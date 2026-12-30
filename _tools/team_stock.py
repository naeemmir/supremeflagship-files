# Makes assets/team-stock.json: today's stock for the private "team" view of the website, locked (AES-GCM).
# Run from the repo folder:  python3 _tools/team_stock.py BACKUP.xlsx "Showroom FULL backup 2026-12-29 17-20 (Excel).xlsx" KEYFILE
# KEYFILE holds the 22-letter code of the private link. Never put that code or any stock number in this repo unlocked.
import sys, os, re, json, base64, subprocess, openpyxl
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# name in the showroom system (without size) -> website product folder. Checked by price on 29 Dec 2026.
SAME = {
 'Supreme': 'supreme-foam-mattress', 'Supreme Soft': 'supreme-soft-mattress', 'Supreme GelCool': 'supreme-gelcool-mattress',
 'Supreme GelCool Memory': 'supreme-gelcool-memory-mattress', 'Supreme Memory': 'supreme-memory-mattress', 'Supreme Silk': 'supreme-silk-mattress',
 'Mattress in a Box': 'mattress-in-a-box', 'Ortica': 'supreme-ortica-mattress', 'Ortica Gel': 'supreme-ortica-gelcool-mattress',
 'Ortica Gel Memory': 'supreme-ortica-gelcool-memory-mattress', 'Supreme Folding Mattress (Fabric)': 'folding-mattress',
 'Dreamer 1000 Standard': 'dreamer1000-mattress', 'Dreamer 1000 Memory': 'dreamer1000-memory-mattress', 'Dreamer 1000 Support': 'dreamer1000-support-mattress',
 'American Spirit': 'american-spirit-mattress', 'Fresco O2': 'fresco-o2-mattress', 'Spine Tonic': 'spine-tonic-mattress',
 'Supreme Passione': 'supreme-passione-mattress', 'Supreme Spirit': 'supreme-spirit-mattress',
 'Neck Posture Foam Pillow': 'dolce-vita-neck-posture-pillow', 'Jelly Foam Pillow': 'jelly-foam-pillow', 'Super Soft Pillow': 'super-soft-pillow',
 'Supreme Memory Cervical Pillow': 'supreme-memory-cervical-pillow', 'Supreme Memory Pillow (Traditional)': 'supreme-memory-pillow',
 'Dolce Vita Micro Fiber Pillow': 'supreme-microfiber-pillow', 'Dolce Vita Feather Pillow': 'duck-down-feather-pillow',
 'Coccyx Cushion Pro': 'coccyx-pro-cushion', 'Ring Cushion Pro': 'ring-cushion-pro', 'Supreme Back Stretcher': 'supreme-back-stretcher',
 'Supreme HeadRest': 'supreme-head-rest', 'Supreme Knee Pillow': 'supreme-knee-pillow', 'Supreme Knee Roll': 'supreme-knee-roll',
 'Supreme Phone Pad': 'supreme-phone-pad', 'Supreme Memory Mattress Topper': 'supreme-memory-mattress-topper',
 'Supreme Soft Comforter Matress Topper': 'supreme-plush-mattress-topper', 'Supreme Back Protector ( Spine Aligner)': 'supreme-spine-aligner',
 'Premium Mattress Protector': 'protect-a-bed-premium-mattress-protector', 'Supreme Memory Jai Namaz': 'memory-foam-prayer-mat',
 'Plush Chair': 'plush-chair', 'Royal Headboard': 'royal-headboard',
}
# one exact choice on the page
PART = {
 'Chill Space Sofa Cum Bed 3 Seater': ('chill-space-sofa-cum-bed', '3 seater'), 'Lyon Sofa Cum Bed 3 Seater': ('lyon-sofa-cum-bed', '3 seater'),
 'Relaxer Sofa Cum Bed 3 Seater': ('relaxer-sofa-cum-bed', '3 seater'), 'King Recliner Glider Motorized': ('king-recliner', 'Glider motorized'),
 'Cloud Rest Recliner Glider Motorized': ('supreme-cloud-recliner', 'Glider motorized'), 'Cloud Rest Recliner Glider Manual': ('supreme-cloud-recliner', 'Glider manual'),
 'Kyoto Bed Set Bed': ('supreme-bed-set', 'Bed'), 'Kyoto Bed Set Side Table': ('supreme-bed-set', 'Side Table'),
 'Murphy Bed Set Bed': ('murphy-bed-set', 'Bed only'), 'Murphy Bed Set Side Table': ('murphy-bed-set', 'Side table (each)'),
 'Murphy Bed Set Dresser': ('murphy-bed-set', 'Dresser'), 'Murphy Bed Set Mirror': ('murphy-bed-set', 'Mirror'),
}
# price in the system is different from the page, so the system's own name is shown on that page
NEAR = {
 'Plush Soft Tight Top': 'plush-soft-mattress', 'Supreme Knitted': 'supreme-knitted-ultra-2in1-mattress',
 'Dream Seat Sofa': 'dream-seat-daybed',
 'Kyoto Bed Set Dresser': 'supreme-bed-set', 'Kyoto Bed Set Mirror': 'supreme-bed-set',
}

def size_of(o1, o2):
    a = re.search(r'(\d+)\D{0,3}[×x]\D{0,3}(\d+)', o1); t = re.search(r'(\d+) inch', o1 + ' ' + o2)
    return ((a[1] + 'x' + a[2]) if a else '') + (('x' if a else 't') + t[1] if t else '')

def pages(items, root='.'):
    """items: [name, category, showroom, safawala, booked, ...] -> which website page and size each one belongs to"""
    web = {}
    for j, it in enumerate(items):
        nm = it[0]; m = re.search(r'\s+(\d+x\d+(?:x\d+)?)$', nm, re.I); base = nm[:m.start()] if m else nm; sz = m[1].lower() if m else ''
        if base == 'Bed Base': slug, lab = ('bed-base-king' if sz == '78x72' else 'bed-base-single'), None
        elif base in PART: slug, lab = PART[base]
        else: slug, lab = SAME.get(base), None
        hit = None
        if slug:
            pg = os.path.join(root, 'products', slug, 'index.html')
            if os.path.exists(pg):
                V = json.loads(re.search(r'id="pdata"[^>]*>(.*?)</script>', open(pg, encoding='utf-8').read(), re.S)[1])['v']
                if lab: hit = [v for v in V if v[0] == lab]
                elif len(V) == 1: hit = V
                else:
                    q = 't' + sz.split('x')[2] if slug == 'folding-mattress' and sz.count('x') == 2 else sz
                    hit = [v for v in V if size_of(v[0], v[1]) == q] if q else None
        near = NEAR.get(base) or (slug if slug and not hit else None)
        if hit: web.setdefault(slug, []).append([hit[0][0] + '|' + hit[0][1], j])
        elif near: web.setdefault(near, []).append(['', j])
    return web

def lock(data, keyfile, out):
    key = base64.urlsafe_b64decode(open(keyfile).read().strip() + '=='); assert len(key) == 16
    iv = os.urandom(12); d = json.dumps(data, ensure_ascii=False, separators=(',', ':')).encode()
    json.dump({'v': 1, 'iv': base64.b64encode(iv).decode(), 'd': base64.b64encode(AESGCM(key).encrypt(iv, d, None)).decode()}, open(out, 'w'))

def keep(items, keyfile, path):
    """the Excel has no product keys, prices or bank box for the tablet invoice: carry them over from the file that is live now"""
    try:
        r = json.load(open(path)); key = base64.urlsafe_b64decode(open(keyfile).read().strip() + '==')
        old = json.loads(AESGCM(key).decrypt(base64.b64decode(r['iv']), base64.b64decode(r['d']), None)); K = {i[0]: i[5:7] for i in old['items'] if len(i) > 6}
        for i in items: i += K.get(i[0], [])
        return {'shop': old['shop']} if old.get('shop') else {}
    except Exception as e: print('nothing carried over:', type(e).__name__); return {}

def on_site(keyfile, path):
    """puts the stock file that is on the website now in place of the repo's copy and gives its time"""
    try:
        t = subprocess.run(['curl', '-s', '-m', '30', 'https://supremeflagship.com/assets/team-stock.json?t=' + str(os.getpid())], capture_output=True, text=True).stdout; r = json.loads(t)
        key = base64.urlsafe_b64decode(open(keyfile).read().strip() + '=='); at = json.loads(AESGCM(key).decrypt(base64.b64decode(r['iv']), base64.b64decode(r['d']), None))['at']
        open(path, 'w').write(t); return at
    except Exception as e: print('website copy not read:', type(e).__name__); return ''

def main(src, name, keyfile, root='.'):
    n = lambda v: int(round(float(v))) if v not in (None, '-', '') else 0
    rows = [list(r) for r in openpyxl.load_workbook(src, read_only=True, data_only=True)['Stock'].iter_rows(values_only=True)]
    i = [k for k, r in enumerate(rows) if r and r[0] == 'Items'][0]
    assert 'Showroom' in str(rows[i+1][1]) and 'Safawala' in str(rows[i+1][2]) and 'Booked' in str(rows[i+1][4]), 'stock sheet has a new shape'
    tot = [r for r in rows[2:i] if r and r[0] == 'All categories'][0]
    items = []
    for r in rows[i+2:]:
        if not r or not r[0]: continue
        p = str(r[0]).split(' · '); nm = re.sub(r'\s*Not in price list\s*$', '', p[0]).strip()
        a, b, t, k = n(r[1]), n(r[2]), n(r[3]), n(r[4]); assert a + b == t and t - k == n(r[5]), nm
        items.append([nm, p[1] if len(p) > 1 else 'Other', a, b, k])
    assert items and sum(x[2] + x[3] for x in items) == n(tot[3]), 'totals do not match the system'
    d = re.search(r'(\d{4}-\d{2}-\d{2}) (\d{2})-(\d{2})', name); assert d, 'no date in the file name'
    live = os.path.join(root, 'assets', 'team-stock.json'); now = on_site(keyfile, live)
    if now and now > f'{d[1]}T{d[2]}:{d[3]}:00+05:00':  # somebody tapped Refresh after this backup: never go back to older stock
        print('stock at', d[0], '| the website already has newer stock from', now[:16].replace('T', ' '), '- kept, all good'); return
    web = pages(items, root); shop = keep(items, keyfile, live); lock({'at': f'{d[1]}T{d[2]}:{d[3]}:00+05:00', 'items': items, 'web': web, **shop}, keyfile, live)
    print('stock at', d[0], '|', len(items), 'items,', n(tot[3]), 'pieces |', len(web), 'website pages |', len(items) - len({x[1] for v in web.values() for x in v}), 'items without a page')

if __name__ == '__main__': main(*sys.argv[1:4])
