"""
Magpie额度监控（MagpieQuota）：查看 Magpie 网关的账号额度，低于阈值时通过 MoviePilot 通知。
"""

import hashlib
import json
import time
import urllib.error
import urllib.request
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

from apscheduler.triggers.cron import CronTrigger
from fastapi import Body

from app.sdk.config import settings
from app.sdk.events import eventmanager, Event
from app.sdk.logging import logger
from app.plugins import _PluginBase
from app.schemas import NotificationType
from app.schemas.types import EventType

DEFAULT_BASE_URL = "http://127.0.0.1:3425"
DEFAULT_CRON = "*/30 * * * *"
DEFAULT_THRESHOLD = 20.0
DEFAULT_COOLDOWN_MINUTES = 60
DEFAULT_PAGE_REFRESH_SECONDS = 15
DEFAULT_NOTIFY_ONCE = True
REQUEST_TIMEOUT = 15
ALERT_STATE_KEY = "alert_state"
API_KEY_DATA_KEY = "api_key"
ERROR_NOTIFY_KEY = "last_error_notified_at"
COMMAND_ACTION = "magpie_quota"
ACCOUNT_MODES = ("active", "all", "selected")
THRESHOLD_MODES = ("percent", "absolute")
# 自动挑选窗口的优先级，未命中时回退到第一个非 aside 且带 remaining 的窗口
WINDOW_PRIORITY = ("Total credits", "Extra credits")


def _to_number(value: Any) -> Optional[float]:
    """
    把上游字段转成数字，无效值返回 None。
    """
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return None


def _to_text(value: Any) -> str:
    """
    把上游字段转成去首尾空白的字符串，空值返回空串。
    """
    if value is None:
        return ""
    return str(value).strip()


def _to_text_list(value: Any) -> List[str]:
    """
    把配置里的列表字段整理成字符串列表，兼容逗号分隔的写法。
    """
    if isinstance(value, str):
        value = value.replace("，", ",").split(",")
    if not isinstance(value, (list, tuple, set)):
        return []
    result: List[str] = []
    for item in value:
        text = _to_text(item)
        if text and text not in result:
            result.append(text)
    return result


def _account_key(source: str) -> str:
    """
    用 pin 或 user 派生稳定的内部标识，避免把 pin 直接对外暴露。
    """
    if not source:
        return ""
    return hashlib.sha256(source.encode("utf-8")).hexdigest()[:16]


def _normalize_base_url(value: Any) -> str:
    """
    规范化网关地址：补全协议、去掉末尾斜杠与误填的 /v1。
    """
    text = _to_text(value) or DEFAULT_BASE_URL
    if not text.lower().startswith(("http://", "https://")):
        text = f"http://{text}"
    # 丢弃 URL 里可能带的用户名密码，避免展示名或通知里泄漏凭据
    scheme, sep, rest = text.partition("://")
    if sep:
        host_part, slash, tail = rest.partition("/")
        if "@" in host_part:
            text = f"{scheme}{sep}{host_part.rsplit('@', 1)[-1]}{slash}{tail}"
    text = text.rstrip("/")
    if text.lower().endswith("/v1"):
        text = text[:-3].rstrip("/")
    return text


def _normalize_choice(value: Any, choices: Tuple[str, ...], default: str) -> str:
    """
    把枚举配置收敛到允许的取值，不合法时回到默认值。
    """
    text = _to_text(value).lower()
    return text if text in choices else default


def _now() -> datetime:
    """
    返回宿主时区下的当前时间，时区配置异常时退回系统本地时间。
    """
    try:
        return datetime.now(ZoneInfo(settings.TZ))
    except Exception:
        return datetime.now().astimezone()


def format_local_time(value: Any) -> str:
    """
    把上游 ISO 时间转成本地可读文本，解析失败时原样返回。
    """
    text = _to_text(value)
    if not text:
        return ""
    try:
        moment = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return text
    try:
        moment = moment.astimezone(ZoneInfo(settings.TZ))
    except Exception:
        moment = moment.astimezone()
    return moment.strftime("%m-%d %H:%M")


def _window_unit(window: Dict[str, Any]) -> str:
    """
    返回窗口的计量单位：优先用上游 unit，缺失时按窗口名推断，仍无则归入「其他单位」。
    """
    unit = _to_text(window.get("unit"))
    if unit:
        return unit
    name = _to_text(window.get("name")).lower()
    if "token" in name:
        return "tokens"
    return "其他单位"


def _parse_window(item: Any) -> Optional[Dict[str, Any]]:
    """
    把单个额度窗口整理成脱敏结构，窗口名为空时丢弃。
    """
    if not isinstance(item, dict):
        return None
    name = _to_text(item.get("name"))
    if not name:
        return None
    used = _to_number(item.get("used"))
    amount = _to_number(item.get("amount"))
    limit = _to_number(item.get("limit"))
    remaining = _to_number(item.get("remaining"))
    if amount is None and limit is not None and used is not None:
        amount = limit * used / 100.0
    # 缺少 remaining 时按 used 推算剩余百分比，再退到 amount / limit
    if remaining is None and used is not None:
        remaining = max(0.0, 100.0 - used)
    if remaining is None and amount is not None and limit:
        remaining = max(0.0, 100.0 - amount / limit * 100.0)
    # 剩余绝对值：有已用量就按时减，否则按剩余百分比折回；两者都没有就留空，不假设已用为 0
    if limit is not None and amount is not None:
        remaining_amount = round(max(0.0, limit - amount), 2)
    elif limit is not None and remaining is not None:
        remaining_amount = round(max(0.0, limit * remaining / 100.0), 2)
    else:
        remaining_amount = None
    return {
        "name": name,
        "display": _to_text(item.get("display")),
        "used": None if used is None else round(used, 2),
        "remaining": None if remaining is None else round(remaining, 2),
        "amount": None if amount is None else round(amount, 2),
        "limit": None if limit is None else round(limit, 2),
        "remaining_amount": remaining_amount,
        "unit": _to_text(item.get("unit")),
        "aside": bool(item.get("aside")),
        "resets_at": _to_text(item.get("resetsAt")) or None,
        "runs_out_at": _to_text(item.get("runsOutAt")) or None,
        "low": False,
    }


def _parse_account(item: Any) -> Optional[Dict[str, Any]]:
    """
    把单个账号对象整理成脱敏结构，丢弃 pin 等凭据字段。
    """
    if not isinstance(item, dict):
        return None
    windows = [window for window in (_parse_window(entry) for entry in item.get("windows") or []) if window]
    provider = _to_text(item.get("provider"))
    account_name = _to_text(item.get("name"))
    user = _to_text(item.get("user"))
    display_name = user or account_name or provider or "未命名账号"
    source = _to_text(item.get("pin")) or user or account_name or provider
    return {
        "key": _account_key(source) or _account_key(display_name) or "unknown",
        "display_name": display_name,
        "provider": provider,
        "plan": _to_text(item.get("plan")),
        "last": bool(item.get("last")),
        "read_at": _to_text(item.get("readAt")) or None,
        "balance": _parse_balance(item.get("balance")),
        "windows": windows,
    }


def _parse_balance(value: Any) -> Optional[Dict[str, Any]]:
    if value is None:
        return None
    if isinstance(value, dict):
        text = next(
            (_to_text(value.get(key)) for key in ("balanceText", "text", "display") if _to_text(value.get(key))),
            "",
        )
        amount = _to_number(next((value.get(key) for key in ("amount", "total", "balance") if value.get(key) is not None), None))
        currency = _to_text(value.get("currency")) or None
        resets_at = _to_text(value.get("resetsAt")) or None
    else:
        text = _to_text(value)
        amount = None
        currency = None
        resets_at = None
    if not any((text, amount is not None, currency, resets_at)):
        return None
    return {
        "text": text or None,
        "amount": None if amount is None else round(amount, 2),
        "currency": currency,
        "resets_at": resets_at,
    }


def _is_low(window: Dict[str, Any], threshold_mode: str, threshold: float) -> bool:
    """
    判断单个窗口是否触及阈值：percent 比较剩余百分比，absolute 比较剩余绝对值。
    """
    value = window.get("remaining_amount") if threshold_mode == "absolute" else window.get("remaining")
    if value is None:
        return False
    return float(value) <= threshold


def parse_quota_payload(
    payload: Any,
    threshold_mode: str = "percent",
    threshold: float = DEFAULT_THRESHOLD,
) -> List[Dict[str, Any]]:
    """
    解析额度接口响应，返回脱敏后的账号与窗口列表。

    :param payload: 上游 /v1/magpie/quotas 的 JSON 字典
    :param threshold_mode: 阈值口径，percent 或 absolute
    :param threshold: 阈值
    :return: 账号列表，每个窗口带 low 标记；不包含 pin、token 或原始响应
    """
    if not isinstance(payload, dict):
        return []
    items = payload.get("data")
    if not isinstance(items, list):
        return []
    accounts: List[Dict[str, Any]] = []
    for item in items:
        account = _parse_account(item)
        if not account:
            continue
        for window in account["windows"]:
            window["low"] = _is_low(window, threshold_mode, threshold)
        accounts.append(account)
    return accounts


def select_accounts(
    accounts: List[Dict[str, Any]],
    account_mode: str,
    selected_accounts: Optional[List[str]] = None,
) -> List[Dict[str, Any]]:
    """
    按账号模式筛选要监控的账号。

    :param accounts: parse_quota_payload 的输出
    :param account_mode: active 只取当前账号，all 全取，selected 按白名单取
    :param selected_accounts: 白名单标识，可填展示名、网关内部标识、pin 或 provider
    :return: 命中账号的 key 列表（保持上游顺序）
    """
    if account_mode == "all":
        return [account["key"] for account in accounts]
    if account_mode == "selected":
        wanted = {item.lower() for item in (selected_accounts or [])}
        wanted_keys = {_account_key(item) for item in (selected_accounts or [])}
        return [
            account["key"]
            for account in accounts
            if account["key"] in wanted_keys
            or account["key"].lower() in wanted
            or account["display_name"].lower() in wanted
            or account["provider"].lower() in wanted
        ]
    active = [account["key"] for account in accounts if account.get("last")]
    return active


def select_windows(account: Dict[str, Any], monitor_windows: Optional[List[str]] = None) -> List[Dict[str, Any]]:
    """
    挑出账号里需要监控的窗口。

    配置了 monitor_windows 时按名称精确匹配（不区分大小写），否则按
    Total credits → Extra credits → 第一个非 aside 且带 remaining 的窗口 的顺序回退。
    """
    windows = account.get("windows") or []
    names = {name.strip().lower() for name in (monitor_windows or []) if name and name.strip()}
    if names:
        return [window for window in windows if window["name"].strip().lower() in names]
    for preferred in WINDOW_PRIORITY:
        for window in windows:
            if window["name"].strip().lower() == preferred.lower():
                return [window]
    for window in windows:
        if not window.get("aside") and window.get("remaining") is not None:
            return [window]
    return []


def describe_window_deadline(window: Dict[str, Any]) -> str:
    """
    返回窗口的重置或用尽时间描述，没有时间信息时返回空串。
    """
    reset_at = format_local_time(window.get("resets_at"))
    if reset_at:
        return f"预计 {reset_at} 重置"
    runs_out_at = format_local_time(window.get("runs_out_at"))
    if runs_out_at:
        return f"预计 {runs_out_at} 用尽"
    return ""


class MagpieQuota(_PluginBase):
    """Magpie额度监控：查看 Magpie 网关的账号额度，低于阈值时通过 MoviePilot 通知。"""

    # 插件名称
    plugin_name = "Magpie额度监控"
    # 插件描述
    plugin_desc = "查看 Magpie 网关的账号额度，低于设定阈值时通过 MoviePilot 通知。"
    # 插件图标
    plugin_icon = "https://raw.githubusercontent.com/Vivitoto/MoviePilot-Plugins/main/icons/magpiequota.png"
    # 插件版本
    plugin_version = "1.0.3"
    # 插件作者
    plugin_author = "Vivitoto"
    # 作者主页
    author_url = "https://github.com/Vivitoto"
    # 插件配置项ID前缀
    plugin_config_prefix = "magpiequota_"
    # 加载顺序
    plugin_order = 30
    # 可使用的用户级别
    auth_level = 2

    # 配置
    _enabled: bool = False
    _base_url: str = DEFAULT_BASE_URL
    _api_key: str = ""
    _cron: str = DEFAULT_CRON
    _account_mode: str = "active"
    _selected_accounts: List[str] = []
    _monitor_windows: List[str] = []
    _threshold_mode: str = "percent"
    _threshold: float = DEFAULT_THRESHOLD
    _notify: bool = True
    _notify_recover: bool = False
    _notify_error: bool = False
    _notify_once: bool = DEFAULT_NOTIFY_ONCE
    _cooldown_minutes: int = DEFAULT_COOLDOWN_MINUTES
    _page_refresh_seconds: int = DEFAULT_PAGE_REFRESH_SECONDS

    def init_plugin(self, config: dict = None):
        """
        读取插件配置，缺省字段回到默认值并写回归一化后的配置。
        """
        raw = config or {}
        self._enabled = bool(raw.get("enabled", False))
        self._base_url = _normalize_base_url(raw.get("base_url"))
        # API Key 存在插件数据区而非 config，宿主的 /plugin/form 合并 stored_config 时不会回传给前端
        try:
            self._api_key = _to_text(self.get_data(API_KEY_DATA_KEY))
        except Exception:
            self._api_key = ""
        incoming_key = _to_text(raw.get("api_key"))
        if incoming_key:
            self._api_key = incoming_key
            try:
                self.save_data(API_KEY_DATA_KEY, self._api_key)
            except Exception:
                logger.error("Magpie额度监控：保存 API Key 失败")
        self._cron = _to_text(raw.get("cron")) or DEFAULT_CRON
        self._account_mode = _normalize_choice(raw.get("account_mode"), ACCOUNT_MODES, "active")
        self._selected_accounts = _to_text_list(raw.get("selected_accounts"))
        self._monitor_windows = _to_text_list(raw.get("monitor_windows"))
        self._threshold_mode = _normalize_choice(raw.get("threshold_mode"), THRESHOLD_MODES, "percent")
        threshold = _to_number(raw.get("threshold"))
        self._threshold = DEFAULT_THRESHOLD if threshold is None else threshold
        self._notify = bool(raw.get("notify", True))
        self._notify_recover = bool(raw.get("notify_recover", False))
        self._notify_error = bool(raw.get("notify_error", False))
        self._notify_once = bool(raw.get("notify_once", DEFAULT_NOTIFY_ONCE))
        cooldown = _to_number(raw.get("cooldown_minutes"))
        self._cooldown_minutes = max(0, int(DEFAULT_COOLDOWN_MINUTES if cooldown is None else cooldown))
        refresh = _to_number(raw.get("page_refresh_seconds"))
        self._page_refresh_seconds = max(0, int(DEFAULT_PAGE_REFRESH_SECONDS if refresh is None else refresh))
        if raw:
            self.__update_config()

    def get_state(self) -> bool:
        """
        返回插件是否处于可用状态。
        """
        return self._enabled and bool(self._base_url)

    def _current_config(self) -> Dict[str, Any]:
        """
        把内存里的配置还原成配置页需要的字典。
        """
        return {
            "enabled": self._enabled,
            "base_url": self._base_url,
            "cron": self._cron,
            "account_mode": self._account_mode,
            "selected_accounts": list(self._selected_accounts),
            "monitor_windows": list(self._monitor_windows),
            "threshold_mode": self._threshold_mode,
            "threshold": self._threshold,
            "notify": self._notify,
            "notify_recover": self._notify_recover,
            "notify_error": self._notify_error,
            "notify_once": self._notify_once,
            "cooldown_minutes": self._cooldown_minutes,
            "page_refresh_seconds": self._page_refresh_seconds,
        }

    def __update_config(self):
        """
        把归一化后的配置写回 MoviePilot。
        """
        self.update_config(self._current_config())

    @staticmethod
    def get_command() -> List[Dict[str, Any]]:
        """
        定义远程控制命令：发一条消息触发一次额度巡检。
        """
        return [{
            "cmd": "/magpie_quota",
            "event": EventType.PluginAction,
            "desc": "Magpie 额度巡检",
            "data": {"action": COMMAND_ACTION},
        }]

    @staticmethod
    def get_render_mode() -> Tuple[str, str]:
        """
        声明使用 Vue 联邦组件渲染插件界面，产物目录为 dist/assets。
        """
        return "vue", "dist/assets"

    def get_form(self) -> Tuple[List[dict], Dict[str, Any]]:
        """
        Vue 配置组件接收当前配置模型，但不回传已保存的 API Key。
        """
        config = self._current_config()
        config["api_key"] = ""
        config["api_key_set"] = bool(self._api_key)
        return [], config

    def get_page(self) -> List[dict]:
        """
        Vue 详情组件自行通过插件 API 获取页面数据。
        """
        return []

    def get_service(self) -> List[Dict[str, Any]]:
        """
        注册后台额度巡检的定时任务。
        """
        if not self._enabled or not self._cron:
            return []
        try:
            trigger = CronTrigger.from_crontab(self._cron, timezone=_now().tzinfo)
        except ValueError:
            logger.error(f"Magpie额度监控：cron 表达式无效，已跳过定时任务：{self._cron}")
            return []
        return [{
            "id": "MagpieQuota",
            "name": "Magpie 额度巡检",
            "trigger": trigger,
            "func": self.run_check,
            "kwargs": {},
        }]

    def get_api(self) -> List[Dict[str, Any]]:
        """
        注册 Vue 联邦界面使用的接口。
        """
        return [
            {
                "path": "/status",
                "endpoint": self.api_status,
                "methods": ["GET"],
                "auth": "bear",
                "summary": "查询额度快照",
            },
            {
                "path": "/windows",
                "endpoint": self.api_windows,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "探测账号与窗口",
            },
            {
                "path": "/test",
                "endpoint": self.api_test,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "测试网关连通性",
            },
            {
                "path": "/refresh",
                "endpoint": self.api_refresh,
                "methods": ["POST"],
                "auth": "bear",
                "summary": "立即巡检一次",
            },
        ]

    def get_gateway_name(self) -> str:
        """
        返回网关的展示名（地址里的主机名），不含任何凭据。
        """
        text = self._base_url.split("://", 1)[-1]
        return text.strip("/") or DEFAULT_BASE_URL

    def _fetch_payload(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        log_error: bool = True,
    ) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
        """
        请求网关的额度接口，可临时传入表单里的地址与密钥（不落盘）。

        直连网关，不走环境代理，避免本地/内网地址被 HTTP_PROXY 干扰。
        :return: (响应字典, None) 或 (None, {"type": 异常类名, "status": HTTP 状态或 None})
        """
        url = f"{_normalize_base_url(base_url) if base_url else self._base_url}/v1/magpie/quotas"
        request = urllib.request.Request(url, method="GET")
        request.add_header("Accept", "application/json")
        key = api_key or self._api_key
        if key:
            request.add_header("Authorization", f"Bearer {key}")
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        status: Optional[int] = None
        try:
            with opener.open(request, timeout=REQUEST_TIMEOUT) as response:
                status = getattr(response, "status", 200)
                raw = response.read()
        except urllib.error.HTTPError as err:
            if log_error:
                logger.error(f"Magpie额度监控：查询额度失败 HTTP {err.code}")
            return None, {"type": type(err).__name__, "status": err.code}
        except Exception as err:
            if log_error:
                logger.error(f"Magpie额度监控：查询额度失败 {type(err).__name__}")
            return None, {"type": type(err).__name__, "status": None}
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception as err:
            if log_error:
                logger.error(f"Magpie额度监控：额度响应解析失败 {type(err).__name__} HTTP {status}")
            return None, {"type": type(err).__name__, "status": status}
        if not isinstance(payload, dict):
            if log_error:
                logger.error(f"Magpie额度监控：额度响应结构异常 HTTP {status}")
            return None, {"type": "UnexpectedPayload", "status": status}
        return payload, None

    def _build_accounts(self, payload: Any) -> List[Dict[str, Any]]:
        """
        解析额度响应，并标出哪些账号与窗口在监控范围内。
        """
        accounts = parse_quota_payload(payload, self._threshold_mode, self._threshold)
        watched_accounts = set(select_accounts(accounts, self._account_mode, self._selected_accounts))
        for account in accounts:
            account["watched"] = account["key"] in watched_accounts
            watched_windows = {
                window["name"].lower()
                for window in select_windows(account, self._monitor_windows)
            }
            for window in account["windows"]:
                window["watched"] = window["name"].lower() in watched_windows
        return accounts

    def _build_aggregate(self, accounts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        把监控范围内所有账号的窗口按单位分组汇总。
        """
        account_count = 0
        grouped: Dict[str, Dict[str, Any]] = {}
        for account in accounts:
            if not account.get("watched"):
                continue
            account_count += 1
            for window in account.get("windows") or []:
                if not window.get("watched"):
                    continue
                unit = _window_unit(window)
                group = grouped.setdefault(unit, {"unit": unit, "windows": 0, "used": 0.0, "limit": 0.0, "remaining": 0.0})
                group["windows"] += 1
                amount = _to_number(window.get("amount"))
                limit = _to_number(window.get("limit"))
                remaining_amount = _to_number(window.get("remaining_amount"))
                if amount is not None:
                    group["used"] += amount
                if limit is not None and limit > 0:
                    group["limit"] += limit
                if remaining_amount is not None:
                    group["remaining"] += remaining_amount

        groups = []
        for group in grouped.values():
            pct = group["remaining"] / group["limit"] * 100.0 if group["limit"] > 0 else None
            low_value = group["remaining"] if self._threshold_mode == "absolute" else pct
            group["pct"] = None if pct is None else round(pct, 2)
            group["low"] = low_value is not None and low_value <= self._threshold
            group["used"] = round(group["used"], 2)
            group["limit"] = round(group["limit"], 2)
            group["remaining"] = round(group["remaining"], 2)
            groups.append(group)
        groups.sort(key=lambda item: item["windows"], reverse=True)
        primary = groups[0] if groups else {"used": 0.0, "limit": 0.0, "remaining": 0.0, "pct": None}
        return {
            "accounts": account_count,
            "windows": sum(group["windows"] for group in groups),
            "groups": groups,
            "amount": primary["used"],
            "limit": primary["limit"],
            "remaining_amount": primary["remaining"],
            "remaining_pct": primary["pct"],
            "low": any(group["low"] for group in groups),
        }

    def _snapshot(self, log_error: bool = True) -> Dict[str, Any]:
        """
        组装详情页需要的脱敏快照，接口失败时带上错误摘要。
        """
        payload, error = self._fetch_payload(log_error=log_error)
        accounts = self._build_accounts(payload) if payload is not None else []
        return {
            "checked_at": _now().isoformat(timespec="seconds"),
            "gateway": self.get_gateway_name(),
            "enabled": self._enabled,
            "threshold": {"mode": self._threshold_mode, "value": self._threshold},
            "account_mode": self._account_mode,
            "monitor_windows": list(self._monitor_windows),
            "page_refresh_seconds": self._page_refresh_seconds,
            "aggregate": self._build_aggregate(accounts),
            "accounts": accounts,
            "error": error,
        }

    def api_status(self) -> Dict[str, Any]:
        """
        详情页轮询接口：返回脱敏后的实时额度快照，不触发通知、不刷错误日志。
        """
        return self._snapshot(log_error=False)

    def api_windows(self, payload: dict = Body(default={})) -> Dict[str, Any]:
        """
        配置页下拉数据：按当前表单配置探测账号与窗口名称。
        """
        form = payload if isinstance(payload, dict) else {}
        probe_url = _to_text(form.get("base_url")) or None
        probe_key = _to_text(form.get("api_key")) or None
        result, error = self._fetch_payload(probe_url, probe_key)
        accounts = parse_quota_payload(result, self._threshold_mode, self._threshold) if result is not None else []
        window_names: List[str] = []
        for account in accounts:
            for window in account["windows"]:
                if window["name"] not in window_names:
                    window_names.append(window["name"])
        return {
            "checked_at": _now().isoformat(timespec="seconds"),
            "gateway": self.get_gateway_name(),
            "accounts": [{
                "key": account["key"],
                "display_name": account["display_name"],
                "provider": account["provider"],
                "plan": account["plan"],
                "last": account["last"],
                "windows": [window["name"] for window in account["windows"]],
            } for account in accounts],
            "windows": window_names,
            "error": error,
        }

    def api_test(self, payload: dict = Body(default={})) -> Dict[str, Any]:
        """
        配置页连通性测试：按当前表单配置连接，只返回账号与窗口数量。
        """
        form = payload if isinstance(payload, dict) else {}
        probe_url = _to_text(form.get("base_url")) or None
        probe_key = _to_text(form.get("api_key")) or None
        result, error = self._fetch_payload(probe_url, probe_key)
        if error or result is None:
            return {"success": False, "accounts": 0, "windows": 0, "error": error}
        accounts = parse_quota_payload(result, self._threshold_mode, self._threshold)
        return {
            "success": True,
            "accounts": len(accounts),
            "windows": sum(len(account["windows"]) for account in accounts),
            "error": None,
        }

    def api_refresh(self) -> Dict[str, Any]:
        """
        立即执行一次巡检，并返回本次的脱敏结果。
        """
        return self._run_check()

    def run_check(self):
        """
        定时任务入口：执行一次巡检，异常只记录类型。
        """
        try:
            self._run_check()
        except Exception as err:
            logger.error(f"Magpie额度监控：巡检异常 {type(err).__name__}")

    @eventmanager.register(EventType.PluginAction)
    def remote_check(self, event: Event):
        """
        响应远程命令，触发一次额度巡检。
        """
        if not event or not event.event_data:
            return
        if event.event_data.get("action") != COMMAND_ACTION:
            return
        self.run_check()

    def _run_check(self) -> Dict[str, Any]:
        """
        拉取额度并按阈值判断，必要时发送通知，返回脱敏的结果摘要。
        """
        summary = self._snapshot()
        del summary["page_refresh_seconds"]
        summary["notified"] = 0
        summary["recovered"] = 0
        summary["error"] = summary.get("error")
        if summary["error"]:
            self._message_failure(summary["error"])
            return summary

        state = self.get_data(ALERT_STATE_KEY) or {}
        now = time.time()
        cooldown = max(0, self._cooldown_minutes) * 60
        # 按监控范围整体聚合判断：所有账号的总额度低于阈值才告警，一整个范围只发一条
        state_key = "__aggregate__"
        aggregate = summary["aggregate"]
        previous = state.get(state_key) or {}
        already_notified = bool(previous.get("notified", previous.get("last_notified_at")))
        last_notified = float(previous.get("last_notified_at") or 0)
        if aggregate["low"]:
            should_notify = self._notify and (
                not already_notified
                if self._notify_once
                else (now - last_notified) >= cooldown
            )
            if should_notify:
                self._message_low_aggregate(aggregate)
                last_notified = now
                already_notified = True
                summary["notified"] += 1
            state[state_key] = {
                "last_notified_at": last_notified,
                "low": True,
                "notified": already_notified,
            }
        elif previous.get("low"):
            if self._notify and self._notify_recover:
                self._message_recover_aggregate(aggregate)
                summary["recovered"] += 1
            state.pop(state_key, None)
        # 旧版按窗口记录的状态已不再使用，清理掉
        for key in [key for key in state if key != state_key]:
            state.pop(key, None)
        self.save_data(ALERT_STATE_KEY, state)
        return summary

    @staticmethod
    def _remaining_text(window: Dict[str, Any]) -> str:
        """
        把窗口剩余百分比格式化成文本，缺值时说明未知。
        """
        remaining = window.get("remaining")
        if remaining is None:
            return "剩余比例未知"
        return f"剩余 {float(remaining):.1f}%"

    def _send_message(self, title: str, text: str):
        """
        统一的通知出口，发送失败只记录异常类型。
        """
        try:
            self.post_message(mtype=NotificationType.Plugin, title=title, text=text)
        except Exception as err:
            logger.error(f"Magpie额度监控：通知发送失败 {type(err).__name__}")

    def _aggregate_text(self, aggregate: Dict[str, Any]) -> str:
        """
        汇总额度的可读文本，不含账号名与凭据。
        """
        def format_number(value: Any) -> str:
            if value is None:
                return "—"
            return f"{float(value):.2f}".rstrip("0").rstrip(".")

        texts = []
        for group in aggregate.get("groups") or []:
            prefix = f"{group['unit']} " if len(aggregate.get("groups") or []) > 1 else ""
            pct = f"{group['pct']:.1f}%" if group.get("pct") is not None else "未知"
            texts.append(
                f"{prefix}合计剩余 {pct}（{format_number(group.get('remaining'))} / {format_number(group.get('limit'))}）"
            )
        if texts:
            return "；".join(texts)
        pct = aggregate.get("remaining_pct")
        return f"合计剩余 {pct:.1f}%" if pct is not None else "合计剩余未知"

    def _message_low_aggregate(self, aggregate: Dict[str, Any]):
        """
        发送监控范围合计低额度通知，一条消息覆盖所有账号。
        """
        scope = {"all": "全部账号", "active": "当前账号", "selected": "指定账号"}.get(
            self._account_mode, "监控范围"
        )
        text = f"{self.get_gateway_name()} · {scope}（{aggregate['accounts']} 个账号）· {self._aggregate_text(aggregate)}"
        logger.info(f"Magpie额度监控：{scope}合计低于阈值，{self._aggregate_text(aggregate)}")
        self._send_message("额度偏低：总剩余", text)

    def _message_recover_aggregate(self, aggregate: Dict[str, Any]):
        """
        发送监控范围合计额度恢复通知。
        """
        scope = {"all": "全部账号", "active": "当前账号", "selected": "指定账号"}.get(
            self._account_mode, "监控范围"
        )
        text = f"{self.get_gateway_name()} · {scope}（{aggregate['accounts']} 个账号）· {self._aggregate_text(aggregate)}"
        self._send_message("额度恢复：总剩余", text)

    def _message_failure(self, error: Dict[str, Any]):
        """
        接口异常时按配置通知，只给错误类型与状态码。
        """
        detail = _to_text(error.get("type")) or "UnknownError"
        status = error.get("status")
        if status:
            detail = f"{detail}（HTTP {status}）"
        if not (self._notify and self._notify_error):
            return
        try:
            last = float(self.get_data(ERROR_NOTIFY_KEY) or 0)
        except (TypeError, ValueError):
            last = 0
        now = time.time()
        if (now - last) < max(0, self._cooldown_minutes) * 60:
            return
        try:
            self.save_data(ERROR_NOTIFY_KEY, now)
        except Exception:
            pass
        self._send_message("Magpie 额度查询失败", f"{self.get_gateway_name()} 查询额度失败：{detail}")

    def stop_service(self):
        """
        退出插件，定时任务由宿主统一停止，这里没有需要手动释放的资源。
        """
        pass
