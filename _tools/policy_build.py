# Builds /returns-policy/ in the site's own design (header + footer copied from /visit-us/).
# Content follows Diamond Supreme Foam's official refund and warranty policy.
# Run: python3 _tools/policy_build.py   (from the repo folder). Safe to run again.
import re

t = open('visit-us/index.html', encoding='utf-8').read()
head_end = t.index('</head>')
head = t[:head_end]
header = t[t.index('<header>'):t.index('</header>') + len('</header>')]
footer = t[t.index('<footer>'):t.index('</footer>') + len('</footer>')]
tail = t[t.index('</footer>') + len('</footer>'):]

TITLE = 'Returns, Exchange & Warranty Policy | Diamond SupremeFoam Flagship Store, Jail Road Lahore'
DESC = ('How returns, exchanges, refunds and Diamond Supreme Foam warranty claims work at the SupremeFoam '
        'Flagship Store, Jail Road, Lahore. WhatsApp 0329 0088671.')
URL = 'https://supremeflagship.com/returns-policy/'

head = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', head, flags=re.S)
head = re.sub(r'(<meta name="description" content=")[^"]*', r'\g<1>' + DESC, head)
head = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>' + TITLE, head)
head = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\g<1>' + DESC, head)
head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{URL}">', head)
head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
head += ('<style id="pol-css">.pol{max-width:820px}.pol h2{font:600 clamp(21px,2.8vw,26px)/1.3 Jost,sans-serif;color:#0b1f44;margin:26px 0 8px}'
         '.pol p,.pol li{font-size:16.5px;line-height:1.7;color:#24324d}.pol ul,.pol ol{padding-left:22px}.pol li{margin:6px 0}'
         '.pol a{color:#0b3d91;font-weight:600}.pol .upd{font-size:14px;color:#6b7a95}</style>')
header = header.replace(' aria-current="page"', '')

body = '''<main><section class="band"><div class="wrap pol"><nav class="crumbs" aria-label="Breadcrumb"><a href="../">Home</a> › Returns &amp; warranty</nav>
<h1 style="font-size:clamp(30px,4vw,42px)">Returns, Exchange &amp; Warranty Policy</h1>
<p>Diamond SupremeFoam Flagship Store, 16/1-A Jail Road, near MCB Head Office, Lahore, is an official franchise showroom of Diamond Supreme Foam. We follow the company's official return, refund and warranty policy.</p>
<h2>Try before you buy</h2>
<p>Please lie down on every mattress in our showroom (open every day, 10 AM to 10 PM), or book <a href="../try-at-home/">Try at Home</a>, so you choose the right comfort and size before you buy.</p>
<h2>Tell us within 24 hours of delivery</h2>
<p>If your product arrives damaged, or you received the wrong product, model or size, send us a WhatsApp on <a href="https://wa.me/923290088671">0329 0088671</a> within 24 hours of delivery with your invoice or order number, clear photos and a video of the product, the damaged area, the packaging and the delivery label. Keep the product and all packaging until we reply. Requests made later may not be approved.</p>
<h2>What we exchange or replace</h2>
<ul>
<li>Damage during delivery, or a manufacturing defect confirmed by the company: replacement after approval.</li>
<li>Wrong product, model or size sent by us: we bring the correct item at no extra cost.</li>
</ul>
<h2>What we cannot take back</h2>
<ul>
<li>Change of mind, personal comfort preference, wrong product chosen, or wrong measurements given by the customer.</li>
<li>Damage after delivery from unpacking, moving, carrying between floors, placing or assembling.</li>
<li>Misuse, stains, odours, liquid damage, cuts or burns.</li>
<li>Mattresses used while still wrapped in plastic.</li>
</ul>
<h2>Product condition</h2>
<ul>
<li>Mattresses: for delivery damage or a wrong item or size, keep the mattress unopened in its plastic wrapping.</li>
<li>Pillows and accessories: only if unopened, unused and in the sealed original packing.</li>
<li>Furniture: check it at delivery, before you sign the delivery receipt; write any damage on the receipt and take photos or a video before moving or assembling it.</li>
</ul>
<h2>Refunds</h2>
<p>Refunds are given only in exceptional cases where an exchange or replacement is not possible, such as a confirmed manufacturing defect with no suitable replacement. Each case is inspected and approved by the company. Approved refunds are paid back the way you paid, or as agreed with you for cash payments.</p>
<h2>Company warranty</h2>
<p>Every product carries the official Diamond Supreme Foam company warranty. The warranty period is shown on the warranty card that comes with your product. The company repairs or replaces a faulty product at its option, under its warranty policy.</p>
<p><b>The mattress warranty covers:</b></p>
<ul>
<li>Broken, burst or bent springs.</li>
<li>Sagging or dents deeper than 1.5 inches.</li>
<li>Foam splitting or cracking that is not caused by misuse.</li>
<li>Manufacturing faults in the mattress cover.</li>
</ul>
<p><b>The warranty does not cover:</b></p>
<ul>
<li>Dents or sagging of less than 1.5 inches, or personal comfort preference.</li>
<li>Burns, cuts, tears, liquid damage or stains.</li>
<li>Using the mattress without a proper, firm bed base, or other misuse.</li>
<li>Keeping the mattress packed for more than 2 to 4 weeks, or not removing its plastic wrapping.</li>
</ul>
<p>For older mattresses, the company works out the claim value by the mattress's age (from the date of purchase).</p>
<h2>How to make a warranty claim</h2>
<ol>
<li>Keep your invoice and your signed and stamped warranty card.</li>
<li>Send us your invoice, warranty card and clear photos of the problem on <a href="https://wa.me/923290088671">WhatsApp 0329 0088671</a>, or bring them to the showroom.</li>
<li>We file the claim with Diamond Supreme Foam. The company's claims team usually gives its decision within 1 to 3 working days.</li>
<li>If the claim is approved, we arrange the exchange with you.</li>
</ol>
<p>Please do not send any product back yourself. We arrange the collection when a claim is approved.</p>
<h2>Contact</h2>
<p>Call or WhatsApp: <a href="https://wa.me/923290088671">0329 0088671</a> · Phone: <a href="tel:+924237458170">042 37458170</a> · Email: <a href="mailto:info@supremeflagship.com">info@supremeflagship.com</a><br>Diamond company helpline: 042-111-111-666 · WhatsApp 03-111-111-666</p>
<p class="upd">Last updated: 21 December 2026</p>
</div></section></main>
'''

import os
os.makedirs('returns-policy', exist_ok=True)
open('returns-policy/index.html', 'w', encoding='utf-8').write(head + '</head><body>\n' + header + '\n' + body + footer + tail)
print('wrote returns-policy/index.html')
