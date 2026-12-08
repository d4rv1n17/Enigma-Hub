"""Read the website's public news data as literals, never execute JavaScript."""
import ast
import hashlib
from datetime import date
import json
import re
from urllib.parse import urljoin, urlsplit
from urllib.request import Request, urlopen

SITE = 'https://enigmastudioo.com/'
FEED = SITE + 'src/news.js'
PUBLISHER = 'Enigma Studio'
MAX_BYTES = 1024 * 1024
FIELDS = ('name', 'tag', 'title', 'body', 'url', 'date')
TOKEN = re.compile(r'''\s+|//[^\n]*|/\*[\s\S]*?\*/|'(?:\\[\s\S]|[^'\\\r\n])*'|"(?:\\[\s\S]|[^"\\\r\n])*"|[{}\[\]:,]|[A-Za-z_$][\w$]*|-?\d+(?:\.\d+)?''')
PREFIX = re.compile(r'\s*(?:(?://[^\n]*|/\*[\s\S]*?\*/)\s*)*window\.ENIGMA_NEWS\s*=\s*')
DESCRIPTION = {
    'en': 'Studio stories from our website, plus product releases from GitHub.',
    'ru': 'Новости студии с нашего сайта и релизы приложений с GitHub.',
    'ro': 'Noutățile studioului de pe site și versiunile aplicațiilor de pe GitHub.',
    'de': 'Studio-Neuigkeiten von unserer Website und App-Versionen von GitHub.',
    'es': 'Noticias del estudio desde nuestra web y versiones de GitHub.',
    'fr': 'Actualités du studio depuis notre site et versions sur GitHub.',
}
READ = {'en': 'Read story', 'ru': 'Читать новость', 'ro': 'Citește știrea',
        'de': 'Nachricht lesen', 'es': 'Leer noticia', 'fr': 'Lire l’actualité'}
LABELS = {
    'en': ('All', 'Studio', 'Releases', 'Latest story', 'More to discover', 'No stories in this view yet.'),
    'ru': ('Все', 'Студия', 'Релизы', 'Главная новость', 'Ещё интересное', 'В этом разделе пока нет публикаций.'),
    'ro': ('Toate', 'Studio', 'Versiuni', 'Știrea principală', 'Mai multe de descoperit', 'Nu există încă știri în această secțiune.'),
    'de': ('Alle', 'Studio', 'Versionen', 'Aktuelle Nachricht', 'Mehr entdecken', 'Hier gibt es noch keine Beiträge.'),
    'es': ('Todas', 'Estudio', 'Versiones', 'Última noticia', 'Más por descubrir', 'Todavía no hay noticias aquí.'),
    'fr': ('Tout', 'Studio', 'Versions', 'À la une', 'À découvrir aussi', 'Aucune actualité dans cette rubrique.'),
}
ART = {
    'assets/app/control-banner-1280.webp': 'control.webp',
    'assets/app/cube-banner-1280.webp': 'cube.webp',
    'assets/app/disk-banner-1280.webp': 'disk.webp',
    'assets/app/hub-banner-1280.webp': 'hub.webp',
    'assets/art/game-banner-1280.webp': 'games.webp',
    'assets/art/studio-banner-1280.webp': 'studio.webp',
    'assets/art/studio-desk-1280.webp': 'desk.webp',
    'assets/lastsignal/banner-1280.webp': 'last-signal.webp',
    'assets/twins/banner-1280.webp': 'twins.webp',
}


def artwork(row):
    known = ART.get(row.get('image', ''))
    if known:
        return known
    product = row.get('product_id') or {'Enigma Cube': 'cube', 'Enigma Disk': 'disk', 'Enigma Control': 'control', 'Enigma Hub': 'hub'}.get(row.get('name'))
    return product + '.webp' if product in ('cube', 'disk', 'control', 'hub') else 'studio.webp'


def sorted_news(rows):
    return sorted(rows, key=lambda row: (row['date'], row.get('source') == 'website', row['tag']), reverse=True)


def news_id(row):
    identity = ('website' if row.get('source') == 'website' else 'github') + ':' + row['name'] + ':' + str(row.get('tag') or row.get('url') or row['title'])
    return hashlib.sha256(identity.encode('utf-8')).hexdigest()


def subscription(row):
    product = row.get('product_id')
    if product in ('hub', 'cube', 'disk', 'control'):
        return product
    return {'Enigma Hub': 'hub', 'Enigma Cube': 'cube', 'Enigma Disk': 'disk', 'Enigma Control': 'control'}.get(row['name'], 'studio')


def allowed_url(url):
    try:
        parsed = urlsplit(url)
        return (parsed.scheme == 'https' and not parsed.username and not parsed.password
                and parsed.port in (None, 443)
                and (parsed.hostname in ('enigmastudioo.com', 'www.enigmastudioo.com')
                     or (parsed.hostname == 'github.com' and parsed.path.startswith('/d4rv1n17/'))))
    except (ValueError, TypeError):
        return False


def _object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('Duplicate news field')
        result[key] = value
    return result


def parse_literal(source):
    """Only the site's assignment of arrays, objects and string literals is allowed.

    Comments, unquoted property names and trailing commas are data syntax.
    Functions, expressions, additional assignments and executable suffixes fail.
    """
    if len(source) > MAX_BYTES:
        raise ValueError('Website news is too large')
    prefix = PREFIX.match(source)
    if not prefix:
        raise ValueError('Unexpected website news format')
    body = source[prefix.end():].strip().removesuffix(';').rstrip()
    tokens, position, depth = [], 0, 0
    while position < len(body):
        match = TOKEN.match(body, position)
        if not match:
            raise ValueError('Unsupported website news syntax')
        token = match.group()
        position = match.end()
        if token.isspace() or token.startswith(('//', '/*')):
            continue
        if token[0] in "'\"":
            # The token grammar permits only a quoted literal; literal_eval
            # cannot execute calls or access Python names, modules or objects.
            try:
                token = json.dumps(ast.literal_eval(token), ensure_ascii=False)
            except (ValueError, SyntaxError) as error:
                raise ValueError('Invalid news string') from error
        elif re.fullmatch(r'[A-Za-z_$][\w$]*', token):
            if token not in ('true', 'false', 'null'):
                if not re.match(r'\s*(?:(?://[^\n]*|/\*[\s\S]*?\*/)\s*)*:', body[position:]):
                    raise ValueError('Only literal news values are allowed')
                token = json.dumps(token)
        if token in ('[', '{'):
            depth += 1
            if depth > 32:
                raise ValueError('Website news is too deeply nested')
        elif token in (']', '}'):
            depth -= 1
        tokens.append(token)
        if len(tokens) > 50000:
            raise ValueError('Too many news fields')
    tokens = [token for i, token in enumerate(tokens)
              if not (token == ',' and i + 1 < len(tokens) and tokens[i + 1] in (']', '}'))]
    try:
        result = json.loads(''.join(tokens), object_pairs_hook=_object)
    except (ValueError, RecursionError) as error:
        raise ValueError('Invalid website news data') from error
    if not isinstance(result, list) or len(result) > 200:
        raise ValueError('Unexpected website news list')
    return result


def translations(value):
    if not isinstance(value, dict):
        return {}
    return {key: text for key, text in value.items()
            if key in ('en', 'ru', 'ro', 'uk', 'de', 'es', 'fr')
            and isinstance(text, str) and 0 < len(text) <= 20000 and '\x00' not in text}


def localize(row, language):
    row = dict(row)
    for field, key in (('title', 'titles'), ('body', 'bodies')):
        values = translations(row.get(key))
        row[field] = values.get(language) or values.get('en') or row.get(field, '')
    return row


def website_rows(source):
    rows, seen = [], set()
    posts = parse_literal(source)
    for post in posts:
        if not isinstance(post, dict):
            continue
        identity, published = post.get('id'), post.get('date')
        titles, bodies = translations(post.get('title')), translations(post.get('text'))
        if not isinstance(identity, str) or not re.fullmatch('[a-z0-9-]{1,100}', identity) or identity in seen:
            continue
        if not isinstance(published, str) or not re.fullmatch(r'\d{4}-\d{2}(?:-\d{2})?', published):
            continue
        try:
            date.fromisoformat(published + '-01' if len(published) == 7 else published)
        except ValueError:
            continue
        if not titles.get('en') or not bodies.get('en'):
            continue
        link = post.get('link')
        if not isinstance(link, str):
            continue
        url = urljoin(SITE, link)
        if not allowed_url(url):
            continue
        seen.add(identity)
        rows.append(dict(name=PUBLISHER, tag=identity, source='website', date=published, url=url,
                         title=titles['en'], body=bodies['en'], titles=titles, bodies=bodies,
                         image=post.get('image') if isinstance(post.get('image'), str) and post['image'] in ART else '',
                         product_id=post.get('tag') if post.get('tag') in ('cube', 'disk', 'control', 'hub') else ''))
    if posts and not rows:
        raise ValueError('Website contains no valid news entries')
    return sorted(rows, key=lambda row: row['date'], reverse=True)[:50]


def fetch_website(version):
    request = Request(FEED, headers={'User-Agent': 'EnigmaHub/' + version,
                                    'Accept': 'text/javascript, application/javascript, text/plain',
                                    'Cache-Control': 'no-cache'})
    with urlopen(request, timeout=8) as response:
        address = response.geturl()
        if not allowed_url(address) or urlsplit(address).hostname == 'github.com':
            raise ValueError('Unexpected website news redirect')
        content = response.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise ValueError('Website news is too large')
    return website_rows(content.decode('utf-8-sig'))


def valid_cached_row(row):
    return (isinstance(row, dict) and all(isinstance(row.get(key), str) for key in FIELDS)
            and allowed_url(row['url']))
