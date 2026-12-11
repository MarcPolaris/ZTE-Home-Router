"""Device tracker platform for ZTE Router (LAN devices)."""
from __future__ import annotations

import ipaddress
import logging
from typing import Any

from homeassistant.components.device_tracker import ScannerEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, KEY_TOPOLOGY
from .coordinator import ZTEDataUpdateCoordinator
from .entity import build_client_device_info

_LOGGER = logging.getLogger(__name__)


def _is_ip_address(value: str) -> bool:
    try:
        ipaddress.ip_address(value)
    except ValueError:
        return False
    return True


def _is_mesh_controller(coordinator: ZTEDataUpdateCoordinator) -> bool:
    """True when this entry's router is the mesh controller.

    In a mesh every node's LAN list contains the whole network, but only
    the controller carries the user-set device names (DevName). HA 2026.12
    forces scanner unique_id = MAC, so slave nodes building trackers for
    the same MACs would steal registry ownership and degrade the display
    names. Trackers are therefore built once, by the controller only.

    The topology endpoint only ever reports the controller's IP, so the
    comparison is IP-only: when the entry was configured with a hostname
    (or anything else that is not a literal IP) there is nothing reliable
    to compare against and the node builds its own trackers, instead of
    silently producing none.
    """
    topo = (coordinator.data or {}).get(KEY_TOPOLOGY) or {}
    ctrl_ip = str(((topo.get("controller") or {}).get("ip") or "")).strip()
    if not ctrl_ip:
        # no topology info (standalone router or fetch hiccup): keep the
        # classic behavior and let this entry track its own LAN
        return True
    host = str(coordinator.entry.data[CONF_HOST]).strip()
    if not _is_ip_address(host) or not _is_ip_address(ctrl_ip):
        _LOGGER.debug(
            "%s is not a literal IP; cannot compare with controller %s, "
            "building device trackers",
            host,
            ctrl_ip,
        )
        return True
    if ipaddress.ip_address(host) != ipaddress.ip_address(ctrl_ip):
        _LOGGER.debug(
            "%s is a mesh agent (controller is %s); skipping device trackers",
            host,
            ctrl_ip,
        )
        return False
    return True


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up device trackers for all known LAN devices."""
    coordinator: ZTEDataUpdateCoordinator = hass.data[DOMAIN][entry.entry_id]
    if not _is_mesh_controller(coordinator):
        return
    known_macs: set[str] = set()

    @callback
    def async_update_trackers() -> None:
        """Add trackers for newly seen devices."""
        new_entities = []
        for device in coordinator.lan_devices:
            mac = device.get("mac")
            if not mac or mac in known_macs:
                continue
            known_macs.add(mac)
            new_entities.append(ZTEDeviceTracker(coordinator, device))
        if new_entities:
            async_add_entities(new_entities)

    # add entities for whatever the first refresh already saw,
    # and keep listening for newly connected devices
    async_update_trackers()
    entry.async_on_unload(coordinator.async_add_listener(async_update_trackers))


class ZTEDeviceTracker(CoordinatorEntity[ZTEDataUpdateCoordinator], ScannerEntity):
    """Representation of a LAN/WiFi device tracked by the ZTE router."""

    _attr_should_poll = False
    # HA 2026.11+ forces scanner entities to be disabled by default; a client
    # tracker is the whole point of this platform, so default to enabled.
    _attr_entity_registry_enabled_default = True

    def __init__(self, coordinator: ZTEDataUpdateCoordinator, device: dict[str, Any]) -> None:
        super().__init__(coordinator)
        self._attr_device_info = build_client_device_info(coordinator)
        self._mac = device["mac"]
        self._last_good_name: str | None = None
        self._update_from_device(device)

    def _current_device(self) -> dict[str, Any] | None:
        for device in self.coordinator.lan_devices:
            if device.get("mac") == self._mac:
                return device
        return None

    def _update_from_device(self, device: dict[str, Any]) -> None:
        # display name chain: DevName (web/app alias, survives offline)
        # > AliasName (app per-client alias) > HostName (self-reported)
        detail = (self.coordinator.data or {}).get("clients", {}).get(self._mac, {})
        name = (
            device.get("dev_name")
            or detail.get("alias")
            or device.get("hostname")
        )
        # anti-downgrade cache: keep the last meaningful name when a poll
        # hiccup returns nothing/generic, but let real renames (or clearing
        # an alias) through as soon as the router reports a value again
        if name and name != "unknown":
            self._last_good_name = name
        elif self._last_good_name:
            name = self._last_good_name
        self._attr_name = name
        # enrich with the per-client detail the app page exposes
        # (vue_client_data): alias, IPv6 addresses, live rates, last seen
        self._attr_extra_state_attributes = {
            "mac": self._mac,
            "ip": device.get("ip"),
            "connection_type": device.get("connection_type"),
            "interface": device.get("interface"),
            "band": device.get("band") or None,
            "rssi": device.get("rssi") or None,
            "is_guest": device.get("is_guest"),
            "parent_device": device.get("parent_device") or None,
            "device_type": device.get("device_type") or None,
            "rx_bytes": device.get("rx_bytes"),
            "tx_bytes": device.get("tx_bytes"),
            "ipv6": detail.get("ipv6") or None,
            "ipv6_gua": detail.get("ipv6_gua") or None,
            "alias": detail.get("alias") or None,
            "iface_type": detail.get("iface_type") or None,
            "last_connection": detail.get("last_connection") or None,
            "up_rate": detail.get("up_rate") or None,
            "down_rate": detail.get("down_rate") or None,
        }

    @callback
    def _handle_coordinator_update(self) -> None:
        device = self._current_device()
        if device:
            self._update_from_device(device)
        self.async_write_ha_state()

    @property
    def ip_address(self) -> str | None:
        device = self._current_device()
        return device.get("ip") if device else None

    @property
    def mac_address(self) -> str | None:
        return self._mac

    @property
    def hostname(self) -> str | None:
        device = self._current_device()
        return device.get("hostname") if device else None

    @property
    def is_connected(self) -> bool:
        device = self._current_device()
        return bool(device and device.get("active"))
