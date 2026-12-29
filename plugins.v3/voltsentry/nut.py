from __future__ import annotations

import shlex
import socket
from dataclasses import dataclass, field
from typing import Any


class NutError(RuntimeError):
    """Base NUT client error."""


class NutProtocolError(NutError):
    """Raised when upsd returns an error or malformed response."""


@dataclass(frozen=True)
class NutDevice:
    name: str
    description: str
    vars: dict[str, str] = field(default_factory=dict)

    def as_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "vars": self.vars,
            "summary": summarize_vars(self.vars),
        }


@dataclass(frozen=True)
class DiscoveryResult:
    host: str
    port: int
    version: str
    devices: list[NutDevice]

    def as_dict(self) -> dict[str, Any]:
        return {
            "host": self.host,
            "port": self.port,
            "version": self.version,
            "devices": [device.as_dict() for device in self.devices],
        }


def _split_protocol_line(line: str) -> list[str]:
    try:
        return shlex.split(line, posix=True)
    except ValueError as exc:
        raise NutProtocolError(f"Malformed NUT response line: {line!r}") from exc


def _raise_if_error(line: str) -> None:
    if line.startswith("ERR "):
        raise NutProtocolError(line)


def parse_list_ups(text: str) -> list[dict[str, str]]:
    devices: list[dict[str, str]] = []
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("BEGIN ") or line.startswith("END "):
            continue
        _raise_if_error(line)
        parts = _split_protocol_line(line)
        if len(parts) >= 3 and parts[0] == "UPS":
            devices.append({"name": parts[1], "description": parts[2]})
    return devices


def parse_list_vars(text: str, ups_name: str) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("BEGIN ") or line.startswith("END "):
            continue
        _raise_if_error(line)
        parts = _split_protocol_line(line)
        if len(parts) >= 4 and parts[0] == "VAR" and parts[1] == ups_name:
            values[parts[2]] = parts[3]
    return values


def summarize_vars(values: dict[str, str]) -> dict[str, str | None]:
    return {
        "model": values.get("device.model") or values.get("ups.model"),
        "manufacturer": values.get("device.mfr") or values.get("ups.mfr"),
        "status": values.get("ups.status"),
        "battery_charge": values.get("battery.charge"),
        "battery_runtime": values.get("battery.runtime"),
        "load": values.get("ups.load"),
        "input_voltage": values.get("input.voltage"),
        "output_voltage": values.get("output.voltage"),
    }


class NutClient:
    def __init__(self, host: str = "127.0.0.1", port: int = 3493, timeout: float = 3.0):
        self.host = host
        self.port = int(port)
        self.timeout = timeout

    def discover(self) -> DiscoveryResult:
        version = self.version()
        devices = []
        for device in parse_list_ups(self.list_ups()):
            values = self.list_vars(device["name"])
            devices.append(
                NutDevice(
                    name=device["name"],
                    description=device["description"],
                    vars=values,
                )
            )
        return DiscoveryResult(self.host, self.port, version, devices)

    def version(self) -> str:
        return self._request("VER", multiline=False).strip()

    def list_ups(self) -> str:
        return self._request("LIST UPS", multiline=True)

    def list_vars(self, ups_name: str) -> dict[str, str]:
        if not ups_name or any(char.isspace() or char in '\\"' for char in ups_name):
            raise NutProtocolError("Invalid UPS name")
        return parse_list_vars(self._request(f"LIST VAR {ups_name}", multiline=True), ups_name)

    def _request(self, command: str, *, multiline: bool) -> str:
        try:
            with socket.create_connection((self.host, self.port), timeout=self.timeout) as sock:
                sock.settimeout(self.timeout)
                sock.sendall(f"{command}\n".encode("utf-8"))
                reader = sock.makefile("rb")
                if not multiline:
                    line = reader.readline().decode("utf-8", errors="replace")
                    if not line:
                        raise NutProtocolError("Empty NUT response")
                    stripped = line.strip()
                    _raise_if_error(stripped)
                    return stripped

                lines: list[str] = []
                while True:
                    line = reader.readline().decode("utf-8", errors="replace")
                    if not line:
                        raise NutProtocolError("Incomplete NUT response")
                    stripped = line.strip()
                    _raise_if_error(stripped)
                    lines.append(stripped)
                    if stripped.startswith("END "):
                        if stripped != f"END {command}" or lines[0] != f"BEGIN {command}":
                            raise NutProtocolError("Unexpected NUT response boundary")
                        break
                if not lines:
                    raise NutProtocolError("Empty NUT response")
                return "\n".join(lines) + "\n"
        except OSError as exc:
            raise NutError(f"Cannot connect to NUT at {self.host}:{self.port}: {exc}") from exc
