"""Parsing and safety checks for MovieJavan ``dlink.html`` handoff URLs."""

from __future__ import annotations

import base64
import urllib.parse
from dataclasses import dataclass
from pathlib import Path

MEDIA_SUFFIXES = ("cloudcdn.site", "downlaodhaa.net", "downloadhaa.net")
DOWNLOAD_DIR_NAME = "MovieJavan"


@dataclass(frozen=True)
class Dlink:
    """One parsed playback/download handoff."""

    kind: str
    media_url: str
    title: str
    params: dict[str, str]


def media_host_allowed(url: str) -> bool:
    """Only the CDN hosts used by the service's signed media links are allowed."""
    try:
        parsed = urllib.parse.urlsplit(url)
    except ValueError:
        return False
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return False
    if parsed.username or parsed.password:
        return False
    host = parsed.hostname.lower()
    return any(host == suffix or host.endswith("." + suffix) for suffix in MEDIA_SUFFIXES)


def decode_pid(raw: str) -> str | None:
    """Decode the Base64 ``pid``; query parsing turns ``+`` into a space."""
    normalized = raw.replace(" ", "+")
    for decoder in (base64.b64decode, base64.urlsafe_b64decode):
        try:
            value = decoder(normalized.encode("ascii")).decode("utf-8")
        except Exception:
            continue
        if value and not any(ord(character) < 0x20 for character in value):
            return value
    return None


def parse_dlink(uri: str) -> Dlink | None:
    """Return a validated handoff, or ``None`` for unrelated navigation."""
    try:
        parsed = urllib.parse.urlsplit(uri)
    except ValueError:
        return None
    if "dlink" not in parsed.path.lower():
        return None
    params = dict(urllib.parse.parse_qsl(parsed.query, keep_blank_values=True))
    kind = (params.get("type") or "").lower()
    if kind not in ("vlc", "idm"):
        return None
    pid = params.get("pid")
    if not pid:
        return None
    media_url = decode_pid(pid)
    if not media_url or not media_host_allowed(media_url):
        return None
    title = params.get("t") or params.get("l") or "moviejavan-video"
    return Dlink(
        kind=kind,
        media_url=media_url,
        title=urllib.parse.unquote_plus(title),
        params=params,
    )


def safe_filename(title: str, media_url: str) -> str:
    """Build a filesystem-safe name while preserving Persian letters."""
    name = " ".join(title.split()).strip() or "moviejavan-video"
    cleaned = []
    for character in name:
        if character.isalnum() or character in " ._-()[]":
            cleaned.append(character)
        else:
            cleaned.append("_")
    name = "".join(cleaned).strip(" ._")[:110] or "moviejavan-video"
    suffix = Path(urllib.parse.urlsplit(media_url).path).suffix
    if not suffix or len(suffix) > 8:
        suffix = ".mp4"
    return name + suffix


def unique_destination(directory: Path, filename: str) -> Path:
    """Avoid overwriting an existing download."""
    candidate = directory / filename
    if not candidate.exists():
        return candidate
    stem = candidate.stem
    suffix = candidate.suffix
    for index in range(1, 1000):
        candidate = directory / f"{stem} ({index}){suffix}"
        if not candidate.exists():
            return candidate
    raise FileExistsError("could not allocate a unique download name")


def download_directory() -> Path:
    return Path.home() / "Downloads" / DOWNLOAD_DIR_NAME
