import unittest

from moviejavan.player import player_command


def which_from(mapping):
    def which(name):
        return mapping.get(name)

    return which


class PlayerTests(unittest.TestCase):
    def test_vlc_is_preferred_with_title(self) -> None:
        choice = player_command(
            "http://sh1.cloudcdn.site/a.mp4",
            "فیلم تست",
            environ={},
            which=which_from({"vlc": "/usr/bin/vlc", "mpv": "/usr/bin/mpv"}),
        )
        self.assertIsNotNone(choice)
        assert choice is not None
        self.assertEqual(choice.kind, "vlc")
        self.assertEqual(choice.command[0], "/usr/bin/vlc")
        self.assertIn("--meta-title", choice.command)
        self.assertIn("فیلم تست", choice.command)

    def test_mpv_and_gstreamer_fallbacks(self) -> None:
        mpv = player_command(
            "http://sh1.cloudcdn.site/a.mp4",
            environ={},
            which=which_from({"mpv": "/usr/bin/mpv"}),
        )
        assert mpv is not None
        self.assertEqual(mpv.kind, "mpv")
        self.assertEqual(mpv.command[-2:], ["--", "http://sh1.cloudcdn.site/a.mp4"])

        gst = player_command(
            "http://sh1.cloudcdn.site/a.mp4",
            environ={},
            which=which_from({"gst-play-1.0": "/usr/bin/gst-play-1.0"}),
        )
        assert gst is not None
        self.assertEqual(gst.kind, "gst-play")

    def test_no_player(self) -> None:
        self.assertIsNone(
            player_command("http://sh1.cloudcdn.site/a.mp4", environ={}, which=lambda _: None)
        )

    def test_environment_override(self) -> None:
        choice = player_command(
            "http://sh1.cloudcdn.site/a.mp4",
            environ={"MOVIEJAVAN_PLAYER": "/opt/player"},
            which=which_from({"vlc": "/usr/bin/vlc"}),
        )
        assert choice is not None
        self.assertEqual(choice.kind, "override")
        self.assertEqual(choice.command, ["/opt/player", "http://sh1.cloudcdn.site/a.mp4"])


if __name__ == "__main__":
    unittest.main()
