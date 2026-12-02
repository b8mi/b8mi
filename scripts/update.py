import json
import os
import random
import re
import textwrap
import time
from datetime import date, datetime, timedelta, timezone
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from xml.sax.saxutils import quoteattr

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
USER = os.environ.get('PROFILE_USER', 'b8mi')
CUSTOM_PROJECT_STYLES = {
    'python-pdf-toolkits': ('Five offline PDF utilities for merging, cropping, compression and conversion.', 'pdf'),
    'snakegame': ('A pixel-style Snake game with grid movement and apple collection.', 'snake'),
    'media_converter': ('Offline audio and video conversion using Python and FFmpeg.', 'media'),
    'mathstools': ('Interactive graphing, geometry, matrices and mathematics tools.', 'math'),
}
PANEL = '#081321'
EDGE = '#254660'
ICE = '#9ce8ff'
BLUE = '#44b9ed'
MUTED = '#9aafc5'
WHITE = '#e2f4ff'
DARK = '#081321'

FONT = {
    'A': ('01110', '10001', '10001', '11111', '10001', '10001', '10001'),
    'B': ('11110', '10001', '10001', '11110', '10001', '10001', '11110'),
    'C': ('01111', '10000', '10000', '10000', '10000', '10000', '01111'),
    'D': ('11110', '10001', '10001', '10001', '10001', '10001', '11110'),
    'E': ('11111', '10000', '10000', '11110', '10000', '10000', '11111'),
    'F': ('11111', '10000', '10000', '11110', '10000', '10000', '10000'),
    'G': ('01111', '10000', '10000', '10111', '10001', '10001', '01111'),
    'H': ('10001', '10001', '10001', '11111', '10001', '10001', '10001'),
    'I': ('111', '010', '010', '010', '010', '010', '111'),
    'J': ('00111', '00010', '00010', '00010', '10010', '10010', '01100'),
    'K': ('10001', '10010', '10100', '11000', '10100', '10010', '10001'),
    'L': ('10000', '10000', '10000', '10000', '10000', '10000', '11111'),
    'M': ('10001', '11011', '10101', '10101', '10001', '10001', '10001'),
    'N': ('10001', '11001', '10101', '10011', '10001', '10001', '10001'),
    'O': ('01110', '10001', '10001', '10001', '10001', '10001', '01110'),
    'P': ('11110', '10001', '10001', '11110', '10000', '10000', '10000'),
    'Q': ('01110', '10001', '10001', '10001', '10101', '10010', '01101'),
    'R': ('11110', '10001', '10001', '11110', '10100', '10010', '10001'),
    'S': ('01111', '10000', '10000', '01110', '00001', '00001', '11110'),
    'T': ('11111', '00100', '00100', '00100', '00100', '00100', '00100'),
    'U': ('10001', '10001', '10001', '10001', '10001', '10001', '01110'),
    'V': ('10001', '10001', '10001', '10001', '10001', '01010', '00100'),
    'W': ('10001', '10001', '10001', '10101', '10101', '10101', '01010'),
    'X': ('10001', '10001', '01010', '00100', '01010', '10001', '10001'),
    'Y': ('10001', '10001', '01010', '00100', '00100', '00100', '00100'),
    'Z': ('11111', '00001', '00010', '00100', '01000', '10000', '11111'),
    '0': ('01110', '10001', '10011', '10101', '11001', '10001', '01110'),
    '1': ('00100', '01100', '00100', '00100', '00100', '00100', '01110'),
    '2': ('01110', '10001', '00001', '00010', '00100', '01000', '11111'),
    '3': ('11110', '00001', '00001', '01110', '00001', '00001', '11110'),
    '4': ('00010', '00110', '01010', '10010', '11111', '00010', '00010'),
    '5': ('11111', '10000', '10000', '11110', '00001', '00001', '11110'),
    '6': ('01110', '10000', '10000', '11110', '10001', '10001', '01110'),
    '7': ('11111', '00001', '00010', '00100', '01000', '01000', '01000'),
    '8': ('01110', '10001', '10001', '01110', '10001', '10001', '01110'),
    '9': ('01110', '10001', '10001', '01111', '00001', '00001', '01110'),
    '/': ('00001', '00010', '00010', '00100', '01000', '01000', '10000'),
    ':': ('000', '010', '010', '000', '010', '010', '000'),
    '.': ('000', '000', '000', '000', '000', '011', '011'),
    ',': ('000', '000', '000', '000', '011', '011', '010'),
    '-': ('00000', '00000', '00000', '11111', '00000', '00000', '00000'),
    '+': ('00000', '00100', '00100', '11111', '00100', '00100', '00000'),
    '>': ('10000', '01000', '00100', '00010', '00100', '01000', '10000'),
    '<': ('00001', '00010', '00100', '01000', '00100', '00010', '00001'),
    '!': ('010', '010', '010', '010', '010', '000', '010'),
    '?': ('01110', '10001', '00001', '00010', '00100', '00000', '00100'),
    '|': ('010', '010', '010', '010', '010', '010', '010'),
    '_': ('00000', '00000', '00000', '00000', '00000', '00000', '11111'),
    '(': ('001', '010', '100', '100', '100', '010', '001'),
    ')': ('100', '010', '001', '001', '001', '010', '100'),
    "'": ('010', '010', '001', '000', '000', '000', '000'),
    ' ': ('000', '000', '000', '000', '000', '000', '000'),
}

ICONS = {
    'pdf': ['001111100', '001222100', '001222111', '001222221', '001212221', '001222221', '001211121', '001222221', '001111111'],
    'beads': ['000111000', '001000100', '010000010', '100000001', '100000001', '100000001', '010000010', '001010100', '000111000'],
    'media': ['111111111', '122222221', '120222221', '120022221', '120002221', '120022221', '120222221', '122222221', '111111111'],
    'math': ['100000001', '100000010', '100000100', '100001000', '111111111', '100100000', '101000000', '110000000', '111111111'],
    'snake': [],
}

FISH_DESIGNS = {
    'orange': {
        'pixels': [
            '...F......',
            'T.TOLO....',
            'TTHOOGgOEW',
            'T.TOOOG...',
            '...FF.....',
        ],
        'colors': {
            'F': '#df7027',
            'T': '#c65b21',
            'O': '#ee8a2f',
            'L': '#ffc66f',
            'H': '#f3a04a',
            'G': '#bd5625',
            'g': '#a94b23',
            'E': '#081321',
            'W': '#fff1d4',
        },
    },
    'blue': {
        'pixels': [
            'T..WBBt...',
            'TTHBBBddEV',
            'T..BBBBt..',
        ],
        'colors': {
            'T': '#145aa6',
            'W': '#a6e5ff',
            'B': '#2d8fe3',
            't': '#164b8a',
            'H': '#62b7f3',
            'd': '#17477f',
            'E': '#071a2d',
            'V': '#effcff',
        },
    },
    'purple': {
        'pixels': [
            '..ppp....',
            'T.PWPP...',
            'TTHPPgPEV',
            'T.PPPPq..',
            '..pppp...',
        ],
        'colors': {
            'p': '#7841b4',
            'T': '#592a91',
            'P': '#9255cf',
            'W': '#d9b3ff',
            'H': '#b17be8',
            'g': '#4d247b',
            'E': '#0c1022',
            'V': '#fff2ff',
            'q': '#53247f',
        },
    },
}


class ContributionParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = []
        self.tooltips = {}
        self.active_tooltip = None
        self.tooltip_text = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag.lower() == 'td' and values.get('data-date'):
            self.cells.append({
                'date': values.get('data-date'),
                'level': int(values.get('data-level', '0') or 0),
                'id': values.get('id'),
                'aria': values.get('aria-label', ''),
                'count': values.get('data-count'),
            })
        if tag.lower() == 'tool-tip' and values.get('for'):
            self.active_tooltip = values['for']
            self.tooltip_text = []

    def handle_data(self, data):
        if self.active_tooltip is not None:
            self.tooltip_text.append(data)

    def handle_endtag(self, tag):
        if tag.lower() == 'tool-tip' and self.active_tooltip is not None:
            self.tooltips[self.active_tooltip] = ' '.join(self.tooltip_text)
            self.active_tooltip = None
            self.tooltip_text = []


def rect(x, y, w, h, color, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{color}" {extra}/>'


def pixel_text(x, y, value, size=10, color=WHITE, extra=''):
    value = str(value).upper()
    scale = size / 7
    advance = 6 * scale
    width = max(0, len(value) * advance - scale)
    if 'text-anchor="end"' in extra:
        x -= width
    elif 'text-anchor="middle"' in extra:
        x -= width / 2
    top = y - 7 * scale
    path = []
    for index, char in enumerate(value):
        glyph = FONT.get(char, FONT[' '])
        for row, pattern in enumerate(glyph):
            for col, bit in enumerate(pattern):
                if bit == '1':
                    px = round(x + index * advance + col * scale, 3)
                    py = round(top + row * scale, 3)
                    sw = round(scale, 3)
                    path.append(f'M{px} {py}h{sw}v{sw}h-{sw}z')
    return f'<path d="{"".join(path)}" fill="{color}" shape-rendering="crispEdges"/>'


def svg(width, height, label, body, css=''):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label={quoteattr(label)}><style>{css}@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>\n'


def write(name, content):
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / name).write_text(content, encoding='utf-8')


def request_json(url, token=None, accept='application/vnd.github+json'):
    headers = {'Accept': accept, 'User-Agent': 'b8mi-pixel-profile'}
    if token:
        headers['Authorization'] = f'Bearer {token}'
        headers['X-GitHub-Api-Version'] = '2022-11-28'
    req = Request(url, headers=headers)
    for attempt in range(4):
        try:
            with urlopen(req, timeout=35) as response:
                return json.load(response)
        except HTTPError as error:
            if error.code not in (403, 429, 500, 502, 503, 504) or attempt == 3:
                raise RuntimeError(f'GitHub API returned HTTP {error.code}: {url}') from error
        except (URLError, TimeoutError):
            if attempt == 3:
                raise
        time.sleep(2 ** attempt)
    raise RuntimeError(f'Could not retrieve {url}')


def request_text(url):
    req = Request(url, headers={'User-Agent': 'Mozilla/5.0 b8mi-pixel-profile'})
    for attempt in range(4):
        try:
            with urlopen(req, timeout=35) as response:
                return response.read().decode('utf-8', 'replace')
        except HTTPError as error:
            if error.code not in (403, 429, 500, 502, 503, 504) or attempt == 3:
                raise RuntimeError(f'GitHub contributions page returned HTTP {error.code}') from error
        except (URLError, TimeoutError):
            if attempt == 3:
                raise
        time.sleep(2 ** attempt)
    raise RuntimeError('Could not retrieve GitHub contribution history')


def parse_contributions(source, min_days=300):
    parser = ContributionParser()
    parser.feed(source)
    if not parser.cells:
        raise RuntimeError('GitHub returned no contribution-day cells. The contribution page format may have changed.')
    counts = {}
    levels = {}
    exact = True
    for cell in parser.cells:
        day = cell['date']
        level = cell['level']
        raw_count = cell.get('count')
        count = int(raw_count) if raw_count and raw_count.isdigit() else None
        tooltip = parser.tooltips.get(cell.get('id'), '') if cell.get('id') else ''
        tooltip = unescape(re.sub(r'<[^>]+>', ' ', tooltip))
        if count is None and tooltip:
            if re.search(r'no contributions', tooltip, re.I):
                count = 0
            else:
                match = re.search(r'([\d,]+)\s+contributions?', tooltip, re.I)
                if match:
                    count = int(match.group(1).replace(',', ''))
        if count is None and cell.get('aria'):
            aria = unescape(cell['aria'])
            if re.search(r'no contributions', aria, re.I):
                count = 0
            else:
                match = re.search(r'([\d,]+)\s+contributions?', aria, re.I)
                if match:
                    count = int(match.group(1).replace(',', ''))
        if count is None:
            if level == 0:
                count = 0
            else:
                exact = False
                count = 1
        counts[day] = count
        levels[day] = level
    if len(counts) < min_days:
        raise RuntimeError(f'GitHub returned only {len(counts)} contribution days; refusing to publish incomplete stats.')
    if not exact:
        raise RuntimeError('Some active contribution days did not include exact tooltip counts; refusing to publish partial totals.')
    return counts, levels


def streaks(days, today):
    best = 0
    run = 0
    previous = None
    for key in sorted(days):
        day = date.fromisoformat(key)
        if day > today:
            continue
        if previous is not None and day != previous + timedelta(days=1):
            run = 0
        run = run + 1 if days[key] > 0 else 0
        best = max(best, run)
        previous = day
    end = today if days.get(today.isoformat(), 0) else today - timedelta(days=1)
    current = 0
    while days.get(end.isoformat(), 0) > 0:
        current += 1
        end -= timedelta(days=1)
    return current, best


def request_graphql(query, variables, token):
    if not token:
        return None
    headers = {
        'Accept': 'application/vnd.github+json',
        'Content-Type': 'application/json',
        'User-Agent': 'b8mi-pixel-profile',
        'Authorization': f'Bearer {token}',
        'X-GitHub-Api-Version': '2022-11-28',
    }
    payload = json.dumps({'query': query, 'variables': variables}).encode('utf-8')
    req = Request('https://api.github.com/graphql', data=payload, headers=headers, method='POST')
    try:
        with urlopen(req, timeout=35) as response:
            result = json.load(response)
        if result.get('errors') or not result.get('data', {}).get('user'):
            return None
        return result['data']['user']['contributionsCollection']
    except Exception:
        return None



def request_graphql_user(query, variables, token):
    if not token:
        return None
    headers = {
        'Accept': 'application/vnd.github+json',
        'Content-Type': 'application/json',
        'User-Agent': 'b8mi-pixel-profile',
        'Authorization': f'Bearer {token}',
        'X-GitHub-Api-Version': '2022-11-28',
    }
    payload = json.dumps({'query': query, 'variables': variables}).encode('utf-8')
    req = Request('https://api.github.com/graphql', data=payload, headers=headers, method='POST')
    try:
        with urlopen(req, timeout=35) as response:
            result = json.load(response)
        if result.get('errors'):
            return None
        return result.get('data', {}).get('user')
    except Exception:
        return None


def normalize_repo(repo):
    if not repo:
        return None
    lang = repo.get('language')
    if isinstance(lang, dict):
        lang = (lang.get('name') or 'Python')
    desc = repo.get('description') or 'Pinned repository.'
    return {
        'name': repo.get('name'),
        'description': desc,
        'language': lang or 'Python',
        'stargazers_count': repo.get('stargazers_count', repo.get('stargazerCount', 0)) or 0,
        'html_url': repo.get('html_url') or repo.get('url') or f'https://github.com/{USER}/{repo.get("name")}',
    }


def choose_icon(repo):
    name = (repo.get('name') or '').casefold()
    if name in CUSTOM_PROJECT_STYLES:
        return CUSTOM_PROJECT_STYLES[name][1]
    text = ' '.join([(repo.get('name') or ''), (repo.get('description') or ''), (repo.get('language') or '')]).casefold()
    if any(k in text for k in ['pdf', 'document', 'merge', 'crop', 'compress']):
        return 'pdf'
    if any(k in text for k in ['math', 'graph', 'matrix', 'geometry', 'calc']):
        return 'math'
    if any(k in text for k in ['snake', 'apple', 'grid']):
        return 'snake'
    return 'media'


def resolve_featured(repo):
    repo = normalize_repo(repo)
    if not repo:
        return None
    style = CUSTOM_PROJECT_STYLES.get((repo.get('name') or '').casefold())
    if style and (not repo.get('description') or repo.get('description') == 'Pinned repository.'):
        repo['description'] = style[0]
    repo['icon'] = choose_icon(repo)
    return repo

def search_count(query, token, accept='application/vnd.github+json', endpoint='issues'):
    url = 'https://api.github.com/search/' + endpoint + '?' + urlencode({'q': query, 'per_page': 1})
    result = request_json(url, token, accept=accept)
    return result.get('total_count')


def fetch():
    token = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
    profile = request_json(f'https://api.github.com/users/{USER}', token)
    repos = []
    page = 1
    while True:
        url = 'https://api.github.com/users/' + USER + '/repos?' + urlencode({'type': 'owner', 'per_page': 100, 'page': page})
        batch = request_json(url, token)
        if not isinstance(batch, list):
            raise RuntimeError('Invalid repository response')
        repos.extend(repo for repo in batch if not repo.get('private', False))
        if len(batch) < 100:
            break
        page += 1

    by_name = {repo['name'].casefold(): repo for repo in repos}

    pinned = []
    pinned_query = "query($login:String!){user(login:$login){pinnedItems(first:6, types:REPOSITORY){nodes{... on Repository{name description stargazerCount url primaryLanguage{name}}}}}}"
    user_data = request_graphql_user(pinned_query, {'login': USER}, token)
    if user_data and user_data.get('pinnedItems'):
        for node in user_data['pinnedItems'].get('nodes', []):
            repo = resolve_featured(node)
            if repo:
                pinned.append(repo)
    if not pinned:
        # fallback to the old preferred repos if GraphQL is unavailable
        fallback_names = ['Python-PDF-Toolkits', 'SnakeGame', 'Media_Converter', 'MathsTools']
        for name in fallback_names:
            repo = by_name.get(name.casefold())
            if repo:
                pinned.append(resolve_featured(repo))

    now = datetime.now(timezone.utc)
    first_day = date(now.year, 1, 1)
    first = first_day.isoformat()
    last = now.date().isoformat()
    days = {}
    levels = {}
    contributions = None
    commits = None
    prs = None
    current = None
    best = None

    query = "query($login:String!, $from:DateTime!, $to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){totalCommitContributions totalPullRequestContributions contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"
    graph_data = request_graphql(query, {
        'login': USER,
        'from': first_day.isoformat() + 'T00:00:00Z',
        'to': last + 'T23:59:59Z',
    }, token)

    if graph_data:
        calendar = graph_data['contributionCalendar']
        days = {day['date']: day['contributionCount'] for week in calendar['weeks'] for day in week['contributionDays']}
        level_map = {'NONE': 0, 'FIRST_QUARTILE': 1, 'SECOND_QUARTILE': 2, 'THIRD_QUARTILE': 3, 'FOURTH_QUARTILE': 4}
        levels = {day['date']: level_map.get(day['contributionLevel'], 0) for week in calendar['weeks'] for day in week['contributionDays']}
        contributions = calendar['totalContributions']
        commits = graph_data.get('totalCommitContributions')
        prs = graph_data.get('totalPullRequestContributions')
    else:
        try:
            html = request_text(f'https://github.com/users/{USER}/contributions?' + urlencode({'from': first, 'to': last}))
            days, levels = parse_contributions(html, min_days=(now.date() - first_day).days + 1)
            days = {key: value for key, value in days.items() if first <= key <= last}
            levels = {key: value for key, value in levels.items() if key in days}
            if len(days) != (now.date() - first_day).days + 1:
                raise RuntimeError("Incomplete contribution year")
            contributions = sum(days.values())
        except Exception:
            days, levels = {}, {}

    if days:
        current, best = streaks(days, now.date())

    if commits is None:
        try:
            commit_query = f'author:{USER} committer-date:{first}..{last}'
            commits = search_count(commit_query, token, 'application/vnd.github.cloak-preview+json', 'commits')
        except Exception:
            commits = None
    if prs is None:
        try:
            pr_query = f'is:pr author:{USER} created:{first}..{last}'
            prs = search_count(pr_query, token)
        except Exception:
            prs = None

    preferred_featured = []
    for name in ['Python-PDF-Toolkits', 'SnakeGame', 'Media_Converter', 'MathsTools']:
        repo = by_name.get(name.casefold())
        if repo:
            preferred_featured.append(resolve_featured(repo))
    if preferred_featured:
        pinned = preferred_featured

    total_stars = sum(repo['stargazers_count'] for repo in repos)
    return {
        'name': profile.get('name') or USER,
        'repos': profile.get('public_repos', len(repos)),
        'stars': total_stars,
        'commits': commits,
        'prs': prs,
        'contributions': contributions,
        'total': sum(days.values()) if days else None,
        'current': current,
        'best': best,
        'days': days,
        'levels': levels,
        'featured': pinned,
        'pinned_count': len(pinned),
        'date': now.date().isoformat(),
        'year': now.year,
        'synced': now.strftime('%Y-%m-%d %H:%M UTC'),
        'cache_version': now.strftime('%Y%m%d%H%M%S'),
    }


def moon(x, y):
    pattern = [
        '001111000',
        '011000000',
        '110000000',
        '110000000',
        '110000000',
        '110000001',
        '111000011',
        '011111110',
        '001111100',
    ]
    parts = []
    for row, line in enumerate(pattern):
        for col, bit in enumerate(line):
            if bit == '1':
                parts.append(rect(x + col * 2, y + row * 2, 2, 2, '#a7e5f5'))
    return ''.join(parts)


def line_points(start, end):
    x1, y1 = start
    x2, y2 = end
    dx = abs(x2 - x1)
    dy = -abs(y2 - y1)
    sx = 1 if x1 < x2 else -1
    sy = 1 if y1 < y2 else -1
    error = dx + dy
    points = []
    while True:
        points.append((x1, y1))
        if x1 == x2 and y1 == y2:
            break
        twice = 2 * error
        if twice >= dy:
            error += dy
            x1 += sx
        if twice <= dx:
            error += dx
            y1 += sy
    return points


def draw_math_icon(parts):
    x0, y0, step = 27, 35, 8
    axis = '#6250c8'
    y_equals_3 = '#4f9fe0'
    y_equals_x = '#76e6ff'

    # Solid coordinate axes.
    for row in range(9):
        parts.append(rect(x0, y0 + row * step, 8, 8, axis))
    for col in range(9):
        parts.append(rect(x0 + col * step, y0 + 8 * step, 8, 8, axis))

    # y = 3: a horizontal line across the graph.
    for col in range(1, 9):
        parts.append(rect(x0 + col * step, y0 + 5 * step, 8, 8, y_equals_3))

    # y = x: a rising, stepped pixel line.
    diagonal = [(1, 7), (2, 6), (3, 5), (4, 4), (5, 3), (6, 2), (7, 1), (8, 0)]
    for col, row in diagonal:
        parts.append(rect(x0 + col * step, y0 + row * step, 8, 8, y_equals_x))


def draw_beads_icon(parts):
    icon_x = 27
    colors = {'1': BLUE, '2': '#205676'}
    parts.append('<g shape-rendering="crispEdges">')
    for row, line in enumerate(ICONS['beads']):
        for col, value in enumerate(line):
            if value != '0':
                parts.append(rect(icon_x + col * 8, 35 + row * 8, 8, 8, colors.get(value, BLUE)))
    parts.append('</g>')

def draw_snake_icon(parts):
    x0, y0, step = 23, 31, 8
    body = BLUE
    shade = '#205676'
    apple = '#ff4d5c'
    cells = [
        (1, 1), (2, 1), (3, 1), (4, 1), (5, 1),
        (1, 2), (1, 3),
        (1, 4), (2, 4), (3, 4), (4, 4),
        (4, 5), (4, 6),
        (1, 7), (2, 7), (3, 7), (4, 7), (5, 7),
    ]
    parts.append('<g shape-rendering="crispEdges">')
    for cx, cy in cells:
        parts.append(rect(x0 + cx * step, y0 + cy * step, 8, 8, body))
        parts.append(rect(x0 + cx * step + 2, y0 + cy * step + 2, 4, 4, shade))
    parts.append(rect(x0 + 7 * step, y0 + 1 * step, 8, 8, apple))
    parts.append(rect(x0 + 7 * step + 2, y0 + 1 * step + 2, 4, 4, '#ff8a92'))
    parts.append(rect(x0 + 5 * step + 5, y0 + 1 * step + 2, 2, 2, '#0b203d'))
    parts.append('</g>')


def draw_fish_sprite(parts, x, y, design, facing='right', scale=1):
    sprite = FISH_DESIGNS[design]
    width = max(len(line) for line in sprite['pixels'])
    for row, line in enumerate(sprite['pixels']):
        for column, pixel in enumerate(line):
            if pixel == '.':
                continue
            draw_column = column if facing == 'right' else width - column - 1
            parts.append(rect(x + draw_column * scale, y + row * scale, scale, scale, sprite['colors'][pixel]))



def fish_showcase():
    parts = [rect(0, 0, 880, 168, '#071321')]
    cards = [
        (10, 'orange', 'ORANGE FISH'),
        (300, 'blue', 'BLUE FISH'),
        (590, 'purple', 'PURPLE FISH'),
    ]
    for x, design, label in cards:
        parts.append(rect(x, 8, 280, 152, PANEL, f'rx="8" stroke="{EDGE}"'))
        parts.append(rect(x + 1, 9, 278, 150, 'none', 'rx="7" stroke="#17344b"'))
        fish_width = max(len(line) for line in FISH_DESIGNS[design]['pixels'])
        fish_height = len(FISH_DESIGNS[design]['pixels'])
        fish_scale = 10
        fish_x = x + (280 - fish_width * fish_scale) // 2
        fish_y = 54 + (50 - fish_height * fish_scale) // 2
        draw_fish_sprite(parts, fish_x, fish_y, design, 'right', fish_scale)
        parts.append(pixel_text(x + 140, 139, label, 10, ICE, 'text-anchor="middle"'))
    write('fish-showcase.svg', svg(880, 168, 'Three distinct shaded pixel-art fish designs in orange, blue and purple', ''.join(parts)))


def room(data):
    rng = random.Random(91)
    fish_rng = random.Random(time.time_ns())
    parts = [rect(0, 0, 220, 112, '#0a1423'), rect(0, 0, 220, 69, '#12263b'), rect(0, 90, 220, 22, '#0a1826')]
    for x in range(0, 220, 11):
        parts.append(rect(x, 0, 1, 90, '#192f45'))
    parts += [rect(5, 6, 210, 60, '#06101e'), rect(8, 9, 204, 54, '#0b203d')]
    parts.append('<g clip-path="url(#window)">')
    for _ in range(82):
        sx = rng.randrange(9, 212)
        sy = rng.randrange(10, 42)
        if 27 <= sx <= 49 and 14 <= sy <= 33:
            continue
        color = rng.choice(['#49718d', '#91d2ef', '#254460'])
        parts.append(rect(sx, sy, 1, 1, color))
    parts.append(moon(28, 14))
    parts.append('<g class="meteor meteor-ltr" shape-rendering="crispEdges">')
    parts += [rect(-6, 2, 2, 1, '#2d5f78'), rect(-5, 2, 1, 1, '#417f9f'), rect(-4, 1, 2, 1, '#5fa8c7'), rect(-2, 1, 2, 1, '#91d8f0'), rect(0, 0, 2, 1, '#d8f7ff'), rect(2, 0, 1, 1, '#ffffff')]
    parts.append('</g>')
    parts.append('<g class="meteor meteor-rtl" shape-rendering="crispEdges">')
    parts += [rect(6, 2, 2, 1, '#2d5f78'), rect(5, 2, 1, 1, '#417f9f'), rect(3, 1, 2, 1, '#5fa8c7'), rect(1, 1, 2, 1, '#91d8f0'), rect(-1, 0, 2, 1, '#d8f7ff'), rect(-2, 0, 1, 1, '#ffffff')]
    parts.append('</g>')
    flicker_css = []
    light_index = 0
    for x in range(8, 212, 9):
        height = rng.randrange(8, 30)
        parts.append(rect(x, 61 - height, 8, height, '#132c47'))
        for yy in range(63 - height, 59, 4):
            for xx in (x + 1, x + 5):
                if rng.random() < 0.55:
                    light_index += 1
                    class_name = f'light{light_index}'
                    delay = rng.randrange(0, 100) / 10
                    duration = rng.randrange(45, 90) / 10
                    dim = rng.choice(['.08', '.16', '.24', '.34'])
                    off_start = rng.randrange(8, 76)
                    off_end = min(99, off_start + rng.randrange(2, 7))
                    flicker_css.append(f'@keyframes {class_name}{{0%,{off_start - 1}%,{off_end + 1}%,100%{{opacity:1}}{off_start}%,{off_end}%{{opacity:{dim}}}}}.{class_name}{{animation:{class_name} {duration}s steps(1) -{delay}s infinite}}')
                    parts.append(rect(xx, yy, 1, 2, rng.choice(['#3e9ec8', '#7de2ff', '#254d6d']), f'class="{class_name}"'))
    parts += [rect(8, 61, 204, 2, '#236080'), '</g>', rect(5, 64, 210, 3, '#3b5970')]
    for y in range(94, 112, 6):
        parts.append(rect(0, y, 220, 1, '#192c40'))
    parts += [rect(19, 79, 182, 4, '#35516a'), rect(19, 83, 182, 2, '#183146'), rect(24, 85, 4, 16, '#243c51'), rect(193, 85, 4, 16, '#243c51'), rect(40, 45, 72, 31, '#385871'), rect(42, 47, 68, 27, '#06121f'), rect(72, 76, 8, 3, '#385871'), rect(65, 78, 22, 1, '#56788c')]
    parts.append(pixel_text(45, 52, '/ TERMINAL', 3.1, ICE))
    labels = ['> REPOSITORIES', '> TOTAL REPO STARS', f'> CONTRIBUTIONS / {data.get("year", "YEAR")}']
    values = [data.get('repos'), data.get('stars'), data.get('contributions')]
    for index, (label, value) in enumerate(zip(labels, values)):
        parts.append(pixel_text(45, 58 + index * 5, label, 2.55, MUTED))
        parts.append(pixel_text(107, 58 + index * 5, '--' if value is None else value, 2.8, ICE, 'text-anchor="end"'))
    parts.append(rect(45, 70, 3, 1, ICE, 'class="blink"'))
    parts += [rect(38, 80, 65, 1, '#7590a4'), rect(116, 77, 7, 2, '#5d7c95'), rect(129, 47, 66, 32, '#51738b'), rect(131, 49, 62, 28, '#123c58'), rect(131, 74, 62, 3, '#24465c')]
    parts.append('<g clip-path="url(#tank)">')
    plants = [
        (135, 66, [(0, 3, 1, 4, '#24545b'), (-1, 2, 1, 2, '#1d4b52'), (1, 1, 1, 2, '#285c60'), (2, 3, 1, 2, '#1e5056')]),
        (141, 67, [(0, 2, 1, 4, '#214e55'), (-1, 1, 1, 2, '#1b454d'), (1, 0, 1, 2, '#285a60')]),
        (182, 66, [(0, 3, 1, 4, '#24545b'), (-1, 2, 1, 2, '#1d4b52'), (1, 1, 1, 2, '#285c60'), (2, 3, 1, 2, '#1e5056')]),
        (188, 67, [(0, 2, 1, 4, '#214e55'), (-1, 1, 1, 2, '#1b454d'), (1, 0, 1, 2, '#285a60')]),
    ]
    for base_x, base_y, pixels in plants:
        for dx, dy, width, height, color in pixels:
            parts.append(rect(base_x + dx, base_y + dy, width, height, color))
    for column in range(60):
        if column in (0, 1, 58, 59):
            height = 4
        elif column < 8 or column > 51:
            height = 3
        else:
            height = fish_rng.choice([2, 2, 2, 3])
        if 17 <= column <= 42 and fish_rng.random() < 0.18:
            height = 3
        top = 74 - height
        color = fish_rng.choice(['#667568', '#718071', '#596b68', '#7a806e'])
        parts.append(rect(132 + column, top, 1, height, color))
        if column % 4 == 0:
            parts.append(rect(132 + column, top, 1, 1, '#92917a'))

    fish_designs = ['orange', 'blue', 'purple']
    fish_starts = [(142, 56), (159, 61), (175, 66)]
    lane_ranges = [(54, 58), (59, 63), (64, 68)]
    fish_css = []
    for index, ((start_x, start_y), design, lane) in enumerate(zip(fish_starts, fish_designs, lane_ranges)):
        route = [(start_x, start_y)]
        for _ in range(5):
            previous = route[-1]
            target_x = max(138, min(184, round(fish_rng.gauss(160, 9))))
            if abs(target_x - previous[0]) < 8:
                target_x = previous[0] + (10 if target_x <= previous[0] else -10)
            target_x = max(138, min(184, target_x))
            target_y = fish_rng.randint(lane[0], lane[1])
            route.append((target_x, target_y))
        route.append((start_x, start_y))
        waits = [fish_rng.randint(5, 12) for _ in range(len(route) - 1)]
        travels = [3 + fish_rng.random() * 1.2 for _ in range(len(route) - 1)]
        total = sum(waits) + sum(travels)
        elapsed = 0.0
        motion_frames = [(0.0, 0, 0)]
        facing_frames = [(0.0, 'right' if route[1][0] >= route[0][0] else 'left')]
        for segment, (current, target) in enumerate(zip(route, route[1:])):
            facing = 'right' if target[0] >= current[0] else 'left'
            facing_frames.append((elapsed, facing))
            elapsed += waits[segment]
            motion_frames.append((elapsed, current[0] - start_x, current[1] - start_y))
            elapsed += travels[segment]
            motion_frames.append((elapsed, target[0] - start_x, target[1] - start_y))
            facing_frames.append((elapsed, facing))
        route_name = f'fish-route-{index}'
        left_name = f'fish-left-{index}'
        right_name = f'fish-right-{index}'
        route_rules = []
        for moment, dx, dy in motion_frames:
            percent = moment / total * 100
            route_rules.append(f'{percent:.4f}%{{transform:translate({dx}px,{dy}px)}}')
        phase = fish_rng.random() * total
        fish_css.append(f'@keyframes {route_name}{{{"".join(route_rules)}}}.fish-{index}{{animation:{route_name} {total:.3f}s linear -{phase:.3f}s infinite}}')
        left_rules = []
        right_rules = []
        for moment, direction in facing_frames:
            percent = moment / total * 100
            left_rules.append(f'{percent:.4f}%{{opacity:{1 if direction == "left" else 0}}}')
            right_rules.append(f'{percent:.4f}%{{opacity:{1 if direction == "right" else 0}}}')
        fish_css.append(f'@keyframes {left_name}{{{"".join(left_rules)}}}.fish-left-{index}{{animation:{left_name} {total:.3f}s steps(1,end) -{phase:.3f}s infinite}}')
        fish_css.append(f'@keyframes {right_name}{{{"".join(right_rules)}}}.fish-right-{index}{{animation:{right_name} {total:.3f}s steps(1,end) -{phase:.3f}s infinite}}')
        parts.append(f'<g class="fish fish-{index}">')
        parts.append(f'<g class="fish-left-{index}" shape-rendering="crispEdges">')
        draw_fish_sprite(parts, start_x, start_y, design, 'left')
        parts.append('</g>')
        parts.append(f'<g class="fish-right-{index}" shape-rendering="crispEdges">')
        draw_fish_sprite(parts, start_x, start_y, design, 'right')
        parts.append('</g></g>')

    for index, y in enumerate([67, 63, 60, 56, 65, 59, 54]):
        parts.append(rect(137 + index * 8, y, 1, 1, '#9fe7f4', f'class="bubble" style="animation-delay:-{index * .6}s"'))
    parts.append('</g>')
    parts += [rect(131, 49, 62, 1, '#78c6e2'), rect(131, 49, 1, 28, '#78c6e2'), rect(129, 77, 66, 2, '#5c8095')]
    parts += [rect(7, 91, 206, 15, '#081321'), pixel_text(12, 101, '3ZM AQUARIUM', 5, ICE), pixel_text(208, 101, 'CODE // EFFICIENT', 3.5, MUTED, 'text-anchor="end"')]
    definitions = '<defs><clipPath id="window"><rect x="8" y="9" width="204" height="54"/></clipPath><clipPath id="tank"><rect x="132" y="50" width="60" height="24"/></clipPath></defs>'
    meteor_css = '@keyframes meteor-ltr{0%{transform:translate(-8px,33px);opacity:0}0.2%{opacity:1}1.1%{transform:translate(38px,21px);opacity:1}2.2%{transform:translate(92px,14px);opacity:1}3.3%{transform:translate(152px,18px);opacity:1}4.6%{transform:translate(228px,34px);opacity:1}4.8%,100%{transform:translate(228px,34px);opacity:0}}@keyframes meteor-rtl{0%{transform:translate(228px,34px);opacity:0}0.2%{opacity:1}1.1%{transform:translate(176px,20px);opacity:1}2.2%{transform:translate(122px,13px);opacity:1}3.3%{transform:translate(62px,17px);opacity:1}4.6%{transform:translate(-8px,32px);opacity:1}4.8%,100%{transform:translate(-8px,32px);opacity:0}}.meteor{opacity:0}.meteor-ltr{animation:meteor-ltr 30s linear 3s infinite}.meteor-rtl{animation:meteor-rtl 30s linear 18s infinite}'
    css = '.blink{animation:cursor 1s steps(1) infinite}.bubble{animation:bubble 4s linear infinite}@keyframes cursor{50%{opacity:0}}@keyframes bubble{to{transform:translateY(-20px);opacity:0}}' + meteor_css + ''.join(flicker_css) + ''.join(fish_css)
    body = definitions + '<g transform="scale(4)" shape-rendering="crispEdges">' + ''.join(parts) + '</g>'
    write('room.svg', svg(880, 448, 'Midnight pixel-art workstation, city skyline and aquarium with moving fish and shooting stars', body, css))


def card(slot_name, repo):
    name = repo.get('name') or 'REPOSITORY'
    description = repo.get('description') or 'Pinned repository.'
    icon = repo.get('icon') or choose_icon(repo)
    parts = [rect(.5, .5, 429, 167, PANEL, f'rx="10" stroke="{EDGE}"'), rect(14, 19, 98, 104, '#0b2b45', 'rx="6"'), rect(15, 20, 96, 102, 'none', 'rx="6" stroke="#275472"')]
    if icon == 'math':
        draw_math_icon(parts)
    elif icon == 'beads':
        draw_beads_icon(parts)
    elif icon == 'snake':
        draw_snake_icon(parts)
    else:
        icon_x = 19 if icon == 'pdf' else 27
        parts.append('<g shape-rendering="crispEdges">')
        for row, line in enumerate(ICONS[icon]):
            for col, value in enumerate(line):
                if value != '0':
                    parts.append(rect(icon_x + col * 8, 35 + row * 8, 8, 8, BLUE if value == '1' else '#205676'))
        parts.append('</g>')
    parts.append(pixel_text(128, 37, name, 13, WHITE))
    for index, line in enumerate(textwrap.wrap(description, width=39)[:4]):
        parts.append(pixel_text(128, 59 + index * 15, line, 8.5, MUTED))
    stars = repo.get('stargazers_count')
    language = (repo.get('language') or 'PYTHON')
    parts.append(pixel_text(18, 148, str(language)[:20], 8.5, ICE))
    parts.append(pixel_text(412, 148, 'STARS: ' + ('--' if stars is None else str(stars)), 8.5, ICE, 'text-anchor="end"'))
    write(slot_name + '.svg', svg(430, 168, name + ' project card with live repository stars', ''.join(parts)))


def intro():
    parts = [pixel_text(440, 28, 'I BUILD SOFTWARE, GAMES AND TOOLS THAT MAKE THINGS A LITTLE EASIER.', 10, WHITE, 'text-anchor="middle"'), pixel_text(440, 49, 'STAR A REPOSITORY IF YOU FIND IT USEFUL.', 9, ICE, 'text-anchor="middle"')]
    write('intro.svg', svg(880, 62, 'Pixel-art introduction', ''.join(parts)))



def projects_heading():
    parts = [pixel_text(24, 24, 'EXAMPLES OF WHAT I DO', 14, ICE), rect(292, 20, 564, 1, EDGE), rect(292, 22, 564, 1, '#18354d')]
    write('projects-heading.svg', svg(880, 34, 'Examples of what I do', ''.join(parts)))


def stats(data):
    def pixel_star(x, y):
        parts = []
        for dx, dy, color in [(0, -2, '#18354d'), (0, 2, '#18354d'), (-2, 0, '#18354d'), (2, 0, '#18354d'), (0, -1, '#438eae'), (0, 1, '#438eae'), (-1, 0, '#438eae'), (1, 0, '#438eae'), (0, 0, '#b9f2ff')]:
            parts.append(rect(x + dx * 2 - 1, y + dy * 2 - 1, 2, 2, color))
        return '<g shape-rendering="crispEdges">' + ''.join(parts) + '</g>'

    parts = [rect(.5, .5, 879, 95, PANEL, f'rx="10" stroke="{EDGE}"')]
    metrics = [
        ('repos', 'REPOSITORIES'),
        ('stars', 'TOTAL GAINED STARS'),
        ('contributions', f'TOTAL CONTRIBUTIONS / {data.get("year", "YEAR")}'),
    ]
    for x in (293, 587):
        parts.append(rect(x, 14, 1, 68, EDGE))
    for index, (key, label) in enumerate(metrics):
        x = (index + .5) * 880 / 3
        value = data.get(key)
        shown = '--' if value is None else value
        parts.append(pixel_text(x, 41, shown, 26, ICE, 'text-anchor="middle"'))
        parts.append(pixel_text(x, 72, label, 9, MUTED, 'text-anchor="middle"'))
    label_half = (len(metrics[1][1]) * 6 - 1) * (9 / 7) / 2
    parts.append(pixel_star(round(440 - label_half - 10), 67))
    parts.append(pixel_star(round(440 + label_half + 10), 67))
    write('stats.svg', svg(880, 96, 'GitHub profile statistics: repositories, total gained stars and yearly contributions', ''.join(parts)))


def update_readme_cache_bust(version):
    readme = ROOT / 'README.md'
    source = readme.read_text(encoding='utf-8')
    source = re.sub(r'(assets/[A-Za-z0-9_.-]+\.svg)(?:\?v=[^" )]+)?', rf'\1?v={version}', source)
    readme.write_text(source, encoding='utf-8')


def write_readme(data):
    version = data.get('cache_version', datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S'))
    featured = data.get('featured', [])[:4]
    lines = [
        '<p align="center">',
        f"  <img src=\"assets/room.svg?v={version}\" width=\"100%\" alt=\"3zm's midnight pixel-art workstation and aquarium\">",
        '</p>', '',
        '<p align="center">',
        f'  <img src="assets/intro.svg?v={version}" width="100%" alt="I build software, games and tools that make things a little easier">',
        '</p>', '',
        '<p align="center">',
        f'  <img src="assets/fish-showcase.svg?v={version}" width="100%" alt="Three distinct pixel-art fish designs in orange, blue and purple">',
        '</p>', '',
        '<p align="center">',
        f'  <img src="assets/stats.svg?v={version}" width="100%" alt="Live GitHub statistics">',
        '</p>', '',
        '<p align="center">',
        f'  <img src="assets/projects-heading.svg?v={version}" width="100%" alt="Examples of what I do">',
        '</p>', '',
        '<p align="center">',
    ]
    for idx, repo in enumerate(featured, start=1):
        href = repo.get('html_url') or f'https://github.com/{USER}/{repo.get("name")}'
        alt = repo.get('name') or f'Pinned repository {idx}'
        lines.append(f'  <a href="{href}"><img src="assets/featured-{idx}.svg?v={version}" width="49%" alt="{alt}"></a>')
    lines += ['</p>', '', '<p align="center">', f'  <a href="https://github.com/{USER}?tab=repositories">View all repositories</a>', '</p>', '']
    (ROOT / 'README.md').write_text('\n'.join(lines), encoding='utf-8')


def render(data):
    room(data)
    intro()
    fish_showcase()
    projects_heading()
    stats(data)
    featured = data.get('featured', [])[:4]
    for idx, repo in enumerate(featured, start=1):
        card(f'featured-{idx}', repo)
    write_readme(data)


def seed_data():
    featured = [
        {'name': 'Python-PDF-Toolkits', 'description': 'Five offline PDF utilities for merging, cropping, compression and conversion.', 'language': 'Python', 'stargazers_count': 24, 'html_url': 'https://github.com/b8mi/Python-PDF-Toolkits', 'icon': 'pdf'},
        {'name': 'SnakeGame', 'description': 'A pixel-style Snake game with grid movement and apple collection.', 'language': 'Python', 'stargazers_count': 8, 'html_url': 'https://github.com/b8mi/SnakeGame', 'icon': 'snake'},
        {'name': 'Media_Converter', 'description': 'Offline audio and video conversion using Python and FFmpeg.', 'language': 'Python', 'stargazers_count': 23, 'html_url': 'https://github.com/b8mi/Media_Converter', 'icon': 'media'},
        {'name': 'MathsTools', 'description': 'Interactive graphing, geometry, matrices and mathematics tools.', 'language': 'Python', 'stargazers_count': 20, 'html_url': 'https://github.com/b8mi/MathsTools', 'icon': 'math'},
    ]
    return {
        'name': USER,
        'repos': 12,
        'stars': 90,
        'commits': None,
        'prs': None,
        'contributions': 273,
        'total': None,
        'current': None,
        'best': None,
        'days': {},
        'levels': {},
        'featured': featured,
        'pinned_count': len(featured),
        'date': '2026-11-26',
        'year': 2026,
        'synced': 'PROFILE SNAPSHOT',
        'cache_version': datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S'),
    }


if __name__ == '__main__':
    import sys
    if '--seed' in sys.argv:
        render(seed_data())
    else:
        live = fetch()
        render(live)
        print(json.dumps({key: live[key] for key in ('repos', 'stars', 'contributions', 'synced')}, indent=2))
