"""Extract large embedded data: URIs from the static quest page.

The original quest HTML contains fonts and videos encoded as data: URIs.  Those
make the initial HTML several megabytes and delay first paint.  This script
writes the binary payloads next to the HTML and rewrites the URIs to normal,
cacheable asset paths.
"""
from __future__ import annotations

import base64
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'den-rozhdeniya-deda-moroza-main' / 'index.html'
ASSETS = ROOT / 'den-rozhdeniya-deda-moroza-main' / 'assets'
DATA_URI = re.compile(r'data:(?P<mime>[a-z0-9.+-]+/[a-z0-9.+-]+);base64,(?P<payload>[A-Za-z0-9+/=]+)')
ATTR_DATA_URI = re.compile(
    r'(?P<quote>["\'])(?P<before>[^"\']*?)data:(?P<mime>[a-z0-9.+-]+/[a-z0-9.+-]+);base64,'
    r'(?P<payload>[A-Za-z0-9+/=]+)(?P<after>[^"\']*?)(?P=quote)'
)
EXTENSIONS = {'video/mp4': '.mp4', 'font/woff': '.woff', 'font/woff2': '.woff2'}
PREFIXES = {'video/mp4': 'intro', 'font/woff': 'font', 'font/woff2': 'font'}
VIDEO_ATTRIBUTES = (
    'preload="none" playsinline webkit-playsinline '
    'poster="/games/ded-moroz-quest/assets/poster.webp"'
)


def main() -> None:
    html = SOURCE.read_text(encoding='utf-8')
    ASSETS.mkdir(exist_ok=True)
    counters: dict[str, int] = {}
    unique_fonts: dict[str, str] = {}

    def replace(match: re.Match[str]) -> str:
        mime = match.group('mime')
        if mime not in EXTENSIONS:
            return match.group(0)
        payload = match.group('payload')
        if mime.startswith('font/'):
            if payload in unique_fonts:
                return unique_fonts[payload]
            name = f'{PREFIXES[mime]}-{counters.get(mime, 0)}{EXTENSIONS[mime]}'
            unique_fonts[payload] = f'/games/ded-moroz-quest/assets/{name}'
        else:
            name = f'{PREFIXES[mime]}-{counters.get(mime, 0)}{EXTENSIONS[mime]}'
        counters[mime] = counters.get(mime, 0) + 1
        (ASSETS / name).write_bytes(base64.b64decode(payload))
        return f'/games/ded-moroz-quest/assets/{name}'

    def replace_attribute(match: re.Match[str]) -> str:
        mime = match.group('mime')
        if mime not in EXTENSIONS and mime not in {'image/jpeg', 'image/png', 'image/webp'}:
            return match.group(0)
        extension = EXTENSIONS.get(mime, '.jpg' if mime == 'image/jpeg' else '.png')
        prefix = 'embedded'
        name = f'{prefix}-{counters.get(mime, 0)}{extension}'
        counters[mime] = counters.get(mime, 0) + 1
        (ASSETS / name).write_bytes(base64.b64decode(match.group('payload')))
        return (f'{match.group("quote")}{match.group("before")}'
                f'/games/ded-moroz-quest/assets/{name}{match.group("after")}'
                f'{match.group("quote")}')

    html = ATTR_DATA_URI.sub(replace_attribute, html)
    html = DATA_URI.sub(replace, html)
    html = html.replace('poster="/games/ded-moroz-quest/assets/poster-0.jpg"',
                        'poster="/games/ded-moroz-quest/assets/poster-1.jpg"')
    html = re.sub(r'<video id="vIntro"[^>]*>',
                  '<video id="vIntro" preload="none" playsinline webkit-playsinline '
                  'poster="/games/ded-moroz-quest/assets/poster-1.jpg" '
                  'src="/games/ded-moroz-quest/assets/intro-0.mp4">', html)
    html = re.sub(r'<video id="vFinal"[^>]*>',
                  '<video id="vFinal" preload="none" playsinline webkit-playsinline '
                  'poster="/games/ded-moroz-quest/assets/poster-1.jpg" '
                  'src="/games/ded-moroz-quest/assets/intro-1.mp4">', html)
    SOURCE.write_text(html, encoding='utf-8')
    print('Extracted assets:', {key: value for key, value in sorted(counters.items())})
    print('HTML size:', SOURCE.stat().st_size)


if __name__ == '__main__':
    main()