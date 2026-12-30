import json
import tempfile
import unittest
from pathlib import Path

from scripts.verify_delivery import VIDEO_NAME, verify_delivery


class DeliveryVerifierTests(unittest.TestCase):
    def prepare_fixture(self, root: Path, include_audio=True):
        (root / VIDEO_NAME).write_bytes(b"x" * 1_100_000)
        (root / "contact_sheet.jpg").write_bytes(b"\xff\xd8\xff" + b"x" * 200)
        streams = [{"codec_name": "h264", "width": 1920, "height": 1080}]
        if include_audio:
            streams.append({"codec_name": "aac"})
        (root / "ffprobe.json").write_text(json.dumps({
            "streams": streams,
            "format": {"duration": "15.0", "size": "1100000"},
        }), encoding="utf-8")
        stages = [
            "blender-eevee-next-animation:ok",
            "espeak-ng-narration:ok",
            "human-corrected-subtitles:ok",
            "hyperframes-gsap-overlay:ok",
            "remotion-master:ok",
            "ffmpeg-audio-subtitle-encode-and-1080p-qc:ok",
        ]
        (root / "stage-success.txt").write_text("\n".join(stages) + "\n", encoding="utf-8")

    def test_valid_delivery_creates_all_five_contract_artifacts(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.prepare_fixture(root)
            qc = verify_delivery(root)
            self.assertEqual(qc["technical_status"], "passed")
            self.assertEqual(qc["visual_status"], "requires_human_review")
            for name in (VIDEO_NAME, "metadata.json", "render_log.txt",
                         "qc_report.json", "contact_sheet.jpg"):
                self.assertTrue((root / name).is_file(), name)

    def test_missing_audio_fails_technical_qc(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.prepare_fixture(root, include_audio=False)
            with self.assertRaisesRegex(ValueError, "aac_audio_stream"):
                verify_delivery(root)
            qc = json.loads((root / "qc_report.json").read_text(encoding="utf-8"))
            self.assertEqual(qc["technical_status"], "failed")
            self.assertIn("aac_audio_stream", qc["failed_checks"])


if __name__ == "__main__":
    unittest.main()
