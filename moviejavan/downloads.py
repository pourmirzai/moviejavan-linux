"""Bounded media download helper for ``type=idm`` links."""

from __future__ import annotations

import shutil
import urllib.request
from pathlib import Path

from .dlink import download_directory, media_host_allowed, safe_filename, unique_destination


class DownloadError(RuntimeError):
    pass


def prepare_destination(title: str, media_url: str) -> Path:
    directory = download_directory()
    directory.mkdir(parents=True, exist_ok=True)
    return unique_destination(directory, safe_filename(title, media_url))


def download_file(
    media_url: str,
    destination: Path,
    user_agent: str,
    *,
    timeout: float = 60.0,
    chunk_size: int = 256 * 1024,
) -> Path:
    """Download to a ``.part`` file and rename atomically on success."""
    temporary = destination.with_name(destination.name + ".part")
    try:
        request = urllib.request.Request(media_url, headers={"User-Agent": user_agent})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            final_url = response.geturl()
            if not media_host_allowed(final_url):
                raise DownloadError("redirected outside the media allow-list")
            with temporary.open("wb") as output:
                shutil.copyfileobj(response, output, length=chunk_size)
        temporary.replace(destination)
        return destination
    except Exception as error:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        if isinstance(error, DownloadError):
            raise
        raise DownloadError("download failed") from error
