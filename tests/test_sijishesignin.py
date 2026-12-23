import ast
import hashlib
import html
import json
import random
import re
import socket
import threading
import time
import urllib.parse
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from types import SimpleNamespace
from typing import Any, Dict, List, Optional, Tuple
from unittest.mock import Mock
from zoneinfo import ZoneInfo

import pytest
from apscheduler.triggers.cron import CronTrigger


ROOT = Path(__file__).resolve().parents[1]
IDENTITY = '<a href="home.php?mod=space&uid=42">Tester</a><a href="member.php?mod=logging&action=logout">退出</a>'
FORM = '''<form method="POST" action="plugin.php?id=k_misign:sign&amp;operation=qiandao">
<input type="hidden" name="formhash" value="1234abcd">
<input type="hidden" name="sign_return" value="1">
<input type="hidden" name="extra" value="a=b&amp;c">
</form>'''
PAGE = IDENTITY + FORM


def ticket_page(owned=1, balance=110240, stock=12201, missed=0, price=300):
    wallet = ''.join(f'<b data-{name}>{value:,} {unit}</b>' for name, value, unit in (
        ('owned', owned, '张'), ('balance', balance, '车票'), ('stock', stock, '张')
    ) if value is not None)
    buy = f'''<form method="post" data-ticket-form="buy"
        action="plugin.php?id=k_misign:misc&amp;operation=magics&amp;act=buy">
        <input type="hidden" name="formhash" value="ticket-secret">
        <input type="hidden" name="ticket_return" value="1">
        <input type="number" name="num" min="1" max="20" value="1">
        <button data-price="{price}">购买</button></form>'''
    uses = ''.join(f'''<form method="post" data-ticket-form="use"
        action="plugin.php?id=k_misign:misc&amp;operation=magics&amp;act=use">
        <input type="hidden" name="formhash" value="ticket-secret">
        <input type="hidden" name="ticket_return" value="1">
        <input type="hidden" name="day" value="2026-12-{21 - index}">
        <input name="arbitrary" value="a=b&amp;c"></form>''' for index in range(missed or 0))
    summary = '当前无断签' if missed == 0 else ''
    return (IDENTITY + '<div class="xsj-sign-tickets" data-ticket="center">' + wallet
            + f'单价<b>{price} 车票</b>' + buy + '<section>最近 30 天' + uses + summary + '</section></div>')


def ticket_reply(**overrides):
    data = dict(code='ok', message='补签成功', owned=0, stock=12200, balance=110240,
                days=243, mdays=1, lasted=88, progress=dict(label='Lv.4', hint='', percent=90),
                html='<div></div>')
    data.update(overrides)
    return json.dumps(data, ensure_ascii=False)


class CookieJar(list):
    def set(self, name, value, **kwargs):
        self.append(SimpleNamespace(name=name, value=value, **kwargs))

    def clear(self, domain=None, path=None, name=None):
        if domain is None and path is None and name is None:
            super().clear()
            return
        self[:] = [cookie for cookie in self if not (
            cookie.domain == domain and cookie.path == path and cookie.name == name
        )]


class Session:
    def __init__(self, pages=(), response="签到成功，积分 +2"):
        self.pages = list(pages)
        self.response = response
        self.calls = []
        self.cookies = CookieJar()
        self.headers = {}
        self.proxies = {}
        self.trust_env = True

    def get(self, url, **kwargs):
        self.calls.append(("GET", url, kwargs))
        assert "operation=qiandao" not in url
        return self.reply(self.pages.pop(0))

    def post(self, url, **kwargs):
        self.calls.append(("POST", url, kwargs))
        if isinstance(self.response, Exception):
            raise self.response
        return self.reply(self.response)

    @staticmethod
    def reply(text):
        return SimpleNamespace(text=text, status_code=200, raise_for_status=lambda: None)


class TicketSession(Session):
    def __init__(self, pages=(), responses=()):
        super().__init__(pages)
        self.responses = list(responses)

    def post(self, url, **kwargs):
        self.calls.append(('POST', url, kwargs))
        return self.reply(self.responses.pop(0))

    @staticmethod
    def reply(value):
        if isinstance(value, Exception):
            raise value
        if isinstance(value, tuple):
            return SimpleNamespace(status_code=value[0], text=value[1])
        return Session.reply(value)

    @property
    def posts(self):
        return [call for call in self.calls if call[0] == 'POST']


@pytest.fixture(params=["plugins.v2", "plugins.v3"])
def plugin(request, monkeypatch):
    monkeypatch.setattr(socket.socket, "connect", Mock(side_effect=AssertionError("Network forbidden")))
    source = (ROOT / request.param / "sijishesignin/__init__.py").read_text()
    tree = ast.parse(source)
    definitions = [node for node in tree.body if isinstance(node, ast.ClassDef)]
    namespace = dict(globals())
    namespace.update(
        _PluginBase=object,
        BackgroundScheduler=Mock,
        CronTrigger=CronTrigger,
        pytz=SimpleNamespace(timezone=ZoneInfo),
        Event=object,
        EventType=SimpleNamespace(PluginAction="action"),
        eventmanager=SimpleNamespace(register=lambda *args: lambda func: func),
        requests=SimpleNamespace(Session=Session, utils=SimpleNamespace(quote=urllib.parse.quote)),
        RequestException=OSError,
        logger=Mock(),
        settings=SimpleNamespace(TZ="UTC"),
        NotificationType=SimpleNamespace(Plugin="plugin"),
    )
    exec(compile(ast.Module(body=definitions, type_ignores=[]), "offline_plugin", "exec"), namespace)
    instance = namespace["SijisheSignIn"]()
    instance._base_url = "https://forum.invalid"
    instance._manual_cookies = ""
    instance.store = {}
    instance.get_data = lambda key: instance.store.get(key)
    instance.save_data = lambda key, value: instance.store.update({key: value})
    instance.update_config = Mock()
    instance._log_step = Mock()
    instance.post_message = Mock()
    instance.source = source
    return instance


def test_ticket_disabled_never_requests(plugin):
    session = TicketSession()
    assert plugin._ticket_flow(session) == dict(status='', message='', steps=[])
    assert session.calls == []


def test_ticket_no_missed_no_purchase(plugin):
    plugin._auto_ticket = True
    session = TicketSession([ticket_page()])
    result = plugin._ticket_flow(session)
    assert result['status'] == '成功'
    assert '未发现断签' in result['message']
    assert '持有 1 张 / 余额 110240 车票 / 单价 300 车票 / 断签 0 天' in result['steps'][0]
    assert session.posts == []
    plugin._log_step.assert_any_call('未发现断签')


def test_ticket_use_existing_generic_fields(plugin):
    plugin._auto_ticket = True
    page = ticket_page(missed=1)
    session = TicketSession([page, page, ticket_page(owned=0)], [ticket_reply()])
    result = plugin._ticket_flow(session)
    assert result['status'] == '成功'
    assert '已补签 1 天' in result['message']
    assert len(session.posts) == 1
    method, target, kwargs = session.posts[0]
    assert target.endswith('&act=use')
    assert kwargs['data'] == dict(formhash='ticket-secret', day='2026-12-21', arbitrary='a=b&c')
    assert kwargs['headers'] == {
        'Content-Type': 'application/x-www-form-urlencoded',
        'Referer': plugin._ticket_page_url(), 'Origin': plugin._base_url,
    }
    assert kwargs['timeout'] == plugin._timeout
    assert kwargs['allow_redirects'] is False
    assert 'ticket-secret' not in str(plugin._log_step.mock_calls)


def test_ticket_buy_two_then_use_two(plugin):
    plugin._auto_ticket = True
    session = TicketSession([
        ticket_page(owned=0, missed=2), ticket_page(owned=2, missed=2),
        ticket_page(owned=1, missed=1), ticket_page(owned=0),
    ], [ticket_reply(owned=2, balance=109640), ticket_reply(owned=1), ticket_reply()])
    result = plugin._ticket_flow(session)
    assert result['status'] == '成功'
    assert '已补签 2 天' in result['message'] and '已购买 2 张' in result['message']
    assert [call[1].split('act=')[-1] for call in session.posts] == ['buy', 'use', 'use']
    assert session.posts[0][2]['data']['num'] == '2'
    assert all('ticket_return' not in call[2]['data'] for call in session.posts)


def test_ticket_balance_reserve_prevents_purchase(plugin):
    plugin._auto_ticket = True
    plugin._ticket_min_balance = 400
    page = ticket_page(owned=0, balance=500, missed=1)
    session = TicketSession([page, page])
    result = plugin._ticket_flow(session)
    assert result['status'] == '失败'
    assert '车票不足或低于保留余额' in result['message']
    assert not session.posts


def test_ticket_purchase_chunks_and_wallet_updates(plugin):
    state = plugin._parse_ticket_state(ticket_page(owned=0, balance=10000))
    session = TicketSession(responses=[ticket_reply(owned=20, balance=4000, stock=12181),
                                       ticket_reply(owned=25, balance=2500, stock=12176)])
    assert plugin._buy_tickets(session, state, 25) == (True, 25, '已购买 25 张补签卡')
    assert [call[2]['data']['num'] for call in session.posts] == ['20', '5']
    assert (state['owned'], state['balance'], state['stock']) == (25, 2500, 12176)


@pytest.mark.parametrize('response', ['not json', (302, '{}'), (500, '{}'), '[]', '{}', '{"code":"ok"}'])
@pytest.mark.parametrize('operation', ['buy', 'use'])
def test_ticket_uncertain_stops_all_writes(plugin, response, operation):
    plugin._auto_ticket = True
    plugin._ticket_keep = 25
    page = ticket_page(owned=0 if operation == 'buy' else 1, missed=1)
    session = TicketSession([page, page], [response])
    result = plugin._ticket_flow(session)
    assert result['status'] == '失败'
    assert '结果未确认，已停止' in result['message']
    assert len(session.posts) == 1
    form = plugin._parse_ticket_state(page)['buy_form']
    assert plugin._submit_ticket_form(TicketSession(responses=[response]), form)[0] is None


@pytest.mark.parametrize('keep', [0, 1])
def test_ticket_keep_stock(plugin, keep):
    plugin._auto_ticket = True
    plugin._ticket_keep = keep
    page = ticket_page(owned=0, balance=1000)
    session = TicketSession([page, page], [ticket_reply(owned=1, balance=700)])
    assert plugin._ticket_flow(session)['status'] == '成功'
    assert len(session.posts) == keep
    if keep:
        assert session.posts[0][2]['data']['num'] == '1'


@pytest.mark.parametrize('value,expected', [(None, 0), ('', 0), ('bad', 0), (-5, 0), ('3', 3), ([], 0)])
def test_ticket_config_and_form(plugin, value, expected):
    plugin.init_plugin()
    assert not plugin._auto_ticket
    assert plugin._ticket_keep == plugin._ticket_min_balance == 0
    plugin.init_plugin(dict(auto_ticket=True, ticket_keep=value, ticket_min_balance=value))
    assert plugin._auto_ticket
    assert plugin._ticket_keep == plugin._ticket_min_balance == expected
    plugin._SijisheSignIn__update_config()
    config = plugin.update_config.call_args.args[0]
    assert config['auto_ticket'] is True
    assert config['ticket_keep'] == config['ticket_min_balance'] == expected
    form, defaults = plugin.get_form()
    assert defaults['auto_ticket'] is False
    assert defaults['ticket_keep'] == defaults['ticket_min_balance'] == 0
    text = json.dumps(form, ensure_ascii=False)
    assert text.index('账号与站点') < text.index('🎫 补签卡') < text.index('定时与重试')
    assert all(f'"model": "{key}"' in text for key in ('auto_ticket', 'ticket_keep', 'ticket_min_balance'))
    plugin.init_plugin({})
    assert not plugin._auto_ticket


@pytest.mark.parametrize('enabled,guarded', [(False, False), (True, False), (True, True)])
@pytest.mark.parametrize('failure', [False, True])
def test_ticket_run_integration_and_notification(plugin, enabled, guarded, failure):
    plugin._auto_ticket = enabled
    plugin._username, plugin._password = 'tester', 'secret'
    plugin._session = Mock(return_value=TicketSession())
    plugin._login = Mock(return_value=(True, '登录成功'))
    plugin._signin = Mock(return_value=(True, '签到成功', None))
    plugin._signin_retry_safe = False
    plugin._submission_guarded = Mock(return_value=guarded)
    plugin._refresh_user_info_requests = Mock(return_value={})
    plugin._ticket_flow = Mock(return_value=dict(status='失败', message='车票不足', steps=['🎫 测试']))
    if failure:
        plugin._ticket_flow.side_effect = ValueError('private-url-cookie')
    result = plugin.run_once()
    assert result['result_label'] == '成功'
    if enabled and not guarded:
        plugin._ticket_flow.assert_called_once()
        assert result['ticket_status'] == '失败'
        assert result['ticket_message'] == ('补签卡处理异常' if failure else '车票不足')
        assert '🎫 补签卡：失败：' in plugin._notify_text(result)
        assert ('🎫 补签卡处理失败' if failure else '🎫 测试') in result['steps']
    else:
        plugin._ticket_flow.assert_not_called()
        assert result['ticket_status'] == result['ticket_message'] == ''
        assert '🎫 补签卡：' not in plugin._notify_text(result)
    assert 'private-url-cookie' not in str(plugin._log_step.mock_calls)


@pytest.mark.parametrize('action', [
    'https://other.invalid/plugin.php?id=k_misign:misc&operation=magics&act=use',
    '//other.invalid/plugin.php?id=k_misign:misc&operation=magics&act=use',
    'plugin.php?id=k_misign:sign&operation=magics&act=use',
    'plugin.php?id=k_misign:misc&operation=qiandao&act=use',
    'plugin.php?id=k_misign:misc&operation=magics',
    'other.php?id=k_misign:misc&operation=magics&act=use',
    'plugin.php?id=k_misign:misc&operation=magics&act=use&act=buy',
])
def test_ticket_untrusted_forms_rejected(plugin, action):
    plugin._auto_ticket = True
    page = ticket_page(missed=1).replace(
        'plugin.php?id=k_misign:misc&amp;operation=magics&amp;act=use', html.escape(action, quote=True))
    session = TicketSession([page])
    result = plugin._ticket_flow(session)
    assert result['status'] == '失败'
    assert not session.posts
    form = plugin._parse_sign_page(page).forms[-1]
    with pytest.raises(ValueError, match='不受信任'):
        plugin._submit_ticket_form(session, form)


@pytest.mark.parametrize('page', [(302, ''), (500, ''), '请先登录', 'Just a moment...', '<div>not logged in</div>'])
def test_ticket_read_requires_logged_in_200(plugin, page):
    session = TicketSession([page])
    with pytest.raises(ValueError):
        plugin._read_ticket_page(session)
    assert session.calls[0][2] == dict(timeout=plugin._timeout, allow_redirects=False)


def test_ticket_parser_missing_wallet_and_unknown_missed(plugin):
    state = plugin._parse_ticket_state('')
    assert all(state[key] is None for key in ('owned', 'balance', 'stock', 'price', 'missed', 'buy_form'))
    plugin._auto_ticket = True
    session = TicketSession([ticket_page(missed=None)])
    result = plugin._ticket_flow(session)
    assert '未能判断断签状态' in result['message']
    assert not session.posts
    page = ticket_page().replace('data-price="300"', '')
    assert plugin._parse_ticket_state(page)['price'] == 300


@pytest.mark.parametrize('field,value', [('owned', None), ('balance', None), ('stock', None), ('stock', 0), ('price', 0), ('buy_form', None)])
def test_ticket_buy_requires_known_wallet(plugin, field, value):
    state = plugin._parse_ticket_state(ticket_page())
    state[field] = value
    session = TicketSession()
    assert not plugin._buy_tickets(session, state, 1)[0]
    assert not session.posts
    assert plugin._buy_tickets(session, state, 0) == (True, 0, '')


def test_ticket_known_purchase_failure_uses_existing_card(plugin):
    plugin._auto_ticket = True
    session = TicketSession([ticket_page(missed=2), ticket_page(missed=2), ticket_page(owned=0, missed=1)],
                            [ticket_reply(code='failed', message='库存不足'), ticket_reply()])
    result = plugin._ticket_flow(session)
    assert result['status'] == '失败'
    assert '购买失败：库存不足' in result['message']
    assert '已补签 1 天' in result['message']
    assert len(session.posts) == 2


@pytest.mark.parametrize('operation', ['buy', 'use'])
def test_ticket_post_exception_stops_and_redacts(plugin, operation):
    plugin._auto_ticket = True
    plugin._ticket_keep = 3
    page = ticket_page(owned=0 if operation == 'buy' else 1, missed=1)
    session = TicketSession([page, page], [TimeoutError('secret-url-cookie')])
    result = plugin._ticket_flow(session)
    assert result['status'] == '失败'
    assert 'TimeoutError' in result['message']
    assert 'secret-url-cookie' not in result['message'] + str(plugin._log_step.mock_calls)
    assert len(session.posts) == 1


def test_ticket_failed_use_stops_and_sanitizes_message(plugin):
    plugin._auto_ticket = True
    page = ticket_page(missed=1)
    session = TicketSession([page, page], [ticket_reply(code='failed', message='失败\nticket-secret')])
    result = plugin._ticket_flow(session)
    assert result['status'] == '失败'
    assert '补签失败：失败 [已隐藏]' in result['message']
    assert 'ticket-secret' not in str(plugin._log_step.mock_calls)
    assert len(session.posts) == 1


@pytest.mark.parametrize('balance,stock,reason', [(1000, 100, '车票'), (10000, 2, '库存')])
def test_ticket_partial_purchase_never_overspends(plugin, balance, stock, reason):
    state = plugin._parse_ticket_state(ticket_page(owned=0, balance=balance, stock=stock))
    session = TicketSession(responses=[json.dumps(dict(code='ok', message='购买成功'))])
    ok, bought, message = plugin._buy_tickets(session, state, 5)
    assert not ok
    assert bought == min(balance // 300, stock)
    assert reason in message
    assert state['owned'] == bought
    assert state['balance'] == balance - bought * 300
    assert state['stock'] == stock - bought
    assert len(session.posts) == 1


def test_ticket_arbitrary_use_marker_and_fields(plugin):
    page = ticket_page(missed=1).replace('data-ticket-form="use"', 'data-ticket-form="repair"')
    page = page.replace('act=use', 'act=repair').replace('name="day"', 'name="unknown_field"')
    form = plugin._parse_ticket_state(page)['use_forms'][0]
    session = TicketSession(responses=[ticket_reply()])
    assert plugin._submit_ticket_form(session, form)[0] is True
    assert session.posts[0][2]['data']['unknown_field'] == '2026-12-21'
    assert 'day' not in session.posts[0][2]['data']


def test_ticket_invalid_base_url_never_requests(plugin):
    plugin._auto_ticket = True
    plugin._base_url = 'https://user:secret@forum.invalid'
    session = TicketSession()
    with pytest.raises(ValueError, match='站点地址配置无效'):
        plugin._ticket_page_url()
    assert plugin._ticket_flow(session)['status'] == '失败'
    assert session.calls == []


def test_ticket_use_limit(plugin):
    plugin._auto_ticket = True
    page = ticket_page(missed=1)
    session = TicketSession([page] * 32, [ticket_reply()] * 31)
    result = plugin._ticket_flow(session)
    assert len(session.posts) == 31
    assert result['status'] == '失败'
    assert '安全上限' in result['message']


def test_requests_session_keeps_configured_proxy_without_env_override(plugin):
    plugin._proxy_url = "http://proxy.invalid:7890"
    session = plugin._session()
    assert session.proxies == {"http": plugin._proxy_url, "https": plugin._proxy_url}
    assert session.trust_env is False


def test_cookie_configuration_and_defaults(plugin):
    plugin.init_plugin({"enabled": True, "manual_cookies": "auth=synthetic"})
    assert plugin.get_state()
    assert plugin._base_url == "https://xsijishe.com"
    plugin._SijisheSignIn__update_config()
    assert plugin.update_config.call_args.args[0]["manual_cookies"] == "auth=synthetic"
    form, defaults = plugin.get_form()
    assert defaults["manual_cookies"] == ""
    assert '"model": "manual_cookies"' in json.dumps(form)
    assert "从已登录浏览器复制 Cookie，优先于账号密码" in json.dumps(form, ensure_ascii=False)
    plugin.init_plugin({"base_url": "https://custom.invalid", "username": "tester", "password": "secret", "enabled": True})
    assert plugin.get_state()
    assert plugin._base_url == "https://custom.invalid"


@pytest.mark.parametrize("location,accepted", [
    ("https://forum.invalid/plugin.php?id=k_misign%3Asign", True),
    ("/plugin.php?id=k_misign:sign", True),
    ("https://other.invalid/plugin.php?id=k_misign:sign", False),
    ("/plugin.php?id=k_misign:sign&operation=qiandao", False),
])
def test_cookie_login_follows_only_safe_canonical_redirect(plugin, location, accepted):
    plugin._manual_cookies = "auth=synthetic"
    session = Session([IDENTITY])
    get = session.get
    calls = []

    def redirect_get(url, **kwargs):
        calls.append(url)
        if len(calls) == 1:
            return SimpleNamespace(status_code=302, headers={"Location": location})
        return get(url, **kwargs)

    session.get = redirect_get
    assert plugin._login(session)[0] is accepted
    assert len(calls) == (2 if accepted else 1)
    assert all(url.startswith("https://forum.invalid/") for url in calls)
    assert not any(call[0] == "POST" for call in session.calls)


def test_cookie_readonly_verification_and_scope(plugin):
    plugin._manual_cookies = "Cookie: auth=synthetic==; good-name=other\nnext=value; bad name=no"
    session = Session([IDENTITY])
    assert plugin._login(session)[0]
    assert [cookie.name for cookie in session.cookies] == ["auth", "good-name", "next"]
    assert session.cookies[0].value == "synthetic=="
    assert all(cookie.domain == "forum.invalid" for cookie in session.cookies)
    assert all(call[0] == "GET" for call in session.calls)
    assert "synthetic" not in str(plugin._log_step.mock_calls)


@pytest.mark.parametrize("page", ["", "登录", "<input name=password>", "Just a moment...", FORM])
def test_expired_cookie_never_signs_in(plugin, page):
    plugin._manual_cookies = "auth=synthetic"
    session = Session([page])
    assert not plugin._login(session)[0]
    assert not any(call[0] == "POST" for call in session.calls)


def test_password_login_compatible_and_no_secrets(plugin):
    plugin._username, plugin._password = "tester", "synthetic-password"
    session = Session(["", '<input name="formhash" value="1234abcd"> loginhash=abcd'], "登录成功")
    assert plugin._login(session)[0]
    post = session.calls[-1]
    assert post[2]["data"]["password"] == hashlib.md5(b"synthetic-password").hexdigest()
    assert "1234abcd" not in str(plugin._log_step.mock_calls)


def test_exact_post_and_fields(plugin):
    session = Session([PAGE])
    result = plugin._signin(session)
    method, target, kwargs = session.calls[-1]
    assert method == "POST"
    assert dict(kwargs["data"]) == {"formhash": "1234abcd", "sign_return": "1", "extra": "a=b&c"}
    assert kwargs["allow_redirects"] is False
    assert target == "https://forum.invalid/plugin.php?id=k_misign:sign&operation=qiandao"
    assert kwargs["headers"]["Content-Type"] == "application/x-www-form-urlencoded"
    assert result[0]
    assert result[2] == "积分 +2"


@pytest.mark.parametrize("page", [IDENTITY + "今日已签到", "Just a moment..." + PAGE, FORM, IDENTITY, PAGE.replace('method="POST"', 'method="GET"'), PAGE.replace('action="plugin.php', 'action="https://other.invalid/plugin.php')])
def test_no_post_without_safe_form(plugin, page):
    session = Session([page])
    result = plugin._signin(session)
    assert result[0] == ("今日已签到" in page)
    assert not any(call[0] == "POST" for call in session.calls)


@pytest.mark.parametrize("response", ["", "积分 +9", "非法字符", "未知 synthetic-secret", OSError("synthetic-secret"), "签到成功失败", "<script>签到成功</script>", "今日已签到人数：10"])
def test_unknown_submission_not_successful_or_retried(plugin, response):
    session = Session([PAGE, PAGE], response)
    success, message, reward = plugin._signin(session)
    assert not success
    assert not plugin._signin_retry_safe
    assert "synthetic-secret" not in message
    plugin._handle_retry_after_result({"result_label": "失败", "source": "cron", "retryable": False}, "签到失败")
    assert plugin._scheduler is None
    assert sum(call[0] == "POST" for call in session.calls) == 1


def test_readonly_recheck_can_confirm_submission(plugin):
    session = Session([PAGE, IDENTITY + "今日已签到"], OSError("timeout"))
    assert plugin._signin(session)[0]
    assert sum(call[0] == "POST" for call in session.calls) == 1


def test_empty_303_submission_is_confirmed_only_by_readonly_recheck(plugin):
    session = Session([PAGE, IDENTITY + "今日已签"], "")
    post = session.post

    def redirect_post(url, **kwargs):
        post(url, **kwargs)
        return SimpleNamespace(status_code=303, text="", headers={"Location": "/plugin.php?id=k_misign%3Asign"})

    session.post = redirect_post
    success, message, reward = plugin._signin(session)
    assert success and "复查" in message
    assert reward is None
    assert sum(call[0] == "POST" for call in session.calls) == 1
    assert plugin._submission_guarded()


def test_full_signin_page_does_not_claim_other_users_reward(plugin):
    response = IDENTITY + "今日已签到" + '<table><tr><td>其他用户</td><td>积分 +300</td></tr></table>'
    session = Session([PAGE], response)
    success, _, reward = plugin._signin(session)
    assert success and reward is None
    assert sum(call[0] == "POST" for call in session.calls) == 1


def test_submission_guard_uses_site_date_across_host_midnight(plugin):
    class FixedDatetime:
        @staticmethod
        def now(tz=None):
            fixed = datetime(2026, 12, 22, 16, 30, tzinfo=timezone.utc)
            return fixed.astimezone(tz) if tz else fixed.replace(tzinfo=None)

    plugin._mark_submission_pending.__globals__["datetime"] = FixedDatetime
    plugin._mark_submission_pending()
    assert plugin.store[plugin._retry_state_key]["date"] == "2026-12-23"
    assert plugin._submission_guarded()


def test_rewards_assets_history_and_retry_contracts(plugin):
    assert plugin._extract_reward("获得 synthetic-secret") is None
    assert "synthetic-secret" not in str(plugin._log_step.mock_calls)
    info = plugin._parse_user_info_html("积分：100 威望：20 车票：5 贡献：2", "42")
    assert info["credits"] == "100"
    reward, changed = plugin._merge_reward_with_asset_delta(None, {"credits": "98"}, info)
    assert changed and "积分 +2" in reward
    plugin._save_result({"executed_at": "2026-12-22 10:00:00", "source": "cron", "result_label": "失败"})
    plugin._save_result({"executed_at": "2026-12-22 10:05:00", "source": "retry", "result_label": "已签到"})
    assert len(plugin.store["history"]) == 1
    scheduler = Mock(running=False)
    scheduler.get_jobs.return_value = []
    plugin._scheduler = scheduler
    plugin._handle_retry_after_result({"result_label": "失败", "source": "cron"}, "登录失败")
    scheduler.add_job.assert_called_once()


def test_run_once_wires_retry_safety_without_execution(plugin):
    tree = ast.parse(plugin.source)
    method = next(node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == "run_once")
    source = ast.get_source_segment(plugin.source, method)
    assert "_manual_cookies" in source
    assert "retryable" in source and "_signin_retry_safe" in source
    assert "已签到" in source


def test_cookie_preference_and_password_fallback(plugin):
    plugin._manual_cookies = "auth=synthetic"
    plugin._username, plugin._password = "tester", "synthetic-password"
    plugin._login_password = Mock(return_value=(True, "登录成功"))
    assert plugin._login(Session([IDENTITY]))[0]
    plugin._login_password.assert_not_called()
    expired = Session(["请先登录"])
    assert plugin._login(expired)[0]
    plugin._login_password.assert_called_once_with(expired)
    assert not expired.cookies


def test_unknown_login_response_and_errors_are_private(plugin):
    plugin._username, plugin._password = "tester", "synthetic-password"
    login_form = '<input name="formhash" value="1234abcd"> loginhash=abcd'
    for response in ["synthetic-secret", OSError("synthetic-secret")]:
        success, message = plugin._login(Session(["", login_form], response))
        assert not success
        assert "synthetic" not in message
        notification = plugin._notify_text({"message": message})
        assert "synthetic" not in notification
    assert "1234abcd" not in str(plugin._log_step.mock_calls)


def test_unknown_stops_pending_and_future_automatic_retries(plugin):
    scheduler = Mock()
    scheduler.get_jobs.return_value = [SimpleNamespace(id="sijishe_retry")]
    plugin._scheduler = scheduler
    plugin._handle_retry_after_result({"result_label": "失败", "source": "cron", "retryable": False}, "状态不明")
    scheduler.remove_job.assert_called_once_with("sijishe_retry")
    plugin.run_once = Mock()
    plugin.run_by_cron()
    plugin._retry_wrapper(1)
    assert plugin.run_once.call_count == 2


def test_asset_snapshot_history(plugin):
    plugin._uid = "42"
    info = plugin._refresh_user_info_requests(Session(["积分：100 威望：20 车票：5 贡献：2"]))
    assert plugin.store["user_info"] == info
    assert plugin.store["asset_history"][0]["credits"] == 100


def configure_run(plugin, response="unknown"):
    plugin._username, plugin._password = "tester", "synthetic-password"
    session = Session([PAGE] * 12, response)
    plugin._session = Mock(return_value=session)
    plugin._login = Mock(return_value=(True, "登录成功"))
    plugin._refresh_user_info_requests = Mock(return_value={})
    return session


@pytest.mark.parametrize("source", ["manual", "api", "cron", "retry"])
def test_run_once_unknown_guard(plugin, monkeypatch, source):
    session = configure_run(plugin, OSError("https://user:secret@proxy.invalid/?token=secret"))
    plugin.store["retry_state"] = {"date": datetime.now().strftime("%Y-%m-%d"), "attempt": 1}
    first = plugin.run_once()
    sleep = Mock(side_effect=AssertionError("Guard must precede delay"))
    monkeypatch.setattr(time, "sleep", sleep)
    second = plugin.run_once(source=source)
    assert first["result_label"] == second["result_label"] == "失败"
    assert sum(call[0] == "POST" for call in session.calls) == 1
    assert plugin.store["retry_state"]["attempt"] == 1
    assert plugin.post_message.call_count == 2
    assert "secret" not in str(plugin.store)
    assert plugin._login.call_count == 1


@pytest.mark.parametrize("error", [SystemExit, OSError])
def test_pending_saved_before_post_and_survives_crash(plugin, error):
    session = configure_run(plugin)
    original_save = plugin.save_data

    def save_then_crash(key, value):
        original_save(key, value)
        if key == "retry_state" and value and value.get("pending"):
            assert not any(call[0] == "POST" for call in session.calls)
            raise error("simulated persistence interruption")

    plugin.save_data = save_then_crash
    if error is SystemExit:
        with pytest.raises(SystemExit):
            plugin.run_once()
    else:
        plugin.run_once()
    plugin.save_data = original_save
    result = plugin.run_once()
    assert result["result_label"] == "失败"
    assert not any(call[0] == "POST" for call in session.calls)


def test_guard_readonly_confirmation_clears_pending(plugin):
    session = configure_run(plugin)
    plugin.run_once()
    session.pages = [IDENTITY + "今日已签到"] * 5
    assert plugin.run_once()["result_label"] == "已签到"
    assert not plugin.store["retry_state"]
    assert sum(call[0] == "POST" for call in session.calls) == 1


def test_proxy_redaction_in_results(plugin):
    configure_run(plugin)
    plugin._proxy_url = "http://user:synthetic-secret@proxy.invalid:8080?token=synthetic-token#synthetic-fragment"
    result = plugin.run_once()
    assert result["proxy_used"] == "http://proxy.invalid:8080"
    assert "synthetic-" not in str(plugin.store)


@pytest.mark.parametrize("text,expected", [("积分 100", None), ("积分：100 车票 5", None), ("积分 +2", "积分 +2"), ("获得积分 2", "积分 +2"), ("奖励：2 积分", "积分 +2"), ("车票 +1", "车票 +1")])
def test_reward_requires_explicit_delta(plugin, text, expected):
    assert plugin._extract_reward(text) == expected


@pytest.mark.parametrize("response,success", [("签到成功，积分 +2", True), ("未知消息，积分 +2", False), ("签到失败", False)])
def test_synthetic_discuz_cdata(plugin, response, success):
    session = Session([PAGE, PAGE], f'<?xml version="1.0"?><root><![CDATA[{response}]]></root>')
    result = plugin._signin(session)
    assert result[0] is success
    if success:
        assert result[2] == "积分 +2"


def test_pending_is_persisted_in_one_write_before_post(plugin):
    session = configure_run(plugin, "签到成功，积分 +2")
    save = plugin.save_data
    plugin.save_data = Mock(side_effect=save)
    post = session.post

    def assert_pending_then_post(url, **kwargs):
        state = plugin.store["retry_state"]
        assert state["pending"] and state["submission_unknown"]
        assert state["date"] == datetime.now().strftime("%Y-%m-%d")
        writes = [call for call in plugin.save_data.call_args_list if call.args[0] == "retry_state"]
        assert len(writes) == 1
        return post(url, **kwargs)

    session.post = assert_pending_then_post
    assert plugin.run_once()["result_label"] == "成功"
    assert not plugin.store["retry_state"]


def test_login_failure_retries_do_not_create_submission_guard(plugin):
    session = configure_run(plugin)
    plugin._login.return_value = (False, "登录请求失败")
    scheduler = Mock(running=True)
    scheduler.get_jobs.return_value = []
    plugin._scheduler = scheduler
    plugin.store["retry_state"] = {"date": datetime.now().strftime("%Y-%m-%d"), "attempt": 1}
    assert plugin.run_once(source="retry")["retryable"]
    assert plugin.store["retry_state"]["attempt"] == 2
    assert not plugin._submission_guarded()
    scheduler.add_job.assert_called_once()
    assert not session.calls


@pytest.mark.parametrize("marker", ["pending", "submission_unknown"])
def test_api_checks_either_persisted_guard_marker(plugin, marker):
    session = configure_run(plugin)
    plugin.store["retry_state"] = {"date": datetime.now().strftime("%Y-%m-%d"), "attempt": 1, marker: True}
    assert plugin.api_run()["result_label"] == "失败"
    assert all(call[0] == "GET" for call in session.calls)
    plugin._login.assert_not_called()


def test_previous_day_guard_does_not_block_today(plugin):
    session = configure_run(plugin, "签到成功")
    plugin.store["retry_state"] = {"date": "2000-01-01", "attempt": 3, "pending": True, "submission_unknown": True}
    assert plugin.api_run()["result_label"] == "成功"
    assert sum(call[0] == "POST" for call in session.calls) == 1


def test_requests_keeps_full_proxy_credentials(plugin, monkeypatch):
    session = SimpleNamespace(headers={}, proxies={})
    monkeypatch.setattr(plugin._session.__globals__["requests"], "Session", lambda: session)
    plugin._proxy_url = "http://user:password@proxy.invalid:8080?token=secret#fragment"
    assert plugin._session().proxies == {"http": plugin._proxy_url, "https": plugin._proxy_url}


def test_concurrent_attempts_claim_pending_once(plugin, monkeypatch):
    barrier = threading.Barrier(3)
    original_mark = plugin._mark_submission_pending
    submitted = []
    results = []

    def slow_mark():
        time.sleep(0.02)
        original_mark()

    monkeypatch.setattr(plugin, "_mark_submission_pending", slow_mark)

    def attempt():
        barrier.wait()
        results.append(plugin._signin_flow(lambda: PAGE, lambda fields: submitted.append(fields) or "未知"))

    threads = [threading.Thread(target=attempt) for _ in range(2)]
    for thread in threads:
        thread.start()
    barrier.wait()
    for thread in threads:
        thread.join(timeout=3)
        assert not thread.is_alive()
    assert len(results) == 2
    assert len(submitted) == 1


def test_historical_signed_text_does_not_mask_unsigned_form(plugin):
    historical_page = PAGE + "<p>昨日记录：今日已签到</p>"
    session = Session([historical_page, historical_page], "状态不明")
    result = plugin._signin(session)
    assert result[0] is False
    assert sum(call[0] == "POST" for call in session.calls) == 1


def test_unconfirmed_submission_has_no_reward_from_balance_delta(plugin):
    configure_run(plugin)
    plugin._refresh_user_info_requests = Mock(side_effect=[{"credits": "98"}, {"credits": "100"}])
    result = plugin.run_once()
    assert result["result_label"] == "失败"
    assert result["reward"] is None


def test_profile_without_assets_does_not_overwrite_previous_snapshot(plugin):
    plugin._uid = "42"
    plugin.store["user_info"] = {"uid": "42", "credits": "100"}
    plugin.store["asset_history"] = [{"day": "2026-01-01", "credits": 100}]
    session = Session(["<html>请先登录</html>"] * 2)
    assert plugin._refresh_user_info_requests(session) is None
    assert len(session.calls) == 2
    assert plugin.store["user_info"]["credits"] == "100"
    assert plugin.store["asset_history"] == [{"day": "2026-01-01", "credits": 100}]


def test_profile_redirect_is_not_saved_as_user_data(plugin):
    plugin._uid = "42"
    session = Session([])
    session.get = Mock(return_value=SimpleNamespace(
        status_code=302, headers={"Location": "/member.php?mod=logging&action=login"},
        text="<html>登录页面</html>", raise_for_status=lambda: None,
    ))
    assert plugin._refresh_user_info_requests(session) is None
    assert "user_info" not in plugin.store
    assert "asset_history" not in plugin.store


def test_configured_uid_747026_wins_over_cookie_uid_when_refreshing_profile(plugin):
    plugin._uid = "747026"
    session = Session(["积分：100 威望：20 车票：5 贡献：2"])
    session.cookies.set("forum_lastcheckfeed", "42%7C123456", domain="forum.invalid", path="/")
    info = plugin._refresh_user_info_requests(session, uid=plugin._uid)
    assert info["uid"] == "747026"
    assert session.calls[0][1] == "https://forum.invalid/home.php?mod=space&uid=747026&do=profile"
    assert plugin.store["user_info"]["credits"] == "100"
    assert plugin.store["asset_history"][0]["credits"] == 100


def test_encoded_lastcheckfeed_cookie_drives_profile_refresh(plugin):
    plugin._uid = ""
    session = Session(["积分：100 威望：20 车票：5 贡献：2"])
    session.cookies.set("forum_lastcheckfeed", "42%7C123456", domain="forum.invalid", path="/")
    info = plugin._refresh_user_info_requests(session)
    assert info["uid"] == "42"
    assert session.calls[0][1] == "https://forum.invalid/home.php?mod=space&uid=42&do=profile"
    assert plugin.store["user_info"]["credits"] == "100"
    assert plugin.store["asset_history"][0]["credits"] == 100


@pytest.mark.parametrize("location,expect_post", [
    ("https://forum.invalid/plugin.php?id=k_misign:sign", True),
    ("https://forum.invalid/plugin.php?id=k_misign%3Asign", True),
    ("https://other.invalid/plugin.php?id=k_misign:sign", False),
])
def test_mobile_page_redirect_only_same_site_canonical(plugin, location, expect_post):
    session = Session([PAGE], "签到成功，积分 +2")
    get = session.get
    calls = 0

    def redirected_get(url, **kwargs):
        nonlocal calls
        calls += 1
        if calls == 1:
            return SimpleNamespace(status_code=302, headers={"Location": location})
        return get(url, **kwargs)

    session.get = redirected_get
    result = plugin._signin(session)
    assert result[0] is expect_post
    assert sum(call[0] == "POST" for call in session.calls) == int(expect_post)


def test_logged_in_page_with_inert_challenge_script_is_not_blocked(plugin):
    page = PAGE + '<script src="/cdn-cgi/challenge-platform/scripts/invisible.js"></script>'
    assert plugin._logged_in_page(page)
    assert plugin._parse_sign_page(page).forms


def test_versions_differ_only_in_sdk_imports():
    source_v2 = (ROOT / "plugins.v2/sijishesignin/__init__.py").read_text()
    source_v3 = (ROOT / "plugins.v3/sijishesignin/__init__.py").read_text()
    normalized = source_v2.replace("from app.core.config import", "from app.sdk.config import").replace("from app.core.event import", "from app.sdk.events import").replace("from app.log import", "from app.sdk.logging import")
    assert normalized == source_v3
    assert 'plugin_version = "1.2.2"' in source_v2


def test_removed_transport_has_no_production_references(plugin):
    assert "flaresolverr" not in plugin.source.lower()
    assert "_fs_" not in plugin.source.lower()
    assert "time.sleep" not in plugin.source
    plugin.init_plugin({"use_flaresolverr": True, "flaresolverr_url": "obsolete"})
    plugin._SijisheSignIn__update_config()
    assert "flaresolverr" not in json.dumps(plugin.update_config.call_args.args[0]).lower()
    assert "flaresolverr" not in json.dumps(plugin.get_form()).lower()
    assert "执行模式" not in plugin._notify_text({})


def test_cookie_proxy_flow_handles_303_and_one_post(plugin):
    plugin._manual_cookies = "auth=synthetic-secret; cf_clearance=manual-clearance"
    plugin._proxy_url = "http://proxy.invalid:7890"
    session = Session([IDENTITY, PAGE, IDENTITY + "今日已签"], "")
    post = session.post
    session.post = lambda url, **kwargs: (post(url, **kwargs), SimpleNamespace(status_code=303, text=""))[1]
    plugin._session = Mock(return_value=session)
    plugin._refresh_user_info_requests = Mock(return_value=None)
    result = plugin.run_once()
    assert result["login_status"] == "成功"
    assert result["signin_status"] == "已签到"
    assert result["reward"] is None
    assert sum(call[0] == "POST" for call in session.calls) == 1
    assert [(cookie.name, cookie.value) for cookie in session.cookies] == [
        ("auth", "synthetic-secret"), ("cf_clearance", "manual-clearance")]
    assert not plugin._submission_guarded()


@pytest.fixture
def clock(plugin, monkeypatch):
    current = SimpleNamespace(now=datetime(2026, 12, 23, 2, tzinfo=timezone.utc))

    class FixedDatetime:
        @staticmethod
        def now(tz=None):
            return current.now.astimezone(tz) if tz else current.now.replace(tzinfo=None)

    monkeypatch.setitem(plugin.run_once.__globals__, "datetime", FixedDatetime)
    return current


def test_cron_delay_schedules_without_blocking(plugin, clock, monkeypatch):
    session = configure_run(plugin, "签到成功，积分 +2")
    scheduler = Mock(running=False)
    plugin._scheduler = scheduler
    delay = Mock(return_value=1375)
    monkeypatch.setattr(random, "randint", delay)
    monkeypatch.setattr(time, "sleep", Mock(side_effect=AssertionError("Must not block")))
    assert plugin.run_once(source="cron") is None
    delay.assert_called_once_with(60, 1800)
    scheduler.start.assert_called_once()
    plugin._session.assert_not_called()
    assert not plugin.store
    job = scheduler.add_job.call_args.kwargs
    assert job["trigger"] == "date"
    assert job["id"] == "sijishe_cron_delayed"
    assert job["replace_existing"] is True
    assert job["run_date"] == clock.now + timedelta(seconds=1375)
    assert job["func"] == plugin._delayed_cron_run
    assert job["func"]()["result_label"] == "成功"
    assert scheduler.add_job.call_count == 1
    assert sum(call[0] == "POST" for call in session.calls) == 1
    plugin._log_step.assert_any_call("延时结束，开始执行（cron）")


@pytest.mark.parametrize("source,skip_delay", [("manual", False), ("api", False), ("retry", False), ("onlyonce", False), ("cron", True)])
def test_immediate_execution_does_not_schedule_delay(plugin, clock, source, skip_delay):
    configure_run(plugin, "签到成功")
    plugin._ensure_scheduler = Mock(side_effect=AssertionError("Unexpected delay"))
    assert plugin.run_once(source=source, skip_delay=skip_delay)["result_label"] == "成功"


def test_scheduler_creation_reuse_and_shutdown(plugin):
    scheduler = Mock(running=False)
    factory = Mock(return_value=scheduler)
    plugin._ensure_scheduler.__globals__["BackgroundScheduler"] = factory
    assert plugin._ensure_scheduler() is scheduler
    factory.assert_called_once_with(timezone="UTC")
    scheduler.start.assert_called_once()
    scheduler.running = True
    assert plugin._ensure_scheduler() is scheduler
    scheduler.start.assert_called_once()
    plugin.stop_service()
    scheduler.shutdown.assert_called_once_with(wait=False)
    assert plugin._scheduler is None


def test_catchup_once_per_site_day_and_executes_without_delay(plugin, clock, monkeypatch):
    scheduler = Mock(running=False)
    plugin._ensure_scheduler.__globals__["BackgroundScheduler"] = Mock(return_value=scheduler)
    delay = Mock(return_value=120)
    monkeypatch.setattr(random, "randint", delay)
    config = {"enabled": True, "manual_cookies": "auth=synthetic", "cron": "0 8 * * *"}
    plugin.init_plugin(config)
    scheduler.start.assert_called_once()
    delay.assert_called_once_with(60, 300)
    assert plugin.store[plugin._catchup_key] == "2026-12-23"
    job = scheduler.add_job.call_args.kwargs
    assert job["trigger"] == "date"
    assert job["id"] == "sijishe_cron_catchup"
    assert job["replace_existing"] is True
    assert job["run_date"] == clock.now + timedelta(seconds=120)
    assert job["kwargs"] == {"source": "cron", "skip_delay": True}
    plugin._log_step.assert_any_call("已错过当天定时，安排补跑")
    plugin.init_plugin(config)
    assert scheduler.add_job.call_count == 1
    clock.now += timedelta(days=1)
    plugin.init_plugin(config)
    assert scheduler.add_job.call_count == 2
    assert plugin.store[plugin._catchup_key] == "2026-12-24"
    configure_run(plugin, "签到成功")
    assert job["func"](**job["kwargs"])["result_label"] == "成功"
    assert scheduler.add_job.call_count == 2


@pytest.mark.parametrize("reason", ["disabled", "no_credentials", "onlyonce", "future", "different_weekday", "invalid_cron", "pending", "uncertain", "exhausted", "already_scheduled", "signin_success", "signin_signed", "result_success", "result_signed"])
def test_catchup_exclusions(plugin, clock, reason):
    scheduler = Mock(running=False)
    plugin._ensure_scheduler.__globals__["BackgroundScheduler"] = Mock(return_value=scheduler)
    scheduler.get_jobs.return_value = [SimpleNamespace(id="onlyonce")]
    config = {"enabled": True, "manual_cookies": "auth=synthetic", "cron": "0 8 * * *"}
    today = plugin._site_today()
    if reason == "disabled":
        config["enabled"] = False
    elif reason == "no_credentials":
        config["manual_cookies"] = ""
    elif reason == "onlyonce":
        config["onlyonce"] = True
    elif reason in {"future", "different_weekday", "invalid_cron"}:
        config["cron"] = {"future": "0 11 * * *", "different_weekday": "0 8 * * thu", "invalid_cron": "invalid"}[reason]
    elif reason in {"pending", "uncertain", "exhausted"}:
        plugin.store[plugin._retry_state_key] = {"date": today, "attempt": 3 if reason == "exhausted" else 0,
                                               "pending": reason == "pending", "submission_unknown": reason == "uncertain"}
    elif reason == "already_scheduled":
        plugin.store[plugin._catchup_key] = today
    else:
        field = "signin_status" if reason.startswith("signin") else "result_label"
        plugin.store[plugin._history_key] = [{"executed_at": today + " 08:30:00", field: "成功" if reason.endswith("success") else "已签到"}]
    plugin.init_plugin(config)
    if reason == "onlyonce":
        scheduler.add_job.assert_called_once()
        assert scheduler.add_job.call_args.kwargs["func"] == plugin.run_by_onlyonce
        assert not plugin._onlyonce
        assert plugin.update_config.call_args.args[0]["onlyonce"] is False
    else:
        scheduler.add_job.assert_not_called()
    if reason != "already_scheduled":
        assert plugin._catchup_key not in plugin.store


@pytest.mark.parametrize("cron", ["0 10 * * *", "0 * * * *"])
def test_catchup_includes_exact_trigger_and_first_daily_trigger(plugin, clock, cron):
    plugin._cron = cron
    plugin._ensure_scheduler = Mock()
    plugin._schedule_catchup()
    plugin._ensure_scheduler.return_value.add_job.assert_called_once()


def test_catchup_ignores_yesterday_success_and_exhaustion(plugin, clock):
    clock.now = datetime(2026, 12, 22, 16, 30, tzinfo=timezone.utc)
    plugin._cron = "0 0 * * *"
    plugin.store[plugin._history_key] = [{"executed_at": "2026-12-22 08:00:00", "result_label": "成功"}]
    plugin.store[plugin._retry_state_key] = {"date": "2026-12-22", "attempt": 3}
    plugin.store[plugin._catchup_key] = "2026-12-22"
    plugin._ensure_scheduler = Mock()
    plugin._schedule_catchup()
    assert plugin.store[plugin._catchup_key] == "2026-12-23"
    plugin._ensure_scheduler.return_value.add_job.assert_called_once()


def test_login_failure_remains_retryable_without_submission_guard(plugin, clock):
    configure_run(plugin)
    plugin._login = Mock(return_value=(False, "登录失败"))
    scheduler = Mock(running=False)
    scheduler.get_jobs.return_value = []
    plugin._scheduler = scheduler
    result = plugin.run_once(source="cron", skip_delay=True)
    assert result["retryable"] is True
    assert not plugin._submission_guarded()
    assert scheduler.add_job.call_args.kwargs["id"] == "sijishe_retry"


@pytest.mark.parametrize("version", ["v2", "v3"])
def test_manifest_version_and_history(version):
    entry = json.loads((ROOT / f"package.{version}.json").read_text())["SijisheSignIn"]
    assert entry["version"] == "1.2.2"
    assert next(iter(entry["history"])) == "v1.2.2"
    assert all(word in entry["history"]["v1.2.2"] for word in ("自动补签卡", "常备", "保留车票余额"))
    assert "FlareSolverr" in entry["history"]["v1.2.1"] and "补跑" in entry["history"]["v1.2.1"] and "do=profile" in entry["history"]["v1.2.1"]
