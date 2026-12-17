"""Tests of the check of the aiohikvision release Python loaded."""

from __future__ import annotations

import pytest

from custom_components.hikvision_virtual_indoor_station import library
from custom_components.hikvision_virtual_indoor_station.library import (
    LIBRARY_VERSION,
    TROUBLESHOOTING_URL,
    LibraryMismatch,
    check_library,
    is_usable,
)


def test_the_pin_is_usable() -> None:
    """The pinned release passes the check."""
    assert is_usable(LIBRARY_VERSION)
    check_library(LIBRARY_VERSION)


@pytest.mark.parametrize(
    "loaded", ["0.1.6", "0.2.11", "0.3.0b2", "0.3.0b9", "0.3.0", "0.3.1", "1.0.0"]
)
def test_only_the_pinned_pre_release_is_usable(
    monkeypatch: pytest.MonkeyPatch, loaded: str
) -> None:
    """A pre-release pin takes no other release: names changed between betas.

    The pin is fixed here, so that moving the real one changes no list.
    """
    monkeypatch.setattr(library, "LIBRARY_VERSION", "0.3.0b8")
    assert is_usable("0.3.0b8")
    assert not is_usable(loaded)


@pytest.mark.parametrize(
    ("pinned", "loaded", "usable"),
    [
        ("0.3.0", "0.3.0", True),
        ("0.3.0", "0.3.7", True),
        ("0.3.0", "0.2.99", False),
        ("0.3.0", "0.4.0", False),
        ("0.3.0", "0.3.1b1", False),
        ("0.3.1", "0.3.0", False),
    ],
)
def test_a_final_pin_takes_newer_finals_of_its_minor(
    monkeypatch: pytest.MonkeyPatch, pinned: str, loaded: str, *, usable: bool
) -> None:
    """A final pin takes a newer final release of its minor version, not a beta."""
    monkeypatch.setattr(library, "LIBRARY_VERSION", pinned)
    assert is_usable(loaded) is usable


def test_the_error_says_which_release_and_what_to_do() -> None:
    """Hikvision Bridge 0.9.26 loads aiohikvision 0.1.6: the error says so.

    It is an ImportError, as the missing name would have been: Home Assistant logs
    it as the reason the integration or its flow could not load.
    """
    with pytest.raises(ImportError) as raised:
        check_library("0.1.6")
    assert isinstance(raised.value, LibraryMismatch)
    message = str(raised.value)
    assert (
        f"aiohikvision 0.1.6 is loaded, and this integration needs {LIBRARY_VERSION}"
        in message
    )
    assert "Hikvision Bridge" in message
    assert "restart Home Assistant" in message
    assert message.endswith(TROUBLESHOOTING_URL)
