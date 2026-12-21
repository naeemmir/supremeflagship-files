# Footer on every page: current Google rating, links to Recliners, Sofa cum beds and Returns & warranty.
# Safe to run again. Run from the repo folder.
import os, re
RATING_OLD = '★ 5.0 on Google · 34 reviews'
RATING_NEW = '★ 4.9 on Google · 44 reviews'
n = 0
for root, ds, fs in os.walk('.'):
    if '.git' in root or '_tools' in root:
        continue
    for f in fs:
        if not f.endswith('.html'):
            continue
        fp = os.path.join(root, f)
        t = open(fp, encoding='utf-8').read()
        if '<footer>' not in t:
            continue
        a, b = t.index('<footer>'), t.index('</footer>')
        ft = t[a:b]
        new = ft.replace(RATING_OLD, RATING_NEW)
        m = re.search(r'<p><a href="([./]*)furniture/">Furniture</a></p>', new)
        if m and 'recliners/">Recliners</a>' not in new:
            pre = m.group(1)
            new = new.replace(m.group(0), m.group(0) + f'<p><a href="{pre}recliners/">Recliners</a></p><p><a href="{pre}sofa-cum-beds/">Sofa cum beds</a></p>', 1)
        m = re.search(r'<p><a href="([./]*)visit-us/"[^>]*>Visit us</a></p>', new)
        if m and 'returns-policy/' not in new:
            new = new.replace(m.group(0), m.group(0) + f'<p><a href="{m.group(1)}returns-policy/">Returns &amp; warranty</a></p>', 1)
        if new != ft:
            open(fp, 'w', encoding='utf-8').write(t[:a] + new + t[b:])
            n += 1
print('footers updated:', n)
