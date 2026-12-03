import base64
import tempfile
import unittest
from pathlib import Path

from moviejavan.dlink import (
    decode_pid,
    media_host_allowed,
    parse_dlink,
    safe_filename,
    unique_destination,
)


def handoff(media_url: str, kind: str = "vlc", label: str = "1080P+زیرنویس") -> str:
    pid = base64.b64encode(media_url.encode("utf-8")).decode("ascii")
    return (
        "https://windowsapps.website/dlink.html"
        f"?type={kind}&vt=m&t=Dead+Eyes&l={label}&pid={pid}"
    )


class DlinkTests(unittest.TestCase):
    def test_parses_vlc_handoff_and_title(self) -> None:
        target = parse_dlink(
            handoff("http://sh20.cloudcdn.site/jsd/vi.mp4?md5=x&expires=1")
        )
        self.assertIsNotNone(target)
        assert target is not None
        self.assertEqual(target.kind, "vlc")
        self.assertEqual(target.title, "Dead Eyes")
        self.assertIn("sh20.cloudcdn.site", target.media_url)

    def test_parses_idm_handoff(self) -> None:
        target = parse_dlink(handoff("https://dl1.downloadhaa.net/a.mkv", kind="idm"))
        self.assertIsNotNone(target)
        assert target is not None
        self.assertEqual(target.kind, "idm")

    def test_rejects_wrong_type_host_or_path(self) -> None:
        self.assertIsNone(parse_dlink("https://windowsapps.website/playstore/"))
        self.assertIsNone(parse_dlink(handoff("http://evil.example/a.mp4")))
        self.assertIsNone(parse_dlink(handoff("http://sh1.cloudcdn.site/a.mp4", "other")))

    def test_media_host_allow_list(self) -> None:
        self.assertTrue(media_host_allowed("http://sh14.cloudcdn.site/a.mp4"))
        self.assertTrue(media_host_allowed("https://dl20bt.downloadhaa.net/a.mp4"))
        self.assertFalse(media_host_allowed("https://cloudcdn.site.evil.example/a.mp4"))
        self.assertFalse(media_host_allowed("ftp://sh1.cloudcdn.site/a.mp4"))
        self.assertFalse(media_host_allowed("https://user:pass@sh1.cloudcdn.site/a.mp4"))

    def test_decode_pid_handles_query_space(self) -> None:
        raw = base64.b64encode(b"http://sh1.cloudcdn.site/a.mp4?x=1").decode("ascii")
        self.assertEqual(decode_pid(raw.replace("+", " ")), "http://sh1.cloudcdn.site/a.mp4?x=1")

    def test_safe_filename_strips_traversal_and_keeps_persian(self) -> None:
        name = safe_filename("../../فیلم: تست/خطر", "http://sh1.cloudcdn.site/a.mkv")
        self.assertTrue(name.endswith(".mkv"))
        self.assertNotIn("/", name)
        self.assertNotIn("..", name)
        self.assertIn("فیلم", name)

    def test_unique_destination_appends_counter(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            original = root / "film.mp4"
            original.write_bytes(b"x")
            self.assertEqual(unique_destination(root, "film.mp4").name, "film (1).mp4")


if __name__ == "__main__":
    unittest.main()
