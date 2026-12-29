import html
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from .countdown import countdown, new_year_target


class CountdownTests(TestCase):
    def test_moscow_target_in_utc(self):
        self.assertEqual(new_year_target('Europe/Moscow').astimezone(timezone.utc),
                         datetime(2026, 12, 31, 21, tzinfo=timezone.utc))

    def test_remaining_time(self):
        target = new_year_target('Europe/Moscow')
        self.assertEqual(countdown(target, target - timedelta(days=2, hours=3, minutes=4, seconds=5)),
                         (2, 3, 4, 5))

    def test_target_reached(self):
        target = new_year_target('Europe/Moscow')
        self.assertIsNone(countdown(target, target))
        self.assertIsNone(countdown(target, target + timedelta(seconds=1)))
        self.assertEqual(countdown(target, target - timedelta(milliseconds=500)), (0, 0, 0, 1))

    def test_naive_datetime_rejected(self):
        with self.assertRaises(ValueError):
            countdown(datetime(2027, 1, 1))


class AboutPageTests(TestCase):
    def test_about_shows_static_photo_and_congratulations_text(self):
        from nicegui import ui
        from . import main

        rendered: list[str] = []
        real_html = ui.html

        def capture_html(content: str, *args, **kwargs):
            rendered.append(content)
            return real_html(content, *args, **kwargs)

        # Заглушим построение UI, чтобы не поднимать сервер NiceGUI в тесте.
        with patch.object(main, 'layout'), \
             patch.object(ui, 'html', side_effect=capture_html), \
             patch.object(ui, 'column'), \
             patch.object(ui, 'row'), \
             patch.object(ui, 'link'):
            main.about()

        page = '\n'.join(rendered)
        self.assertIn('<img class="about-photo"', page)
        self.assertIn('src="/static/Mikle.webp', page)
        self.assertNotIn('about-video', page)
        self.assertNotIn('sayt.mp4', page)
        self.assertNotIn('sayt-small.mp4', page)

        paragraphs = [
            line.strip() for line in
            Path(main.CONGRATULATIONS_FILE).read_text(encoding='utf-8').splitlines()
            if line.strip()
        ]
        self.assertTrue(paragraphs)
        for line in paragraphs:
            self.assertIn(html.escape(line, quote=True), page)

        static_photo = Path(main.STATIC_DIR) / 'Mikle.webp'
        self.assertTrue(static_photo.is_file(), f'Отсутствует фото: {static_photo}')
