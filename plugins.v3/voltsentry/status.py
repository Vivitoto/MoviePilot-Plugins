from __future__ import annotations

import math
from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


_STATUS_TOKEN_DESCRIPTIONS = {
    "OL": "市电供电",
    "OB": "电池供电",
    "LB": "电池电量低",
    "HB": "电池电量高",
    "CHRG": "电池充电中",
    "DISCHRG": "电池放电中",
    "BYPASS": "旁路供电",
    "BOOST": "升压稳压",
    "TRIM": "降压稳压",
    "CAL": "校准中",
    "OFF": "UPS 已关闭",
    "FSD": "强制关机中",
    "OVER": "过载",
    "RB": "需要更换电池",
    "SD": "关机中",
}


def _parse_status_tokens(raw_status: str | None) -> tuple[str, ...]:
    raw = (raw_status or "").strip()
    return tuple(token.upper() for token in raw.replace(",", " ").split() if token.strip())


def describe_status(status: str | Iterable[str] | None) -> str:
    if isinstance(status, str) or status is None:
        tokens = _parse_status_tokens(status)
    else:
        tokens = tuple(str(token).strip().upper() for token in status if str(token).strip())

    if not tokens:
        return "无状态"

    return "，".join(
        _STATUS_TOKEN_DESCRIPTIONS.get(token, f"未知状态 {token}") for token in tokens
    )


def _to_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        number = float(value)
        return number if math.isfinite(number) else None
    except (TypeError, ValueError):
        return None


@dataclass(frozen=True)
class NormalizedStatus:
    raw: str
    tokens: tuple[str, ...]
    online: bool
    on_battery: bool
    low_battery: bool
    charging: bool
    discharging: bool
    state: str
    label: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "raw": self.raw,
            "tokens": list(self.tokens),
            "online": self.online,
            "on_battery": self.on_battery,
            "low_battery": self.low_battery,
            "charging": self.charging,
            "discharging": self.discharging,
            "state": self.state,
            "label": self.label,
        }


def normalize_status(raw_status: str | None) -> NormalizedStatus:
    raw = (raw_status or "").strip()
    tokens = _parse_status_tokens(raw_status)
    online = "OL" in tokens
    on_battery = "OB" in tokens
    low_battery = "LB" in tokens
    charging = "CHRG" in tokens
    discharging = "DISCHRG" in tokens

    if low_battery:
        state = "low_battery"
        label = "低电量"
    elif on_battery:
        state = "on_battery"
        label = "电池供电"
    elif online:
        state = "online"
        label = "市电正常"
    elif tokens:
        state = "unknown"
        label = "状态未知"
    else:
        state = "unknown"
        label = "无状态"

    return NormalizedStatus(
        raw=raw,
        tokens=tokens,
        online=online,
        on_battery=on_battery,
        low_battery=low_battery,
        charging=charging,
        discharging=discharging,
        state=state,
        label=label,
    )


@dataclass(frozen=True)
class UPSState:
    connected: bool
    vars: dict[str, str] = field(default_factory=dict)
    error: str | None = None
    status: NormalizedStatus = field(default_factory=lambda: normalize_status(""))
    battery_charge: float | None = None
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    @classmethod
    def connected_state(cls, values: dict[str, Any]) -> "UPSState":
        string_values = {str(key): str(value) for key, value in values.items() if value is not None}
        return cls(
            connected=True,
            vars=string_values,
            status=normalize_status(string_values.get("ups.status")),
            battery_charge=_to_float(string_values.get("battery.charge")),
        )

    @classmethod
    def disconnected_state(cls, error: str) -> "UPSState":
        return cls(connected=False, error=error, status=normalize_status(""))

    def as_dict(self) -> dict[str, Any]:
        return {
            "connected": self.connected,
            "error": self.error,
            "status": self.status.as_dict(),
            "battery_charge": self.battery_charge,
            "vars": self.vars,
            "created_at": self.created_at.isoformat(),
        }


@dataclass(frozen=True)
class MonitorEvent:
    type: str
    title: str
    body: str
    severity: str
    data: dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def as_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "title": self.title,
            "body": self.body,
            "severity": self.severity,
            "data": self.data,
            "created_at": self.created_at.isoformat(),
        }


def detect_status_events(
    previous: UPSState | None,
    current: UPSState,
    thresholds: list[int],
    fired_thresholds: set[int],
    low_battery_threshold: int | None = None,
) -> tuple[list[MonitorEvent], set[int]]:
    events: list[MonitorEvent] = []
    fired = set(fired_thresholds)

    if previous is None:
        return events, fired

    if previous.connected and not current.connected:
        events.append(
            MonitorEvent(
                type="nut_disconnected",
                title="NUT 连接中断",
                body=current.error or "无法连接到 NUT 服务",
                severity="critical",
            )
        )
        return events, fired

    if not previous.connected and current.connected:
        events.append(
            MonitorEvent(
                type="nut_recovered",
                title="NUT 连接恢复",
                body="已重新获取 UPS 状态",
                severity="info",
            )
        )
        return events, fired

    if not current.connected:
        return events, fired

    if previous.status.on_battery is False and current.status.on_battery is True:
        events.append(
            MonitorEvent(
                type="power_loss",
                title="市电中断",
                body="UPS 已切换到电池供电",
                severity="warning",
                data={"charge": current.battery_charge},
            )
        )

    if previous.status.on_battery is True and current.status.online is True and current.status.on_battery is False:
        fired.clear()
        events.append(
            MonitorEvent(
                type="power_restore",
                title="市电恢复",
                body="UPS 已恢复市电供电",
                severity="info",
                data={"charge": current.battery_charge},
            )
        )

    configured_low = int(low_battery_threshold) if low_battery_threshold is not None else None
    charge_crossed_low = (
        configured_low is not None
        and previous.battery_charge is not None
        and current.battery_charge is not None
        and previous.battery_charge > configured_low >= current.battery_charge
    )
    if (current.status.low_battery and not previous.status.low_battery) or charge_crossed_low:
        body = "UPS 已报告低电量状态"
        data = {"charge": current.battery_charge}
        if charge_crossed_low:
            body = f"UPS 电池电量已低于 {configured_low}%"
            data["threshold"] = configured_low
            fired.add(configured_low)
        events.append(
            MonitorEvent(
                type="low_battery",
                title="UPS 低电量",
                body=body,
                severity="critical",
                data=data,
            )
        )

    if current.status.on_battery or current.status.discharging:
        previous_charge = previous.battery_charge
        current_charge = current.battery_charge
        if previous_charge is not None and current_charge is not None:
            for threshold in sorted({int(value) for value in thresholds}, reverse=True):
                crossed = previous_charge > threshold >= current_charge
                if crossed and threshold not in fired:
                    events.append(
                        MonitorEvent(
                            type="battery_threshold",
                            title=f"电量低于 {threshold}%",
                            body=f"UPS 电池电量已降至 {current_charge:g}%",
                            severity="warning" if threshold > 15 else "critical",
                            data={"charge": current_charge, "threshold": threshold},
                        )
                    )
                    fired.add(threshold)
    else:
        fired.clear()

    return events, fired
