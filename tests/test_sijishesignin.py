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


ROOT = Path(__file__).resolve().parents[1]
IDENTITY = '<a href="home.php?mod=space&uid=42">Tester</a><a href="member.php?mod=logging&action=logout">退出</a>'
FORM = '''<form method="POST" action="plugin.php?id=k_misign:sign&amp;operation=qiandao">
<input type="hidden" name="formhash" value="1234abcd">
<input type="hidden" name="sign_return" value="1">
<input type="hidden" name="extra" value="a=b&amp;c">
</form>'''
PAGE = IDENTITY + FORM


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


def offline_signin(plugin, session, transport):
    if transport == "requests":
        return plugin._signin(session)

    def get_page(sid, url):
        response = session.get(url)
        return {"solution": {"response": response.text, "status": response.status_code, "url": url}}

    def post_page(sid, url, data, **kwargs):
        response = session.post(url, data=data, **kwargs)
        return {"solution": {"response": response.text, "status": response.status_code, "url": url}}

    plugin._fs_get, plugin._fs_post = get_page, post_page
    return plugin._signin_fs("offline")


def test_fs_control_request_ignores_ambient_proxy(plugin):
    class ControlSession:
        trust_env = True
        called = False

        def __enter__(self):
            return self

        def __exit__(self, *args):
            pass

        def post(self, url, **kwargs):
            self.called = True
            return SimpleNamespace(raise_for_status=lambda: None, json=lambda: {"status": "ok"})

    control = ControlSession()
    plugin._fs_call.__globals__["requests"] = SimpleNamespace(
        Session=lambda: control,
        post=lambda *a, **k: (_ for _ in ()).throw(AssertionError("ambient proxy path")),
    )
    assert plugin._fs_call({"cmd": "sessions.create"}) == {"status": "ok"}
    assert control.called and control.trust_env is False


def test_requests_session_keeps_configured_proxy_without_env_override(plugin):
    plugin._proxy_url = "http://proxy.invalid:7890"
    session = plugin._session()
    assert session.proxies == {"http": plugin._proxy_url, "https": plugin._proxy_url}
    assert session.trust_env is False


def test_cookie_fs_proxy_combination_uses_requests_without_leaking_auth(plugin):
    plugin._manual_cookies = "auth=synthetic-secret"
    plugin._use_flaresolverr = True
    plugin._proxy_url = "http://proxy.invalid:7890"
    plugin._notify = False
    session = Session([IDENTITY])
    session.headers = {}
    plugin._session = Mock(return_value=session)
    plugin._fs_create_session = Mock(return_value="offline")
    plugin._fs_destroy_session = Mock()
    plugin._fs_get = Mock(return_value={"solution": {
        "status": 200, "url": plugin._sign_page_url(), "response": "public page",
        "userAgent": "SyntheticBrowser/1.0",
        "cookies": [
            {"name": "cf_clearance", "value": "synthetic-clearance", "domain": ".forum.invalid", "path": "/"},
            {"name": "auth", "value": "should-not-copy", "domain": ".forum.invalid", "path": "/"},
            {"name": "cf_clearance", "value": "evil", "domain": ".other.invalid", "path": "/"},
        ],
    }})
    plugin._refresh_user_info_requests = Mock(return_value=None)
    plugin._signin = Mock(return_value=(True, "今日已签到", None))
    plugin._signin_retry_safe = False
    plugin._login_fs = Mock(side_effect=AssertionError("Authentication must stay in requests"))
    plugin._signin_fs = Mock(side_effect=AssertionError("FS must not submit with credentials"))
    result = plugin.run_once(source="manual")
    assert result["login_status"] == "成功" and result["signin_status"] == "已签到"
    assert plugin._fs_get.call_args.args == ("offline", plugin._sign_page_url())
    assert plugin._fs_get.call_args.kwargs == {}
    assert [c.value for c in session.cookies if c.name == "auth"] == ["synthetic-secret"]
    assert [c.value for c in session.cookies if c.name == "cf_clearance"] == ["synthetic-clearance"]
    assert session.headers["User-Agent"] == "SyntheticBrowser/1.0"
    plugin._signin.assert_called_once_with(session)
    plugin._fs_destroy_session.assert_called_once_with("offline")


def test_cookie_fs_proxy_real_flow_handles_303_and_one_post(plugin):
    plugin._manual_cookies = "auth=synthetic-secret"
    plugin._use_flaresolverr = True
    plugin._proxy_url = "http://proxy.invalid:7890"
    plugin._notify = False
    session = Session([IDENTITY, PAGE, IDENTITY + "今日已签"], "")
    session.headers = {}
    post = session.post
    session.post = lambda url, **kwargs: (post(url, **kwargs), SimpleNamespace(status_code=303, text=""))[1]
    plugin._session = Mock(return_value=session)
    plugin._fs_create_session = Mock(return_value="offline")
    plugin._fs_destroy_session = Mock()
    plugin._fs_get = Mock(return_value={"solution": {"status": 200, "url": plugin._sign_page_url(),
                                                   "cookies": [{"name": "cf_clearance", "value": "synthetic", "domain": "forum.invalid"}]}})
    plugin._refresh_user_info_requests = Mock(return_value=None)
    result = plugin.run_once(source="manual")
    assert result["login_status"] == "成功" and result["signin_status"] == "已签到"
    assert result["reward"] is None
    assert sum(call[0] == "POST" for call in session.calls) == 1
    assert plugin._fs_get.call_count == 1
    assert plugin._submission_guarded() is False  # 成功后清除本日待确认门禁
    plugin._fs_destroy_session.assert_called_once_with("offline")


@pytest.mark.parametrize("solution", [
    {"status": 200, "url": "https://other.invalid/plugin.php", "cookies": [{"name": "cf_clearance", "value": "a"}]},
    {"status": 200, "url": "https://forum.invalid/plugin.php", "cookies": []},
    {"status": 403, "url": "https://forum.invalid/plugin.php", "cookies": [{"name": "cf_clearance", "value": "a"}]},
    {"status": 200, "url": "https://forum.invalid/plugin.php", "cookies": [{"name": "cf_clearance", "value": "a", "domain": ".invalid"}]},
])
def test_cookie_fs_unverified_clearance_is_not_copied_and_never_posts(plugin, solution):
    """FS 给的辅助结果不可信时：不抄那些 cookie，继续直连并由登录态校验决定成败，绝不提交签到。"""
    plugin._manual_cookies = "auth=synthetic-secret"
    plugin._use_flaresolverr = True
    plugin._notify = False
    session = Session([])
    session.headers = {}
    plugin._session = Mock(return_value=session)
    plugin._fs_create_session = Mock(return_value="offline")
    plugin._fs_destroy_session = Mock()
    plugin._fs_get = Mock(return_value={"solution": solution})
    result = plugin.run_once(source="manual")
    assert result["result_label"] == "失败"
    assert result["message"].startswith("登录失败")
    assert not [c for c in session.calls if c[0] == "POST"]
    assert not [c for c in session.cookies if "clearance" in c.name]
    assert "synthetic-secret" not in str(plugin._fs_get.call_args)
    plugin._fs_destroy_session.assert_called_once_with("offline")


def test_cookie_mode_continues_when_flaresolverr_seed_fails(plugin):
    """FlareSolverr 拿不到辅助 Cookie 时，手动 Cookie 直连仍应继续，而不是整轮报错。"""
    plugin._manual_cookies = "auth=synthetic-secret"
    plugin._use_flaresolverr = True
    plugin._proxy_url = "http://proxy.invalid:7890"
    plugin._notify = False
    session = Session([IDENTITY, PAGE, IDENTITY + "今日已签"], "")
    plugin._session = Mock(return_value=session)
    plugin._fs_create_session = Mock(return_value="offline")
    plugin._fs_destroy_session = Mock()
    plugin._fs_get = Mock(side_effect=RuntimeError("FlareSolverr 调用失败"))
    plugin._refresh_user_info_requests = Mock(return_value=None)
    result = plugin.run_once(source="manual")
    assert result["login_status"] == "成功"
    assert result["signin_status"] in ("成功", "已签到")
    assert result["message"] != "执行异常，请检查配置或稍后只读核查"
    plugin._fs_destroy_session.assert_called_once_with("offline")


def test_cookie_configuration_and_defaults(plugin):
    plugin.init_plugin({"enabled": True, "manual_cookies": "auth=synthetic"})
    assert plugin.get_state()
    assert plugin._base_url == "https://xsijishe.com"
    plugin._SijisheSignIn__update_config()
    assert plugin.update_config.call_args.args[0]["manual_cookies"] == "auth=synthetic"
    form, defaults = plugin.get_form()
    assert defaults["manual_cookies"] == ""
    assert '"model": "manual_cookies"' in json.dumps(form)
    assert "Cookie 与 FlareSolverr 可同时使用" in json.dumps(form, ensure_ascii=False)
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


def test_fs_cookie_mode_explicitly_rejected(plugin):
    plugin._manual_cookies = "auth=synthetic"
    plugin._fs_get = Mock(side_effect=AssertionError("Unexpected request"))
    success, message = plugin._login_fs("offline")
    assert not success
    assert "关闭" in message and "FlareSolverr" in message
    assert "synthetic" not in message
    plugin._fs_get.assert_not_called()


def test_password_login_compatible_and_no_secrets(plugin):
    plugin._username, plugin._password = "tester", "synthetic-password"
    session = Session(["", '<input name="formhash" value="1234abcd"> loginhash=abcd'], "登录成功")
    assert plugin._login(session)[0]
    post = session.calls[-1]
    assert post[2]["data"]["password"] == hashlib.md5(b"synthetic-password").hexdigest()
    assert "1234abcd" not in str(plugin._log_step.mock_calls)


@pytest.mark.parametrize("transport", ["requests", "fs"])
def test_exact_post_and_fields(plugin, transport):
    session = Session([PAGE])
    if transport == "fs":
        plugin._fs_get = Mock(return_value={"solution": {"response": PAGE, "status": 200}})
        plugin._fs_post = Mock(return_value={"solution": {"response": session.response, "status": 200}})
        result = plugin._signin_fs("offline")
        args, kwargs = plugin._fs_post.call_args
        target = args[1]
        fields = urllib.parse.parse_qs(args[2])
        assert fields == {"formhash": ["1234abcd"], "sign_return": ["1"], "extra": ["a=b&c"]}
    else:
        result = plugin._signin(session)
        method, target, kwargs = session.calls[-1]
        assert method == "POST"
        assert dict(kwargs["data"]) == {"formhash": "1234abcd", "sign_return": "1", "extra": "a=b&c"}
        assert kwargs["allow_redirects"] is False
    assert target == "https://forum.invalid/plugin.php?id=k_misign:sign&operation=qiandao"
    assert kwargs["headers"]["Content-Type"] == "application/x-www-form-urlencoded"
    assert result[0]
    assert result[2] == "积分 +2"


@pytest.mark.parametrize("transport", ["requests", "fs"])
@pytest.mark.parametrize("page", [IDENTITY + "今日已签到", "Just a moment..." + PAGE, FORM, IDENTITY, PAGE.replace('method="POST"', 'method="GET"'), PAGE.replace('action="plugin.php', 'action="https://other.invalid/plugin.php')])
def test_no_post_without_safe_form(plugin, page, transport):
    session = Session([page])
    result = offline_signin(plugin, session, transport)
    assert result[0] == ("今日已签到" in page)
    assert not any(call[0] == "POST" for call in session.calls)


@pytest.mark.parametrize("transport", ["requests", "fs"])
@pytest.mark.parametrize("response", ["", "积分 +9", "非法字符", "未知 synthetic-secret", OSError("synthetic-secret"), "签到成功失败", "<script>签到成功</script>", "今日已签到人数：10"])
def test_unknown_submission_not_successful_or_retried(plugin, response, transport):
    session = Session([PAGE, PAGE], response)
    success, message, reward = offline_signin(plugin, session, transport)
    assert not success
    assert not plugin._signin_retry_safe
    assert "synthetic-secret" not in message
    plugin._handle_retry_after_result({"result_label": "失败", "source": "cron", "retryable": False}, "签到失败")
    assert plugin._scheduler is None
    assert sum(call[0] == "POST" for call in session.calls) == 1


@pytest.mark.parametrize("transport", ["requests", "fs"])
def test_readonly_recheck_can_confirm_submission(plugin, transport):
    session = Session([PAGE, IDENTITY + "今日已签到"], OSError("timeout"))
    assert offline_signin(plugin, session, transport)[0]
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


def test_expired_manual_cookie_fallback_keeps_fs_clearance(plugin):
    plugin._manual_cookies = "auth=expired; cf_clearance=stale"
    plugin._username, plugin._password = "tester", "synthetic-password"
    plugin._use_flaresolverr = True
    session = Session(["请先登录"])
    session.cookies.set("cf_clearance", "fresh", domain="forum.invalid", path="/")
    plugin._login_password = Mock(return_value=(True, "登录成功"))
    assert plugin._login(session)[0]
    assert [(c.name, c.value) for c in session.cookies] == [("cf_clearance", "fresh")]
    plugin._login_password.assert_called_once_with(session)


def test_fs_password_login_retained(plugin):
    plugin._username, plugin._password = "tester", "synthetic-password"
    plugin._fs_get = Mock(return_value={"solution": {"response": '<input name="formhash" value="1234abcd"> loginhash=abcd'}})
    plugin._fs_post = Mock(return_value={"solution": {"cookies": [{"name": "prefix_auth", "value": "synthetic"}]}})
    assert plugin._login_fs("offline")[0]
    assert "password=" in plugin._fs_post.call_args.args[2]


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


def test_proxy_and_fs_transport_contracts(plugin):
    plugin._proxy_url = "http://proxy.invalid:8080"
    plugin._fs_call = Mock(return_value={"status": "ok"})
    plugin._fs_get("offline", plugin._sign_page_url())
    payload = plugin._fs_call.call_args.args[0]
    assert payload["cmd"] == "request.get"
    assert payload["proxy"]["url"] == plugin._proxy_url
    assert "cookies" not in payload


def test_fs_profile_without_uid_does_not_read_other_users_data(plugin):
    plugin._uid = ""
    plugin._fs_get = Mock(return_value={"solution": {"status": 200, "response": "积分：999"}})
    assert plugin._refresh_user_info_fs("offline") is None
    plugin._fs_get.assert_called_once_with("offline", plugin._sign_page_url())
    assert "user_info" not in plugin.store
    assert "asset_history" not in plugin.store


def test_fs_profile_uses_authenticated_uid_cookie(plugin):
    plugin._uid = ""
    plugin._fs_get = Mock(side_effect=[
        {"solution": {"status": 200, "url": plugin._sign_page_url(),
                      "cookies": [{"name": "forum_lastcheckfeed", "value": "42%7C123"}]}},
        {"solution": {"status": 200, "url": "https://forum.invalid/home.php?mod=space&uid=42",
                      "response": "积分：100 威望：20"}},
    ])
    info = plugin._refresh_user_info_fs("offline")
    assert info["uid"] == "42" and info["credits"] == "100"
    assert plugin._fs_get.call_args_list[1].args == (
        "offline", "https://forum.invalid/home.php?mod=space&uid=42")


def test_asset_snapshot_history(plugin):
    plugin._uid = "42"
    info = plugin._refresh_user_info_requests(Session(["积分：100 威望：20 车票：5 贡献：2"]))
    assert plugin.store["user_info"] == info
    assert plugin.store["asset_history"][0]["credits"] == 100


def configure_run(plugin, response="unknown", transport="requests"):
    plugin._username, plugin._password = "tester", "synthetic-password"
    session = Session([PAGE] * 12, response)
    plugin._session = Mock(return_value=session)
    plugin._login = Mock(return_value=(True, "登录成功"))
    plugin._login_fs = Mock(return_value=(True, "登录成功"))
    plugin._refresh_user_info_requests = Mock(return_value={})
    plugin._refresh_user_info_fs = Mock(return_value={})
    plugin._use_flaresolverr = transport == "fs"
    plugin._fs_create_session = Mock(return_value="offline")
    plugin._fs_destroy_session = Mock()
    plugin._fs_get = lambda sid, url: {"solution": {"response": session.get(url).text, "status": 200}}
    plugin._fs_post = lambda sid, url, data, **kwargs: {"solution": {"response": session.post(url, data=data).text, "status": 200}}
    return session


@pytest.mark.parametrize("transport", ["requests", "fs"])
@pytest.mark.parametrize("source", ["manual", "api", "cron", "retry"])
def test_run_once_unknown_guard(plugin, monkeypatch, transport, source):
    session = configure_run(plugin, OSError("https://user:secret@proxy.invalid/?token=secret"), transport)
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
    assert plugin._login.call_count + plugin._login_fs.call_count == 1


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
    assert plugin._fs_proxy()["url"] == plugin._proxy_url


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
    session = Session(["<html>请先登录</html>"] * 3)
    assert plugin._refresh_user_info_requests(session) is None
    assert len(session.calls) == 3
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
    assert session.calls[0][1] == "https://forum.invalid/home.php?mod=space&uid=747026"
    assert plugin.store["user_info"]["credits"] == "100"
    assert plugin.store["asset_history"][0]["credits"] == 100


def test_encoded_lastcheckfeed_cookie_drives_profile_refresh(plugin):
    plugin._uid = ""
    session = Session(["积分：100 威望：20 车票：5 贡献：2"])
    session.cookies.set("forum_lastcheckfeed", "42%7C123456", domain="forum.invalid", path="/")
    info = plugin._refresh_user_info_requests(session)
    assert info["uid"] == "42"
    assert session.calls[0][1] == "https://forum.invalid/home.php?mod=space&uid=42"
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


@pytest.mark.parametrize("mode", ["requests", "fs"])
def test_logged_in_page_with_inert_challenge_script_is_not_blocked(plugin, mode):
    page = PAGE + '<script src="/cdn-cgi/challenge-platform/scripts/invisible.js"></script>'
    assert plugin._logged_in_page(page)
    assert plugin._parse_sign_page(page).forms


def test_versions_differ_only_in_sdk_imports():
    source_v2 = (ROOT / "plugins.v2/sijishesignin/__init__.py").read_text()
    source_v3 = (ROOT / "plugins.v3/sijishesignin/__init__.py").read_text()
    normalized = source_v2.replace("from app.core.config import", "from app.sdk.config import").replace("from app.core.event import", "from app.sdk.events import").replace("from app.log import", "from app.sdk.logging import")
    assert normalized == source_v3
    assert 'plugin_version = "1.2.0"' in source_v2
