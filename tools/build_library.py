"""Library pages: /k/ and /k/<slug>/ for published Arabic books, /en/k/ and /en/k/<slug>/ for English ones.

The live pages are the template (head, menu, styles, footer), so new pages look
exactly like the old ones. Only the book fields, metadata and JSON-LD change.
    python tools/build_library.py
Slugs are permanent: the app links to them (Links.bookSlugs). Never rename one.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import seo  # noqa: E402
from build_articles import PLAY, SITE, esc, fetch  # noqa: E402
from site_footer import footer  # noqa: E402
from site_nav import header  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'k'
OUT_EN = ROOT / 'en' / 'k'
TEMPLATE_BOOK = OUT / 'al-bukhala' / 'index.html'
TEMPLATE_INDEX = OUT / 'index.html'

# Title in the database -> page slug. Do not change a published slug.
SLUGS = {
    'كليلة ودمنة': 'kalila-wa-dimna', 'طوق الحمامة': 'tawq-al-hamama',
    'حي بن يقظان': 'hayy-ibn-yaqzan', 'البخلاء': 'al-bukhala', 'النظرات': 'al-nazarat',
    'طبائع الاستبداد ومصارع الاستعباد': 'tabai-al-istibdad', 'الأجنحة المتكسرة': 'al-ajniha-al-mutakassira',
    'أيها الولد': 'ayyuha-al-walad', 'الأدب الصغير': 'al-adab-al-saghir', 'الأدب الكبير': 'al-adab-al-kabir',
    'المنقذ من الضلال': 'al-munqidh-min-al-dalal', 'رسالة الغفران': 'risalat-al-ghufran',
    'رسالة التوابع والزوابع': 'al-tawabi-wa-al-zawabi', 'رحلة ابن بطوطة': 'rihlat-ibn-battuta',
}
EN_SLUG_FIX = {}  # title -> slug, only if the generated one must change; never rename a published slug
READ = PLAY + '&referrer=utm_source%3Dweb%26utm_medium%3Dlibrary'
OTHERS = 6


def by_author(author: str) -> str:
    """«للجاحظ», «لابن طفيل», «لأبي حامد الغزالي»"""
    if author.startswith('ال'):
        return 'لل' + author[2:]
    if author.startswith('أبو '):
        return 'لأبي ' + author[4:]
    return 'ل' + author


def slug_en(title: str) -> str:
    if title in EN_SLUG_FIX:
        return EN_SLUG_FIX[title]
    t = re.sub(r"[’']", '', title.lower())
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def chrome(s: str, path: str, en: bool) -> str:
    """Menu, footer and language of the page for this path."""
    s = re.sub(r'<div class="snav">.*?<script src="/nav\.js[^"]*" defer></script></div>',
               lambda m: header(path), s, count=1, flags=re.S)
    s = re.sub(r'<footer class="sfoot">.*?</footer>', lambda m: footer(path), s, count=1, flags=re.S)
    if en:
        s = s.replace('<html lang="ar" dir="rtl">', '<html lang="en" dir="ltr">', 1)
        s = set_attr(s, 'og:site_name', 'Ishraqa Daily')
        s = set_attr(s, 'og:locale', 'en_US')
    return s


def alternates(s: str) -> str:
    """hreflang pair for the two library indexes."""
    s = re.sub(r'<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n?', '', s)
    alt = (f'<link rel="alternate" hreflang="ar" href="{SITE}/k/">\n'
           f'<link rel="alternate" hreflang="en" href="{SITE}/en/k/">\n'
           f'<link rel="alternate" hreflang="x-default" href="{SITE}/k/">\n')
    i = s.index('<link rel="canonical"')
    j = s.index('\n', i) + 1
    return s[:j] + alt + s[j:]


def path_of(b: dict) -> str:
    return f'/en/k/{slug_en(b["title"])}/' if b['language'] == 'en' else f'/k/{SLUGS[b["title"]]}/'


def meta_line(b: dict) -> str:
    unit = ' pages' if b['language'] == 'en' else ' صفحة'
    return esc(b['author']) + (f' · {b["pages"]}{unit}' if b.get('pages') else '')


def item(b: dict) -> str:
    return (f'<a class="item" href="{path_of(b)}"><img src="{esc(b["cover_url"])}" '
            f'alt="{esc(cover_alt(b))}" width="120" height="78" loading="lazy">'
            f'<span><b>{esc(b["title"])}</b><small>{meta_line(b)}</small></span></a>')


def cover_alt(b: dict) -> str:
    return f'Cover of {b["title"]}' if b['language'] == 'en' else f'غلاف كتاب {b["title"]}'


def set_attr(s: str, key: str, value: str) -> str:
    """Replace content="…" of <meta property|name="key">."""
    pat = re.compile(r'(<meta (?:property|name)="' + re.escape(key) + r'" content=")[^"]*(")')
    if not pat.search(s):
        raise SystemExit(f'template has no meta {key}')
    return pat.sub(lambda m: m.group(1) + esc(value) + m.group(2), s, count=1)


def set_head(s: str, title: str, desc: str, url: str, image: str, alt: str, graph: list) -> str:
    s = re.sub(r'<title>.*?</title>', lambda m: f'<title>{esc(title)}</title>', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', lambda m: f'<link rel="canonical" href="{url}">', s, count=1)
    for k, v in (('description', desc), ('og:url', url), ('og:title', title), ('og:description', desc),
                 ('og:image', image), ('og:image:alt', alt), ('twitter:title', title),
                 ('twitter:description', desc), ('twitter:image', image), ('twitter:image:alt', alt)):
        if k.startswith('twitter:') and f'name="{k}"' not in s:
            continue
        s = set_attr(s, k, v)
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':'))
    return re.sub(r'<script type="application/ld\+json">.*?</script>',
                  lambda m: f'<script type="application/ld+json">{ld}</script>', s, count=1, flags=re.S)


def set_main(s: str, body: str) -> str:
    a, b = s.index('<div class="wrap"><main>'), s.index('</main></div><footer')
    return s[:a] + '<div class="wrap"><main>' + body + s[b:]


def node(template: str, typ: str) -> dict:
    """Reuse the Organization / WebSite nodes exactly as the live template has them."""
    ld = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', template, re.S).group(1))
    return next(n for n in ld['@graph'] if n['@type'] == typ)


def others_for(b: dict, books: list) -> list:
    same = [x for x in books if x['author'] == b['author'] and x is not b]
    i = books.index(b)
    ring = books[i + 1:] + books[:i]
    return (same + [x for x in ring if x not in same])[:OTHERS]


TEXT = {
    'ar': {'home': ('إشراقة يومية', '/'), 'lib': ('مكتبة إشراقة', '/k/'),
           'title': lambda b: f'كتاب {b["title"]} {by_author(b["author"])}: اقرأه في إشراقة · إشراقة يومية',
           'cta': lambda b: f'اقرأ «{esc(b["title"])}» كاملًا في إشراقة، وناقشه مع ناديك جزءًا جزءًا',
           'read': 'اقرأه في إشراقة', 'more': 'كتب أخرى في مكتبة إشراقة',
           'i_title': 'روائع الكتب: مكتبة إشراقة · إشراقة يومية',
           'i_desc': lambda names: f'{"، و".join(names)}، وغيرها من روائع الكتب: اقرأها في إشراقة يومية وناقشها مع ناديك.',
           'i_cta': 'اقرأ هذه الكتب مع أصحابك في نادي القرّاء', 'get': 'حمّل إشراقة يومية'},
    'en': {'home': ('Ishraqa Daily', '/en/'), 'lib': ('Ishraqa Library', '/en/k/'),
           'title': lambda b: f'{b["title"]} by {b["author"]}: read it in Ishraqa · Ishraqa Daily',
           'cta': lambda b: f'Read {esc(b["title"])} in full in Ishraqa, and talk it through with your club part by part',
           'read': 'Read it in Ishraqa', 'more': 'More books in the Ishraqa Library',
           'i_title': 'Great books: the Ishraqa Library · Ishraqa Daily',
           'i_desc': lambda names: f'{", ".join(names)} and more great books: read them in Ishraqa Daily and talk them through with your club.',
           'i_cta': 'Read these books with friends in a readers\' club', 'get': 'Download Ishraqa Daily'},
}


def book_page(t: str, b: dict, books: list, org: dict, site: dict) -> str:
    lang = b['language']
    x = TEXT[lang]
    path = path_of(b)
    url = SITE + path
    title = x['title'](b)
    desc = seo.clip(b['text'], 155)
    book = {'@type': 'Book', '@id': url + '#book', 'name': b['title'],
            'author': {'@type': 'Person', 'name': b['author']}, 'description': b['text'],
            'inLanguage': lang, 'isAccessibleForFree': True, 'bookFormat': 'https://schema.org/EBook',
            'numberOfPages': int(b['pages']) if b.get('pages') else None, 'image': b['cover_url'], 'url': url,
            'isPartOf': {'@id': f'{SITE}{x["lib"][1]}#webpage'},
            'potentialAction': {'@type': 'ReadAction', 'target': PLAY}}
    graph = [
        {'@type': 'ItemPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc,
         'inLanguage': lang, 'isPartOf': {'@id': f'{SITE}/#website'}, 'breadcrumb': {'@id': url + '#breadcrumb'},
         'mainEntity': {'@id': url + '#book'}},
        {k: v for k, v in book.items() if v is not None},
        {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': x['home'][0], 'item': SITE + x['home'][1]},
            {'@type': 'ListItem', 'position': 2, 'name': x['lib'][0], 'item': SITE + x['lib'][1]},
            {'@type': 'ListItem', 'position': 3, 'name': b['title'], 'item': url}]},
        org, site]
    s = chrome(t, path, lang == 'en')
    s = set_head(s, title, desc, url, b['cover_url'], cover_alt(b), graph)
    body = (
        f'<div class="book"><img src="{esc(b["cover_url"])}" alt="{esc(cover_alt(b))}" width="600" '
        f'height="900" fetchpriority="high"><div><h1>{esc(b["title"])}</h1><div class="meta">{meta_line(b)}</div>'
        f'<p style="font-size:18px">{esc(b["text"])}</p></div></div>'
        f'<div class="cta"><p>{x["cta"](b)}</p>'
        f'<a class="btn main" href="{READ}">{x["read"]}</a></div>'
        f'<h2>{x["more"]}</h2><div class="list">'
        + ''.join(item(o) for o in others_for(b, books)) + '</div>')
    return set_main(s, body)


def index_page(t: str, books: list, org: dict, site: dict, lang: str) -> str:
    x = TEXT[lang]
    path = x['lib'][1]
    url = SITE + path
    title = x['i_title']
    desc = seo.clip(x['i_desc']([b['title'] for b in books[:5]]), 155)
    graph = [
        {'@type': 'CollectionPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc,
         'inLanguage': lang, 'isPartOf': {'@id': f'{SITE}/#website'},
         'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(books), 'itemListElement': [
             {'@type': 'ListItem', 'position': i + 1, 'url': SITE + path_of(b), 'name': b['title']}
             for i, b in enumerate(books)]}},
        org, site]
    s = alternates(chrome(t, path, lang == 'en'))
    s = set_head(s, title, desc, url, books[0]['cover_url'], x['lib'][0], graph)
    body = (f'<h1>{x["lib"][0]}</h1><div class="list">' + ''.join(item(b) for b in books) + '</div>'
            f'<div class="cta"><p>{x["i_cta"]}</p><a class="btn main" href="{READ}">{x["get"]}</a></div>')
    return set_main(s, body)


def write(path: Path, html: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding='utf-8')


def main() -> None:
    t_book = TEMPLATE_BOOK.read_text(encoding='utf-8')
    t_index = TEMPLATE_INDEX.read_text(encoding='utf-8')
    org, site = node(t_book, 'Organization'), node(t_book, 'WebSite')
    rows = fetch('books?select=title,author,description,description_en,pages,cover_url,language'
                 '&status=eq.published&language=in.(ar,en)&order=created_at.asc')
    missing = [b['title'] for b in rows if b['language'] == 'ar' and b['title'] not in SLUGS]
    if missing:
        print('no slug, skipped:', ', '.join(missing))
    shelves = {'ar': [], 'en': []}
    for b in rows:
        b['text'] = b.get('description_en') if b['language'] == 'en' else b.get('description')
        if not (b.get('cover_url') and b['text']) or (b['language'] == 'ar' and b['title'] not in SLUGS):
            continue
        shelves[b['language']].append(b)
    if not shelves['ar'] or not shelves['en']:
        raise SystemExit('no books fetched; nothing written')
    slugs = [slug_en(b['title']) for b in shelves['en']]
    if len(set(slugs)) != len(slugs):
        raise SystemExit('two English books share a slug; add one to EN_SLUG_FIX')
    for lang, books in shelves.items():
        for b in books:
            write(ROOT / path_of(b).strip('/') / 'index.html', book_page(t_book, b, books, org, site))
        write(ROOT / TEXT[lang]['lib'][1].strip('/') / 'index.html', index_page(t_index, books, org, site, lang))
    n = len(seo.write_sitemap(ROOT))
    seo.write_llms(ROOT)
    print(f'{len(shelves["ar"])} Arabic and {len(shelves["en"])} English book pages, {n} urls in sitemap')


if __name__ == '__main__':
    main()
