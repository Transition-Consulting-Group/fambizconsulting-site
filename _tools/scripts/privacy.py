import re, os, glob
os.chdir('/home/claude/fambizconsulting-site')
src = open('about/index.html').read()  # an indexable page to copy the head, header and footer from

main = '''<main id="main">
<section class="page-hero bg-navy">
<div class="wrap">
<p class="kicker">Privacy policy</p>
<h1 class="h1">How we handle your information.</h1>
<p class="lede">Families trust us with sensitive conversations. We treat what you share through this website with the same care.</p>
</div>
</section>
<section class="section">
<div class="wrap">
<div class="prose privacy">
<p class="muted">Last updated December 2, 2026</p>
<p>This policy explains what information Transition Consulting Group, Ltd. (&#8220;TCG,&#8221; &#8220;we,&#8221; or &#8220;us&#8221;) collects through fambizconsulting.com, how we use it, and the choices you have. It covers this website only. Information you share with us during a consulting engagement is governed by our engagement agreement with you.</p>

<h2 class="h3">Information we collect</h2>
<p><strong>Information you give us.</strong> We collect only what you choose to send us through the site:</p>
<ul>
<li><strong>Contact form:</strong> your name, email address, phone number (optional), the topic you select, and your message.</li>
<li><strong>Family Business Health Check:</strong> your answers to the assessment questions, any comments, your name, company, email address, phone number (optional), and whether you&#8217;d like us to follow up.</li>
</ul>
<p><strong>Information collected automatically.</strong> Like most websites, our hosting provider records basic technical information when you visit, such as your IP address, browser type, and the pages requested, to deliver the site and keep it secure. We do not currently use analytics or advertising trackers. If we add visitor analytics in the future, we will update this policy first.</p>

<h2 class="h3">How we use your information</h2>
<ul>
<li>To respond to your message or request, and to schedule a conversation if you ask for one.</li>
<li>To review your Health Check answers and, if you asked us to, follow up to discuss them.</li>
<li>To keep the site secure and protect our forms from spam.</li>
</ul>
<p>We do not sell, rent, or trade your personal information, and we do not add you to a mailing list unless you ask us to.</p>

<h2 class="h3">Who we share it with</h2>
<p>Form submissions go only to David Karofsky and Adam Karofsky. We use a small number of service providers to run the site, and they process information on our behalf:</p>
<ul>
<li><strong>Netlify</strong> hosts the website and receives form submissions.</li>
<li><strong>Google reCAPTCHA</strong> appears on our forms to tell people from automated spam. It collects information about your device and how you use the page, and its use is subject to Google&#8217;s <a href="https://policies.google.com/privacy" target="_blank" rel="noopener">Privacy Policy</a> and <a href="https://policies.google.com/terms" target="_blank" rel="noopener">Terms of Service</a>.</li>
<li><strong>Email:</strong> submissions are delivered to our business email accounts.</li>
</ul>
<p>We may also disclose information if the law requires it, or to protect the rights and safety of TCG or others.</p>

<h2 class="h3">Cookies</h2>
<p>Our own pages do not set cookies for tracking or advertising. Google reCAPTCHA, which loads on the Contact and Health Check pages, may set cookies needed for it to work. You can block or delete cookies in your browser settings, but the forms may not work without reCAPTCHA.</p>

<h2 class="h3">How long we keep it</h2>
<p>We keep form submissions for as long as we need them to respond to you and to keep a record of our conversations, and then delete them. You can ask us to delete your information at any time.</p>

<h2 class="h3">Your choices</h2>
<p>You can ask us to tell you what information we have about you, correct it, or delete it. Email <a href="mailto:David@FamBizConsulting.com">David@FamBizConsulting.com</a> or <a href="mailto:Adam@FamBizConsulting.com">Adam@FamBizConsulting.com</a>, and we will respond promptly. Depending on where you live, you may have additional rights under local law, and we will honor them.</p>

<h2 class="h3">Security</h2>
<p>We use reasonable measures to protect the information you send us, including encrypted (HTTPS) connections throughout the site. No method of sending information over the internet is completely secure, so please don&#8217;t send highly sensitive details, such as financial account numbers, through our forms.</p>

<h2 class="h3">Children</h2>
<p>This website is intended for adults. We do not knowingly collect information from children under 13.</p>

<h2 class="h3">Changes to this policy</h2>
<p>If we change how we handle information, we will update this page and the date at the top.</p>

<h2 class="h3">Contact us</h2>
<p>Questions about this policy? Contact David Karofsky at (617) 699-7899 or <a href="mailto:David@FamBizConsulting.com">David@FamBizConsulting.com</a>, or Adam Karofsky at (508) 308-5591 or <a href="mailto:Adam@FamBizConsulting.com">Adam@FamBizConsulting.com</a>.</p>
</div>
</div>
</section>
</main>'''

s = src
s = re.sub(r'<title>.*?</title>', '<title>Privacy Policy | Transition Consulting Group</title>', s)
desc = 'How Transition Consulting Group collects, uses, and protects the information you share through fambizconsulting.com.'
s = re.sub(r'(<meta name="description" content=")[^"]*', r'\g<1>' + desc, s)
s = re.sub(r'(<meta property="og:description" content=")[^"]*', r'\g<1>' + desc, s)
s = re.sub(r'(<meta property="og:title" content=")[^"]*', r'\g<1>Privacy Policy | Transition Consulting Group', s)
s = s.replace('https://fambizconsulting.com/about/', 'https://fambizconsulting.com/privacy/')
s = re.sub(r'<main id="main">.*?</main>', lambda m: main, s, flags=re.S)
# no menu item is current on this page
s = re.sub(r' aria-current="page"', '', s)
os.makedirs('privacy', exist_ok=True)
open('privacy/index.html', 'w').write(s)

# footer link on every page, after Contact
for f in glob.glob('**/*.html', recursive=True):
    t = open(f).read()
    if '<a href="/privacy/">Privacy</a>' in t: continue
    t2 = t.replace('<a href="/contact/">Contact</a>\n</nav>', '<a href="/contact/">Contact</a>\n<a href="/privacy/">Privacy</a>\n</nav>', 1)
    if t2 != t: open(f, 'w').write(t2)

sm = open('sitemap.xml').read()
if '/privacy/' not in sm:
    sm = sm.replace('</urlset>', '  <url><loc>https://fambizconsulting.com/privacy/</loc></url>\n</urlset>')
    open('sitemap.xml', 'w').write(sm)
print('ok')
