from datetime import datetime, timedelta, timezone
from unittest import TestCase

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