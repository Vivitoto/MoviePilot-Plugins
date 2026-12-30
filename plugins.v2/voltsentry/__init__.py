import math
import time
from threading import RLock

from fastapi import Body, Response

from app.sdk.config import settings
from app.sdk.events import eventmanager, Event
from app.sdk.logging import logger
from app.plugins import _PluginBase
from app.schemas import NotificationType

from .nut import NutClient, NutError
from .repository import Repository
from .status import MonitorEvent, UPSState, describe_status, detect_status_events


class VoltSentry(_PluginBase):
    plugin_name = "UPS监控"
    plugin_desc = "监控 NUT UPS 状态与电量，市电中断、低电量时通过 MoviePilot 通知。"
    plugin_icon = "https://raw.githubusercontent.com/Vivitoto/MoviePilot-Plugins/main/icons/voltsentry.png"
    plugin_version = "1.0.1"
    plugin_author = "Vivitoto"
    author_url = "https://github.com/Vivitoto"
    plugin_config_prefix = "voltsentry_"
    plugin_order = 10
    auth_level = 1
    _enabled = False
    _repository = None

    @staticmethod
    def _default_config():
        return {
            "enabled": False,
            "nut_host": "127.0.0.1",
            "nut_port": 3493,
            "ups_name": "",
            "ups_display_name": "",
            "poll_interval_seconds": 15,
            "notify_enabled": True,
            "notify_on_status_change": True,
            "low_battery_threshold": 20,
            "notify_thresholds": "30,20,15",
            "notify_cooldown_seconds": 300,
            "notify_repeat_minutes": 30,
            "data_retention_days": 30,
            "page_refresh_seconds": 15,
            "chart_metrics": "battery.charge,ups.load",
        }

    @staticmethod
    def _integer(value, default, minimum, maximum):
        try:
            if isinstance(value, bool):
                return default
            return min(max(int(value), minimum), maximum)
        except (TypeError, ValueError, OverflowError):
            return default

    @staticmethod
    def _boolean(value, default):
        if isinstance(value, bool):
            return value
        if isinstance(value, (str, int)):
            text = str(value).strip().lower()
            if text in {"true", "1", "yes", "on"}:
                return True
            if text in {"false", "0", "no", "off"}:
                return False
        return default

    @staticmethod
    def _text(value, default=""):
        return value.strip() if isinstance(value, str) and value.strip() else default

    @staticmethod
    def _parse_chart_metrics(value):
        defaults = ["battery.charge", "ups.load"]
        items = value if isinstance(value, (list, tuple)) else str(value or "").replace("，", ",").split(",")
        keys = []
        for item in items:
            key = str(item).strip()
            if not key or key in keys:
                continue
            if not all(char.isalnum() or char in "._-" for char in key):
                continue
            keys.append(key)
        return keys[:24] or defaults

    def init_plugin(self, config: dict = None):
        if not hasattr(self, "_lock"):
            self._lock = RLock()
        with self._lock:
            self.stop_service()
            defaults = self._default_config()
            form = config if isinstance(config, dict) else {}
            bounds = {
                "nut_port": (1, 65535),
                "poll_interval_seconds": (5, 3600),
                "low_battery_threshold": (1, 100),
                "notify_cooldown_seconds": (0, 86400),
                "notify_repeat_minutes": (0, 1440),
                "data_retention_days": (1, 3650),
                "page_refresh_seconds": (0, 600),
            }
            for key, default in defaults.items():
                value = form.get(key, default)
                if key in bounds:
                    value = self._integer(value, default, *bounds[key])
                elif isinstance(default, bool):
                    value = self._boolean(value, default)
                elif key not in ("notify_thresholds", "chart_metrics"):
                    value = self._text(value, default)
                setattr(self, f"_{key}", value)
            candidates = self._notify_thresholds
            if isinstance(candidates, str):
                candidates = candidates.replace("，", ",").split(",")
            if not isinstance(candidates, (list, tuple)):
                candidates = [30, 20, 15]
            thresholds = {
                self._integer(value, 0, 1, 100) for value in candidates
                if not isinstance(value, bool)
            } - {0}
            self._chart_metrics = self._parse_chart_metrics(form.get("chart_metrics", defaults["chart_metrics"]))
            self._notify_thresholds = sorted(
                (thresholds or {30, 20, 15}) | {self._low_battery_threshold}, reverse=True
            )
            path = self.get_data_path() / "voltsentry.db"
            if self._repository is None or self._repository.path != path:
                self._repository = Repository(path)
            self._previous_state = self._repository.get_latest_state()

    def get_state(self) -> bool:
        return bool(self._enabled)

    def stop_service(self):
        if not hasattr(self, "_lock"):
            self._lock = RLock()
        with self._lock:
            self._enabled = False
            self._previous_state = None
            self._fired_thresholds = set()
            self._cooldown = {}
            self._repeat_sent_at = {}
            self._last_pruned_at = None

    @staticmethod
    def get_render_mode():
        return "vue", "dist/assets"

    def get_form(self):
        config = self._default_config()
        for key in config:
            value = getattr(self, f"_{key}", None)
            if value is None:
                continue
            config[key] = ",".join(str(item) for item in value) if isinstance(value, (list, tuple)) else value
        return [], config

    def get_page(self):
        return []

    @staticmethod
    def get_command():
        return []

    def get_service(self):
        if not self._enabled:
            return []
        return [{
            "id": "voltsentry_poll",
            "name": "VoltSentry UPS 采样",
            "trigger": "interval",
            "func": self._poll_tick,
            "kwargs": {"seconds": max(5, self._poll_interval_seconds)},
        }]

    def get_api(self):
        routes = [
            ("status", "GET", self.api_status),
            ("vars", "GET", self.api_vars),
            ("events", "GET", self.api_events),
            ("samples", "GET", self.api_samples),
            ("discover", "POST", self.api_discover),
            ("test_notify", "POST", self.api_test_notify),
        ]
        return [{"path": f"/{name}", "methods": [method], "endpoint": endpoint,
                 "auth": "bear", "summary": f"VoltSentry {name}"}
                for name, method, endpoint in routes] + [{
                    "path": "/metrics", "methods": ["GET"], "endpoint": self.api_metrics,
                    "allow_anonymous": True, "summary": "VoltSentry Prometheus 指标",
                }]

    def _read_state(self):
        try:
            if not self._ups_name:
                raise NutError("尚未配置 UPS 名称，请先探测并保存配置")
            return UPSState.connected_state(
                NutClient(self._nut_host, self._nut_port).list_vars(self._ups_name)
            )
        except NutError as exc:
            return UPSState.disconnected_state(str(exc))

    def _poll_tick(self):
        if not self._enabled or not self._lock.acquire(blocking=False):
            return
        try:
            if not self._enabled:
                return
            state = self._read_state()
            self._repository.save_sample(state)
            events, self._fired_thresholds = detect_status_events(
                self._previous_state, state, self._notify_thresholds,
                self._fired_thresholds, low_battery_threshold=self._low_battery_threshold,
            )
            if self._notify_on_status_change:
                events.extend(_status_change_events(self._previous_state, state, events))
            self._previous_state = state
            for event in events:
                self._repository.add_event(event)
                self._maybe_notify(event)
            self._maybe_notify_ongoing(state)
            now = time.monotonic()
            if self._last_pruned_at is None or now - self._last_pruned_at >= 600:
                self._repository.prune_samples(self._data_retention_days)
                self._last_pruned_at = now
        except Exception as exc:
            logger.error(f"VoltSentry 采样失败：{type(exc).__name__}")
        finally:
            self._lock.release()

    def _maybe_notify(self, event, repeat=False):
        if not self._notify_enabled:
            return False
        key = event.type
        if event.type == "battery_threshold":
            key += f":{event.data.get('threshold')}"
        now = time.monotonic()
        last = self._cooldown.get(key)
        if not repeat and last is not None and now - last < self._notify_cooldown_seconds:
            return False
        try:
            name = self._ups_display_name or self._ups_name or "UPS"
            self.post_message(mtype=NotificationType.Plugin,
                              title=f"{name} · {event.title}", text=event.body)
        except Exception as exc:
            logger.error(f"VoltSentry 通知失败：{type(exc).__name__}")
            return False
        self._cooldown[key] = now
        if event.type in {"power_loss", "nut_disconnected"}:
            self._repeat_sent_at[event.type] = now
        return True

    def _maybe_notify_ongoing(self, state):
        if not self._notify_enabled or self._notify_repeat_minutes <= 0:
            return
        if state.connected and state.status.on_battery:
            charge = state.battery_charge if state.battery_charge is not None else "--"
            event = MonitorEvent(
                type="power_loss", title="市电仍未恢复",
                body=f"UPS 仍在电池供电，当前电量 {charge}%", severity="warning",
                data={"charge": state.battery_charge, "repeat": True},
            )
            self._repeat_sent_at.pop("nut_disconnected", None)
        elif not state.connected:
            event = MonitorEvent(
                type="nut_disconnected", title="NUT 仍未恢复",
                body=state.error or "仍无法连接到 NUT 服务", severity="critical",
                data={"repeat": True},
            )
            self._repeat_sent_at.pop("power_loss", None)
        else:
            self._repeat_sent_at.clear()
            return
        now = time.monotonic()
        last = self._repeat_sent_at.setdefault(event.type, now)
        if now - last >= self._notify_repeat_minutes * 60:
            self._maybe_notify(event, repeat=True)

    @staticmethod
    def _numeric_values(variables):
        values = {}
        for key, raw in (variables or {}).items():
            if key.startswith("driver.") or key.endswith((".nominal", ".low", ".high", ".warning")):
                continue
            if any(part in key for part in ("vendorid", "productid", ".delay.")):
                continue
            try:
                number = float(str(raw).strip())
            except (TypeError, ValueError):
                continue
            if math.isfinite(number):
                values[key] = number
        return values

    @classmethod
    def _sample_summary(cls, sample):
        keys = ("created_at", "connected", "battery_charge", "battery_voltage",
                "input_voltage", "output_voltage", "output_frequency", "load_percent")
        if not sample:
            return None
        summary = {key: sample.get(key) for key in keys}
        summary["values"] = cls._numeric_values(sample.get("vars"))
        return summary

    @classmethod
    def _available_metrics(cls, sample):
        return sorted(cls._numeric_values((sample or {}).get("vars")))

    def api_status(self):
        sample = self._repository.get_latest_sample()
        state = {key: sample[key] for key in
                 ("connected", "error", "status", "battery_charge", "vars", "created_at")} if sample else None
        return {
            "checked_at": sample["created_at"] if sample else None,
            "monitor": {"host": self._nut_host, "port": self._nut_port,
                        "name": self._ups_name, "display_name": self._ups_display_name or self._ups_name,
                        "connected": bool(sample and sample["connected"])},
            "state": state, "latest": self._sample_summary(sample),
            "events": self._repository.list_events(10),
            "retention_days": self._data_retention_days,
            "page_refresh_seconds": self._page_refresh_seconds,
            "chart_metrics": list(self._chart_metrics),
            "available_metrics": self._available_metrics(sample),
        }

    def api_vars(self):
        sample = self._repository.get_latest_sample()
        return {"vars": sample["vars"] if sample else {},
                "status": sample["status"] if sample else None}

    def api_events(self, limit: int = 50):
        return {"events": self._repository.list_events(self._integer(limit, 50, 1, 5000))}

    def api_samples(self, limit: int = 120):
        return {"samples": [self._sample_summary(sample) for sample in
                            self._repository.list_samples(self._integer(limit, 120, 1, 1000))]}

    def api_discover(self, payload: dict = Body(default={})):
        form = payload if isinstance(payload, dict) else {}
        host = self._text(form.get("host"), "127.0.0.1")
        port = self._integer(form.get("port"), 3493, 1, 65535)
        try:
            result = NutClient(host, port).discover()
            return {"ok": True, "host": result.host, "port": result.port,
                    "version": result.version, "devices": [
                        {key: device.as_dict()[key] for key in ("name", "description", "summary")}
                        for device in result.devices]}
        except Exception as exc:
            return {"ok": False, "error": type(exc).__name__}

    def api_test_notify(self):
        title = f"{self._ups_display_name or self._ups_name or 'UPS'} · VoltSentry 测试通知"
        text = "MoviePilot 通知渠道测试。此消息不代表 UPS 状态变化。"
        try:
            self.post_message(mtype=NotificationType.Plugin, title=title, text=text)
            return {"ok": True, "title": title, "text": text}
        except Exception as exc:
            return {"ok": False, "error": type(exc).__name__}

    def api_metrics(self):
        sample = self._repository.get_latest_sample() or {}
        values = {"connected": int(bool(sample.get("connected"))),
                  **{key: sample.get(key) for key in (
                      "battery_charge", "load_percent", "input_voltage", "output_voltage", "output_frequency")},
                  "event_count_total": self._repository.count_events()}
        lines = []
        for name, value in values.items():
            metric = f"ups_{name}"
            kind = "counter" if name == "event_count_total" else "gauge"
            lines.extend([f"# TYPE {metric} {kind}", f"{metric} {value if value is not None else 'NaN'}"])
        return Response(content="\n".join(lines) + "\n",
                        headers={"Content-Type": "text/plain; version=0.0.4"})


def _status_change_events(previous, current, existing_events):
    if previous is None or not previous.connected or not current.connected:
        return []
    if previous.status.raw == current.status.raw:
        return []
    if any(event.type in {"power_loss", "power_restore", "low_battery"} for event in existing_events):
        return []
    previous_description = describe_status(previous.status.tokens)
    current_description = describe_status(current.status.tokens)
    return [MonitorEvent(
        type="ups_status_change", title="UPS 状态变化",
        body=f"{previous_description} -> {current_description}", severity="info",
        data={"previous": previous.status.raw, "current": current.status.raw,
              "previous_description": previous_description, "current_description": current_description},
    )]
