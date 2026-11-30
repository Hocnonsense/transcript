"""Local Chromium sessions for browser-based exports."""

import base64
import hashlib
import os
import subprocess
import sys
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen

from ..tmd import write


def javascript(url: str, integrity: str):
    """Cache a pinned renderer script on first use and return its local path."""
    cache = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache")
    path = cache / "transcript" / urlsplit(url).path.removeprefix("/npm/")
    if path.is_file():
        return path
    with urlopen(url, timeout=60) as response:
        data = response.read()
    digest = base64.b64encode(hashlib.sha384(data).digest()).decode()
    if f"sha384-{digest}" != integrity:
        raise RuntimeError(f"Integrity check failed for {url}")
    path.parent.mkdir(parents=True, exist_ok=True)
    write(path, data.decode("utf-8"))
    return path


@contextmanager
def chromium():
    """Launch Chromium, installing the matching headless shell if missing."""
    try:
        from playwright.sync_api import Error, sync_playwright
    except ModuleNotFoundError as error:
        raise RuntimeError(
            'Browser export requires: pip install "transcript.md[html]"'
        ) from error

    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch()
        except Error as error:
            if "Executable doesn't exist at" not in error.message:
                raise
            command = [sys.executable, "-m", "playwright", "install"]
            subprocess.run(
                [*command, "--only-shell", "chromium"], check=True, stdout=sys.stderr
            )
            browser = playwright.chromium.launch()
        with browser:
            yield browser
