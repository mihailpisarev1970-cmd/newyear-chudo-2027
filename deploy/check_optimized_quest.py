from pathlib import Path
import re

root = Path(__file__).resolve().parent.parent
html = (root / 'den-rozhdeniya-deda-moroza-main' / 'index.html').read_text(encoding='utf-8')
paths = sorted(set(re.findall(r'/games/ded-moroz-quest/assets/([A-Za-z0-9_.-]+)', html)))
missing = [path for path in paths if not (root / 'den-rozhdeniya-deda-moroza-main' / 'assets' / path).is_file()]
print('assets_referenced', len(paths))
print('missing', missing)
print('data_uris', len(re.findall(r'data:(?:image|video|font)/', html)))
print('html_bytes', len(html.encode('utf-8')))