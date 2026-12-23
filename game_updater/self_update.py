"""Finds, downloads and installs newer versions from the GitHub releases.

Each release has the installer (GameUpdater-Setup.exe) attached. An installed copy
updates itself by running the new installer silently, which replaces the files
and starts the app again. A portable copy just points to the release page.
"""

import os
import subprocess
import sys
import tempfile
import urllib.request

from .version import __version__

REPO = "AleonSC/unity-game-updater"
RELEASES_URL = f"https://github.com/{REPO}/releases"
SETUP_NAME = "GameUpdater-Setup.exe"
INSTALL_MARKER = "install.ini"  # written next to the exe by the installer
TIMEOUT = 15  # seconds


def parse_version(text):
    """'v1.0.42' -> (1, 0, 42), or None if it isn't a version number."""
    try:
        return tuple(int(part) for part in text.strip().lstrip("vV").split("."))
    except ValueError:
        return None


def can_update():
    """Whether this is a released build (not running from source)."""
    return getattr(sys, "frozen", False) and parse_version(__version__) is not None


def is_installed():
    """Whether this copy was installed with the installer (so it can update itself)."""
    return os.path.exists(os.path.join(os.path.dirname(sys.executable), INSTALL_MARKER))


def _open(url, method="GET"):
    request = urllib.request.Request(url, method=method, headers={
        "User-Agent": f"GameUpdater/{__version__}"})
    return urllib.request.urlopen(request, timeout=TIMEOUT)


def check():
    """The newest release if it's newer than this one, else None.

    Returns {"version", "page", "setup_url"}. Raises OSError if GitHub can't be reached.

    The website sends /releases/latest on to the newest release's page, whose address
    ends in its version. Unlike the API, that doesn't count towards GitHub's limit on
    checks, which a long list of games can use up.
    """
    with _open(f"{RELEASES_URL}/latest", "HEAD") as response:
        page = response.geturl()
    tag = page.rsplit("/", 1)[-1]
    latest, current = parse_version(tag), parse_version(__version__)
    if latest is None or current is None or latest <= current:
        return None
    return {"version": tag.lstrip("vV"), "page": page,
            "setup_url": f"{RELEASES_URL}/download/{tag}/{SETUP_NAME}"}


def download(update, on_progress=None, should_cancel=None):
    """Download the update's installer to a temporary file and return its path.

    Returns None if cancelled; raises OSError if the download fails.
    """
    path = os.path.join(tempfile.mkdtemp(prefix="gameupdater-update-"), SETUP_NAME)
    with _open(update["setup_url"]) as response, open(path, "wb") as f:
        total = int(response.headers.get("Content-Length") or 0)
        done = 0
        while True:
            if should_cancel and should_cancel():
                return None
            chunk = response.read(256 * 1024)
            if not chunk:
                break
            f.write(chunk)
            done += len(chunk)
            if on_progress and total:
                on_progress(min(1.0, done / total))
    if total and done < total:
        raise OSError("The download was cut short.")
    return path


def install(path):
    """Start the installer silently; the caller should then quit straight away.

    The installer waits for the app to close, replaces it, and starts it again.
    """
    flags = 0
    if sys.platform == "win32":
        flags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    subprocess.Popen([path, "/VERYSILENT", "/SUPPRESSMSGBOXES", "/NORESTART",
                      "/CLOSEAPPLICATIONS"], creationflags=flags, close_fds=True)
