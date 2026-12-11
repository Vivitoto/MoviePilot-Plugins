# MoviePilot Mox SignIn Plugin

一个面向 MoviePilot V2 的第三方插件仓库，提供 `MoxSignIn` 插件（显示名：`mox签到自用`）：

- 自动访问 `https://mox.moxing.chat/forum/sign`
- 自动登录（站点启用了滑块人机验证，推荐改用手动 Cookie）
- 支持手动填入浏览器 Cookie，优先于自动登录使用
- 自动获取验证码并提交签到抽奖
- 返回签到结果和中奖信息
- 支持代理访问
- 支持定时执行、自定义 cron、手动执行一次、远程命令触发
- 记录最近一次执行结果与近 30 天每日执行情况

## 目录结构

- `plugins.v2/moxsignin/__init__.py`（MoviePilot V2，`app.core.*` 导入）
- `plugins.v3/moxsignin/__init__.py`（MoviePilot V3，`app.sdk.*` 导入）
- `package.v2.json` / `package.v3.json`
- `icons/moxsignin.png`

## 配置说明

插件配置中需要填写：

- 用户名
- 密码
- 代理地址（默认 `http://192.168.31.216:7890`）
- 手动 Cookie（可选，推荐：浏览器登录后复制 Cookie 请求头整段）
- 执行 CRON
- 是否发送通知
- 时区自动设置值（默认 `Asia/Shanghai`）

## 登录与人机验证

站点的登录接口已从图片验证码改为 GoCaptcha 人机验证（表单字段 `captcha_pass`），
自动登录和 cloakbrowser 都过不了滑块，所以 cookie 过期后往往登不回去。

插件取会话的顺序是：

1. 配置里的「手动 Cookie」
2. 上次登录缓存下来的 cookie
3. 账号密码自动登录

推荐做法：浏览器登录 `https://mox.moxing.chat`（勾选「记住我」），
DevTools → Network → 任意请求 → 复制 Cookie 请求头整段，粘贴到「手动 Cookie」。
`remember_web_*` 的有效期比 `mox_session` 长得多，两个都要带上。

插件支持：
- 保存配置后立即执行一次
- 远程命令 `/mox_signin`
- 详情页查看最近执行结果、今日是否已签到、最近中奖信息和每日执行历史

## 安全说明

- 账号密码仅通过插件配置保存，不应写入代码仓库。
- 插件日志与通知不会输出原始密码。
- 发布前请确认仓库中不包含真实凭据。

## 行为说明

- 如果当天已经签到过，插件会识别 `is_checked_in` 状态，并直接记录“已签到”，不会重复请求签到接口。
- 详情页会保存近 30 天的执行情况，便于查看每天的登录、签到和奖励结果。

## 发布前清理清单

在发布到 GitHub 前建议再次确认：

- 仓库中没有写死的真实账号密码
- README 不包含敏感信息
- 插件默认代理地址是否保留为当前值
- `package.v2.json` 版本号与插件内 `plugin_version` 保持一致
- 若本地产生测试数据，仅保存在 MoviePilot 运行环境，不提交到仓库

## 已知站点前端弹窗

前端页面中至少存在两类弹窗：

1. **时区选择弹窗**：当账号没有设置 timezone 时会弹出，插件可自动提交配置。
2. **签到卡介绍弹窗**：前端通过 localStorage 控制，仅影响网页交互，不影响后端签到接口自动化。
