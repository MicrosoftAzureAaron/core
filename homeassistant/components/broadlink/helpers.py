"""Helper functions for the Broadlink integration."""

from base64 import b64decode
import re
from typing import Any

from homeassistant import config_entries
from homeassistant.const import CONF_HOST
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv

from .const import DOMAIN


def data_packet(value: Any) -> bytes:
    """Decode a data packet given for a Broadlink remote."""
    value = cv.string(value)
    extra = len(value) % 4
    if extra > 0:
        value = value + ("=" * (4 - extra))
    return b64decode(value)


def mac_address(mac: Any) -> bytes:
    """Validate and convert a MAC address to bytes."""
    mac = cv.string(mac)
    # Strip only consistent separators; anything else fails the check below.
    if len(mac) == 17 and mac[2::3] in (":::::", "-----"):
        mac = "".join(mac[i : i + 2] for i in range(0, 17, 3))
    elif len(mac) == 14 and mac[4::5] in ("..", "--"):
        mac = "".join(mac[i : i + 4] for i in range(0, 14, 5))
    # bytes.fromhex() skips whitespace, so require exactly 12 hex digits.
    if not re.fullmatch(r"[0-9a-fA-F]{12}", mac):
        raise ValueError("Invalid MAC address")
    return bytes.fromhex(mac)


def format_mac(mac: bytes) -> str:
    """Format a MAC address."""
    return ":".join([format(octet, "02x") for octet in mac])


def import_device(hass: HomeAssistant, host: str) -> None:
    """Create a config flow for a device."""
    configured_hosts = {
        entry.data.get(CONF_HOST) for entry in hass.config_entries.async_entries(DOMAIN)
    }

    if host not in configured_hosts:
        task = hass.config_entries.flow.async_init(
            DOMAIN,
            context={"source": config_entries.SOURCE_IMPORT},
            data={CONF_HOST: host},
        )
        hass.async_create_task(task)
