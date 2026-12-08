"""Tests of the check of the aiohikvision release Python loaded."""

from __future__ import annotations

import pytest

from custom_components.hikvision_virtual_indoor_station.library import (
    LIBRARY_VERSION,
    TROUBLESHOOTING_URL,
    LibraryMismatch,
    check_library,
    is_usable,
)


@pytest.mark.parametrize("loaded", [LIBRARY_VERSION, "0.2.99"])
def test_the_pin_and_newer_releases_of_its_minor_are_usable(loaded: str) -> None:
    """The pin, and a newer release of its minor version, pass the check."""
    assert is_usable(loaded)
    check_library(loaded)


@pytest.mark.parametrize("loaded", ["0.1.6", "0.2.5", "0.3.0", "1.0.0"])
def test_another_release_is_not_usable(loaded: str) -> None:
    """An older release, or another minor version, is not."""
    assert not is_usable(loaded)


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
