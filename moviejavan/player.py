"""External player selection, mirroring the Windows client's VLC handoff."""

from __future__ import annotations

import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Mapping


@dataclass(frozen=True)
class PlayerChoice:
    kind: str
    command: list[str]


def player_command(
    url: str,
    title: str = "",
    environ: Mapping[str, str] | None = None,
    which: Callable[[str], str | None] | None = None,
) -> PlayerChoice | None:
    """Pick a native player. VLC is preferred to match the Windows client."""
    env = environ if environ is not None else os.environ
    find = which if which is not None else shutil.which

    override = env.get("MOVIEJAVAN_PLAYER")
    if override:
        return PlayerChoice("override", [override, url])

    vlc = find("vlc")
    if vlc:
        command = [vlc, "--video-on-top"]
        if title:
            command.extend(["--meta-title", title])
        command.append(url)
        return PlayerChoice("vlc", command)

    flatpak = find("flatpak")
    if flatpak:
        candidates = (
            Path.home() / ".local/share/flatpak/exports/bin/org.videolan.VLC",
            Path("/var/lib/flatpak/exports/bin/org.videolan.VLC"),
        )
        if any(candidate.exists() for candidate in candidates):
            command = [flatpak, "run", "org.videolan.VLC", "--video-on-top"]
            if title:
                command.extend(["--meta-title", title])
            command.append(url)
            return PlayerChoice("vlc-flatpak", command)

    mpv = find("mpv")
    if mpv:
        return PlayerChoice("mpv", [mpv, "--force-window=yes", "--", url])

    gst_play = find("gst-play-1.0")
    if gst_play:
        return PlayerChoice("gst-play", [gst_play, url])

    xdg_open = find("xdg-open")
    if xdg_open:
        return PlayerChoice("xdg-open", [xdg_open, url])

    return None


def launch(choice: PlayerChoice) -> bool:
    """Start the player without a shell. Returns False when exec fails."""
    try:
        subprocess.Popen(
            choice.command,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        return True
    except OSError:
        return False
