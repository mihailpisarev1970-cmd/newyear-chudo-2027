from pathlib import Path
import re

root = Path(__file__).resolve().parent.parent
html = (root / 'den-rozhdeniya-deda-moroza-main' / 'index.html').read_text(encoding='utf-8')
fonts = sorted(set(re.findall(r'/games/ded-moroz-quest/assets/(font-\d+\.woff)', html)))
print('fonts', fonts)
for font in fonts:
    for match in re.finditer(r'@font-face\{font-family:([^;]+);src:url\([^)]*' + re.escape(font) + r'\)[^}]*\}', html):
        print(font, match.group(1), 'size', len(match.group(0)))