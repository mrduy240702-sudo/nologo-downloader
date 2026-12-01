import unittest

from app import audio_volume_is_audible, health, tiktok_format_selector


class StableReleaseTests(unittest.TestCase):
    def test_health_reports_v6_4_and_runtime_tools(self):
        payload = health()
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["service"], "NoLogo Downloader")
        self.assertEqual(payload["version"], "6.4")
        self.assertIn("ffmpeg", payload)
        self.assertIn("ffprobe", payload)
        self.assertIn("yt_dlp", payload)

    def test_default_video_download_does_not_force_h264(self):
        selector = tiktok_format_selector("best")
        self.assertIn("bestvideo*[vcodec^=avc1]+bestaudio", selector)
        self.assertIn("bestvideo*+bestaudio", selector)
        self.assertIn("best[acodec!=none]", selector)
        self.assertIn("acodec!=none", selector)

    def test_all_tiktok_quality_fallbacks_require_audio(self):
        for quality in ("2160", "1440", "1080", "720", "480"):
            selector = tiktok_format_selector(quality)
            self.assertIn("bestaudio", selector)
            self.assertIn("[vcodec^=avc1]", selector)
            self.assertIn("[height<=%s]" % quality, selector)
            self.assertIn("[acodec!=none]", selector)


    def test_silent_audio_detection_uses_decoded_volume(self):
        self.assertTrue(audio_volume_is_audible("mean_volume: -18.4 dB"))
        self.assertFalse(audio_volume_is_audible("mean_volume: -inf dB"))
        self.assertFalse(audio_volume_is_audible("mean_volume: -72.0 dB"))
        self.assertFalse(audio_volume_is_audible("no volume report"))

    def test_resolution_caps_include_2k_and_4k(self):
        self.assertIn("height<=2160", tiktok_format_selector("2160"))
        self.assertIn("height<=1440", tiktok_format_selector("1440"))
        self.assertIn("height<=1080", tiktok_format_selector("1080"))


if __name__ == "__main__":
    unittest.main()


class KhoCuaTuiCorsTests(unittest.TestCase):
    def test_only_kho_cua_tui_pages_origin_is_allowed(self):
        from app import app, KHO_CUA_TUI_ORIGINS
        from fastapi.middleware.cors import CORSMiddleware

        self.assertEqual(KHO_CUA_TUI_ORIGINS, [
            "https://mrduy240702-sudo.github.io"
        ])
        middleware = next(
            item for item in app.user_middleware if item.cls is CORSMiddleware
        )
        self.assertEqual(middleware.kwargs["allow_origins"], KHO_CUA_TUI_ORIGINS)
        self.assertFalse(middleware.kwargs["allow_credentials"])
        self.assertIn("POST", middleware.kwargs["allow_methods"])
        self.assertIn("Content-Disposition", middleware.kwargs["expose_headers"])
        self.assertIn("X-NoLogo-Saved-Assets", middleware.kwargs["expose_headers"])


if __name__ == "__main__":
    unittest.main()
