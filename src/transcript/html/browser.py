"""Local Chromium sessions for browser-based exports."""

import subprocess
import sys
from contextlib import contextmanager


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
