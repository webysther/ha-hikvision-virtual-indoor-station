"""The touch screen of a door station (a DS-KD-TDM): its pictures, and their copies.

The door station keeps a few JPG pictures for its screen saver and shows one at a
time (aiohikvision's ``Screen``); it never gives them back. ScreenCoordinator follows
which it keeps, which it shows and the text over them, every few minutes. The pictures
Home Assistant adds are kept here too (ScreenCopies), so that the one shown can be
seen.
"""

from __future__ import annotations

from dataclasses import dataclass
import io
import logging
from pathlib import Path
import re
import shutil
from typing import TYPE_CHECKING, Final

from aiohikvision import (
    DoorStation,
    ScreenLimits,
    ScreenPicture,
    ScreenProgram,
    ScreenText,
)
from homeassistant.helpers.storage import STORAGE_DIR
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from PIL import (
    Image,
    ImageOps,
)  # Pillow comes with Home Assistant (its own requirement)

from .const import DOMAIN, SETTINGS_INTERVAL
from .coordinator import reading

if TYPE_CHECKING:
    from homeassistant.config_entries import ConfigEntry
    from homeassistant.core import HomeAssistant

_POLLING = logging.getLogger(f"{__package__}.coordinator.polling")

# The JPEG quality a picture is first saved at, as the door station's web page saves it
# (0.92); lowered by QUALITY_STEP until the picture fits the door station's limit.
FIRST_QUALITY: Final = 92
LOWEST_QUALITY: Final = 40
QUALITY_STEP: Final = 8
# The characters of a picture's name: a DS-KD8003 refused "ha-test" and took "hatest";
# its names are at most 32 characters.
NAME_LENGTH: Final = 32
DEFAULT_NAME: Final = "picture"
# The length of the text over the pictures: a DS-KD8003's CustomText capabilities
# (content, 1 to 64 characters).
TEXT_LENGTH: Final = 64


@dataclass(frozen=True, slots=True)
class ScreenState:
    """What the door station keeps for its screen, what it shows, and its text."""

    pictures: tuple[ScreenPicture, ...]
    program: ScreenProgram | None
    text: ScreenText | None

    @property
    def shown(self) -> ScreenPicture | None:
        """Return the picture shown first, if the door station keeps it."""
        first = (
            self.program.pictures[0] if self.program and self.program.pictures else None
        )
        return next((picture for picture in self.pictures if picture.id == first), None)

    def named(self, name: str) -> ScreenPicture | None:
        """Return the picture with this name, as the door station lists it."""
        return next(
            (picture for picture in self.pictures if picture.name == name), None
        )


class ScreenCoordinator(DataUpdateCoordinator[ScreenState]):
    """Read which pictures the door station keeps for its screen, and which it shows."""

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        door: DoorStation,
        limits: ScreenLimits,
    ) -> None:
        """Follow the screen of one door station; what it takes is read once."""
        super().__init__(
            hass,
            _POLLING,
            config_entry=entry,
            name=f"{DOMAIN} {entry.title} screen",
            update_interval=SETTINGS_INTERVAL,
        )
        self.door = door
        self.limits = limits

    async def _async_update_data(self) -> ScreenState:
        """Read the pictures, the program and the text again."""
        with reading():
            return await read_screen(self.door)


async def read_screen(door: DoorStation) -> ScreenState:
    """Read what the screen of a door station keeps and shows."""
    return ScreenState(
        await door.screen.pictures(),
        await door.screen.program(),
        await door.screen.text(),
    )


class ScreenCopies:
    """The pictures Home Assistant added to a door station's screen, by their id.

    In Home Assistant's storage, one folder per door station: the door station does not
    give its pictures back, and a picture added on its web page has no copy.
    """

    def __init__(self, hass: HomeAssistant, unique_id: str) -> None:
        """Keep the copies of one door station."""
        self.hass = hass
        self.folder = Path(hass.config.path(STORAGE_DIR, DOMAIN, unique_id))
        # The pictures that have a copy, known after async_keep (at setup)
        self.kept: set[int] = set()

    def _path(self, picture_id: int) -> Path:
        return self.folder / f"{picture_id}.jpg"

    async def async_save(self, picture_id: int, jpeg: bytes) -> None:
        """Keep the copy of a picture just added."""

        def save() -> None:
            self.folder.mkdir(parents=True, exist_ok=True)
            self._path(picture_id).write_bytes(jpeg)

        await self.hass.async_add_executor_job(save)
        self.kept.add(picture_id)

    async def async_load(self, picture_id: int) -> bytes | None:
        """Return the copy of a picture; None when Home Assistant did not add it."""
        path = self._path(picture_id)
        return await self.hass.async_add_executor_job(
            lambda: path.read_bytes() if path.is_file() else None
        )

    async def async_keep(self, picture_ids: set[int]) -> None:
        """Forget the copies of the pictures the door station no longer keeps."""

        def prune() -> set[int]:
            kept: set[int] = set()
            if not self.folder.is_dir():
                return kept
            for path in self.folder.glob("*.jpg"):
                if path.stem.isdigit() and int(path.stem) in picture_ids:
                    kept.add(int(path.stem))
                else:
                    path.unlink(missing_ok=True)
            return kept

        self.kept = await self.hass.async_add_executor_job(prune)

    async def async_remove(self) -> None:
        """Forget every copy: the door station is removed."""
        await self.hass.async_add_executor_job(
            lambda: shutil.rmtree(self.folder, ignore_errors=True)
        )
        self.kept = set()


def picture_name(name: str) -> str:
    """Return a name the door station takes: letters and digits, no extension."""
    stem = re.sub(r"\.[A-Za-z0-9]+$", "", name.strip())
    kept = re.sub(r"[^A-Za-z0-9]", "", stem)[:NAME_LENGTH]
    return kept or DEFAULT_NAME


def screen_picture(data: bytes, limits: ScreenLimits) -> bytes:
    """Return a picture as the door station takes it: a JPG within its window and size.

    Turned as its camera took it, made smaller (never larger) to fit the window, and
    saved at a lower quality until it fits. Raises ValueError for a file Pillow cannot
    read, or one that does not fit even at the lowest quality. Runs in the executor.
    """
    try:
        with Image.open(io.BytesIO(data)) as opened:
            picture = ImageOps.exif_transpose(opened).convert("RGB")
    except (OSError, Image.DecompressionBombError) as err:
        raise ValueError(str(err)) from err
    if limits.width and limits.height:
        picture.thumbnail((limits.width, limits.height))
    for quality in range(FIRST_QUALITY, LOWEST_QUALITY - 1, -QUALITY_STEP):
        out = io.BytesIO()
        picture.save(out, "JPEG", quality=quality)
        if out.tell() <= limits.max_bytes:
            return out.getvalue()
    msg = f"larger than {limits.max_bytes} bytes even at quality {LOWEST_QUALITY}"
    raise ValueError(msg)
