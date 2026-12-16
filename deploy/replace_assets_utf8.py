from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAIRS = [
    ('frontend/main.py', 'C:/Users/User/AppData/Local/Temp/restore-frontend-main.py'),
    ('config/urls.py', 'C:/Users/User/AppData/Local/Temp/restore-config-urls.py'),
    ('accounts/tests.py', 'C:/Users/User/AppData/Local/Temp/restore-accounts-tests.py'),
    ('accounts/templates/accounts/dashboard.html', 'C:/Users/User/AppData/Local/Temp/restore-dashboard.html'),
    ('accounts/templates/accounts/form.html', 'C:/Users/User/AppData/Local/Temp/restore-form.html'),
    ('game/templates/game/quiz_list.html', 'C:/Users/User/AppData/Local/Temp/restore-quiz_list.html'),
    ('game/templates/game/catalog.html', 'C:/Users/User/AppData/Local/Temp/restore-catalog.html'),
    ('game/templates/game/quiz.html', 'C:/Users/User/AppData/Local/Temp/restore-quiz.html'),
    ('game/templates/game/snow_lab.html', 'C:/Users/User/AppData/Local/Temp/restore-snow_lab.html'),
]
REPLACEMENTS = [
    ('Main.png', 'Main.webp'),
    ('tree.jpg', 'tree.webp'),
    ('kids.jpg', 'kids.webp'),
    ('mary.jpg', 'mary.webp'),
    ('fary.jpeg', 'fary.webp'),
    ('sayt.mp4?v=20261208', 'sayt-small.mp4?v=20261210'),
    ('sayt.mp4', 'sayt-small.mp4'),
]


def main() -> None:
    for relative, backup in PAIRS:
        text = Path(backup).read_text(encoding='utf-8')
        for old, new in REPLACEMENTS:
            text = text.replace(old, new)
        if relative == 'config/urls.py':
            text = text.replace("'static/kids.webp').open('rb'), content_type='image/jpeg'",
                                "'static/kids.webp').open('rb'), content_type='image/webp'")
            text = text.replace("'static/mary.webp').open('rb'), content_type='image/jpeg'",
                                "'static/mary.webp').open('rb'), content_type='image/webp'")
        (ROOT / relative).write_text(text, encoding='utf-8', newline='')
        print('updated', relative)


if __name__ == '__main__':
    main()