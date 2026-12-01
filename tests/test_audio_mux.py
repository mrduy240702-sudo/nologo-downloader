import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

import app


class AudioMuxTests(unittest.TestCase):
    def test_mux_preserves_video_stream_and_copies_audio_when_supported(self):
        with tempfile.TemporaryDirectory() as directory:
            video = Path(directory) / "video.mp4"
            audio = Path(directory) / "music.mp3"
            video.write_bytes(b"video")
            audio.write_bytes(b"audio")

            def fake_run(command, **kwargs):
                Path(command[-1]).write_bytes(b"muxed")
                return Mock(returncode=0, stdout="", stderr="")

            with patch.object(app.shutil, "which", return_value="/usr/bin/ffmpeg"), \
                 patch.object(app.subprocess, "run", side_effect=fake_run) as run, \
                 patch.object(app, "has_audio_stream", return_value=True):
                output = app.mux_external_audio(video, audio)

            self.assertEqual(output.read_bytes(), b"muxed")
            command = run.call_args.args[0]
            self.assertIn("-c:v", command)
            self.assertIn("copy", command)
            self.assertIn("-c:a", command)
            self.assertEqual(command[command.index("-c:a") + 1], "copy")

    def test_mux_retries_with_aac_when_audio_copy_is_not_mp4_compatible(self):
        with tempfile.TemporaryDirectory() as directory:
            video = Path(directory) / "video.mp4"
            audio = Path(directory) / "music.bin"
            video.write_bytes(b"video")
            audio.write_bytes(b"audio")
            calls = []

            def fake_run(command, **kwargs):
                calls.append(command)
                if len(calls) == 1:
                    return Mock(returncode=1, stdout="", stderr="unsupported codec")
                Path(command[-1]).write_bytes(b"muxed")
                return Mock(returncode=0, stdout="", stderr="")

            with patch.object(app.shutil, "which", return_value="/usr/bin/ffmpeg"), \
                 patch.object(app.subprocess, "run", side_effect=fake_run), \
                 patch.object(app, "has_audio_stream", return_value=True):
                output = app.mux_external_audio(video, audio)

            self.assertEqual(len(calls), 2)
            self.assertEqual(calls[1][calls[1].index("-c:a") + 1], "aac")
            self.assertEqual(output.read_bytes(), b"muxed")

    def test_missing_ffmpeg_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            video = Path(directory) / "video.mp4"
            audio = Path(directory) / "music.mp3"
            with patch.object(app.shutil, "which", return_value=None):
                with self.assertRaisesRegex(RuntimeError, "thiếu FFmpeg"):
                    app.mux_external_audio(video, audio)


if __name__ == "__main__":
    unittest.main()
