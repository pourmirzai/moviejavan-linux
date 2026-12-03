import tempfile
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

from moviejavan.downloads import DownloadError, download_file


class FakeResponse:
    def __init__(self, payload: bytes, final_url: str) -> None:
        self.payload = payload
        self.final_url = final_url

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def geturl(self) -> str:
        return self.final_url

    def read(self, size: int = -1):
        if size == -1 or size >= len(self.payload):
            payload = self.payload
            self.payload = b""
            return payload
        chunk = self.payload[:size]
        self.payload = self.payload[size:]
        return chunk

    def __iter__(self):
        return iter(lambda: self.read(65536) or None, None)


class DownloadTests(unittest.TestCase):
    def test_writes_and_renames_atomically(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "film.mp4"
            fake = FakeResponse(b"video-bytes", "http://sh1.cloudcdn.site/a.mp4")
            with mock.patch.object(urllib.request, "urlopen", return_value=fake):
                result = download_file(
                    "http://sh1.cloudcdn.site/a.mp4", destination, "UA"
                )
            self.assertEqual(result, destination)
            self.assertEqual(destination.read_bytes(), b"video-bytes")
            self.assertFalse(destination.with_name("film.mp4.part").exists())

    def test_rejects_redirect_outside_allow_list_and_cleans_part(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "film.mp4"
            fake = FakeResponse(b"evil", "http://evil.example/a.mp4")
            with mock.patch.object(urllib.request, "urlopen", return_value=fake):
                with self.assertRaises(DownloadError):
                    download_file("http://sh1.cloudcdn.site/a.mp4", destination, "UA")
            self.assertFalse(destination.exists())
            self.assertFalse(destination.with_name("film.mp4.part").exists())

    def test_transport_failure_cleans_part(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "film.mp4"
            with mock.patch.object(
                urllib.request,
                "urlopen",
                side_effect=OSError("boom"),
            ):
                with self.assertRaises(DownloadError):
                    download_file("http://sh1.cloudcdn.site/a.mp4", destination, "UA")
            self.assertFalse(destination.with_name("film.mp4.part").exists())


if __name__ == "__main__":
    unittest.main()
