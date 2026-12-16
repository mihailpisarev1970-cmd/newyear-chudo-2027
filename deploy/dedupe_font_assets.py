"""Deduplicate font files already extracted from the quest page."""
from __future__ import annotations

import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML = ROOT / 'den-rozhdeniya-deda-moroza-main' / 'index.html'
ASSETS = HTML.parent / 'assets'
FONT_URL = re.compile(r'/games/ded-moroz-quest/assets/(font-\d+\.woff)')


def main() -> None:
    html = HTML.read_text(encoding='utf-8')
    seen: dict[str, str] = {}
    replacements: dict[str, str] = {}
    removed: list[Path] = []
    for path in sorted(ASSETS.glob('font-*.woff')):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest in seen:
            replacements[path.name] = seen[digest]
            removed.append(path)
        else:
            seen[digest] = path.name
    for old, new in replacements.items():
        html = html.replace(f'/games/ded-moroz-quest/assets/{old}',
                            f'/games/ded-moroz-quest/assets/{new}')
    for path in removed:
        path.unlink()
    HTML.write_text(html, encoding='utf-8')
    print('Unique fonts:', len(seen), 'Removed duplicates:', len(removed))
    print('HTML size:', HTML.stat().st_size)


if __name__ == '__main__':
    main()