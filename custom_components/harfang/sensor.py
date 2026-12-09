"""Harfang's sensors: unread email, followed senders, today's events and tasks."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorEntityDescription, SensorStateClass
from homeassistant.const import CONF_URL, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
from homeassistant.util import dt as dt_util

from .const import DOMAIN
from .coordinator import HarfangConfigEntry, HarfangCoordinator

# One coordinator reads everything: no parallel updates to limit.
PARALLEL_UPDATES = 0


def _when(text: Any) -> datetime | None:
    # A timestamp sensor needs a time zone: a time without one is not shown rather than failing.
    when = dt_util.parse_datetime(text) if isinstance(text, str) else None
    return when if when is not None and when.tzinfo is not None else None


def _count(key: str) -> Callable[[dict[str, Any]], Any]:
    return lambda d: d.get(key) if isinstance(d.get(key), int) and not isinstance(d.get(key), bool) else None


def _event(d: dict[str, Any]) -> dict[str, Any]:
    ev = d.get("next_event")
    return ev if isinstance(ev, dict) else {}


def _next_event_attrs(d: dict[str, Any]) -> dict[str, Any]:
    ev = _event(d)
    return {k: v for k, v in (("end", ev.get("end")), ("title", ev.get("title"))) if v is not None}


@dataclass(frozen=True, kw_only=True)
class HarfangSensorDescription(SensorEntityDescription):
    """How to read one sensor from Harfang's answer."""

    value_fn: Callable[[dict[str, Any]], Any]
    attrs_fn: Callable[[dict[str, Any]], dict[str, Any]] | None = None


COUNT = {"state_class": SensorStateClass.MEASUREMENT}

SENSORS: tuple[HarfangSensorDescription, ...] = (
    HarfangSensorDescription(
        key="unread",
        translation_key="unread",
        **COUNT,
        value_fn=_count("unread"),
        # Who wrote and the subject are there only if allowed in Harfang.
        attrs_fn=lambda d: {k: d[k] for k in ("accounts", "latest") if d.get(k) is not None},
    ),
    HarfangSensorDescription(
        key="followed_unread",
        translation_key="followed_unread",
        **COUNT,
        value_fn=_count("followed_unread"),
        attrs_fn=lambda d: {"latest": d["followed_latest"]} if isinstance(d.get("followed_latest"), dict) else {},
    ),
    HarfangSensorDescription(key="events_today", translation_key="events_today", **COUNT, value_fn=_count("events_today")),
    HarfangSensorDescription(
        key="next_event",
        translation_key="next_event",
        device_class=SensorDeviceClass.TIMESTAMP,
        value_fn=lambda d: _when(_event(d).get("start")),
        attrs_fn=_next_event_attrs,
    ),
    HarfangSensorDescription(key="tasks_due", translation_key="tasks_due", **COUNT, value_fn=_count("tasks_due")),
    HarfangSensorDescription(key="tasks_late", translation_key="tasks_late", **COUNT, value_fn=_count("tasks_late")),
    HarfangSensorDescription(key="todos_due", translation_key="todos_due", **COUNT, value_fn=_count("todos_due")),
    HarfangSensorDescription(key="nudges", translation_key="nudges", **COUNT, value_fn=_count("nudges")),
    HarfangSensorDescription(
        key="accounts_not_listening",
        translation_key="accounts_not_listening",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_count("accounts_not_listening"),
    ),
    HarfangSensorDescription(
        key="updated",
        translation_key="updated",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: _when(d.get("updated")),
    ),
)


async def async_setup_entry(hass: HomeAssistant, entry: HarfangConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback) -> None:
    """One sensor per figure."""
    coordinator = entry.runtime_data
    async_add_entities(HarfangSensor(coordinator, description) for description in SENSORS)


class HarfangSensor(CoordinatorEntity[HarfangCoordinator], SensorEntity):
    """A figure from Harfang."""

    _attr_has_entity_name = True
    # Who wrote, the subjects and event titles stay out of the recorder: Home Assistant would keep them in its history for good.
    _unrecorded_attributes = frozenset({"accounts", "latest", "title"})
    entity_description: HarfangSensorDescription

    def __init__(self, coordinator: HarfangCoordinator, description: HarfangSensorDescription) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self.entity_description = description
        self._attr_unique_id = f"{entry.entry_id}_{description.key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name="Harfang",
            manufacturer="Harfang",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url=entry.data[CONF_URL],
        )

    @property
    def native_value(self) -> Any:
        return self.entity_description.value_fn(self.coordinator.data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        fn = self.entity_description.attrs_fn
        return fn(self.coordinator.data) if fn else None
