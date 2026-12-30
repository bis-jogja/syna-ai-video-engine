import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

MODULE_PATH = Path(__file__).resolve().parents[1] / "video" / "svd_xt_infer.py"
SPEC = importlib.util.spec_from_file_location("syna_svd_xt_infer", MODULE_PATH)
svd = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(svd)


class SvdXtSafetyTests(unittest.TestCase):
    def test_model_id_is_exact_requested_checkpoint(self):
        self.assertEqual(
            svd.MODEL_ID,
            "stabilityai/stable-video-diffusion-img2vid-xt",
        )

    def test_download_rejects_http(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "HTTPS"):
                svd.download_image("http://huggingface.co/example.png", Path(tmp) / "in.png")

    def test_download_rejects_untrusted_host(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "allowlisted"):
                svd.download_image("https://example.com/image.png", Path(tmp) / "in.png")

    def test_cpu_execution_is_refused_before_model_load(self):
        fake_torch = type("Torch", (), {"cuda": type("Cuda", (), {"is_available": staticmethod(lambda: False)})})
        with patch.dict("sys.modules", {"torch": fake_torch}):
            with self.assertRaisesRegex(RuntimeError, "requires a CUDA GPU"):
                svd.run_inference(Path("missing.png"), Path("out.mp4"))


if __name__ == "__main__":
    unittest.main()
