"""Run isolated source probes, not Home Assistant integration tests or a soak."""

import argparse
import ast
import asyncio
import datetime as dt
import logging
from pathlib import Path
import re
import subprocess
from types import MethodType, SimpleNamespace
from typing import Any
import unittest
from unittest.mock import AsyncMock, Mock
from urllib.parse import urlparse

from dateutil.parser import ParserError, parse
import probatio
import pytest

ROOT = Path(__file__).resolve().parents[1]
SOURCE_REF: str | None = None


def load_function(relative: str, name: str, **namespace: Any) -> Any:
    """Compile one unchanged function body without importing Home Assistant."""
    path = f"homeassistant/components/{relative}"
    source = (
        subprocess.check_output(
            ["git", "show", f"{SOURCE_REF}:{path}"], cwd=ROOT, text=True
        )
        if SOURCE_REF
        else (ROOT / path).read_text(encoding="utf-8")
    )
    node = next(
        node
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef)
        and node.name == name
    )
    node.decorator_list = []
    module = ast.Module(body=[node], type_ignores=[])
    exec(compile(ast.fix_missing_locations(module), path, "exec"), namespace)  # noqa: S102
    return namespace[name]


class ProbeError(Exception):
    """Represent a library error without importing its Home Assistant consumer."""


class Unresolvable(Exception):
    """Capture the translated error emitted by the isolated resolver."""

    def __init__(self, **kwargs: str) -> None:
        """Store translation metadata."""
        self.translation_key = kwargs["translation_key"]


class CoreBetaProbes(unittest.TestCase):
    """Exercise exact source bodies with explicit collaborator substitutes."""

    def test_input_number(self) -> None:
        """Check error values and unchanged number-boundary validation."""
        validate = load_function(
            "input_number/__init__.py",
            "_cv_input_number",
            probatio=probatio,
            CONF_MIN="min",
            CONF_MAX="max",
            CONF_INITIAL="initial",
            CONF_DEVICE_CLASS="device_class",
        )
        with pytest.raises(
            probatio.Invalid, match=r"Maximum \(5\) is not greater than minimum \(10\)"
        ):
            validate({"min": 10, "max": 5})
        with pytest.raises(probatio.Invalid):
            validate({"min": 5, "max": 5})
        config = {"min": 0, "max": 5, "initial": 0}
        assert validate(config) is config

    def test_input_text(self) -> None:
        """Check error values and that equal text bounds remain valid."""
        validate = load_function(
            "input_text/__init__.py",
            "_cv_input_text",
            probatio=probatio,
            CONF_MIN="min",
            CONF_MAX="max",
            CONF_INITIAL="initial",
        )
        with pytest.raises(
            probatio.Invalid, match=r"Max len \(5\) is less than min len \(10\)"
        ):
            validate({"min": 10, "max": 5})
        config = {"min": 5, "max": 5, "initial": "hello"}
        assert validate(config) is config

    def test_mqtt_date(self) -> None:
        """Retain the last value after malformed dates and recover on valid data."""
        logger = Mock()
        receive = load_function(
            "mqtt/date.py",
            "_handle_state_message_received",
            parse=parse,
            ParserError=ParserError,
            PAYLOAD_NONE="None",
            _LOGGER=logger,
        )
        entity = SimpleNamespace(
            _value_template=lambda payload: payload,
            _attr_native_value=dt.date(2025, 12, 2),
            entity_id="date.test",
        )
        for payload in (
            "No valid date",
            "10000-01-01",
            "999999999999999999999-01-01",
        ):
            with self.subTest(payload=payload):
                receive(entity, SimpleNamespace(payload=payload, topic="state-topic"))
                assert entity._attr_native_value == dt.date(2025, 12, 2)  # noqa: SLF001
        assert logger.warning.call_count == 3
        receive(entity, SimpleNamespace(payload="2025-12-03", topic="state-topic"))
        assert entity._attr_native_value == dt.date(2025, 12, 3)  # noqa: SLF001

    def test_radio_browser(self) -> None:
        """Translate failures from either awaited API operation."""
        loaded = object()
        resolve = load_function(
            "radio_browser/media_source.py",
            "async_resolve_media",
            ConfigEntryState=SimpleNamespace(LOADED=loaded),
            RadioBrowserError=ProbeError,
            Unresolvable=Unresolvable,
            DOMAIN="radio_browser",
            PlayMedia=lambda *args: args,
        )
        station = SimpleNamespace(uuid="123456", url_resolved="https://example.com/a")
        for method in ("station", "station_click"):
            with self.subTest(method=method):
                radios = SimpleNamespace(
                    station=AsyncMock(return_value=station), station_click=AsyncMock()
                )
                error = ProbeError()
                getattr(radios, method).side_effect = error
                entity = SimpleNamespace(
                    entry=SimpleNamespace(state=loaded),
                    radios=radios,
                    _async_get_station_mime_type=lambda _: "audio/mpeg",
                )
                with pytest.raises(Unresolvable) as raised:
                    asyncio.run(resolve(entity, SimpleNamespace(identifier="123456")))
                assert raised.value.translation_key == "radio_browser_error"
                assert raised.value.__cause__ is error

    def check_discovery(self, domain: str, identity: str, parse_method: str) -> None:
        """Exercise discovery selection with the real schema and mock flow services."""
        step = load_function(
            f"{domain}/config_flow.py",
            "async_step_user",
            LOGGER=logging.getLogger(__name__),
            CONF_HOST="host",
            ATTR_UPNP_FRIENDLY_NAME="friendlyName",
            probatio=probatio,
            urlparse=urlparse,
            cast=lambda _, value: value,
        )
        discoveries = [
            SimpleNamespace(
                ssdp_usn=f"uuid:{index}::device",
                ssdp_udn=f"uuid:{index}",
                ssdp_location=f"http://192.0.2.1:{8200 + index}/description.xml",
                upnp={"friendlyName": "Same name"},
            )
            for index in range(2)
        ]
        for discovery in discoveries:
            with self.subTest(domain=domain, identity=getattr(discovery, identity)):
                parser = AsyncMock()
                flow = SimpleNamespace(
                    _async_get_discoveries=AsyncMock(return_value=discoveries),
                    _create_entry=Mock(return_value="created"),
                    async_show_form=lambda **kwargs: kwargs,
                    **{parse_method: parser},
                )
                flow.async_step_user = MethodType(step, flow)
                result = asyncio.run(flow.async_step_user())
                assert len(flow._discoveries) == 2  # noqa: SLF001
                selection = {"host": getattr(discovery, identity)}
                assert result["data_schema"](selection) == selection
                assert asyncio.run(flow.async_step_user(selection)) == "created"
                assert parser.await_args.args[0] is discovery

    def test_dlna_dms(self) -> None:
        """Two servers on one host must both remain selectable."""
        self.check_discovery("dlna_dms", "ssdp_usn", "_async_parse_discovery")

    def test_dlna_dmr(self) -> None:
        """Two renderers with one friendly name must both remain selectable."""
        self.check_discovery("dlna_dmr", "ssdp_udn", "_async_set_info_from_discovery")

    def test_broadlink(self) -> None:
        """Preserve conventional formats while rejecting malformed separators."""
        validate = load_function(
            "broadlink/helpers.py",
            "mac_address",
            cv=SimpleNamespace(string=lambda value: value),
            re=re,
        )
        for value in (
            "A1B2C3D4E5F6",
            "a1b2-c3d4-e5f6",
            "A1B2.C3D4.E5F6",
            "a1-b2-c3-d4-e5-f6",
            "A1:B2:C3:D4:E5:F6",
        ):
            with self.subTest(valid=value):
                assert validate(value) == bytes.fromhex("a1b2c3d4e5f6")
        for value in (
            "a1/b2/c3/d4/e5/f6",
            "a1 b2 c3 d4 e5 f6",
            "a1:b2-c3:d4:e5:f6",
            "a1b2/c3d4/e5f6",
            "a1b2.c3d4-e5f6",
            "a1b2c3d4e5  ",
        ):
            with self.subTest(invalid=value), pytest.raises(ValueError):
                validate(value)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--ref", help="Read source at a Git ref instead of the worktree"
    )
    args, remaining = parser.parse_known_args()
    SOURCE_REF = args.ref
    unittest.main(argv=[__file__, *remaining])
