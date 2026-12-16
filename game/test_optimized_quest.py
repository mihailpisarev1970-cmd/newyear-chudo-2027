from django.test import TestCase
from django.urls import reverse

from accounts.models import User


class OptimizedQuestTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='speed',
                                             email='speed@test.local',
                                             password='SpeedTest12345!',
                                             display_name='Speed')
        self.client.force_login(self.user)

    def test_page_and_asset(self):
        page = self.client.get(reverse('ded_moroz_quest'))
        self.assertEqual(page.status_code, 200)
        self.assertLess(len(page.content), 200_000)
        asset = self.client.get(reverse('ded_moroz_asset',
                                        kwargs={'asset_path': 'intro-0.mp4'}))
        self.assertEqual(asset.status_code, 200)
        self.assertEqual(asset['Content-Type'], 'video/mp4')
        self.assertIn('max-age=31536000', asset['Cache-Control'])