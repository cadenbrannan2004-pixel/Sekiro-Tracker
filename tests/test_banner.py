import base64
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sekiro_tracker import app_settings, server


GIF = base64.b64decode("R0lGODlhAQABAIAAAAAAAP///ywAAAAAAQABAAACAUwAOw==")


class BannerTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        setting = patch.object(app_settings, "SETTINGS_PATH", Path(folder.name) / "settings.json")
        setting.start()
        self.addCleanup(setting.stop)
        self.client = server.app.test_client()

    def test_banner_lifecycle(self):
        self.assertEqual(self.client.get("/api/banner").status_code, 404)
        self.assertEqual(self.client.put("/api/banner", data=GIF, content_type="image/gif").status_code, 204)
        self.client.post("/api/settings", json={"bannerPosition": "72"})
        page = self.client.get("/").data
        self.assertIn(b'data-banner="on"', page)
        self.assertIn(b'data-banner-position="72"', page)
        response = self.client.get("/api/banner")
        self.assertEqual(response.data, GIF)
        self.assertEqual(response.mimetype, "image/gif")
        self.assertEqual(self.client.delete("/api/banner").status_code, 204)
        self.assertNotIn(b'data-banner="on"', self.client.get("/").data)

    def test_rejected_upload_keeps_previous_image(self):
        self.client.put("/api/banner", data=GIF, content_type="image/gif")
        for body, status in [(b"<svg/>", 415), (GIF + bytes(20 * 1024 * 1024), 413)]:
            response = self.client.put("/api/banner", data=body, content_type="image/gif")
            self.assertEqual(response.status_code, status)
        self.assertEqual(self.client.get("/api/banner").data, GIF)
