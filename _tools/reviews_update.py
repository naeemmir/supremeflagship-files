# 21 Dec 2026: add new Google reviews with comments; update totals (Google: 4.9, 44 reviews, 42 five-star).
# Left out: reviews with no comment, the owner's own review, reviews that may be from staff, and the 2-star review (owner's choice, see chat).
import html, re
NEW = [  # newest first
    ('wasimanjum80 Wasimanjum', 'Very good service'),
    ('Abdullah Arif', 'Excellent mattress quality and comfort! Very cooperative and professional staff at Dolce Vita Jail Road branch. Smooth buying experience and great customer service. Highly recommended!'),
    ('Behram Majeed', 'Outstanding & detailed information gathered'),
    ('Muhammad Rashid Hussain', 'Good service'),
    ('Muhammad Umair', 'Good service'),
    ('Aisha Zaman', 'Good sales service'),
]
def initials(n):
    w = [x for x in re.split(r'\s+', n) if x]
    return (w[0][0] + (w[1][0] if len(w) > 1 else '')).upper()
def card(n, q):
    return (f'<figure class="rev"><div class="rv-h"><span class="rv-a">{initials(n)}</span><div><b>{html.escape(n)}</b>'
            f'<small>Dec 2026 · Google review</small></div></div><span class="stars">★★★★★</span>'
            f'<blockquote>“{html.escape(q)}”</blockquote></figure>')
p = 'reviews/index.html'
t = open(p, encoding='utf-8').read()
if 'Behram Majeed' not in t:
    t = t.replace('<div class="rv-grid">', '<div class="rv-grid">' + ''.join(card(n, q) for n, q in NEW), 1)
t = t.replace('Every review is shown here as the customer wrote it.', 'Here are the reviews with comments, shown as each customer wrote them. See every review on Google.')
for f in (p, 'index.html'):
    s = t if f == p else open(f, encoding='utf-8').read()
    s = s.replace('<div class="rv-big">5.0</div>', '<div class="rv-big">4.9</div>')
    s = s.replace('34 Google reviews · 33 five-star', '44 Google reviews · 42 five-star')
    s = s.replace('Read all 34 reviews', 'Read all reviews')
    open(f, 'w', encoding='utf-8').write(s)
print('ok', open(p, encoding='utf-8').read().count('class="rev"'))
