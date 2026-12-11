"""The charts of the visits and the motion of a door station, and its screen's picture.

A chart (as in ha-arpa-piemonte) is drawn when it is asked for, from the visits or the
motion kept (a few kilobytes of SVG, no request to the door). A dashboard asks again
when its state changes, at each visit or detection, and when its access token is
renewed (every 5 minutes): its days move on soon after midnight without a timer of its
own. Its state is when the last visit or detection came.

The door station never gives its pictures back: the picture shown is the copy kept when
Home Assistant added it (ScreenCopies); one added on its web page has none.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime, tzinfo
from typing import Final, Protocol

from homeassistant.components.image import ImageEntity, ImageEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.translation import async_get_translations
from homeassistant.util import dt as dt_util

from . import IndoorStationConfigEntry
from .charts import (
    days_chart,
    first_day,
    hours_chart,
    motion_days_chart,
    motion_hours_chart,
    quarters_since,
    since,
)
from .const import (
    CONF_CHART_DAYS,
    CONF_MOTION_PERIOD,
    DEFAULT_CHART_DAYS,
    DEFAULT_MOTION_PERIOD,
    DOMAIN,
)
from .entity import IndoorStationEntity, ScreenEntity
from .station import IndoorStation
from .visits import Outcome

# The charts are drawn from the visits kept in Home Assistant: nothing to ask the door
PARALLEL_UPDATES = 0

SVG: Final = "image/svg+xml"
"""The type of the charts: Home Assistant serves any image/ type."""
JPEG: Final = "image/jpeg"
"""The type of the touch screen's pictures: the door station takes only JPG."""
OUTCOME_NAMES: Final = (
    f"component.{DOMAIN}.entity.event.doorbell.state_attributes.event_type.state."
)
"""Where the doorbell's events are named, an outcome of a visit by the event it ends
with (``answered``, ``voicemail``, ``missed``, ``rejected``)."""


class History(Protocol):
    """What a chart is drawn from: the visits, or the motion, kept."""

    def async_add_listener(self, listener: Callable[[], None]) -> Callable[[], None]:
        """Call a listener when something is added; return what removes it."""

    def latest(self) -> datetime | None:
        """Return when the last thing kept came; None without any."""


@dataclass(frozen=True, kw_only=True)
class ChartDescription(ImageEntityDescription):
    """A chart of the visits, or of the motion."""

    history_fn: Callable[[IndoorStation], History]
    """What the chart is drawn from."""
    draw_fn: Callable[[IndoorStation, datetime, tzinfo, Mapping[Outcome, str]], str]
    """Draw the chart, at a moment, in a time zone, naming the visits' outcomes."""


VISIT_CHARTS: Final = (
    ChartDescription(
        key="visits_by_hour",
        translation_key="visits_by_hour",
        history_fn=lambda station: station.visits,
        draw_fn=lambda station, now, zone, names: hours_chart(
            since(
                station.visits.recent(),
                first_day(now.date(), chart_days(station.entry)),
                zone,
            ),
            zone,
            names,
        ),
    ),
    ChartDescription(
        key="visits_by_day",
        translation_key="visits_by_day",
        history_fn=lambda station: station.visits,
        draw_fn=lambda station, now, zone, _names: days_chart(
            station.visits.recent(), now.date(), zone, chart_days(station.entry)
        ),
    ),
)
MOTION_CHARTS: Final = (
    ChartDescription(
        key="motion_by_hour",
        translation_key="motion_by_hour",
        history_fn=lambda station: station.motion_log,
        draw_fn=lambda station, now, zone, _names: motion_hours_chart(
            quarters_since(
                station.motion_log.recent(),
                first_day(now.date(), chart_days(station.entry)),
                zone,
            ),
            zone,
            motion_period(station.entry),
        ),
    ),
    ChartDescription(
        key="motion_by_day",
        translation_key="motion_by_day",
        history_fn=lambda station: station.motion_log,
        draw_fn=lambda station, now, zone, _names: motion_days_chart(
            station.motion_log.recent(), now.date(), zone, chart_days(station.entry)
        ),
    ),
)


def chart_days(entry: ConfigEntry) -> int:
    """Return the days the charts cover, today the last (its options)."""
    return int(entry.options.get(CONF_CHART_DAYS, DEFAULT_CHART_DAYS))


def motion_period(entry: ConfigEntry) -> int:
    """Return the hours of the periods the chart of the motion names (its options)."""
    return int(entry.options.get(CONF_MOTION_PERIOD, DEFAULT_MOTION_PERIOD))


async def async_outcome_names(hass: HomeAssistant) -> dict[Outcome, str]:
    """Return the name of each outcome of a visit, in Home Assistant's language.

    As the doorbell names its events: an image is drawn once for every viewer.
    """
    translations = await async_get_translations(
        hass, hass.config.language, "entity", {DOMAIN}
    )
    return {
        outcome: name
        for outcome in Outcome
        if (name := translations.get(f"{OUTCOME_NAMES}{outcome.value}"))
    }


async def async_setup_entry(
    hass: HomeAssistant,
    entry: IndoorStationConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the charts of the visits, and of the motion when it notifies motion."""
    station = entry.runtime_data
    # The entities of the groups its options hide are left out
    async_add_entities = station.adding(async_add_entities)
    charts = VISIT_CHARTS + (MOTION_CHARTS if station.motion is not None else ())
    async_add_entities(ChartImage(hass, station, description) for description in charts)
    if station.screen is not None:
        async_add_entities([ScreenPictureImage(hass, station)])


class ChartImage(IndoorStationEntity, ImageEntity):
    """A chart of the visits, or of the motion, of the door station, as SVG."""

    entity_description: ChartDescription
    _attr_content_type = SVG

    def __init__(
        self,
        hass: HomeAssistant,
        station: IndoorStation,
        description: ChartDescription,
    ) -> None:
        """Create a chart, last changed when the last thing it draws came."""
        IndoorStationEntity.__init__(self, station, description.key)
        ImageEntity.__init__(self, hass)
        self.entity_description = description
        self._history = description.history_fn(station)
        self._attr_image_last_updated = self._history.latest()

    async def async_added_to_hass(self) -> None:
        """Change with each addition: a dashboard then asks for the chart again."""
        await super().async_added_to_hass()
        self.async_on_remove(self._history.async_add_listener(self._added))
        # Its options (the days covered, the motion's periods) draw it otherwise
        self.async_on_remove(self.station.entry.add_update_listener(self._options))

    async def _options(self, _hass: HomeAssistant, _entry: ConfigEntry) -> None:
        self._added()

    @callback
    def _added(self) -> None:
        self._attr_image_last_updated = dt_util.utcnow()
        self.async_write_ha_state()

    async def async_image(self) -> bytes | None:
        """Draw the chart now, in the time zone and the language of Home Assistant."""
        now = dt_util.now()
        zone = dt_util.get_default_time_zone()
        names = await async_outcome_names(self.hass)
        return self.entity_description.draw_fn(self.station, now, zone, names).encode()


class ScreenPictureImage(ScreenEntity, ImageEntity):
    """The picture the touch screen shows, as Home Assistant added it.

    Unavailable while the screen shows a picture without a copy (added on the door
    station's web page), or none.
    """

    _attr_content_type = JPEG

    def __init__(self, hass: HomeAssistant, station: IndoorStation) -> None:
        """Create the image of the picture shown."""
        ScreenEntity.__init__(self, station, "screen_picture")
        ImageEntity.__init__(self, hass)
        self._shown = self._shown_id()
        self._attr_image_last_updated = dt_util.utcnow()

    def _shown_id(self) -> int | None:
        shown = self.screen.data.shown
        return shown.id if shown is not None else None

    @property
    def available(self) -> bool:
        """Available while the picture shown has its copy."""
        return (
            super().available
            and self._shown is not None
            and self._shown in self.station.screen_copies.kept
        )

    @callback
    def _screen_changed(self) -> None:
        """Change when another picture shows: a dashboard then asks for it again."""
        shown = self._shown_id()
        if shown != self._shown:
            self._shown = shown
            self._attr_image_last_updated = dt_util.utcnow()
        self.async_write_ha_state()

    async def async_image(self) -> bytes | None:
        """Return the copy of the picture shown."""
        if self._shown is None:
            return None
        return await self.station.screen_copies.async_load(self._shown)
