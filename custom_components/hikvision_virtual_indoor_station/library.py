"""The release of aiohikvision this integration needs, checked before any of its names.

Home Assistant runs every integration in one Python process, with one installed
release of each library. When another integration requires another release of
aiohikvision (Hikvision Bridge 0.9.26 and older require 0.1.6) and loads first, Home
Assistant installs that release and Python loads it; installing this integration's
pin afterwards changes the disk only, as Python keeps what it loaded until Home
Assistant restarts, and the next start loads the other integration's release again.
A name this integration imports is then missing, and the error names only that name
("cannot import name 'AlarmServer' from 'aiohikvision'"). The package imports this
module before anything of the library, so the error says instead which release is
loaded, which one this integration needs, and what to do.
"""

from __future__ import annotations

from typing import Final

import aiohikvision
from packaging.version import Version

LIBRARY: Final = "aiohikvision"

LIBRARY_VERSION: Final = "0.2.10"
"""The release manifest.json pins (tests/test_requirements.py keeps them the same)."""

TROUBLESHOOTING_URL: Final = (
    "https://github.com/webysther/ha-hikvision-virtual-indoor-station#troubleshooting"
)
"""The README's Troubleshooting, which says what to do when the release differs."""


class LibraryMismatch(ImportError):
    """The aiohikvision Python loaded is not one this integration can use."""


def is_usable(loaded: str) -> bool:
    """Whether a loaded release has what this integration uses.

    A newer release of the same minor version keeps every name (before 1.0, only a
    minor version of aiohikvision may change its API), so it is usable too: another
    integration may have installed a newer one.
    """
    needed, release = Version(LIBRARY_VERSION), Version(loaded)
    return release >= needed and release.release[:2] == needed.release[:2]


def check_library(loaded: str) -> None:
    """Raise LibraryMismatch, saying what to do, when the loaded release is unusable."""
    if is_usable(loaded):
        return
    msg = (
        f"{LIBRARY} {loaded} is loaded, and this integration needs {LIBRARY_VERSION}: "
        f"another integration installed its own release of {LIBRARY} first "
        "(Hikvision Bridge 0.9.26 and older require 0.1.6), and Home Assistant runs "
        "one release of a library at a time. Update that integration to a release "
        f"that accepts {LIBRARY} {LIBRARY_VERSION}, or disable it, then restart Home "
        f"Assistant: {TROUBLESHOOTING_URL}"
    )
    raise LibraryMismatch(msg)


check_library(aiohikvision.__version__)
