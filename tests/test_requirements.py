"""Tests of what the integration requires, against what it uses and what it tells.

Home Assistant installs a requirement only when the installed version does not match
it: a range whose lowest release lacked what the integration called left that release
in place, and the integration failed to set up (2026.12.6b1 called read_voip_first,
of aiohikvision 0.2.4, with 0.2.3 installed). aiohikvision is pinned, so the tests
run on the release users get; these keep the pin, the tests and the changelog in
step.
"""

from __future__ import annotations

from importlib.metadata import requires, version
import json
from pathlib import Path
import re

from packaging.requirements import Requirement
from packaging.version import Version

from custom_components.hikvision_virtual_indoor_station.library import LIBRARY_VERSION

ROOT = Path(__file__).parent.parent
MANIFEST = (
    ROOT / "custom_components" / "hikvision_virtual_indoor_station" / "manifest.json"
)
REQUIREMENTS_TEST = ROOT / "requirements_test.txt"
CHANGELOG = ROOT / "CHANGELOG.md"
LIBRARY = "aiohikvision"

# How the changelog tells the release a change needs ("Requires aiohikvision 0.2.4.",
# "Requires aiohikvision 0.3.0b8"): a final release or a pre-release
REQUIRES_LIBRARY = re.compile(rf"Requires {LIBRARY} (\d+\.\d+\.\d+(?:(?:a|b|rc)\d+)?)")


def manifest_requirements() -> dict[str, Requirement]:
    """Read the manifest's requirements, by name."""
    lines = json.loads(MANIFEST.read_text())["requirements"]
    return {(r := Requirement(line)).name: r for line in lines}


def pinned_release(requirement: Requirement) -> Version:
    """Give the one release a requirement pins (`==`)."""
    (spec,) = requirement.specifier
    assert spec.operator == "==", f"{requirement} is not pinned"
    return Version(spec.version)


def test_the_tests_require_what_the_manifest_does() -> None:
    """requirements_test.txt holds each requirement of the manifest, as it is."""
    tested = {
        line.strip()
        for line in REQUIREMENTS_TEST.read_text().splitlines()
        if line.strip() and not line.startswith("#")
    }
    for requirement in json.loads(MANIFEST.read_text())["requirements"]:
        assert requirement in tested


def test_the_tests_run_on_the_pinned_library() -> None:
    """The installed aiohikvision is the release users get."""
    pinned = pinned_release(manifest_requirements()[LIBRARY])
    assert Version(version(LIBRARY)) == pinned


def test_aiosipua_at_the_library_s_pin() -> None:
    """Require aiosipua at the version aiohikvision's [sip] extra pins.

    Home Assistant checks no extras: an aiohikvision installed without [sip] would
    leave aiosipua out.
    """
    pins = [
        Requirement(line)
        for line in requires(LIBRARY) or []
        if line.startswith("aiosipua") and "sip" in line
    ]
    assert pins
    assert manifest_requirements()["aiosipua"].specifier == pins[0].specifier


def test_no_change_needs_a_library_newer_than_the_pin() -> None:
    """Each "Requires aiohikvision X" of the changelog is the pin or older."""
    pinned = pinned_release(manifest_requirements()[LIBRARY])
    needed = [Version(v) for v in REQUIRES_LIBRARY.findall(CHANGELOG.read_text())]
    assert needed
    assert max(needed) <= pinned, f"the changelog requires {max(needed)}"


def test_the_check_needs_the_pinned_library() -> None:
    """The release library.py tells and checks is the one the manifest pins."""
    pinned = pinned_release(manifest_requirements()[LIBRARY])
    assert Version(LIBRARY_VERSION) == pinned


def test_the_changelog_names_pre_releases_whole() -> None:
    """A beta the changelog requires is read as that beta, not as its final release."""
    text = "Requires aiohikvision 0.3.0b8. Requires aiohikvision 0.2.4."
    assert REQUIRES_LIBRARY.findall(text) == ["0.3.0b8", "0.2.4"]
