"""Library pages: ishraqa.app/k/ and /k/<slug>/ for every published Arabic book.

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

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'k'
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
READ = PLAY + '&referrer=utm_source%3Dweb%26utm_medium%3Dlibrary'
OTHERS = 6


def by_author(author: str) -> str:
    """«للجاحظ», «لابن طفيل», «لأبي حامد الغزالي»"""
    if author.startswith('ال'):
        return 'لل' + author[2:]
    if author.startswith('أبو '):
        return 'لأبي ' + author[4:]
    return 'ل' + author


def meta_line(b: dict) -> str:
    return esc(b['author']) + (f' · {b["pages"]} صفحة' if b.get('pages') else '')


def item(b: dict) -> str:
    return (f'<a class="item" href="/k/{SLUGS[b["title"]]}/"><img src="{esc(b["cover_url"])}" '
            f'alt="غلاف كتاب {esc(b["title"])}" width="120" height="78" loading="lazy">'
            f'<span><b>{esc(b["title"])}</b><small>{meta_line(b)}</small></span></a>')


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


def book_page(t: str, b: dict, books: list, org: dict, site: dict) -> str:
    slug = SLUGS[b['title']]
    url = f'{SITE}/k/{slug}/'
    title = f'كتاب {b["title"]} {by_author(b["author"])}: اقرأه في إشراقة · إشراقة يومية'
    desc = seo.clip(b['description'], 155)
    book = {'@type': 'Book', '@id': url + '#book', 'name': b['title'],
            'author': {'@type': 'Person', 'name': b['author']}, 'description': b['description'],
            'inLanguage': 'ar', 'isAccessibleForFree': True, 'bookFormat': 'https://schema.org/EBook',
            'numberOfPages': int(b['pages']) if b.get('pages') else None, 'image': b['cover_url'], 'url': url,
            'isPartOf': {'@id': f'{SITE}/k/#webpage'},
            'potentialAction': {'@type': 'ReadAction', 'target': PLAY}}
    graph = [
        {'@type': 'ItemPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc,
         'inLanguage': 'ar', 'isPartOf': {'@id': f'{SITE}/#website'}, 'breadcrumb': {'@id': url + '#breadcrumb'},
         'mainEntity': {'@id': url + '#book'}},
        {k: v for k, v in book.items() if v is not None},
        {'@type': 'BreadcrumbList', '@id': url + '#breadcrumb', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'إشراقة يومية', 'item': f'{SITE}/'},
            {'@type': 'ListItem', 'position': 2, 'name': 'مكتبة إشراقة', 'item': f'{SITE}/k/'},
            {'@type': 'ListItem', 'position': 3, 'name': b['title'], 'item': url}]},
        org, site]
    s = set_head(t, title, desc, url, b['cover_url'], f'غلاف كتاب {b["title"]}', graph)
    body = (
        f'<div class="book"><img src="{esc(b["cover_url"])}" alt="غلاف كتاب {esc(b["title"])}" width="600" '
        f'height="900" fetchpriority="high"><div><h1>{esc(b["title"])}</h1><div class="meta">{meta_line(b)}</div>'
        f'<p style="font-size:18px">{esc(b["description"])}</p></div></div>'
        f'<div class="cta"><p>اقرأ «{esc(b["title"])}» كاملًا في إشراقة، وناقشه مع ناديك جزءًا جزءًا</p>'
        f'<a class="btn main" href="{READ}">اقرأه في إشراقة</a></div>'
        '<h2>كتب أخرى في مكتبة إشراقة</h2><div class="list">'
        + ''.join(item(x) for x in others_for(b, books)) + '</div>')
    return set_main(s, body)


def index_page(t: str, books: list, org: dict, site: dict) -> str:
    url = f'{SITE}/k/'
    title = 'روائع الكتب: مكتبة إشراقة · إشراقة يومية'
    names = '، و'.join(b['title'] for b in books[:5])
    desc = seo.clip(f'{names}، وغيرها من روائع الكتب: اقرأها في إشراقة يومية وناقشها مع ناديك.', 155)
    graph = [
        {'@type': 'CollectionPage', '@id': url + '#webpage', 'url': url, 'name': title, 'description': desc,
         'inLanguage': 'ar', 'isPartOf': {'@id': f'{SITE}/#website'},
         'mainEntity': {'@type': 'ItemList', 'numberOfItems': len(books), 'itemListElement': [
             {'@type': 'ListItem', 'position': i + 1, 'url': f'{SITE}/k/{SLUGS[b["title"]]}/', 'name': b['title']}
             for i, b in enumerate(books)]}},
        org, site]
    s = set_head(t, title, desc, url, books[0]['cover_url'], 'مكتبة إشراقة', graph)
    body = ('<h1>مكتبة إشراقة</h1><div class="list">' + ''.join(item(b) for b in books) + '</div>'
            '<div class="cta"><p>اقرأ هذه الكتب مع أصحابك في نادي القرّاء</p>'
            f'<a class="btn main" href="{READ}">حمّل إشراقة يومية</a></div>')
    return set_main(s, body)


def main() -> None:
    t_book = TEMPLATE_BOOK.read_text(encoding='utf-8')
    t_index = TEMPLATE_INDEX.read_text(encoding='utf-8')
    org, site = node(t_book, 'Organization'), node(t_book, 'WebSite')
    rows = fetch('books?select=title,author,description,pages,cover_url'
                 '&status=eq.published&language=eq.ar&order=created_at.asc')
    missing = [b['title'] for b in rows if b['title'] not in SLUGS]
    if missing:
        print('no slug, skipped:', ', '.join(missing))
    books = [b for b in rows if b['title'] in SLUGS and b.get('cover_url') and b.get('description')]
    if not books:
        raise SystemExit('no books fetched; nothing written')
    for b in books:
        d = OUT / SLUGS[b['title']]
        d.mkdir(exist_ok=True)
        (d / 'index.html').write_text(book_page(t_book, b, books, org, site), encoding='utf-8')
    TEMPLATE_INDEX.write_text(index_page(t_index, books, org, site), encoding='utf-8')
    n = len(seo.write_sitemap(ROOT))
    seo.write_llms(ROOT)
    print(f'{len(books)} book pages, {n} urls in sitemap')


if __name__ == '__main__':
    main()
