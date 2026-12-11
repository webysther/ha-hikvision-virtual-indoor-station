"""The touch screen of a door station: its device, settings, pictures and text."""

from __future__ import annotations

from dataclasses import replace
from http import HTTPStatus
import io
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

from aiohikvision import (
    PictureRefused,
    ScreenLimits,
    ScreenPicture,
    ScreenProgram,
    ScreenText,
    Setting,
    SettingCapability,
    SettingValue,
    SubModule,
)
from aiohikvision.isapi.wire.faults import DeviceRejected, Unreachable
from freezegun.api import FrozenDateTimeFactory
from homeassistant.components.image import async_get_image
from homeassistant.components.select import ATTR_OPTION, SERVICE_SELECT_OPTION
from homeassistant.components.text import SERVICE_SET_VALUE
from homeassistant.const import (
    ATTR_ENTITY_ID,
    SERVICE_TURN_OFF,
    SERVICE_TURN_ON,
    STATE_OFF,
    STATE_ON,
    STATE_UNAVAILABLE,
    STATE_UNKNOWN,
)
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr, entity_registry as er
from PIL import Image
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
)
from pytest_homeassistant_custom_component.typing import ClientSessionGenerator

from custom_components.hikvision_virtual_indoor_station.config_flow import (
    IndoorStationConfigFlow,
)
from custom_components.hikvision_virtual_indoor_station.const import (
    DOMAIN,
    SETTINGS_INTERVAL,
)
from custom_components.hikvision_virtual_indoor_station.screen import (
    ScreenCopies,
    ScreenState,
    picture_name,
    screen_picture,
)

from .conftest import ALL_SHOWN, DOOR_IP, ENTRY_DATA, INFO, UNIQUE_ID
from .test_options import schema_values

# As a DS-KD8003 with a DS-KD-TDM (V1.0.3) answers: five pictures, a 600x1024 window
LIMITS = ScreenLimits(5, 1_048_576, 600, 1024, 1, (1, 120))
MODULE = SubModule(1, "DS-KD-TDM", online=True, firmware="V1.0.3 build250519")
PICTURES = (
    ScreenPicture(7, "winter.jpg", 120_000),
    ScreenPicture(8, "summer.jpg", 130_000),
)
PROGRAM = ScreenProgram(1, "Pictures", (8,), 5)
TEXT = ScreenText(enabled=False, content="")
SCREEN_SETTINGS = (
    Setting("screen_brightness", "1", SettingCapability("x", minimum=1, maximum=10)),
    Setting("keypad_tone", "1", SettingCapability("keypad_tone")),
    Setting(
        "home_screen",
        "1",
        SettingCapability("x", options=("dial", "contacts", "callButton", "card")),
    ),
    Setting("screen_theme", "1", SettingCapability("x", options=("dark", "light"))),
)
SCREEN_VALUES = {
    ("screen_brightness", "1"): SettingValue("Backlight/brightness", "9"),
    ("keypad_tone", "1"): SettingValue("enableKeypadTone", "true"),
    ("home_screen", "1"): SettingValue("customInterface", "callButton"),
    ("screen_theme", "1"): SettingValue("themeMode", "light"),
}
SELECT = "select.door_station_touch_screen_picture_shown"
IMAGE = "image.door_station_touch_screen_picture_shown"
TEXT_ENTITY = "text.door_station_touch_screen_text"
TEXT_SHOWN = "switch.door_station_touch_screen_show_text"


def _jpeg(width: int, height: int, mode: str = "RGB") -> bytes:
    out = io.BytesIO()
    Image.new(mode, (width, height), "white").save(
        out, "PNG" if mode == "RGBA" else "JPEG"
    )
    return out.getvalue()


@pytest.fixture
def screen(door: MagicMock) -> MagicMock:
    """Mock a door station with a touch screen, two pictures, the second shown."""
    door.read_info.return_value = replace(INFO, sub_modules=(MODULE,))
    door.read_settings.return_value = SCREEN_SETTINGS
    door.read_setting_values.return_value = dict(SCREEN_VALUES)
    state = {"pictures": PICTURES, "program": PROGRAM, "text": TEXT}
    door.screen.limits.return_value = LIMITS
    door.screen.pictures.side_effect = lambda: state["pictures"]
    door.screen.program.side_effect = lambda: state["program"]
    door.screen.text.side_effect = lambda: state["text"]

    async def add(name: str, jpeg: bytes) -> ScreenPicture:
        added = ScreenPicture(11, f"{name}.jpg", len(jpeg))
        state["pictures"] = (*state["pictures"], added)
        return added

    async def show(ids: list[int]) -> None:
        state["program"] = replace(state["program"], pictures=tuple(ids))

    async def remove(picture_id: int) -> None:
        state["pictures"] = tuple(p for p in state["pictures"] if p.id != picture_id)

    async def set_text(*, enabled: bool | None = None, content: str | None = None):
        text = state["text"]
        state["text"] = ScreenText(
            text.enabled if enabled is None else enabled,
            text.content if content is None else content,
        )

    door.screen.add_picture.side_effect = add
    door.screen.show.side_effect = show
    door.screen.remove_picture.side_effect = remove
    door.screen.set_text.side_effect = set_text
    door.screen.state = state  # for the tests that change it
    return door


@pytest.fixture(autouse=True)
def config_dir(hass: HomeAssistant, tmp_path: Path) -> None:
    """Keep the copies of the pictures in a folder of the test's own."""
    hass.config.config_dir = str(tmp_path / "config")


@pytest.fixture
def allowed(hass: HomeAssistant, tmp_path: Path) -> Path:
    """Return a folder Home Assistant may read."""
    hass.config.allowlist_external_dirs = {str(tmp_path)}
    return tmp_path


async def _set_up(hass: HomeAssistant, entry: MockConfigEntry) -> None:
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()


async def _add(
    hass: HomeAssistant, entry: MockConfigEntry, file: Path, **fields: object
) -> None:
    await hass.services.async_call(
        DOMAIN,
        "add_screen_picture",
        {"config_entry_id": entry.entry_id, "file": str(file), **fields},
        blocking=True,
    )


async def test_without_a_touch_screen(
    hass: HomeAssistant,
    device_registry: dr.DeviceRegistry,
    entry: MockConfigEntry,
    door: MagicMock,
    allowed: Path,
) -> None:
    """A door station without a screen has neither its device nor its entities."""
    await _set_up(hass, entry)
    assert len(dr.async_entries_for_config_entry(device_registry, entry.entry_id)) == 1
    assert not hass.states.async_entity_ids("text")
    assert not hass.states.async_entity_ids("select")
    door.screen.pictures.assert_not_called()
    picture = allowed / "welcome.jpg"
    picture.write_bytes(_jpeg(10, 10))
    with pytest.raises(ServiceValidationError) as raised:
        await _add(hass, entry, picture)
    assert raised.value.translation_key == "no_screen"
    with pytest.raises(ServiceValidationError) as raised:
        await hass.services.async_call(
            DOMAIN,
            "remove_screen_picture",
            {"config_entry_id": entry.entry_id, "picture": "winter.jpg"},
            blocking=True,
        )
    assert raised.value.translation_key == "no_screen"


async def test_the_touch_screen_is_a_device(
    hass: HomeAssistant,
    device_registry: dr.DeviceRegistry,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    screen: MagicMock,
) -> None:
    """The screen is a device through the door station's, with its settings."""
    await _set_up(hass, entry)
    door_device = device_registry.async_get_device_by_identifier(
        (DOMAIN, UNIQUE_ID), entry.entry_id
    )
    device = device_registry.async_get_device_by_identifier(
        (DOMAIN, f"{UNIQUE_ID}_screen_1"), entry.entry_id
    )
    assert device.via_device_id == door_device.id
    assert device.model == "DS-KD-TDM"
    assert device.sw_version == "V1.0.3 build250519"
    assert device.name == "Door Station touch screen"
    # Visit opens the page of the door station's sub modules
    assert device.configuration_url == (
        f"https://{DOOR_IP}/doc/index.html#/config/door/subModuleConfig"
    )
    on_screen = {
        entity.entity_id: entity.unique_id
        for entity in er.async_entries_for_device(entity_registry, device.id)
    }
    assert on_screen == {
        "number.door_station_touch_screen_brightness": f"{UNIQUE_ID}_screen_brightness",
        "switch.door_station_touch_screen_key_tone": f"{UNIQUE_ID}_keypad_tone",
        "select.door_station_touch_screen_home_page": f"{UNIQUE_ID}_home_screen",
        "select.door_station_touch_screen_theme": f"{UNIQUE_ID}_screen_theme",
        SELECT: f"{UNIQUE_ID}_screen_picture",
        IMAGE: f"{UNIQUE_ID}_screen_picture",
        TEXT_ENTITY: f"{UNIQUE_ID}_screen_text",
        TEXT_SHOWN: f"{UNIQUE_ID}_screen_text_shown",
    }
    assert hass.states.get("number.door_station_touch_screen_brightness").state == (
        "9.0"
    )
    assert hass.states.get("switch.door_station_touch_screen_key_tone").state == (
        STATE_ON
    )
    assert hass.states.get("select.door_station_touch_screen_home_page").state == (
        "callbutton"
    )
    assert hass.states.get("select.door_station_touch_screen_theme").state == "light"


async def test_the_screen_module_is_the_one_with_settings(
    hass: HomeAssistant,
    device_registry: dr.DeviceRegistry,
    screen: MagicMock,
) -> None:
    """Of several sub modules, the screen is the one whose settings it offers."""
    keypad = SubModule(1, "DS-KD-KP", online=True)
    touch = replace(MODULE, id=2)
    screen.read_info.return_value = replace(INFO, sub_modules=(keypad, touch))
    screen.read_settings.return_value = tuple(
        replace(setting, channel="2") for setting in SCREEN_SETTINGS
    )
    screen.read_setting_values.return_value = {
        (key, "2"): value for (key, _), value in SCREEN_VALUES.items()
    }
    # Both read: the keypad's id would be the screen's by default
    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Door Station",
        unique_id=UNIQUE_ID,
        data=ENTRY_DATA,
        options={**ALL_SHOWN, "read_sub_modules": ["1", "2"]},
        minor_version=IndoorStationConfigFlow.MINOR_VERSION,
    )
    await _set_up(hass, entry)
    assert device_registry.async_get_device_by_identifier(
        (DOMAIN, f"{UNIQUE_ID}_screen_2"), entry.entry_id
    )
    assert not device_registry.async_get_device_by_identifier(
        (DOMAIN, f"{UNIQUE_ID}_screen_1"), entry.entry_id
    )


async def test_a_screen_without_a_module_listed(
    hass: HomeAssistant,
    device_registry: dr.DeviceRegistry,
    entry: MockConfigEntry,
    screen: MagicMock,
) -> None:
    """Pictures without a sub module listed are the door station's entities."""
    screen.read_info.return_value = INFO
    await _set_up(hass, entry)
    assert len(dr.async_entries_for_config_entry(device_registry, entry.entry_id)) == 1
    assert hass.states.get("select.door_station_picture_shown").state == "summer.jpg"
    # Its settings, for a module the door station does not list, are no entities
    assert not hass.states.async_entity_ids("number")


async def test_the_pictures_and_the_text(
    hass: HomeAssistant, entry: MockConfigEntry, screen: MagicMock
) -> None:
    """The picture shown is a choice among those kept; its text, a text and a switch."""
    await _set_up(hass, entry)
    select = hass.states.get(SELECT)
    assert select.state == "summer.jpg"
    assert select.attributes["options"] == ["winter.jpg", "summer.jpg"]
    # Added on the door station's web page: Home Assistant has no copy to show
    assert hass.states.get(IMAGE).state == STATE_UNAVAILABLE
    assert hass.states.get(TEXT_ENTITY).state == ""
    assert hass.states.get(TEXT_SHOWN).state == STATE_OFF

    await hass.services.async_call(
        "select",
        SERVICE_SELECT_OPTION,
        {ATTR_ENTITY_ID: SELECT, ATTR_OPTION: "winter.jpg"},
        blocking=True,
    )
    screen.screen.show.assert_awaited_with([7])
    assert hass.states.get(SELECT).state == "winter.jpg"

    await hass.services.async_call(
        "text",
        SERVICE_SET_VALUE,
        {ATTR_ENTITY_ID: TEXT_ENTITY, "value": "Welcome"},
        blocking=True,
    )
    screen.screen.set_text.assert_awaited_with(enabled=None, content="Welcome")
    assert hass.states.get(TEXT_ENTITY).state == "Welcome"
    await hass.services.async_call(
        "switch", SERVICE_TURN_ON, {ATTR_ENTITY_ID: TEXT_SHOWN}, blocking=True
    )
    assert hass.states.get(TEXT_SHOWN).state == STATE_ON
    await hass.services.async_call(
        "switch", SERVICE_TURN_OFF, {ATTR_ENTITY_ID: TEXT_SHOWN}, blocking=True
    )
    screen.screen.set_text.assert_awaited_with(enabled=False, content=None)
    assert hass.states.get(TEXT_SHOWN).state == STATE_OFF


async def test_what_the_door_station_does_not_say(
    hass: HomeAssistant, entry: MockConfigEntry, screen: MagicMock
) -> None:
    """Without a program nor a text, nothing is shown and the text is unknown."""
    screen.screen.state.update(program=None, text=None)
    await _set_up(hass, entry)
    assert hass.states.get(SELECT).state == STATE_UNKNOWN
    assert hass.states.get(IMAGE).state == STATE_UNAVAILABLE
    assert hass.states.get(TEXT_ENTITY).state == STATE_UNKNOWN
    assert hass.states.get(TEXT_SHOWN).state == STATE_UNKNOWN
    # Asked anyway, the image has nothing to give
    with pytest.raises(HomeAssistantError):
        await async_get_image(hass, IMAGE)


async def test_adding_a_picture(
    hass: HomeAssistant,
    hass_client: ClientSessionGenerator,
    entry: MockConfigEntry,
    screen: MagicMock,
    allowed: Path,
) -> None:
    """A picture is made to fit the screen, added, shown, and seen in Home Assistant."""
    await _set_up(hass, entry)
    picture = allowed / "Front door.png"
    picture.write_bytes(_jpeg(1200, 800, "RGBA"))
    await _add(hass, entry, picture)
    await hass.async_block_till_done()

    name, jpeg = screen.screen.add_picture.await_args.args
    assert name == "Frontdoor"
    with Image.open(io.BytesIO(jpeg)) as sent:
        assert (sent.format, sent.size) == ("JPEG", (600, 400))
    screen.screen.show.assert_awaited_with([11])
    assert hass.states.get(SELECT).state == "Frontdoor.jpg"
    image = hass.states.get(IMAGE)
    assert image.state != STATE_UNAVAILABLE
    client = await hass_client()
    response = await client.get(image.attributes["entity_picture"])
    assert response.status == HTTPStatus.OK
    assert await response.read() == jpeg
    copies = Path(hass.config.path(".storage", DOMAIN, UNIQUE_ID))
    assert [path.name for path in copies.iterdir()] == ["11.jpg"]

    # Shown elsewhere, the picture is the one shown; back, it shows again
    await hass.services.async_call(
        "select",
        SERVICE_SELECT_OPTION,
        {ATTR_ENTITY_ID: SELECT, ATTR_OPTION: "winter.jpg"},
        blocking=True,
    )
    assert hass.states.get(IMAGE).state == STATE_UNAVAILABLE
    await hass.services.async_call(
        DOMAIN,
        "remove_screen_picture",
        {"config_entry_id": entry.entry_id, "picture": "Frontdoor.jpg"},
        blocking=True,
    )
    screen.screen.remove_picture.assert_awaited_with(11)
    assert not list(copies.iterdir())
    assert hass.states.get(SELECT).attributes["options"] == ["winter.jpg", "summer.jpg"]


async def test_adding_a_picture_without_showing_it(
    hass: HomeAssistant, entry: MockConfigEntry, screen: MagicMock, allowed: Path
) -> None:
    """Kept under the name given, and the screen goes on showing its picture."""
    await _set_up(hass, entry)
    picture = allowed / "a.jpg"
    picture.write_bytes(_jpeg(100, 100))
    await _add(hass, entry, picture, name="Welcome!", show=False)
    assert screen.screen.add_picture.await_args.args[0] == "Welcome"
    screen.screen.show.assert_not_called()
    assert "Welcome.jpg" in hass.states.get(SELECT).attributes["options"]
    assert hass.states.get(SELECT).state == "summer.jpg"


async def test_pictures_that_cannot_be_added(
    hass: HomeAssistant,
    entry: MockConfigEntry,
    screen: MagicMock,
    allowed: Path,
    tmp_path_factory: pytest.TempPathFactory,
) -> None:
    """Each refusal says why, and nothing reaches the door station."""
    await _set_up(hass, entry)
    elsewhere = tmp_path_factory.mktemp("elsewhere") / "a.jpg"
    elsewhere.write_bytes(_jpeg(10, 10))
    not_a_picture = allowed / "notes.jpg"
    not_a_picture.write_text("not a picture")
    for file, reason in (
        (elsewhere, "path_not_allowed"),
        (allowed / "missing.jpg", "picture_unreadable"),
        (not_a_picture, "picture_unreadable"),
    ):
        with pytest.raises(ServiceValidationError) as raised:
            await _add(hass, entry, file)
        assert raised.value.translation_key == reason, file
    screen.screen.add_picture.assert_not_called()

    with pytest.raises(ServiceValidationError) as raised:
        await hass.services.async_call(
            DOMAIN,
            "remove_screen_picture",
            {"config_entry_id": entry.entry_id, "picture": "autumn.jpg"},
            blocking=True,
        )
    assert raised.value.translation_key == "unknown_picture"


async def test_a_full_screen(
    hass: HomeAssistant, entry: MockConfigEntry, screen: MagicMock, allowed: Path
) -> None:
    """A screen that keeps as many pictures as it takes takes no more."""
    screen.screen.limits.return_value = replace(LIMITS, max_pictures=2)
    await _set_up(hass, entry)
    picture = allowed / "a.jpg"
    picture.write_bytes(_jpeg(10, 10))
    with pytest.raises(ServiceValidationError) as raised:
        await _add(hass, entry, picture)
    assert raised.value.translation_key == "screen_full"
    assert raised.value.translation_placeholders == {"max": "2"}


async def test_what_the_door_station_refuses(
    hass: HomeAssistant, entry: MockConfigEntry, screen: MagicMock, allowed: Path
) -> None:
    """A refused picture, or a change that fails, says why."""
    await _set_up(hass, entry)
    picture = allowed / "a.jpg"
    picture.write_bytes(_jpeg(10, 10))
    screen.screen.add_picture.side_effect = PictureRefused(
        "refused", 400, "fileNameIncorrect"
    )
    with pytest.raises(HomeAssistantError) as raised:
        await _add(hass, entry, picture)
    assert raised.value.translation_key == "picture_refused"
    assert raised.value.translation_placeholders == {"error": "fileNameIncorrect"}
    screen.screen.add_picture.side_effect = Unreachable("timed out")
    with pytest.raises(HomeAssistantError) as raised:
        await _add(hass, entry, picture)
    assert raised.value.translation_key == "screen_failed"

    rejected = DeviceRejected("badParameters", 400)
    screen.screen.show.side_effect = rejected
    screen.screen.set_text.side_effect = rejected
    screen.screen.remove_picture.side_effect = rejected
    for domain, action, data in (
        (
            "select",
            SERVICE_SELECT_OPTION,
            {ATTR_ENTITY_ID: SELECT, ATTR_OPTION: "winter.jpg"},
        ),
        ("switch", SERVICE_TURN_ON, {ATTR_ENTITY_ID: TEXT_SHOWN}),
        (
            DOMAIN,
            "remove_screen_picture",
            {"config_entry_id": entry.entry_id, "picture": "winter.jpg"},
        ),
    ):
        with pytest.raises(HomeAssistantError) as raised:
            await hass.services.async_call(domain, action, data, blocking=True)
        assert raised.value.translation_key == "screen_failed", action
    assert hass.states.get(SELECT).state == "summer.jpg"


async def test_the_screen_is_read_again(
    hass: HomeAssistant,
    freezer: FrozenDateTimeFactory,
    entry: MockConfigEntry,
    screen: MagicMock,
) -> None:
    """Changes made on the door station show; the entities wait while it is silent."""
    await _set_up(hass, entry)
    screen.screen.state.update(text=ScreenText(enabled=True, content="Hi"))
    freezer.tick(SETTINGS_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(TEXT_ENTITY).state == "Hi"

    screen.screen.pictures.side_effect = Unreachable("timed out")
    freezer.tick(SETTINGS_INTERVAL)
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert hass.states.get(TEXT_ENTITY).state == STATE_UNAVAILABLE
    assert hass.states.get(SELECT).state == STATE_UNAVAILABLE


async def test_the_copies_go_with_the_door_station(
    hass: HomeAssistant, entry: MockConfigEntry, screen: MagicMock, allowed: Path
) -> None:
    """Copies of pictures it no longer keeps are forgotten; all, once it is removed."""
    copies = Path(hass.config.path(".storage", DOMAIN, UNIQUE_ID))
    copies.mkdir(parents=True)
    for name in ("7.jpg", "99.jpg", "notes.jpg"):
        (copies / name).write_bytes(b"copy")
    await _set_up(hass, entry)
    assert sorted(path.name for path in copies.iterdir()) == ["7.jpg"]

    assert await hass.config_entries.async_remove(entry.entry_id)
    await hass.async_block_till_done()
    assert not copies.exists()


async def test_the_copies_of_a_door_station_never_seen(hass: HomeAssistant) -> None:
    """Without a folder there is nothing to keep, and none is made to forget it."""
    copies = ScreenCopies(hass, "never-seen")
    await copies.async_keep({1})
    assert copies.kept == set()
    assert await copies.async_load(1) is None
    await copies.async_remove()
    assert not copies.folder.exists()


def test_the_picture_shown() -> None:
    """The first picture of the program, if the door station keeps it."""
    assert ScreenState(PICTURES, PROGRAM, TEXT).shown == PICTURES[1]
    assert ScreenState(PICTURES, replace(PROGRAM, pictures=()), TEXT).shown is None
    assert ScreenState(PICTURES, replace(PROGRAM, pictures=(3,)), TEXT).shown is None
    assert ScreenState(PICTURES, None, None).shown is None


@pytest.mark.parametrize(
    ("given", "kept"),
    [
        ("Front door.JPEG", "Frontdoor"),
        ("ha-test.jpg", "hatest"),
        ("  ", "picture"),
        ("ção.png", "o"),
        ("x" * 40, "x" * 32),
    ],
)
def test_the_name_of_a_picture(given: str, kept: str) -> None:
    """Letters and digits only, without the extension the door station adds."""
    assert picture_name(given) == kept


def test_a_picture_made_for_the_screen() -> None:
    """Turned as taken, made smaller to fit, and saved lower until it fits."""
    noisy = Image.effect_noise((600, 1024), 100).convert("RGB")
    out = io.BytesIO()
    exif = Image.Exif()
    exif[0x0112] = 6  # taken turned: the picture is shown a quarter turn round
    noisy.save(out, "JPEG", quality=100, exif=exif)
    fitted = screen_picture(out.getvalue(), replace(LIMITS, max_bytes=200_000))
    assert len(fitted) <= 200_000
    with Image.open(io.BytesIO(fitted)) as made:
        assert made.size == (600, 352)  # 1024x600 turned, made to fit 600 wide

    # Without a window, only its size counts
    small = screen_picture(_jpeg(40, 30), replace(LIMITS, width=None))
    with Image.open(io.BytesIO(small)) as made:
        assert made.size == (40, 30)
    with pytest.raises(ValueError, match="larger than 10 bytes"):
        screen_picture(_jpeg(40, 30), replace(LIMITS, max_bytes=10))
    with pytest.raises(ValueError, match="cannot identify"):
        screen_picture(b"not a picture", LIMITS)


async def _keep(hass: HomeAssistant, entry: MockConfigEntry, kept: list[str]) -> None:
    """Keep these sub modules in the options, by id; the others are removed."""
    result = await _sub_modules_step(hass, entry)
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], user_input={"sub_modules": kept}
    )
    await hass.async_block_till_done()
    assert result["type"] is FlowResultType.CREATE_ENTRY


async def _sub_modules_step(
    hass: HomeAssistant, entry: MockConfigEntry
) -> dict[str, Any]:
    """Open the sub modules of the options, last in their menu."""
    result = await hass.config_entries.options.async_init(entry.entry_id)
    assert result["menu_options"][-1] == "sub_modules"
    result = await hass.config_entries.options.async_configure(
        result["flow_id"], {"next_step_id": "sub_modules"}
    )
    return dict(result)


def _listed(result: dict[str, Any]) -> list[tuple[str, str]]:
    """Return the sub modules a form lists: id and label."""
    selector = next(iter(result["data_schema"].schema.values()))
    return [(option["value"], option["label"]) for option in selector.config["options"]]


async def test_the_options_remove_the_touch_screen(
    hass: HomeAssistant,
    device_registry: dr.DeviceRegistry,
    entity_registry: er.EntityRegistry,
    entry: MockConfigEntry,
    screen: MagicMock,
) -> None:
    """Removed, the screen leaves with its entities and is no longer read; kept, back.

    The door station reloads for it.
    """
    await _set_up(hass, entry)
    identifier = (DOMAIN, f"{UNIQUE_ID}_screen_1")
    result = await _sub_modules_step(hass, entry)
    assert _listed(result) == [("1", "DS-KD-TDM (1)")]
    assert schema_values(result["data_schema"].schema) == {"sub_modules": ["1"]}
    hass.config_entries.options.async_abort(result["flow_id"])
    read = screen.screen.limits.call_count

    await _keep(hass, entry, [])

    assert entry.options == {**ALL_SHOWN, "read_sub_modules": []}
    assert screen.read_info.call_count == 2
    assert (
        device_registry.async_get_device_by_identifier(identifier, entry.entry_id)
        is None
    )
    assert entity_registry.async_get(SELECT) is None
    assert hass.states.get("number.door_station_touch_screen_brightness") is None
    # Not read at all: its pictures, nor its settings
    assert screen.screen.limits.call_count == read
    assert not any(
        setting.spec.source == "screen"
        for setting in entry.runtime_data.settings.settings
    )
    # The options still list it, unchecked
    result = await _sub_modules_step(hass, entry)
    assert schema_values(result["data_schema"].schema) == {"sub_modules": []}
    hass.config_entries.options.async_abort(result["flow_id"])

    await _keep(hass, entry, ["1"])

    assert entry.options == ALL_SHOWN
    assert (
        device_registry.async_get_device_by_identifier(identifier, entry.entry_id)
        is not None
    )
    assert hass.states.get(SELECT) is not None


async def test_each_sub_module_is_kept_or_removed(
    hass: HomeAssistant, entry: MockConfigEntry, screen: MagicMock
) -> None:
    """The options list every sub module; removing another keeps the touch screen.

    A keypad listed before the screen, whose settings it does not offer.
    """
    keypad = SubModule(2, "DS-KD-KP", online=True)
    screen.read_info.return_value = replace(INFO, sub_modules=(keypad, MODULE))
    await _set_up(hass, entry)
    result = await _sub_modules_step(hass, entry)
    assert _listed(result) == [("2", "DS-KD-KP (2)"), ("1", "DS-KD-TDM (1)")]
    hass.config_entries.options.async_abort(result["flow_id"])

    await _keep(hass, entry, ["1"])

    assert entry.options == {**ALL_SHOWN, "read_sub_modules": ["1"]}
    assert hass.states.get(SELECT) is not None
    assert hass.states.get("number.door_station_touch_screen_brightness") is not None


async def test_a_sub_module_without_model(
    hass: HomeAssistant, entry: MockConfigEntry, screen: MagicMock
) -> None:
    """One whose model the door station does not say is listed by its id."""
    screen.read_info.return_value = replace(
        INFO, sub_modules=(replace(MODULE, type=""),)
    )
    await _set_up(hass, entry)

    result = await _sub_modules_step(hass, entry)

    assert _listed(result) == [("1", "1")]
