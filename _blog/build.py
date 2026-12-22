#!/usr/bin/env python3
"""Build the InviteDaddy blog from the sources in _blog/.

Usage (from the repository root):  python3 _blog/build.py

Sources
  _blog/posts/<lang>/<slug>.html   one article: a <!--meta {...} --> JSON header, then the body HTML
  _blog/authors.json               author profiles

Output (do not edit by hand, re-run the script instead)
  blog/index.html                  article list
  blog/<slug>.html                 English articles
  blog/<lang>/<slug>.html          Hindi (hi) and Telugu (te) versions
  authors/<id>.html                author pages
  sitemap.xml                      the block between the BLOG markers

In a body, write {root} for the site root and {blog} for the English blog folder,
e.g. href="{root}countries/germany/index.html" or href="{blog}jobs-in-europe-for-indians.html".
"""
import html, json, os, re, glob

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://invitedaddy.ie'
OG_IMAGE = SITE + '/assets/og-image-placeholder.jpg'

LANGS = {
    'en': dict(name='English', hreflang='en', html='en', home='Home', blog='Blog', by='By', published='Published',
               updated='Updated', minread='min read', readin='Also available in', related='Related pages',
               note='<strong>Please note:</strong> visa and work-permit rules, fees and processing times are set by each country\'s authorities and change often. Figures here were checked on the date shown above; always confirm them with the official source before you apply. InviteDaddy is an independent private company, not affiliated with any embassy, consulate or government body, and does not guarantee visa approval.',
               about='About the author', cta_btn='Request a Callback',
               checked='Fact-checked against official government sources on', nsrc='official sources cited',
               company='Invite Daddy Limited, registered in Ireland (CRO 759077). Not affiliated with any embassy or government.',
               editorial='How we research and check our articles', sources='Sources'),
    'hi': dict(name='हिन्दी', hreflang='hi-IN', html='hi', home='Home', blog='Blog', by='लेखक:', published='प्रकाशित',
               updated='अपडेट', minread='मिनट पढ़ने का समय', readin='यह लेख इन भाषाओं में भी है:', related='संबंधित पेज',
               note='<strong>ध्यान दें:</strong> वीज़ा और वर्क परमिट के नियम, फीस और प्रोसेसिंग टाइम हर देश की सरकार तय करती है और ये अक्सर बदलते हैं। इस लेख के आंकड़े ऊपर दी गई तारीख पर जांचे गए थे; आवेदन से पहले आधिकारिक स्रोत पर ज़रूर पुष्टि करें। InviteDaddy एक स्वतंत्र प्राइवेट कंपनी है, किसी दूतावास या सरकार से जुड़ी नहीं है, और वीज़ा मंज़ूरी की गारंटी नहीं देती।',
               about='लेखक के बारे में', cta_btn='Request a Callback',
               checked='आधिकारिक सरकारी स्रोतों से जांचा गया:', nsrc='आधिकारिक स्रोतों का हवाला',
               company='Invite Daddy Limited, आयरलैंड में रजिस्टर्ड (CRO 759077)। किसी दूतावास या सरकार से संबद्ध नहीं।',
               editorial='हम लेख कैसे लिखते और जांचते हैं', sources='स्रोत'),
    'te': dict(name='తెలుగు', hreflang='te-IN', html='te', home='Home', blog='Blog', by='రచయిత:', published='ప్రచురణ',
               updated='అప్‌డేట్', minread='నిమిషాల చదువు', readin='ఈ వ్యాసం ఈ భాషల్లో కూడా ఉంది:', related='సంబంధిత పేజీలు',
               note='<strong>గమనిక:</strong> వీసా, వర్క్ పర్మిట్ నియమాలు, ఫీజులు, ప్రాసెసింగ్ సమయం ఆయా దేశాల ప్రభుత్వాలు నిర్ణయిస్తాయి, ఇవి తరచూ మారుతుంటాయి. ఈ వ్యాసంలోని వివరాలు పైన చూపిన తేదీ నాటికి తనిఖీ చేసినవి; దరఖాస్తు చేసే ముందు అధికారిక వెబ్‌సైట్‌లో తప్పకుండా నిర్ధారించుకోండి. InviteDaddy ఒక స్వతంత్ర ప్రైవేట్ కంపెనీ, ఏ ఎంబసీ లేదా ప్రభుత్వంతోనూ సంబంధం లేదు, వీసా ఆమోదానికి హామీ ఇవ్వదు.',
               about='రచయిత గురించి', cta_btn='Request a Callback',
               checked='అధికారిక ప్రభుత్వ వనరులతో సరిచూసిన తేదీ:', nsrc='అధికారిక వనరుల ఆధారం',
               company='Invite Daddy Limited, ఐర్లాండ్‌లో నమోదైన కంపెనీ (CRO 759077). ఏ ఎంబసీ లేదా ప్రభుత్వంతోనూ సంబంధం లేదు.',
               editorial='మేము వ్యాసాలు ఎలా రాసి, తనిఖీ చేస్తాం', sources='వనరులు'),
}
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']


def human_date(d):
    y, m, dd = d.split('-')
    return f'{int(dd)} {MONTHS[int(m) - 1]} {y}'


def esc(s):
    return html.escape(s, quote=True)


def jdump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2).replace('</', '<\\/')


# ---------------------------------------------------------------- template
TPL = open(os.path.join(ROOT, 'guides/index.html'), encoding='utf-8').read()
_body_start = TPL.index('<script src="/assets/js/consent-analytics.js"')
_main_s = TPL.index('<main id="main">')
_main_e = TPL.index('</main>') + len('</main>')
HEADER = TPL[_body_start:_main_s]   # consent script + </head> + header (paths relative to depth 1)
FOOTER = TPL[_main_e:]


def relocate(chunk, depth):
    """Template chunks use ../ (depth 1). Adjust for pages at another depth."""
    if depth == 1:
        return chunk
    return chunk.replace('href="../', 'href="' + '../' * depth)


def page(*, lang, depth, title, desc, url, ogtype, head_extra, main):
    prefix = '../' * depth
    head = f'''<!DOCTYPE html>
<html lang="{LANGS[lang]['html']}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
{head_extra}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lora:wght@600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{prefix}styles.css">

<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="{ogtype}">
<meta property="og:image" content="{OG_IMAGE}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{OG_IMAGE}">
'''
    return head + relocate(HEADER, depth) + main + '\n' + relocate(FOOTER, depth)


def ld(obj):
    return f'<script type="application/ld+json">\n{jdump(obj)}\n</script>\n'


def crumbs_ld(items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList',
            'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': u}
                                for i, (n, u) in enumerate(items, 1)]}


# ---------------------------------------------------------------- sources
AUTHORS = json.load(open(os.path.join(ROOT, '_blog/authors.json'), encoding='utf-8'))


def author_url(aid):
    return f'{SITE}/authors/{aid}.html'


def person_ld(aid, full=False):
    a = AUTHORS[aid]
    p = {'@type': 'Person', 'name': a['name'], 'url': author_url(aid), 'jobTitle': a['jobTitle'],
         'worksFor': {'@type': 'Organization', 'name': 'InviteDaddy', 'url': SITE + '/'}}
    if a.get('photo'):
        p['image'] = f"{SITE}/{a['photo']}"
    if a.get('id'):
        p['@id'] = a['id']
    if a.get('alternateName'):
        p['alternateName'] = a['alternateName']
    if full:
        p['description'] = a['bio_text']
        p['knowsAbout'] = a['knowsAbout']
        p['knowsLanguage'] = a.get('knowsLanguage', [])
        if a.get('sameAs'):
            p['sameAs'] = a['sameAs']
    return p


def load_posts():
    posts = []
    for f in sorted(glob.glob(os.path.join(ROOT, '_blog/posts/*/*.html'))):
        raw = open(f, encoding='utf-8').read()
        m = re.match(r'\s*<!--meta\s*(\{.*?\})\s*-->\s*', raw, re.S)
        if not m:
            raise SystemExit(f'{f}: missing <!--meta {{...}} --> header')
        meta = json.loads(m.group(1))
        meta['lang'] = os.path.basename(os.path.dirname(f))
        meta['slug'] = os.path.splitext(os.path.basename(f))[0]
        meta['body'] = raw[m.end():]
        meta.setdefault('updated', meta['date'])
        meta.setdefault('author', 'sergei-zoshchuk')
        words = len(re.sub(r'<[^>]+>', ' ', meta['body']).split())
        meta['read'] = max(3, round(words / (200 if meta['lang'] == 'en' else 160)))
        posts.append(meta)
    return posts


def post_path(p):
    return f"blog/{p['slug']}.html" if p['lang'] == 'en' else f"blog/{p['lang']}/{p['slug']}.html"


def post_url(p):
    return f'{SITE}/{post_path(p)}'


def faq_items(body):
    items = []
    for m in re.finditer(r'<details class="faq-item">\s*<summary>(.*?)</summary>\s*<div class="faq-a">(.*?)</div>\s*</details>', body, re.S):
        q = re.sub(r'<[^>]+>', '', m.group(1)).strip()
        a = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', m.group(2))).strip()
        items.append({'@type': 'Question', 'name': html.unescape(q),
                      'acceptedAnswer': {'@type': 'Answer', 'text': html.unescape(a)}})
    return items


# ---------------------------------------------------------------- render a post
def render_post(p, versions):
    L = LANGS[p['lang']]
    depth = 1 if p['lang'] == 'en' else 2
    root = '../' * depth
    blog = '' if p['lang'] == 'en' else '../'
    a = AUTHORS[p['author']]
    body = p['body'].replace('{root}', root).replace('{blog}', blog)

    alts = ''
    for v in versions:
        alts += f'<link rel="alternate" hreflang="{LANGS[v["lang"]]["hreflang"]}" href="{post_url(v)}">\n'
    if len(versions) > 1:
        en = [v for v in versions if v['lang'] == 'en'][0]
        alts += f'<link rel="alternate" hreflang="x-default" href="{post_url(en)}">\n'

    crumbs = [(L['home'], SITE + '/'), (L['blog'], SITE + '/blog/index.html'), (p['title'], post_url(p))]
    posting = {'@context': 'https://schema.org', '@type': 'BlogPosting', 'headline': p['title'],
               'description': p['desc'], 'inLanguage': L['hreflang'], 'datePublished': p['date'],
               'dateModified': p['updated'], 'mainEntityOfPage': post_url(p), 'image': OG_IMAGE,
               'author': person_ld(p['author']),
               'publisher': {'@type': 'Organization', 'name': 'Invite Daddy Limited', 'url': SITE + '/'}}
    if p.get('keywords'):
        posting['keywords'] = ', '.join(p['keywords'])
    if p.get('about'):
        posting['about'] = p['about']
    if p.get('citations'):
        posting['citation'] = p['citations']
    head_extra = alts + '\n' + ld(crumbs_ld(crumbs)) + ld(posting)
    faqs = faq_items(body)
    if faqs:
        head_extra += ld({'@context': 'https://schema.org', '@type': 'FAQPage', 'inLanguage': L['hreflang'], 'mainEntity': faqs})

    others = [v for v in versions if v['lang'] != p['lang']]
    switch = ''
    if others:
        links = ' · '.join(f'<a href="{root}{post_path(v)}" hreflang="{LANGS[v["lang"]]["hreflang"]}" lang="{LANGS[v["lang"]]["html"]}">{LANGS[v["lang"]]["name"]}</a>' for v in others)
        switch = f'      <p class="lang-switch">{L["readin"]} {links}</p>\n'

    upd = ''
    if p['updated'] != p['date']:
        upd = f' &middot; {L["updated"]} <time datetime="{p["updated"]}">{human_date(p["updated"])}</time>'
    related = ''.join(f'          <li><a href="{h.replace("{root}", root).replace("{blog}", blog)}">&rarr; {t}</a></li>\n' for h, t in p.get('related', []))
    cites = p.get('citations') or next((v.get('citations', []) for v in versions if v['lang'] == 'en'), [])
    avatar = (f'<img class="author-avatar" src="{root}{a["photo"]}" alt="{a["name"]}" width="64" height="64">'
              if a.get('photo') else f'<div class="author-avatar" aria-hidden="true">{a["initials"]}</div>')
    author_box = f'''      <aside class="author-box author-box-top" aria-label="{L['about']}">
        {avatar}
        <div>
          <p class="author-box-name">{L['by']} <a href="{root}authors/{p['author']}.html" rel="author">{a['name']}</a> &middot; {a['jobTitle']}</p>
          <p class="author-box-meta">{L['published']} <time datetime="{p['date']}">{human_date(p['date'])}</time>{upd} &middot; {p['read']} {L['minread']}</p>
          <p class="author-box-bio">{a['short_bio'].get(p['lang'], a['short_bio']['en'])}</p>
          <ul class="eeat-facts">
            <li>{L['checked']} <time datetime="{p['updated']}">{human_date(p['updated'])}</time>{f" &middot; {len(cites)} {L['nsrc']}" if cites else ""}</li>
            <li>{L['company']}</li>
          </ul>
          <p class="author-box-link"><a href="{root}authors/{p['author']}.html#editorial">{L['editorial']} &rarr;</a></p>
        </div>
      </aside>
'''
    sources = ''
    if cites:
        items = ''.join(f'          <li><a href="{esc(u)}" rel="noopener" target="_blank">{esc(re.sub(r"^www[.]", "", u.split("/")[2]))}</a> <span class="src-path">{esc("/" + "/".join(u.split("/")[3:])[:70])}</span></li>\n' for u in cites)
        sources = f'''      <section class="post-sources">
        <h2>{L['sources']}</h2>
        <ol>
{items}        </ol>
      </section>
'''
    main = f'''<main id="main">
  <nav class="breadcrumbs wrap" aria-label="Breadcrumb">
    <ol>
      <li><a href="{root}index.html">{L['home']}</a></li>
      <li><a href="{blog}index.html">{L['blog']}</a></li>
      <li aria-current="page">{p['crumb']}</li>
    </ol>
  </nav>

  <article class="blog-post" lang="{L['html']}">
    <div class="wrap">
      <p class="eyebrow-label">{L['blog']} &middot; {p['category']}</p>
      <h1>{p['h1']}</h1>
{author_box}{switch}
{body.strip()}

{sources}
      <div class="disclaimer" style="margin-top:36px;">
        <p>{L['note']}</p>
      </div>

      <section style="margin-top:40px;">
        <h2>{L['related']}</h2>
        <ul class="related-links grid grid-3">
{related}        </ul>
      </section>

      <section class="cta-band" style="margin-top:20px;">
        <div>
          <h2>{p['cta_h']}</h2>
          <p>{p['cta_p']}</p>
        </div>
        <button type="button" class="btn btn-gold" data-callback-modal>{L['cta_btn']}</button>
      </section>
    </div>
  </article>
</main>'''
    return page(lang=p['lang'], depth=depth, title=p['title'] + ' | InviteDaddy', desc=p['desc'],
                url=post_url(p), ogtype='article', head_extra=head_extra, main=main)


# ---------------------------------------------------------------- list + author pages
def card(p, versions, root, blog_prefix):
    others = [v for v in versions if v['lang'] != 'en']
    also = ''
    if others:
        also = ' &middot; ' + ' · '.join(f'<a href="{blog_prefix}{v["lang"]}/{v["slug"]}.html" lang="{LANGS[v["lang"]]["html"]}">{LANGS[v["lang"]]["name"]}</a>' for v in others)
    return f'''        <article class="card service-card post-card">
          <span class="eyebrow"><time datetime="{p['date']}">{human_date(p['date'])}</time> · {p['category']}</span>
          <h3><a href="{blog_prefix}{p['slug']}.html">{p['h1']}</a></h3>
          <p>{p['teaser']}</p>
          <p class="post-card-meta"><a class="card-link" href="{blog_prefix}{p['slug']}.html">Read the article →</a>{also}</p>
        </article>
'''


def render_index(en_posts, groups):
    cards = ''.join(card(p, groups[p['slug']], '../', '') for p in en_posts)
    a = AUTHORS['sergei-zoshchuk']
    main = f'''<main id="main">
  <nav class="breadcrumbs wrap" aria-label="Breadcrumb">
    <ol>
      <li><a href="../index.html">Home</a></li>
      <li aria-current="page">Blog</li>
    </ol>
  </nav>

  <article>
    <div class="wrap">
      <p class="eyebrow-label">Blog</p>
      <h1>Work and visa guides for Indians moving to Europe</h1>
      <p class="lede">Practical, source-checked articles on work visas, job search and invitation letters for applicants from India, Nepal, Pakistan and Bangladesh. Written by <a href="../authors/sergei-zoshchuk.html">{a['name']}</a>, {a['jobTitle']}. Selected articles are also available in हिन्दी and తెలుగు.</p>

      <h2>Latest articles</h2>
      <div class="grid grid-2 post-list">
{cards}      </div>

      <section style="margin-top:48px;">
        <h2>More resources</h2>
        <ul class="related-links grid grid-3">
          <li><a href="../guides/index.html">→ Step-by-step visa guides</a></li>
          <li><a href="../countries/index.html">→ Visa information by country</a></li>
          <li><a href="../visa-consultation-case-assessment.html">→ Visa Consultation &amp; Case Assessment</a></li>
        </ul>
      </section>

      <section class="cta-band" style="margin-top:20px;">
        <div>
          <h2>Have a question about your own case?</h2>
          <p>Leave your contact details and we'll call you back.</p>
        </div>
        <button type="button" class="btn btn-gold" data-callback-modal>Request a Callback</button>
      </section>
    </div>
  </article>
</main>'''
    head_extra = '\n' + ld(crumbs_ld([('Home', SITE + '/'), ('Blog', SITE + '/blog/index.html')])) + ld({
        '@context': 'https://schema.org', '@type': 'Blog', 'name': 'InviteDaddy blog', 'url': SITE + '/blog/index.html',
        'publisher': {'@type': 'Organization', 'name': 'Invite Daddy Limited', 'url': SITE + '/'},
        'blogPost': [{'@type': 'BlogPosting', 'headline': p['title'], 'url': post_url(p), 'datePublished': p['date'],
                      'author': {'@type': 'Person', 'name': AUTHORS[p['author']]['name'], 'url': author_url(p['author'])}} for p in en_posts]})
    return page(lang='en', depth=1, title='Blog: work visas and jobs in Europe for Indians | InviteDaddy',
                desc='Source-checked articles on European work visas, job search and invitation letters for applicants from India, Nepal, Pakistan and Bangladesh.',
                url=SITE + '/blog/index.html', ogtype='website', head_extra=head_extra, main=main)


def render_author(aid, posts):
    a = AUTHORS[aid]
    mine = [p for p in posts if p['author'] == aid]
    items = ''.join(f'          <li><a href="../{post_path(p)}" lang="{LANGS[p["lang"]]["html"]}">{p["h1"]}</a>{"" if p["lang"] == "en" else " (" + LANGS[p["lang"]]["name"] + ")"}</li>\n' for p in mine)
    topics = ''.join(f'          <li>{t}</li>\n' for t in a['knowsAbout'])
    main = f'''<main id="main">
  <nav class="breadcrumbs wrap" aria-label="Breadcrumb">
    <ol>
      <li><a href="../index.html">Home</a></li>
      <li><a href="../blog/index.html">Blog</a></li>
      <li aria-current="page">{a['name']}</li>
    </ol>
  </nav>

  <article>
    <div class="wrap">
      <div class="author-hero">
        {f'<img class="author-avatar author-avatar-lg" src="../{a["photo"]}" alt="{a["name"]}" width="96" height="96">' if a.get('photo') else f'<div class="author-avatar author-avatar-lg" aria-hidden="true">{a["initials"]}</div>'}
        <div>
          <p class="eyebrow-label">Author</p>
          <h1>{a['name']}</h1>
          <p class="lede">{a['jobTitle']}</p>
        </div>
      </div>
{a['bio_html']}
      <h2>Areas of expertise</h2>
      <ul>
{topics}      </ul>

      <h2 id="editorial">How we research and check our articles</h2>
      <ul>
        <li><strong>Official sources first.</strong> Every rule, fee, salary threshold and date comes from a government source: embassies and consulates, immigration authorities, ministries and official gazettes. Each article links to them in its "Sources" list.</li>
        <li><strong>Dated facts.</strong> Each article shows the date its figures were checked. Salary thresholds, fees and minimum wages change every January; we update the articles and the "updated" date when they do.</li>
        <li><strong>No guarantees, no paid placements.</strong> We never promise a visa outcome, and no employer, agency or embassy pays to be mentioned.</li>
        <li><strong>Translations.</strong> Hindi and Telugu versions follow the English original, which is the reference text.</li>
        <li><strong>Corrections.</strong> If you find an error, write to <a href="mailto:info@invitedaddy.ie">info@invitedaddy.ie</a> and we will check and correct it.</li>
      </ul>

      <h2>Articles by {a['name']}</h2>
      <ul class="related-links">
{items}      </ul>

      <section class="cta-band" style="margin-top:32px;">
        <div>
          <h2>Want {a['first_name']} to look at your case?</h2>
          <p>Leave your contact details and we'll call you back.</p>
        </div>
        <button type="button" class="btn btn-gold" data-callback-modal>Request a Callback</button>
      </section>
    </div>
  </article>
</main>'''
    head_extra = '\n' + ld(crumbs_ld([('Home', SITE + '/'), ('Blog', SITE + '/blog/index.html'), (a['name'], author_url(aid))])) + \
        ld({'@context': 'https://schema.org', '@type': 'ProfilePage', 'url': author_url(aid),
            'mainEntity': person_ld(aid, full=True)})
    return page(lang='en', depth=1, title=f"{a['name']}, {a['jobTitle']} | InviteDaddy",
                desc=a['bio_text'][:155], url=author_url(aid), ogtype='profile', head_extra=head_extra, main=main)


# ---------------------------------------------------------------- sitemap
def update_sitemap(posts):
    path = os.path.join(ROOT, 'sitemap.xml')
    s = open(path, encoding='utf-8').read()
    latest = max(p['updated'] for p in posts)
    urls = [(SITE + '/blog/', latest, 'weekly', '0.7')]
    urls += [(author_url(aid), latest, 'monthly', '0.5') for aid in AUTHORS]
    urls += [(post_url(p), p['updated'], 'monthly', '0.6') for p in posts]
    block = '  <!-- BLOG:START (generated by _blog/build.py) -->\n' + ''.join(
        f'  <url>\n    <loc>{u}</loc>\n    <lastmod>{d}</lastmod>\n    <changefreq>{c}</changefreq>\n    <priority>{pr}</priority>\n  </url>\n'
        for u, d, c, pr in urls) + '  <!-- BLOG:END -->\n'
    if '<!-- BLOG:START' in s:
        s = re.sub(r'  <!-- BLOG:START.*?<!-- BLOG:END -->\n', lambda _: block, s, flags=re.S)
    else:
        # first run: drop any hand-written blog entries, then insert the block before </urlset>
        s = re.sub(r'  <url>\n    <loc>https://invitedaddy\.ie/blog/[^<]*</loc>.*?</url>\n', '', s, flags=re.S)
        s = s.replace('</urlset>', block + '</urlset>')
    open(path, 'w', encoding='utf-8').write(s)


def write(rel, content):
    full = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(content)
    print('wrote', rel)


def main():
    posts = load_posts()
    groups = {}
    for p in posts:
        groups.setdefault(p['slug'], []).append(p)
    for g in groups.values():
        g.sort(key=lambda v: list(LANGS).index(v['lang']))
        if g[0]['lang'] != 'en':
            raise SystemExit(f"{g[0]['slug']}: every article needs an English version in _blog/posts/en/")
    for p in posts:
        write(post_path(p), render_post(p, groups[p['slug']]))
    en_posts = sorted((p for p in posts if p['lang'] == 'en'), key=lambda p: (p['date'], p.get('order', 0)), reverse=True)
    write('blog/index.html', render_index(en_posts, groups))
    for aid in AUTHORS:
        write(f'authors/{aid}.html', render_author(aid, en_posts + [p for p in posts if p['lang'] != 'en']))
    update_sitemap(posts)
    print('sitemap.xml updated')


if __name__ == '__main__':
    main()
