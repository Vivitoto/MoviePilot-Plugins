import html
import json
import random
import re
import time
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple

import pytz
import requests
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from requests import RequestException

from app.sdk.config import settings
from app.sdk.events import eventmanager, Event
from app.sdk.logging import logger
from app.plugins import _PluginBase
from app.schemas import NotificationType
from app.schemas.types import EventType

# 浏览侧动作（登录 / 过 Turnstile / 签到）
# 相对导入在插件被 MP 以包形式加载时生效；直接运行该文件时退回绝对导入。
try:
    from .mox_browser import (
        checkin_with_browser,
        login_with_browser,
        read_checkin_state,
    )
except ImportError:  # pragma: no cover
    from mox_browser import (  # type: ignore
        checkin_with_browser,
        login_with_browser,
        read_checkin_state,
    )


class MoxSignIn(_PluginBase):
    plugin_name = "Mox签到自用"
    plugin_desc = "自动登录魔性论坛签到。"
    plugin_icon = "https://raw.githubusercontent.com/Vivitoto/MoviePilot-Plugins/main/icons/moxsignin.png"
    plugin_version = "1.3.7"
    plugin_author = "Vivitoto"
    author_url = "https://github.com/Vivitoto"
    plugin_config_prefix = "moxsignin_"
    plugin_order = 20
    auth_level = 1

    _enabled = False
    _notify = True
    _onlyonce = False
    _cron = "10 9 * * *"
    _username = ""
    _password = ""
    _proxy_url = ""
    _manual_cookies = ""
    _base_url = "https://mox.moxing.chat"
    _timeout = 20
    _timezone = "Asia/Shanghai"
    _remember = True
    _user_id = ""
    _refresh_user_info = True
    _retry_count = 3
    _retry_interval_minutes = 5

    _scheduler: Optional[BackgroundScheduler] = None
    _history_key = "history"
    _last_result_key = "last_result"
    _user_info_key = "user_info"
    _asset_history_key = "asset_history"
    _retry_state_key = "retry_state"
    _group_name_map = {
        1: "魔域创造者 (管理员)",
        2: "魔域守护者 (超级版主)",
        3: "魔域长老 (版主)",
        10: "外院新生",
        11: "内院新生",
        12: "魔者（一）",
        13: "魔师（二）",
        14: "魔灵（三）",
        15: "魔王（四）",
        21: "魔皇（五）",
        22: "魔宗（六）",
        23: "魔尊（七）",
        24: "魔圣（八）",
        25: "魔帝（九）",
        26: "一年VIP（异火附体）",
        27: "永久VIP（炎帝）",
        31: "净莲妖火（异火）",
        34: "三年VIP（焚决大成）",
        35: "半年VIP（焚决残卷）",
        36: "虚无吞炎（异火）",
    }

    # 用户资料字段的取数顺序：站内签到页 → 签到页 discuz → 登录态 auth → 资料接口。
    # 站点把用户数据拆在几个地方，各给一部分，字段名还不统一。这里统一成一张表，
    # 按顺序取第一个非空值；以后站点加字段只要在这补一行，不用再逐个接口试。
    _profile_field_sources: Dict[str, Tuple[Tuple[str, str], ...]] = {
        'name': (('auth', 'name'), ('api', 'name')),
        'user_id': (('discuz', 'uid'), ('auth', 'discuz_user_id'), ('api', 'id')),
        'credits': (('site', 'credits'), ('discuz', 'credits'), ('api', 'credits')),
        'group_id': (('discuz', 'group_id'), ('auth', 'group_id'), ('api', 'group_id')),
        'level_group_id': (('discuz', 'level_group_id'), ('api', 'level_group_id')),
        'group_expiry': (('discuz', 'group_expiry'), ('auth', 'group_expiry'), ('api', 'group_expiry')),
        'rmb': (('discuz', 'rmb'), ('api', 'rmb')),
        'mobi': (('discuz', 'mobi'), ('api', 'mobi')),
        'free': (('discuz', 'free'), ('api', 'free')),
        'is_vip': (('discuz', 'is_vip'),),
        'medals': (('discuz', 'medals'), ('api', 'medal_ids')),
        'register_at': (('api', 'register_at'), ('auth', 'created_at')),
        'last_login': (('api', 'last_login'),),
        'last_sign_in': (('auth', 'last_sign_in'),),
        'sign_in_count': (('site', 'total_check_in'), ('auth', 'sign_in_count')),
        'posts': (('api', 'posts'),),
        'threads': (('api', 'threads'),),
        'oltime': (('api', 'oltime'),),
    }


    def init_plugin(self, config: dict = None):
        self.stop_service()
        try:
            if config:
                self._enabled = config.get("enabled", False)
                self._notify = config.get("notify", True)
                self._onlyonce = config.get("onlyonce", False)
                self._cron = config.get("cron") or "10 9 * * *"
                self._username = str(config.get("username") or "").strip()
                self._password = str(config.get("password") or "")
                self._proxy_url = str(config.get("proxy_url") or "").strip()
                self._manual_cookies = str(config.get("manual_cookies") or "").strip()
                self._base_url = str(config.get("base_url") or "https://mox.moxing.chat").strip().rstrip("/")
                self._timeout = max(1, int(config.get("timeout") or 20))
                self._remember = config.get("remember", True)
                self._user_id = str(config.get("user_id") or "").strip()
                self._refresh_user_info = config.get("refresh_user_info", True)
                retry_count = config.get("retry_count", 3)
                retry_interval = config.get("retry_interval_minutes", 5)
                self._retry_count = max(0, int(3 if retry_count in (None, "") else retry_count))
                self._retry_interval_minutes = max(1, int(5 if retry_interval in (None, "") else retry_interval))

            if self._onlyonce:
                logger.info("Mox签到自用：保存配置后执行一次")
                self._scheduler = BackgroundScheduler(timezone=settings.TZ)
                self._scheduler.add_job(
                    func=self.run_by_onlyonce,
                    trigger="date",
                    run_date=datetime.now(tz=pytz.timezone(settings.TZ)) + timedelta(seconds=3),
                    name="Mox签到自用",
                    kwargs={}
                )
                self._onlyonce = False
                self.__update_config()
                if self._scheduler.get_jobs():
                    self._scheduler.start()
        except Exception as e:
            logger.error(f"Mox签到自用初始化错误：{str(e)}", exc_info=True)

    def get_state(self) -> bool:
        # 有手动 cookie 时不需要账号密码也能跑
        return self._enabled and bool(
            (self._username and self._password) or self._manual_cookies
        )

    def __update_config(self):
        self.update_config({
            "enabled": self._enabled,
            "notify": self._notify,
            "onlyonce": self._onlyonce,
            "cron": self._cron,
            "username": self._username,
            "password": self._password,
            "proxy_url": self._proxy_url,
            "manual_cookies": self._manual_cookies,
            "base_url": self._base_url,
            "timeout": self._timeout,
            "timezone": self._timezone,
            "remember": self._remember,
            "user_id": self._user_id,
            "refresh_user_info": self._refresh_user_info,
            "retry_count": self._retry_count,
            "retry_interval_minutes": self._retry_interval_minutes,
        })

    @staticmethod
    def get_command() -> List[Dict[str, Any]]:
        return [{
            "cmd": "/mox_signin",
            "event": EventType.PluginAction,
            "desc": "执行魔性签到",
            "data": {"action": "mox_signin"}
        }]

    def get_api(self) -> List[Dict[str, Any]]:
        return [{
            "path": "/run",
            "endpoint": self.api_run,
            "methods": ["GET"],
            "summary": "执行签到"
        }]

    def get_service(self) -> List[Dict[str, Any]]:
        if not self._enabled or not self._cron:
            return []
        return [{
            "id": "MoxSignIn",
            "name": "Mox签到自用",
            "trigger": CronTrigger.from_crontab(self._cron),
            "func": self.run_by_cron,
            "kwargs": {}
        }]

    def get_form(self) -> Tuple[List[dict], Dict[str, Any]]:
        version = getattr(settings, "VERSION_FLAG", "v1")
        cron_field_component = "VCronField" if version == "v2" else "VTextField"
        return [
            {
                'component': 'VForm',
                'content': [
                    # ── Card 1：基本配置 ──────────────────────────────────
                    {
                        'component': 'VCard',
                        'props': {'variant': 'flat', 'class': 'mb-4'},
                        'content': [{
                            'component': 'VCardItem',
                            'content': [
                                {'component': 'div', 'props': {'class': 'text-subtitle-2 font-weight-bold mb-3'}, 'text': '🟢 基本配置'},
                                {
                                    'component': 'VRow',
                                    'content': [
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 4}, 'content': [{'component': 'VSwitch', 'props': {'model': 'enabled', 'label': '启用插件'}}]},
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 4}, 'content': [{'component': 'VSwitch', 'props': {'model': 'notify', 'label': '发送通知'}}]},
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 4}, 'content': [{'component': 'VSwitch', 'props': {'model': 'onlyonce', 'label': '保存后执行一次'}}]},
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 4}, 'content': [{'component': 'VSwitch', 'props': {'model': 'remember', 'label': '保持登录'}}]},
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 4}, 'content': [{'component': 'VSwitch', 'props': {'model': 'refresh_user_info', 'label': '刷新用户信息'}}]},
                                    ]
                                }
                            ]
                        }]
                    },
                    # ── Card 2：账号与站点 ──────────────────────────────
                    {
                        'component': 'VCard',
                        'props': {'variant': 'flat', 'class': 'mb-4'},
                        'content': [{
                            'component': 'VCardItem',
                            'content': [
                                {'component': 'div', 'props': {'class': 'text-subtitle-2 font-weight-bold mb-3'}, 'text': '👤 账号与站点'},
                                {
                                    'component': 'VRow',
                                    'content': [
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 6}, 'content': [{'component': 'VTextField', 'props': {'model': 'username', 'label': '用户名'}}]},
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 6}, 'content': [{'component': 'VTextField', 'props': {'model': 'password', 'label': '密码', 'type': 'password'}}]},
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 6}, 'content': [{'component': 'VTextField', 'props': {'model': 'user_id', 'label': '用户ID（可选）', 'placeholder': '留空自动获取（Discuz 编号）'}}]},
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 6}, 'content': [{'component': 'VTextField', 'props': {'model': 'base_url', 'label': '站点地址', 'placeholder': 'https://mox.moxing.chat'}}]},
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 6}, 'content': [{'component': 'VTextField', 'props': {'model': 'proxy_url', 'label': '代理地址', 'placeholder': 'http://127.0.0.1:7890'}}]},
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 6}, 'content': [{'component': 'VTextField', 'props': {'model': 'timeout', 'label': '请求超时（秒）', 'type': 'number', 'placeholder': '20'}}]},
                                        {'component': 'VCol', 'props': {'cols': 12}, 'content': [
                                            {'component': 'VTextarea', 'props': {'model': 'manual_cookies', 'label': '手动 Cookie', 'rows': 3, 'auto-grow': True, 'placeholder': 'mox_session=...; XSRF-TOKEN=...; remember_web_...=...'}},
                                            {'component': 'div', 'props': {'class': 'text-body-2 text-medium-emphasis mt-1'}, 'text': '💡 站点登录已启用滑块人机验证，自动登录成功率低。在浏览器登录后，DevTools → Network → 任意请求 → 复制 Cookie 请求头整段粘贴到这里。留空则依次尝试上次缓存的 cookie、账号密码自动登录。'}
                                        ]},
                                    ]
                                }
                            ]
                        }]
                    },
                    # ── Card 3：定时与重试 ──────────────────────────────
                    {
                        'component': 'VCard',
                        'props': {'variant': 'tonal', 'class': 'mb-2'},
                        'content': [{
                            'component': 'VCardItem',
                            'content': [
                                {'component': 'div', 'props': {'class': 'text-subtitle-2 font-weight-bold mb-3'}, 'text': '⏰ 定时与重试'},
                                {
                                    'component': 'VRow',
                                    'content': [
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 6}, 'content': [{'component': cron_field_component, 'props': {'model': 'cron', 'label': '定时任务', 'placeholder': '10 9 * * *'}}]},
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 3}, 'content': [{'component': 'VTextField', 'props': {'model': 'retry_count', 'label': '失败重试次数', 'type': 'number', 'placeholder': '3'}}]},
                                        {'component': 'VCol', 'props': {'cols': 12, 'md': 3}, 'content': [{'component': 'VTextField', 'props': {'model': 'retry_interval_minutes', 'label': '重试间隔（分钟）', 'type': 'number', 'placeholder': '5'}}]},
                                        {'component': 'VCol', 'props': {'cols': 12}, 'content': [
                                            {'component': 'div', 'props': {'class': 'text-body-2 text-medium-emphasis mt-1'}, 'text': '💡 定时任务触发失败后自动重试，限当天内；自动定时首轮会随机延时 1-30 分钟，失败重试按配置间隔准时触发。'}
                                        ]},
                                    ]
                                }
                            ]
                        }]
                    },
                ]
            }
        ], {
            "enabled": False,
            "notify": True,
            "onlyonce": False,
            "cron": "10 9 * * *",
            "username": "",
            "password": "",
            "proxy_url": "",
            "manual_cookies": "",
            "base_url": "https://mox.moxing.chat",
            "timeout": 20,
            "timezone": "Asia/Shanghai",
            "remember": True,
            "user_id": "",
            "refresh_user_info": True,
            "retry_count": 3,
            "retry_interval_minutes": 5,
        }

    def get_page(self) -> List[dict]:
        last_result = self.get_data(self._last_result_key) or {}
        history = self.get_data(self._history_key) or []
        user_info = self.get_data(self._user_info_key) or {}
        asset_history = self.get_data(self._asset_history_key) or []
        if not last_result and not history and not user_info:
            return [{'component': 'div', 'text': '暂无数据', 'props': {'class': 'text-center'}}]

        history = sorted(history, key=lambda x: x.get('executed_at', ''), reverse=True) if history else []
        username = user_info.get('username', self._username or '未知用户')
        user_id_value = self._user_id or user_info.get('user_id') or '未获取'
        member_status = dict(user_info.get('member_status') or {})
        assets = user_info.get('assets') or {}

        group_name = member_status.get('用户组') or user_info.get('member_status_raw', '暂无')
        level_name = member_status.get('积分等级') or '暂无'
        register_at = member_status.get('注册时间', '-')
        last_login = member_status.get('上次登录', '-')
        sign_in_count = member_status.get('累计签到', '-')
        posts_count = member_status.get('发帖数', '-')
        oltime_text = member_status.get('在线时长', '-')
        credits = member_status.get('积分', '-')

        def _metric_card(label: str, value: str, color: str, cols: Dict[str, int] = None) -> Dict[str, Any]:
            props = {'cols': 6, 'sm': 4, 'md': 2}
            if cols:
                props.update(cols)
            color_map = {
                'primary': ('rgba(25,118,210,.08)', 'rgba(25,118,210,.22)', '#1565C0'),
                'secondary': ('rgba(123,31,162,.08)', 'rgba(123,31,162,.22)', '#6A1B9A'),
                'warning': ('rgba(245,124,0,.10)', 'rgba(245,124,0,.24)', '#E65100'),
                'success': ('rgba(46,125,50,.08)', 'rgba(46,125,50,.22)', '#2E7D32'),
            }
            bg, border, text_color = color_map.get(color, color_map['primary'])
            return {
                'component': 'VCol',
                'props': props,
                'content': [{
                    'component': 'div',
                    'props': {'style': f'background:{bg};border:1px solid {border};border-radius:10px;padding:7px 10px;min-height:54px;'},
                    'content': [
                        {'component': 'div', 'props': {'class': 'text-caption text-medium-emphasis'}, 'text': label},
                        {'component': 'div', 'props': {'class': 'text-subtitle-2 font-weight-bold text-truncate', 'style': f'color:{text_color};'}, 'text': value or '-'}
                    ]
                }]
            }

        def _meta_chip(label: str, value: str) -> Dict[str, Any]:
            return {
                'component': 'div',
                'props': {'class': 'text-caption', 'style': 'background:rgba(0,0,0,.04);border-radius:999px;padding:3px 9px;'},
                'text': f'{label}：{value or "-"}'
            }

        def _chip(text: str, color: str) -> Dict[str, Any]:
            return {'component': 'VChip', 'props': {'size': 'x-small', 'variant': 'tonal', 'color': color}, 'text': text or '-'}

        def _status_chip(text: Any) -> Dict[str, Any]:
            value = str(text or '-')
            if '失败' in value:
                return _chip(value, 'error')
            if '未' in value or value == '否':
                return _chip(value, 'warning')
            if '已签到' in value:
                return _chip(value, 'info')
            if '成功' in value or value == '是':
                return _chip(value, 'success')
            return _chip(value, 'primary')

        def _source_chip(text: Any) -> Dict[str, Any]:
            value = str(text or '-')
            return _chip(value, 'info' if '自动' in value else 'warning')

        page = [{
            'component': 'VCard',
            'props': {'variant': 'flat', 'class': 'mb-3'},
            'content': [
                {'component': 'VCardText', 'props': {'class': 'py-3'}, 'content': [
                    {'component': 'div', 'props': {'class': 'd-flex align-center justify-space-between mb-2'}, 'content': [
                        {'component': 'div', 'content': [
                            {'component': 'div', 'props': {'class': 'text-subtitle-1 font-weight-bold'}, 'text': username},
                            {'component': 'div', 'props': {'class': 'text-caption text-medium-emphasis'}, 'text': f'ID：{user_id_value}'}
                        ]},
                        {'component': 'VChip', 'props': {'size': 'small', 'variant': 'tonal', 'color': 'primary'}, 'text': group_name}
                    ]},
                    {'component': 'VRow', 'props': {'dense': True, 'class': 'mb-1'}, 'content': [
                        _metric_card('积分', str(credits), 'primary'),
                        _metric_card('等级', level_name, 'secondary'),
                        _metric_card('软妹币', str(assets.get('软妹币', '-')), 'warning'),
                        _metric_card('交易魔币', str(assets.get('交易魔币', '-')), 'warning'),
                        _metric_card('绑定魔币', str(assets.get('绑定魔币', '-')), 'success'),
                    ]},
                    {'component': 'div', 'props': {'class': 'd-flex flex-wrap ga-2 mt-2'}, 'content': [
                        _meta_chip('注册', register_at),
                        _meta_chip('上次登录', last_login),
                        _meta_chip('累计签到', sign_in_count),
                        _meta_chip('发帖', posts_count),
                        _meta_chip('在线', oltime_text),
                    ]}
                ]}
            ]
        }]

        chart_card = self._asset_chart_card(asset_history)
        if chart_card:
            chart_card['props']['class'] = 'mb-3'
            chart_card['content'][0]['props'] = {'class': 'text-subtitle-1 py-2'}
            chart_card['content'][0]['text'] = '📈 资产趋势图'
            if chart_card.get('content') and len(chart_card['content']) > 1:
                chart_card['content'][1]['props']['height'] = 220
            page.append(chart_card)

        page.append({
            'component': 'VCard',
            'props': {'variant': 'flat', 'class': 'mb-3'},
            'content': [
                {'component': 'VCardTitle', 'props': {'class': 'text-subtitle-1 py-2'}, 'text': f'🗂️ 执行记录（共 {len(history)} 条）'},
                {'component': 'VTable', 'props': {'density': 'compact', 'hover': True}, 'content': [
                    {'component': 'thead', 'content': [{
                        'component': 'tr', 'content': [
                            {'component': 'th', 'props': {'style': 'text-align:center; width: 26%;'}, 'text': '时间'},
                            {'component': 'th', 'props': {'style': 'text-align:center; width: 14%;'}, 'text': '触发方式'},
                            {'component': 'th', 'props': {'style': 'text-align:center; width: 12%;'}, 'text': '登录'},
                            {'component': 'th', 'props': {'style': 'text-align:center; width: 16%;'}, 'text': '签到'},
                            {'component': 'th', 'props': {'style': 'text-align:center; width: 20%;'}, 'text': '奖励'},
                            {'component': 'th', 'props': {'style': 'text-align:center; width: 12%;'}, 'text': '完成'},
                        ]
                    }]},
                    {'component': 'tbody', 'content': [{
                        'component': 'tr', 'content': [
                            {'component': 'td', 'props': {'style': 'text-align:center;'}, 'text': item.get('executed_at', '-')},
                            {'component': 'td', 'props': {'style': 'text-align:center;'}, 'content': [_source_chip(item.get('source_text') or self._source_text(item.get('source')))]},
                            {'component': 'td', 'props': {'style': 'text-align:center;'}, 'content': [_status_chip(item.get('login_status', '-'))]},
                            {'component': 'td', 'props': {'style': 'text-align:center;'}, 'content': [_status_chip(item.get('signin_status', '-'))]},
                            {'component': 'td', 'props': {'style': 'text-align:center;'}, 'text': item.get('reward_text', '-')},
                            {'component': 'td', 'props': {'style': 'text-align:center;'}, 'content': [_status_chip('是' if (item.get('finished') or item.get('signin_status') == '今日已签到') else '否')]},
                        ]
                    } for item in history[:30]]}
                ]}
            ]
        })

        return page

    def api_run(self):
        return self.run_once(source="api")

    def run_by_cron(self):
        """供主调度器调用：定时任务执行"""
        self._log_step("【run_by_cron】被主调度器调用，source=cron")
        return self.run_once(source="cron")

    def run_by_onlyonce(self):
        """供初始化调度器调用：保存后执行一次"""
        self._log_step("【run_by_onlyonce】被初始化调度器调用，source=onlyonce")
        return self.run_once(source="onlyonce")

    @eventmanager.register(EventType.PluginAction)
    def remote_run(self, event: Event):
        if not event or not event.event_data:
            return
        if event.event_data.get("action") != "mox_signin":
            return
        self.run_once(source="command")

    def _session(self) -> requests.Session:
        session = requests.Session()
        session.headers.update({
            "user-agent": "Mozilla/5.0",
            "accept": "application/json, text/plain, */*",
            "x-requested-with": "XMLHttpRequest",
        })
        if self._proxy_url:
            session.proxies.update({"http": self._proxy_url, "https": self._proxy_url})
        return session

    def _get_with_retry(self, session: requests.Session, url: str, label: str, **kwargs) -> requests.Response:
        """GET helper for flaky WebDAV/forum pages.

        Mox occasionally closes the response before the declared content-length
        is fully read. Retrying idempotent GET requests avoids failing the whole
        sign-in flow on a transient IncompleteRead while keeping POST sign-in
        requests single-shot.
        """
        attempts = 3
        last_error = None
        for attempt in range(1, attempts + 1):
            try:
                resp = session.get(url, timeout=self._timeout, **kwargs)
                resp.raise_for_status()
                return resp
            except RequestException as e:
                last_error = e
                if attempt < attempts:
                    wait_seconds = min(2 * attempt, 5)
                    self._log_step(f"{label}失败，{wait_seconds} 秒后重试（{attempt}/{attempts}）：{e}")
                    time.sleep(wait_seconds)
        raise last_error

    def _extract_csrf(self, html_text: str) -> str:
        match = re.search(r'csrf-token" content="([^"]+)"', html_text)
        if not match:
            raise RuntimeError("站点页面缺少 csrf token")
        return match.group(1)

    def _extract_page_data(self, html_text: str) -> Dict[str, Any]:
        match = re.search(r'data-page="(.*?)"', html_text)
        if not match:
            return {}
        raw = html.unescape(match.group(1))
        try:
            return json.loads(raw)
        except Exception:
            return {}

    def _captcha(self, session: requests.Session) -> Dict[str, str]:
        """已废弃：站点把图片验证码换成了 Cloudflare Turnstile。

        保留这个空壳是为了兼容可能存在的旧调用点，实际不再使用。
        现在登录和签到的验证都由 mox_browser 阶段的 cloakbrowser 完成
        （Turnstile token 无法用 requests 伪造）。

        历史：2026-10-24 前后站点还把验证码图片字段从 image 改成 img，
        当时靠双字段兼容撑着；再往后整个机制就换成 Turnstile 了。
        """
        raise RuntimeError(
            "图片验证码方案已失效，站点改用 Cloudflare Turnstile；"
            "请通过 mox_browser.login_with_browser / checkin_with_browser 完成验证"
        )

    def _login(self, session: requests.Session):
        """登录并拿到可用会话。

        站点登录已换成 GoCaptcha 人机验证（登录接口要 captcha_pass），
        纯 requests 拿不到，cloakbrowser 走浏览器登录也要过滑块，自动成功率低。
        所以按这个顺序取会话：

          1. 配置里填了「手动 Cookie」就用它（人手动过滑块，最可靠）
          2. 否则用上次登录缓存下来的 cookie
          3. 都没有才开浏览器登录

        cookie 全都失效时：在浏览器里登录一次，把 DevTools 里
        Cookie 请求头那一整段（形如 a=1; b=2）贴进「手动 Cookie」配置项。
        """
        manual = self._parse_manual_cookies(self._manual_cookies)
        if manual:
            if self._apply_cookies(session, manual) and self._probe_session(session):
                self._log_step(f"使用手动配置的cookie（{len(manual)} 项），跳过登录")
                return {"success": True, "reused": True, "manual": True}
            self._log_step("手动配置的cookie已失效，请重新登录站点后更新配置")

        cached = self._load_cached_cookies()
        if cached:
            if self._apply_cookies(session, cached) and self._probe_session(session):
                self._log_step("复用已保存的cookie，跳过登录")
                return {"success": True, "reused": True}
            self._log_step("已保存的cookie失效，重新登录")

        try:
            result = login_with_browser(
                base_url=self._base_url,
                username=self._username,
                password=self._password,
                proxy=self._proxy_url,
                remember=bool(self._remember),
                timeout=self._timeout,
                log=self._log_step,
            )
        except Exception as exc:
            raise RuntimeError(
                f"自动登录失败：{exc}。站点登录需要人机验证，"
                f"请在浏览器登录后把 Cookie 填到插件配置的「手动 Cookie」里"
            ) from exc

        if not result.ok:
            raise RuntimeError(
                f"登录失败：{result.message}。站点登录需要人机验证，"
                f"请在浏览器登录后把 Cookie 填到插件配置的「手动 Cookie」里"
            )

        if not result.cookies:
            raise RuntimeError("登录成功但没有拿到cookie")

        self._apply_cookies(session, result.cookies)
        self._save_cached_cookies(result.cookies)
        self._log_step(f"登录成功，已缓存 {len(result.cookies)} 个cookie")

        if not self._probe_session(session):
            raise RuntimeError("登录后会话验证失败（签到页仍要求登录）")

        return {"success": True, "reused": False}

    @staticmethod
    def _resolve_uid(props: Dict[str, Any], configured: str = "") -> str:
        """资料接口要的是 Discuz 侧的 uid，不是 auth.user.id。

        auth.user.id 是 Laravel 用户 id，auth.user.discuz_user_id 才是 Discuz 编号。
        两个混用不会报错，只会静默返回另一个用户的资料（实测 laravel id 对应的
        是别的账号），所以这里优先 discuz_user_id，配置里显式填了才用配置值。
        """
        if configured:
            return str(configured).strip()
        user = ((props.get('auth') or {}).get('user') or {})
        return str(user.get('discuz_user_id') or user.get('id') or '').strip()

    # ---------- cookie 缓存 ----------

    @staticmethod
    def _parse_manual_cookies(text: str) -> Dict[str, str]:
        """把手动粘贴的 cookie 文本解析成 name->value。

        支持浏览器 DevTools 里直接复制的这几种形式，混着写也行：
            mox_session=abc; XSRF-TOKEN=def; remember_web_xxx=ghi
            mox_session=abc\nXSRF-TOKEN=def
        名字前面误带的 "Cookie:" 前缀会去掉；值里出现的等号保留。
        """
        out: Dict[str, str] = {}
        raw = str(text or "").strip()
        if not raw:
            return out
        raw = re.sub(r"^\s*cookie\s*:\s*", "", raw, flags=re.I)
        for part in re.split(r"[;\n\r]+", raw):
            part = part.strip()
            if not part or "=" not in part:
                continue
            name, value = part.split("=", 1)
            name = name.strip()
            value = value.strip().strip('"')
            if name:
                out[name] = value
        return out

    def _cached_cookie_key(self) -> str:
        return "cached_cookies"

    def _load_cached_cookies(self) -> Dict[str, str]:
        """读取上次登录保存的 cookie。"""
        try:
            data = self.get_data(self._cached_cookie_key())
        except Exception:
            return {}
        if not isinstance(data, dict):
            return {}
        # 只保留字符串值，避免历史数据里混进奇怪结构
        return {str(k): str(v) for k, v in data.items() if isinstance(v, (str, int, float))}

    def _save_cached_cookies(self, cookies: Dict[str, str]) -> None:
        try:
            self.save_data(self._cached_cookie_key(), dict(cookies))
        except Exception as exc:
            self._log_step(f"保存cookie缓存失败（不影响本次执行）：{exc}")

    def _apply_cookies(self, session: requests.Session, cookies: Dict[str, str]) -> bool:
        if not cookies:
            return False
        domain = self._base_url.split("//", 1)[-1].split("/", 1)[0]
        for name, value in cookies.items():
            try:
                session.cookies.set(name, value, domain=domain, path="/")
            except Exception:
                try:
                    session.cookies.set(name, value)
                except Exception:
                    continue
        return True

    def _probe_session(self, session: requests.Session) -> bool:
        """验证会话是否有效：能打开签到页且不被踢到登录页。

        **不能把 Cloudflare 的 403 当成会话失效。** 站点挡在 CF 后面，
        requests 没有 cf_clearance 就会拿到挑战页；浏览器却完全能进。
        这种情况判 False 会让刚登录成功的流程整个失败。
        真正的登录态判断交给 checkin_with_browser（看是否被踢回 /login）。
        """
        try:
            resp = session.get(
                f"{self._base_url}/forum/sign",
                timeout=self._timeout,
                allow_redirects=True,
            )
        except Exception:
            return False

        final_url = str(getattr(resp, "url", "") or "")
        if "/login" in final_url:
            return False

        if resp.status_code != 200:
            body = (resp.text or "")[:3000]
            if (resp.status_code in (403, 429)
                    or "Just a moment" in body
                    or "Attention Required" in body):
                self._log_step("会话探测被 Cloudflare 拦截，交由浏览器判定")
                return True
            return False

        # 页面里能读到 auth.user 才算真的进去了
        page = self._extract_page_data(resp.text)
        props = page.get("props", {}) if isinstance(page, dict) else {}
        auth = props.get("auth", {}) if isinstance(props, dict) else {}
        if auth.get("user"):
            return True
        # props 解析不到（页面结构变了）也不要一口咬定失效
        if not props:
            self._log_step("会话探测页面无法解析，交由浏览器判定")
            return True
        return False

    def _load_sign_page(self, session: requests.Session) -> Tuple[str, Dict[str, Any]]:
        try:
            resp = self._get_with_retry(session, f"{self._base_url}/forum/sign", "打开签到页")
        except RequestException as e:
            raise RuntimeError(f"打开签到页失败：{e}") from e
        csrf = self._extract_csrf(resp.text)
        session.headers.update({"x-csrf-token": csrf, "referer": f"{self._base_url}/forum/sign"})
        page = self._extract_page_data(resp.text)
        return resp.text, page.get("props", {}) if isinstance(page, dict) else {}

    def _ensure_timezone(self, session: requests.Session, props: Dict[str, Any]) -> Optional[str]:
        auth = props.get("auth", {}) if isinstance(props, dict) else {}
        user = auth.get("user") or {}
        if user.get("timezone"):
            return None
        try:
            resp = session.post(f"{self._base_url}/api/forum/check-in/timezone/update", json={"timezone": self._timezone}, timeout=self._timeout)
            resp.raise_for_status()
        except RequestException as e:
            raise RuntimeError(f"时区设置失败：{e}") from e
        return f"已自动设置时区为 {self._timezone}"

    def _reward_from_props(self, props: Dict[str, Any], index: Any) -> Optional[Dict[str, Any]]:
        rewards = props.get("rewardsReal") or []
        try:
            idx = int(index)
        except Exception:
            return None
        return rewards[idx] if 0 <= idx < len(rewards) else None

    def _log_step(self, message: str):
        logger.info(f"{self.plugin_name}：{message}")

    def _notify_text(self, result: Dict[str, Any]) -> str:
        trigger = self._source_text(result.get('source'))
        refresh_status = result.get('refresh_status', '未刷新')
        lines = [
            '✨ Mox 签到结果',
            '━━━━━━━━━━',
            f"🕒 执行时间：{result.get('executed_at', '-')}",
            f"🚦 触发方式：{trigger}",
            f"🔐 登录状态：{result.get('login_status', '-')}",
            f"✍️ 签到状态：{result.get('signin_status', '-')}",
            f"🔢 验证码：{result.get('captcha_result', '-')}",
            f"🎁 奖励结果：{result.get('reward_text', '无')}",
            f"👤 刷新资料：{refresh_status}",
            f"📝 结果说明：{result.get('message', '-')}",
        ]
        return "\n".join(lines)

    def _source_text(self, source: Any) -> str:
        source_value = str(source or '').strip().lower()
        if source_value in {'cron', 'scheduler', 'schedule', 'service', 'auto', 'automatic', 'retry'}:
            return '自动触发'
        if source_value in {'command', 'api', 'manual', 'onlyonce'}:
            return '手动触发'
        return '自动触发' if 'cron' in source_value or 'sched' in source_value else '手动触发'

    def _save_result(self, result: Dict[str, Any]):
        history = self.get_data(self._history_key) or []
        if not isinstance(history, list):
            history = []
        result_day = str(result.get('executed_at') or '')[:10]
        result_source = str(result.get('source') or '').strip().lower()
        result_label = str(result.get('result_label') or '')
        auto_sources = {'cron', 'scheduler', 'schedule', 'service', 'auto', 'automatic', 'retry'}
        if result_day and result_source == 'retry' and result_label in {'成功', '已签到'}:
            history = [
                item for item in history
                if not (
                    str(item.get('executed_at') or '').startswith(result_day)
                    and str(item.get('source') or '').strip().lower() in auto_sources
                    and str(item.get('result_label') or '') == '失败'
                )
            ]
        history.append(result)
        history = sorted(history, key=lambda x: x.get('executed_at', ''), reverse=True)[:30]
        self.save_data(self._history_key, history)
        self.save_data(self._last_result_key, result)

    def _to_number(self, value: Any) -> float:
        if value is None:
            return 0.0
        if isinstance(value, (int, float)):
            return float(value)
        m = re.search(r'-?\d+(?:\.\d+)?', str(value).replace(',', ''))
        return float(m.group(0)) if m else 0.0

    def _group_name(self, group_id: Any) -> str:
        try:
            gid = int(group_id)
        except Exception:
            return str(group_id or '-')
        return self._group_name_map.get(gid, str(gid))

    def _save_asset_point(self, user_info: Dict[str, Any]):
        assets = user_info.get('assets') or {}
        if not assets:
            return
        items = list(assets.items())[:3]
        point = {'day': datetime.now().strftime('%Y-%m-%d')}
        for idx, (k, v) in enumerate(items, start=1):
            point[f'label{idx}'] = k
            point[f'value{idx}'] = self._to_number(v)
        history = self.get_data(self._asset_history_key) or []
        history = [x for x in history if x.get('day') != point['day']]
        history.append(point)
        history = sorted(history, key=lambda x: x.get('day', ''), reverse=True)[:30]
        self.save_data(self._asset_history_key, list(reversed(history)))

    def _search_user_id(self, session: requests.Session, username: str) -> Optional[str]:
        candidates = [
            {'keyword': username},
            {'q': username},
            {'keyword': username, 'type': 'user'},
            {'query': username},
        ]
        for params in candidates:
            try:
                resp = session.get(f"{self._base_url}/forum/search", params=params, timeout=self._timeout)
                if resp.status_code != 200:
                    continue
                match = re.search(r'/forum/profile/(\d+)', resp.text)
                if match:
                    return match.group(1)
                decoded = html.unescape(resp.text)
                match = re.search(r'"url":"\\?/forum/profile/(\d+)"', decoded)
                if match:
                    return match.group(1)
            except Exception:
                continue
        return None

    def _parse_info_pairs(self, text: str) -> Dict[str, str]:
        pairs = {}
        lines = [x.strip(' ：:') for x in text.splitlines() if x.strip()]
        i = 0
        while i < len(lines) - 1:
            key = lines[i]
            val = lines[i + 1]
            if len(key) <= 20 and key not in pairs:
                pairs[key] = val
                i += 2
            else:
                i += 1
        if not pairs:
            for line in lines:
                match = re.match(r'([^：:]{1,20})[：:](.+)', line)
                if match:
                    pairs[match.group(1).strip()] = match.group(2).strip()
        return pairs

    def _extract_dt_dd_pairs(self, html_text: str, title: str) -> Dict[str, str]:
        pattern = rf'{title}</h3>(.*?)(?:</div>\s*<div class="bg-white|<!---->|</div>\s*</div>)'
        match = re.search(pattern, html_text, re.S)
        if not match:
            return {}
        section = match.group(1)
        pairs = {}
        for key, value in re.findall(r'<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>', section, re.S):
            k = re.sub(r'<[^>]+>', '', html.unescape(key)).strip()
            v = re.sub(r'<[^>]+>', '', html.unescape(value)).strip()
            if k and v:
                pairs[k] = v
        return pairs

    def _extract_asset_cards(self, html_text: str) -> Dict[str, str]:
        match = re.search(r'虚拟资产</h3>(.*?)(?:</div>\s*<div class="bg-white|<!---->|</div>\s*</div>)', html_text, re.S)
        if not match:
            return {}
        section = match.group(1)
        assets = {}
        for value, name in re.findall(r'<dd[^>]*>(.*?)</dd>\s*<dt[^>]*>(.*?)</dt>', section, re.S):
            n = re.sub(r'<[^>]+>', '', html.unescape(name)).strip()
            v = re.sub(r'<[^>]+>', '', html.unescape(value)).strip()
            if n and v:
                assets[n] = v
        return assets

    def _fetch_profile_sections(self, session: requests.Session, props: Dict[str, Any]) -> Dict[str, Any]:
        user_info = {
            'username': self._username,
            'user_id': self._user_id or '',
            'profile_url': '',
            'member_status': {},
            'member_status_raw': '',
            'assets': {},
            'assets_raw': '',
        }
        auth_user = (props.get('auth') or {}).get('user') or {}
        user_id = self._resolve_uid(props, self._user_id)
        if auth_user.get('name'):
            user_info['username'] = auth_user.get('name')

        profile_url = ''
        if user_id:
            profile_url = f"{self._base_url}/forum/profile/{user_id}"

        if not profile_url:
            candidate_urls = []
            for key in ['profile_url', 'profileUrl', 'url', 'link']:
                value = auth_user.get(key)
                if isinstance(value, str) and '/forum/profile/' in value:
                    candidate_urls.append(value)
            for value in props.values() if isinstance(props, dict) else []:
                if isinstance(value, str) and '/forum/profile/' in value:
                    candidate_urls.append(value)
            if candidate_urls:
                raw_url = candidate_urls[0]
                profile_url = raw_url if raw_url.startswith('http') else f"{self._base_url}{raw_url}"
                match = re.search(r'/forum/profile/(\d+)', profile_url)
                if match:
                    user_id = match.group(1)

        if not profile_url and self._username:
            user_id = self._search_user_id(session, self._username)
            if user_id:
                profile_url = f"{self._base_url}/forum/profile/{user_id}"

        if not profile_url and self._user_id:
            profile_url = f"{self._base_url}/forum/profile/{self._user_id}"

        if not profile_url:
            home_resp = self._get_with_retry(session, f"{self._base_url}/forum/sign", "打开签到页")
            match = re.search(r'/forum/profile/(\d+)', home_resp.text)
            if match:
                user_id = match.group(1)
                profile_url = f"{self._base_url}/forum/profile/{user_id}"

        if not profile_url:
            return user_info

        user_info['profile_url'] = profile_url
        user_info['user_id'] = str(user_id or self._user_id or '')
        resp = self._get_with_retry(session, profile_url, "打开用户主页")
        self._log_step(f"已获取用户主页：{profile_url}")
        html_text = resp.text
        text = re.sub(r'<[^>]+>', '\n', html_text)
        text = html.unescape(text)
        text = re.sub(r'\n+', '\n', text)

        member_pairs = self._extract_dt_dd_pairs(html_text, '会员状态')
        asset_pairs = self._extract_asset_cards(html_text)
        account_pairs = self._extract_dt_dd_pairs(html_text, '账户信息')

        member_match = re.search(r'会员状态(.*?)(虚拟资产|$)', text, re.S)
        assets_match = re.search(r'虚拟资产(.*?)(账户信息|勋章|成就|最近访客|$)', text, re.S)
        member_raw = member_match.group(1).strip() if member_match else ''
        assets_raw = assets_match.group(1).strip() if assets_match else ''

        user_info['member_status_raw'] = member_raw or '暂无'
        user_info['assets_raw'] = assets_raw or '暂无'
        user_info['member_status'] = member_pairs or self._parse_info_pairs(member_raw)
        user_info['assets'] = asset_pairs or self._parse_info_pairs(assets_raw)

        if account_pairs:
            user_info['member_status'].update({k: v for k, v in account_pairs.items() if k not in user_info['member_status']})

        if not user_info['assets'] and assets_raw:
            for match in re.finditer(r'([\u4e00-\u9fa5A-Za-z0-9_\-]{1,20})[：: ]+([^\n]{1,80})', assets_raw):
                user_info['assets'][match.group(1).strip()] = match.group(2).strip()

        if not user_info.get('username') or user_info.get('username') == self._username:
            profile_name = re.search(r'个人主页\s*\n\s*([^\n]+)', text)
            if profile_name:
                user_info['username'] = profile_name.group(1).strip()
        return user_info

    def _build_user_info(self, payload: Dict[str, Any], uid: str,
                         props: Optional[Dict[str, Any]] = None,
                         auth_user: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """把几个来源的用户资料合并成统一结构。

        站点把用户数据拆成三份，每份只给一部分字段，名字还不统一：
          - 签到页 props：credits（站内积分展示口径）、discuz（用户组 + 三个币种余额）
          - 签到页 props.auth.user：用户名、discuz_user_id、最后签到时间
          - 资料接口 user-profile-data：注册时间、发帖数、在线时长

        任何单一来源都不完整：只看资料接口，资产全是 0、用户组是空；
        只看签到页，发帖数和注册时间又拿不到。所以统一走 _profile_field_sources，
        按顺序取第一个非空值，每个字段最终用的来源记在 field_sources 里备查。
        """
        props = props or {}
        discuz = props.get('discuz') or {}
        auth_user = auth_user or (props.get('auth') or {}).get('user') or {}
        payload = payload or {}

        sources: Dict[str, Dict[str, Any]] = {
            'site': props,
            'discuz': discuz,
            'auth': auth_user,
            'api': payload,
        }
        field_sources: Dict[str, str] = {}

        def resolve(field: str) -> Any:
            for source_name, key in self._profile_field_sources.get(field, ()):
                value = (sources.get(source_name) or {}).get(key)
                if value not in (None, ''):
                    field_sources[field] = f'{source_name}.{key}'
                    return value
            return None

        name = resolve('name')
        user_id = resolve('user_id') or uid
        credits = resolve('credits')
        group_id = resolve('group_id')
        # 站点只有一套等级体系，用户组就是等级（魔者一、魔王四……魔帝九），
        # 资料接口既不给 group_id 也不给 level_group_id，取不到就退回 group_id。
        level_group_id = resolve('level_group_id') or group_id
        rmb = resolve('rmb')
        mobi = resolve('mobi')
        free = resolve('free')

        member_status: Dict[str, str] = {
            '用户组': self._group_name(group_id),
            '用户组到期': str(resolve('group_expiry') or 'N/A'),
            '积分': str(credits if credits is not None else '0'),
            '积分等级': self._group_name(level_group_id),
        }
        for label, field in (
            ('注册时间', 'register_at'),
            ('上次登录', 'last_login'),
            ('上次签到', 'last_sign_in'),
        ):
            value = resolve(field)
            if value is not None:
                member_status[label] = str(value)
        for label, field, suffix in (
            ('累计签到', 'sign_in_count', ' 次'),
            ('发帖数', 'posts', ''),
            ('主题数', 'threads', ''),
            ('在线时长', 'oltime', ' 小时'),
        ):
            value = resolve(field)
            if value is not None:
                member_status[label] = f'{value}{suffix}'
        is_vip = resolve('is_vip')
        if is_vip is not None:
            member_status['VIP'] = '是' if is_vip else '否'

        assets = {
            '软妹币': str(rmb if rmb is not None else '0'),
            '交易魔币': str(mobi if mobi is not None else '0'),
            '绑定魔币': str(free if free is not None else '0'),
        }

        return {
            'username': str(name or self._username or ''),
            'user_id': str(user_id or ''),
            'profile_url': f"{self._base_url}/forum/profile/{user_id}" if user_id else '',
            'member_status': member_status,
            'member_status_raw': '；'.join(f'{k}：{v}' for k, v in member_status.items()),
            'assets': assets,
            'assets_raw': '；'.join(f'{k}：{v}' for k, v in assets.items()),
            'field_sources': field_sources,
        }

    def _fetch_profile_via_api(self, session: requests.Session, uid: str,
                               props: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        if not uid:
            return self._build_user_info({}, uid, props)
        resp = session.post(f"{self._base_url}/api/forum/user-profile-data", json={'uid': int(uid)}, timeout=self._timeout)
        resp.raise_for_status()
        data = resp.json() or {}
        payload = (data.get('data') or {}) if isinstance(data, dict) else {}
        return self._build_user_info(payload, uid, props)

    def _refresh_user_snapshot(self, session: requests.Session, props: Dict[str, Any],
                               profile_payload: Optional[Dict[str, Any]] = None) -> Optional[Dict[str, Any]]:
        """刷新用户资料与资产。

        profile_payload 是浏览器侧顺手取回的资料接口数据。站点挡在 CF 后面，
        requests 没有 cf_clearance 时会拿到 403，这条兜底很关键。
        """
        if not self._refresh_user_info:
            self._log_step('已跳过用户信息刷新（配置关闭）')
            return None
        uid = self._resolve_uid(props, self._user_id)

        # 优先用浏览器带回来的数据，省一次可能被 CF 拦下的 requests
        if profile_payload:
            prof_name = str(profile_payload.get('name') or '').strip()
            if self._username and prof_name and prof_name != self._username:
                # 资料接口拿错 uid 时不会报错，只会默默返回别人的数据。
                # 这里挡一道，宁可不刷新也不能记错。
                self._log_step(
                    f"浏览器返回的资料属于 {prof_name}，与账号 {self._username} 不符，已丢弃"
                )
            else:
                user_info = self._build_user_info(profile_payload, uid, props)
                if user_info.get('assets') or user_info.get('member_status'):
                    self._log_step('已用浏览器返回的资料刷新用户信息与资产')
                    self.save_data(self._user_info_key, user_info)
                    self._save_asset_point(user_info)
                    return user_info

        if not uid and self._username:
            uid = self._search_user_id(session, self._username) or ''
        user_info = {}
        last_error = None
        if uid:
            try:
                user_info = self._fetch_profile_via_api(session, uid, props)
                if user_info.get('assets') or user_info.get('member_status'):
                    self._log_step(f'已通过资料接口刷新用户信息：{uid}')
                    self.save_data(self._user_info_key, user_info)
                    self._save_asset_point(user_info)
                    return user_info
            except Exception as e:
                last_error = e
                self._log_step(f'资料接口刷新失败，改走页面解析：{e}')
        try:
            user_info = self._fetch_profile_sections(session, props)
            if user_info:
                self.save_data(self._user_info_key, user_info)
                self._save_asset_point(user_info)
                self._log_step('已通过页面解析刷新用户信息与资产数据')
                return user_info
        except Exception as e:
            last_error = e
        if last_error:
            raise last_error
        return None

    def _asset_chart_card(self, asset_history: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        if not asset_history:
            return None
        first = asset_history[-1]
        return {
            'component': 'VCard',
            'props': {'variant': 'flat', 'class': 'mb-4'},
            'content': [
                {'component': 'VCardTitle', 'text': '📈 虚拟资产近30天趋势'},
                {
                    'component': 'VApexChart',
                    'props': {
                        'height': 320,
                        'options': {
                            'chart': {'type': 'line', 'toolbar': {'show': True}},
                            'stroke': {'curve': 'smooth', 'width': 3},
                            'xaxis': {'categories': [x.get('day', '') for x in asset_history]},
                            'colors': ['#3B82F6', '#F59E0B', '#10B981'],
                            'legend': {'show': True},
                            'noData': {'text': '暂无资产趋势数据'}
                        },
                        'series': [
                            {'name': first.get('label1') or '资产1', 'data': [self._to_number(x.get('value1')) for x in asset_history]},
                            {'name': first.get('label2') or '资产2', 'data': [self._to_number(x.get('value2')) for x in asset_history]},
                            {'name': first.get('label3') or '资产3', 'data': [self._to_number(x.get('value3')) for x in asset_history]},
                        ]
                    }
                }
            ]
        }

    def _now_text(self) -> str:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def run_once(self, source: str = "manual"):
        steps: List[str] = []
        trigger_text = self._source_text(source)
        if str(source).strip().lower() == 'cron':
            delay_seconds = random.randint(60, 1800)
            self._log_step(f"随机延时 {delay_seconds // 60} 分 {delay_seconds % 60} 秒后开始执行（{source}）")
            steps.append(f"⏳ 定时任务随机延时 {delay_seconds // 60} 分 {delay_seconds % 60} 秒")
            time.sleep(delay_seconds)
        result = {
            'executed_at': self._now_text(),
            'source': source,
            'source_text': trigger_text,
            'login_status': '未开始',
            'signin_status': '未开始',
            'reward_text': '无',
            'signed_today': False,
            'result_label': '执行中',
            'message': '',
            'finished': False,
            'captcha_result': '未获取',
            'proxy_used': self._proxy_url or '未配置',
            'refresh_status': '未刷新' if not self._refresh_user_info else '待刷新',
            'steps': steps,
        }
        if not ((self._username and self._password) or self._manual_cookies):
            steps.append('❌ 未配置账号密码，也未配置手动 Cookie，终止执行')
            result.update({'login_status': '失败', 'signin_status': '未执行', 'result_label': '失败', 'message': '未配置账号密码', 'finished': True})
            self._save_result(result)
            if self._notify:
                self.post_message(mtype=NotificationType.Plugin, title=f"【{self.plugin_name}】", text=self._notify_text(result))
            return result
        try:
            steps.append('🚀 开始执行签到流程')
            self._log_step(f"开始执行签到流程（{trigger_text}）")
            session = self._session()
            steps.append(f"🌐 已创建会话，代理：{self._proxy_url or '未配置'}")
            self._log_step(f"已创建会话，代理：{self._proxy_url or '未配置'}")
            self._login(session)
            result['login_status'] = '成功'
            steps.append('🔐 登录成功')
            self._log_step('登录成功')
            try:
                _, props = self._load_sign_page(session)
                steps.append('📄 已打开签到页')
                self._log_step('已打开签到页')
            except Exception as load_error:
                # 刚用浏览器登录完时 cookie 里没有 cf_clearance，requests 会被 CF 拦。
                # 这时不能直接失败——状态判断和签到都交给浏览器那一趟去做。
                props = {}
                steps.append(f"⚠️ 签到页无法直接请求（{load_error}），改由浏览器判断")
                self._log_step(f"签到页请求失败，改由浏览器判断：{load_error}")
            timezone_note = None
            try:
                timezone_note = self._ensure_timezone(session, props)
            except Exception as tz_error:
                self._log_step(f"时区设置跳过：{tz_error}")
            if timezone_note:
                try:
                    _, props = self._load_sign_page(session)
                except Exception:
                    props = {}
                result['message'] = timezone_note
                steps.append(f"🌍 {timezone_note}")
                self._log_step(timezone_note)
            if props.get('is_checked_in'):
                steps.append('ℹ️ 检测到今天已经签到过')
                self._log_step('检测到今天已经签到过')
                result.update({'signin_status': '今日已签到', 'signed_today': True, 'result_label': '已签到', 'message': '今天已经签到过了，本次不会重复请求签到接口', 'finished': True})
                try:
                    user_info = self._refresh_user_snapshot(session, props)
                    if user_info:
                        result['refresh_status'] = '成功'
                        steps.append('👤 已刷新用户信息与资产数据')
                    elif not self._refresh_user_info:
                        result['refresh_status'] = '未刷新'
                except Exception as info_error:
                    result['refresh_status'] = '失败'
                    steps.append(f"⚠️ 用户信息刷新失败：{info_error}")
                self._save_result(result)
                if self._notify:
                    self.post_message(mtype=NotificationType.Plugin, title=f"【{self.plugin_name}】", text=self._notify_text(result))
                self._handle_retry_after_result(result, "今日已签到")
                return result
            # 签到接口同样要求 Turnstile token，走浏览器完成。
            # 页面状态可能在这一刻之前刚变（比如别处签过了），
            # 所以这里再用浏览器判一次，已签到就直接收工，不点按钮。
            session_cookies = {
                ck.name: ck.value for ck in session.cookies if ck.value is not None
            }
            checkin_res = checkin_with_browser(
                base_url=self._base_url,
                cookies=session_cookies,
                proxy=self._proxy_url,
                timeout=self._timeout,
                log=self._log_step,
                user_id=str(self._user_id or ""),
            )

            # 缓存 cookie 过期时，浏览器会被踢回登录页。_probe_session 遇到 CF 403
            # 会放行，所以这里必须自己兜住：清掉缓存重新登录，再试一次。
            if not checkin_res.ok and checkin_res.status == "login":
                steps.append('🔐 会话已失效，重新登录后重试')
                self._log_step(f"浏览器判定未登录（{checkin_res.message}），清缓存重新登录")
                try:
                    self.save_data(self._cached_cookie_key(), {})
                except Exception:
                    pass
                self._login(session)
                session_cookies = {
                    ck.name: ck.value for ck in session.cookies if ck.value is not None
                }
                checkin_res = checkin_with_browser(
                    base_url=self._base_url,
                    cookies=session_cookies,
                    proxy=self._proxy_url,
                    timeout=self._timeout,
                    log=self._log_step,
                    user_id=str(self._user_id or ""),
                )
                ocr_steps = [s for s in checkin_res.steps if "识别" in s]
                result['captcha_result'] = ocr_steps[-1] if ocr_steps else "未使用"

            ocr_steps = [s for s in checkin_res.steps if "识别" in s]
            result['captcha_result'] = ocr_steps[-1] if ocr_steps else "未使用"

            if not checkin_res.ok:
                steps.append(f"❌ 签到失败：{checkin_res.message}")
                self._log_step(f"签到失败：{checkin_res.message}")
                raise RuntimeError(checkin_res.message)

            # 浏览器侧可能刷新了 cookie，同步回 session 供后续刷新用户信息
            if checkin_res.cookies:
                self._apply_cookies(session, checkin_res.cookies)
                self._save_cached_cookies(checkin_res.cookies)

            if checkin_res.status == "already":
                steps.append('ℹ️ 检测到今天已经签到过')
                self._log_step('检测到今天已经签到过')
                result.update({
                    'signin_status': '今日已签到',
                    'signed_today': True,
                    'result_label': '已签到',
                    'message': checkin_res.message or '今天已经签到过了',
                    'finished': True,
                })
                try:
                    user_info = self._refresh_user_snapshot(session, props, getattr(checkin_res, 'profile', None))
                    if user_info:
                        result['refresh_status'] = '成功'
                        steps.append('👤 已刷新用户信息与资产数据')
                except Exception as info_error:
                    result['refresh_status'] = '失败'
                    steps.append(f"⚠️ 用户信息刷新失败：{info_error}")
                self._save_result(result)
                if self._notify:
                    self.post_message(mtype=NotificationType.Plugin,
                                      title=f"【{self.plugin_name}】",
                                      text=self._notify_text(result))
                self._handle_retry_after_result(result, "今日已签到")
                return result

            steps.append('📝 已提交签到请求')
            self._log_step('已提交签到请求')

            # 解析签到响应里的奖励信息（结构沿用站点返回）
            data: Dict[str, Any] = {}
            try:
                data = json.loads(checkin_res.response) if checkin_res.response else {}
            except Exception:
                data = {}
            reward_index = (((data or {}).get('data') or {}).get('data'))
            # 浏览器侧已经把页面 props.rewardsReal 取回来了，requests 拿不到 props 时用它兜底
            reward_props = props if props.get('rewardsReal') else {
                'rewardsReal': getattr(checkin_res, 'rewards', None) or []
            }
            reward = self._reward_from_props(reward_props, reward_index)
            reward_text = reward.get('text') or reward.get('name') if reward else None
            if reward_text:
                steps.append(f"🎁 获得奖励：{reward_text}")
                self._log_step(f"获得奖励：{reward_text}")
            else:
                steps.append('🎁 未解析到明确奖励信息')
                self._log_step('未解析到明确奖励信息')
            message = (((data or {}).get('data') or {}).get('message')) or data.get('message') or '签到完成'
            if reward_text and reward_text not in message:
                message = f"{message}；抽奖结果：{reward_text}"
            result.update({'signin_status': '成功', 'signed_today': True, 'reward_text': reward_text or '未解析到奖励详情', 'result_label': '成功', 'message': message, 'finished': True})
            try:
                user_info = self._refresh_user_snapshot(session, props)
                if user_info:
                    result['refresh_status'] = '成功'
                    steps.append('👤 已刷新用户信息与资产数据')
                elif not self._refresh_user_info:
                    result['refresh_status'] = '未刷新'
            except Exception as info_error:
                result['refresh_status'] = '失败'
                steps.append(f"⚠️ 用户信息刷新失败：{info_error}")
            steps.append('✅ 执行完成')
            self._log_step('执行完成')
            self._save_result(result)
            logger.info(f"Mox签到自用执行完成：{result.get('result_label')} - {result.get('message')}")
            if self._notify:
                self.post_message(mtype=NotificationType.Plugin, title=f"【{self.plugin_name}】", text=self._notify_text(result))

            self._handle_retry_after_result(result, "签到失败")
            return result
        except Exception as e:
            steps.append(f"💥 执行失败：{str(e)}")
            self._log_step(f"执行失败：{str(e)}")
            result.update({'result_label': '失败', 'message': str(e), 'finished': True})
            if result['login_status'] == '未开始':
                result['login_status'] = '失败'
                result['signin_status'] = '未执行'
                steps.append('🔐 登录未完成')
            else:
                result['signin_status'] = '失败'
            self._save_result(result)
            logger.error(f"Mox签到自用执行失败：{str(e)}", exc_info=True)
            if self._notify:
                self.post_message(mtype=NotificationType.Plugin, title=f"【{self.plugin_name}】", text=self._notify_text(result))

            self._handle_retry_after_result(result, "签到失败（异常）")
            return result

    def _handle_retry_after_result(self, result: Dict[str, Any], reason: str):
        """根据执行结果安排失败重试；兼容 MoviePilot 主调度器触发时内部调度器为空的情况。"""
        if result.get("result_label") == "成功":
            if self.get_data(self._retry_state_key):
                self.save_data(self._retry_state_key, None)
            return
        if result.get("result_label") != "失败" or self._retry_count <= 0:
            return

        source_value = str(result.get("source") or "").strip().lower()
        if source_value not in {"cron", "scheduler", "schedule", "service", "auto", "automatic", "retry"}:
            return

        if not self._scheduler:
            self._scheduler = BackgroundScheduler(timezone=settings.TZ)

        # 检查是否已有待执行的重试任务，避免重复排队
        existing_jobs = [j.id for j in self._scheduler.get_jobs()]
        if f"{self.plugin_config_prefix}retry" in existing_jobs:
            return

        retry_state = self.get_data(self._retry_state_key) or {}
        today = datetime.now().strftime("%Y-%m-%d")
        if retry_state.get("date") != today:
            retry_state = {"date": today, "attempt": 0}
        retry_state["attempt"] = retry_state.get("attempt", 0) + 1
        if retry_state["attempt"] <= self._retry_count:
            next_retry_time = datetime.now() + timedelta(minutes=self._retry_interval_minutes)
            if next_retry_time.strftime("%Y-%m-%d") != today:
                self._log_step("失败重试时间已跨天，按当日限制不再安排重试")
                retry_state["attempt"] = self._retry_count
                self.save_data(self._retry_state_key, retry_state)
                return
            self._scheduler.add_job(
                func=self._retry_wrapper,
                trigger="date",
                run_date=next_retry_time,
                id=f"{self.plugin_config_prefix}retry",
                name=f"{self.plugin_name}（第 {retry_state['attempt']} 次重试）",
                kwargs={"attempt": retry_state["attempt"]},
                replace_existing=True,
            )
            if not self._scheduler.running:
                self._scheduler.start()
            self._log_step(
                f"{reason}，第 {retry_state['attempt']} 次重试已安排在 "
                f"{next_retry_time.strftime('%H:%M:%S')}（间隔 {self._retry_interval_minutes} 分钟）"
            )
            retry_state["scheduled_at"] = next_retry_time.strftime("%Y-%m-%d %H:%M:%S")
        else:
            self._log_step(f"当日重试次数（{self._retry_count} 次）已耗尽，不再重试")
            retry_state["attempt"] = self._retry_count
        self.save_data(self._retry_state_key, retry_state)

    def _retry_wrapper(self, attempt: int):
        """由 APScheduler 调用的重试入口，避免直接传递 self.run_once（不可序列化）"""
        self._log_step(f"【重试 #{attempt}】触发执行")
        self.run_once(source="retry")

    def stop_service(self):
        if self._scheduler:
            try:
                self._scheduler.shutdown(wait=False)
            except Exception:
                pass
            self._scheduler = None
