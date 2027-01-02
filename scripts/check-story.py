"""Dependency-free publication checks. Run after render-site.py."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import argparse
import json

ROOT = Path(__file__).resolve().parent.parent
# Nov 2026: primary CTAs lead to the free playbook.
PLAYBOOK_URLS = {'/playbook', '/playbook.html'}
REQUIRED_SECTIONS = ('main', 'managed-service', 'starter-pack', 'problem', 'journey', 'founder', 'get-the-playbook')
LEGACY_ASSETS = {'/story.css', '/story.js', '/guest-strategy.css', '/guest-strategy.js'}
MEDIA_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.webp', '.avif', '.gif',
                    '.svg', '.ico', '.mp4', '.webm', '.woff', '.woff2'}


class Document(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.tags = []
        self.ids = []
        self.json_blocks = []
        self.json_errors = []
        self._json = None
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append((tag, attrs))
        if attrs.get('id'):
            self.ids.append(attrs['id'])
        if tag == 'script' and attrs.get('type') == 'application/ld+json':
            self._json = ''

    def handle_data(self, data):
        if self._json is not None:
            self._json += data

    def handle_endtag(self, tag):
        if tag == 'script' and self._json is not None:
            try:
                self.json_blocks.append(json.loads(self._json))
            except json.JSONDecodeError as error:
                self.json_errors.append(str(error))
            self._json = None


def check(root, content_only=False):
    root = Path(root)
    texts = {p.name: p.read_text(encoding='utf-8') for p in sorted(root.glob('*.html'))}
    docs = {name: Document(text) for name, text in texts.items()}
    text, doc = texts['index.html'], docs['index.html']
    errors = []
    skipped_media = set()

    def require(test, message):
        if not test:
            errors.append(message)

    require(sum(tag == 'h1' for tag, _ in doc.tags) == 1, 'Homepage must have one H1.')
    for ident in REQUIRED_SECTIONS:
        require(ident in doc.ids, f'Homepage is missing section: {ident}')
    for tag, attrs in doc.tags:
        if tag == 'img':
            require('alt' in attrs, f'Homepage image needs an alt attribute: {attrs.get("src")}')
            require(attrs.get('width') and attrs.get('height'),
                    f'Homepage image needs intrinsic dimensions: {attrs.get("src")}')
        if tag == 'video':
            require('muted' in attrs and 'autoplay' not in attrs,
                    'Homepage video must be muted and started only by the motion script.')
    require(not any(tag == 'audio' for tag, _ in doc.tags), 'Homepage must not play audio.')
    require('<!--include:' not in text, 'Homepage has an unresolved partial include.')
    require('Get Started for Free' not in text and 'Get my free Guest Strategy' not in text,
            'Homepage must lead to the free playbook rather than the previous free entry.')
    # The only form allowed is the newsletter signup; playbook CTAs stay plain links.
    require(not any(tag == 'form' and 'sb-signup' not in attrs.get('class', '') for tag, attrs in doc.tags),
            'Homepage playbook CTA must be a direct, accessible link.')
    require('client-results' not in text and 'case-study-' not in text and 'sb-proof' not in text,
            'Homepage must not contain client stories or results promotions.')
    home_canonicals = [a for tag, a in doc.tags if tag == 'link' and a.get('rel') == 'canonical']
    require(len(home_canonicals) == 1 and home_canonicals[0].get('href') == 'https://strbooster.com/',
            'Homepage canonical must uniquely identify the live home URL.')
    require(len(doc.json_blocks) == 1 and not doc.json_errors,
            'Homepage needs one valid structured-data block.')
    if len(doc.json_blocks) == 1:
        schema = doc.json_blocks[0]
        nodes = schema.get('@graph', [schema]) if isinstance(schema, dict) else []
        types = {node.get('@type') for node in nodes if isinstance(node, dict) and isinstance(node.get('@type'), str)}
        require({'Organization', 'WebSite', 'WebPage'} <= types,
                'Homepage structured data must describe the organisation, site and page.')

    managed = {name: page for name, page in docs.items()
               if name != 'STR Booster Website.dc.html'
               and any(tag == 'header' and 'site-header' in attrs.get('class', '').split()
                       for tag, attrs in page.tags)}
    require('index.html' in managed, 'Homepage shared navigation is missing.')
    require('playbook.html' in managed, 'Free playbook page is missing.')
    for name, page in managed.items():
        page_text = texts[name]
        require(not [key for key, n in Counter(page.ids).items() if n > 1],
                f'{name}: duplicate HTML IDs.')
        require(not page.json_errors, f'{name}: invalid structured data.')
        # GA4 (G-YQ9L9GHV31) loads once, through the GTM container's Google tag. A second,
        # direct gtag.js config would double-count page views, so it must stay out.
        require('GTM-55FK2NZ' in page_text and 'gtag/js?id=' not in page_text and 'function gtag()' in page_text,
                f'{name}: analytics must load once through GTM-55FK2NZ, with the gtag() stub for events.')
        navigation = [a for tag, a in page.tags if tag == 'a' and a.get('data-cta') == 'navigation']
        require(len(navigation) == 1 and navigation[0].get('href') == '/#managed-service',
                f'{name}: navigation CTA must open the managed service section.')
        scripts = [urlsplit(a.get('src', '')).path for tag, a in page.tags if tag == 'script']
        styles = [urlsplit(a.get('href', '')).path for tag, a in page.tags
                  if tag == 'link' and a.get('rel') == 'stylesheet']
        require(scripts.count('/app.js') == 1 and scripts.count('/growth.js') == 1,
                f'{name}: load the shared integration and motion scripts once each.')
        require(styles.count('/growth.css') == 1, f'{name}: shared growth stylesheet missing or duplicated.')
        require(not LEGACY_ASSETS.intersection(scripts + styles),
                f'{name}: old story or Guest Strategy assets are still loaded.')
        require(not any(tag == 'form' and 'data-guest-strategy' in a for tag, a in page.tags),
                f'{name}: obsolete free-report form remains.')
        footer = page_text.split('<footer', 1)[-1].split('</footer>', 1)[0]
        for destination in ('/privacy', '/terms', 'https://www.instagram.com/strbooster/',
                            'https://www.youtube.com/@strbooster'):
            require(destination in footer, f'{name}: footer is missing {destination}')
        for tag, attrs in page.tags:
            if tag == 'a' and attrs.get('data-cta') in {'final', 'page-final'}:
                require(attrs.get('href') in PLAYBOOK_URLS,
                        f'{name}: closing CTA must lead to the free playbook.')
            for attr in ('href', 'src', 'data-src', 'action', 'poster'):
                value = attrs.get(attr, '')
                if not value:
                    continue
                url = urlsplit(value)
                if url.scheme or url.netloc:
                    continue
                require(value != '#', f'{name}: placeholder link has no destination.')
                relative = unquote(url.path).lstrip('/')
                target = root / (relative or name)
                if url.path == '/':
                    target = root / 'index.html'
                elif url.path.startswith('/.netlify/functions/'):
                    # Netlify maps this public route to the checked-in handler.
                    target = root / 'netlify/functions' / (url.path.rsplit('/', 1)[-1] + '.js')
                elif url.path.startswith('/skills/') and url.path.endswith('.zip'):
                    # build-public.py packages each skill folder or kit file as this zip.
                    slug = url.path[len('/skills/'):-len('.zip')]
                    target = root / 'skills' / slug / 'SKILL.md'
                    if not target.is_file():
                        target = root / 'assets' / 'kits' / f'{slug}.md'
                if not target.is_file() and not target.suffix and target.with_name(target.name + '.html').is_file():
                    # Netlify pretty URLs: /growth-services serves growth-services.html.
                    target = target.with_name(target.name + '.html')
                if not target.is_file():
                    if content_only and name != 'index.html' and target.suffix.lower() in MEDIA_EXTENSIONS:
                        skipped_media.add(relative)
                    else:
                        require(False, f'{name}: missing local target {value}')
                if url.fragment and target.suffix == '.html' and target.is_file():
                    target_doc = docs.get(target.name)
                    if target_doc is None:
                        target_doc = Document(target.read_text(encoding='utf-8'))
                    require(unquote(url.fragment) in target_doc.ids,
                            f'{name}: missing anchor {value}')

    # Every Starter Pack form asks how many homes, and the managers' strip shows once, on the skills page.
    for name, page in managed.items():
        forms = sum(tag == 'form' and 'sb-signup' in a.get('class', '').split() for tag, a in page.tags)
        asks = sum(tag == 'select' and a.get('name') == 'homes' for tag, a in page.tags)
        require(forms == asks, f'{name}: every Starter Pack form needs the homes question.')
        strips = sum(a.get('data-cta') == 'managers-strip' for _, a in page.tags)
        require(strips == (name == 'skills.html'), f'{name}: unexpected managers strip count {strips}.')

    playbook = texts.get('playbook.html', '')
    require('newsletter-signup' in playbook and 'newsletter-signup' in texts['index.html'] and 'mailto:info@strbooster.com' in texts['index.html'],
            'Playbook signup form and a contact email are required.')
    # Affiliate links are retired site-wide. The one exception, approved by David on
    # 2026-12-10, is the owner pipeline blueprint's GoHighLevel referral link, which
    # must keep its affiliate note and rel="sponsored".
    AFFILIATE_PAGES = {'owner-pipeline-blueprint.html'}
    require(not any('fp_ref=' in t or 'rel="sponsored' in t for n, t in texts.items() if n not in AFFILIATE_PAGES),
            'Affiliate links are retired: no page may carry one.')
    for n in AFFILIATE_PAGES:
        t = texts.get(n, '')
        require('fp_ref=' not in t or 'Affiliate note.' in t,
                f'{n}: affiliate links need the affiliate note.')

    # Structured data must match what visitors read: offer prices visible on the
    # page, and every FAQ in the schema shown in the page's FAQ block.
    import html
    import re
    for name in ('index.html', 'playbook.html', 'skills.html'):
        page_text = texts.get(name, '')
        nodes = []
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', page_text, re.S):
            data = json.loads(block)
            nodes.extend(data.get('@graph', [data]))
        faq = [n for n in nodes if n.get('@type') == 'FAQPage']
        require(faq and faq[0]['mainEntity'], f'{name}: FAQPage schema is missing.')
        for question in (faq[0]['mainEntity'] if faq else []):
            require(f'<summary>{question["name"]}' in html.unescape(page_text),
                    f'{name}: FAQ schema question not shown on the page: {question["name"]}')
        for service in (n for n in nodes if n.get('@type') == 'Service'):
            for offer in service.get('offers', []):
                for spec in offer.get('priceSpecification', []):
                    shown = 'Free' if spec['price'] == 0 else f'${spec["price"]:,}'
                    require(shown in page_text, f'{name}: offer price {shown} for {offer["name"]} is not on the page.')
    if errors:
        raise AssertionError('\n'.join(errors))
    print(f'PASS: {len(managed)} pages; playbook CTAs, shared assets, schema, anchors and analytics.')
    if skipped_media:
        print(f'Legacy media not checked in this snapshot: {len(skipped_media)} asset(s). '
              'Homepage and all local code/link targets were checked.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--content-only', action='store_true',
                        help='Skip missing legacy media only; still verify homepage assets, code and links.')
    check(ROOT, parser.parse_args().content_only)
