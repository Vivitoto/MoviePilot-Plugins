# MoviePilot Plugin Repository

MoviePilot V2/V3 第三方插件仓库，包含以下插件：

- **JuyingSignIn**（聚影签到）：自动登录聚影并完成每日签到。
- **NodeSeekSignIn**（Nodeseek签到）：通过 Cookie 自动完成 NodeSeek 每日签到。
- **WeWorkIPCB**（企微配置IP Cloak）：适配 MoviePilot 新浏览器内核 Cloak，定时获取最新动态公网IP，配置到企业微信应用可信IP列表。

## 目录结构

- `plugins.v2/`：MoviePilot V2 插件（`app.core.*` / `app.log` 导入）
- `plugins.v3/`：MoviePilot V3 插件（`app.sdk.*` 导入）
- `package.v2.json`、`package.v3.json`：插件索引
- `icons/`：插件图标
- `tests/`：插件单元测试

## 安装

在 MoviePilot 的插件市场添加本仓库：

```
https://github.com/Vivitoto/MoviePilot-Plugins
```

或直接把仓库地址加入 `PLUGIN_MARKET` 设置（多个地址用逗号分隔）。

## 说明

- 插件版本与 `package.v2.json` / `package.v3.json` 保持一致。
- 仓库内不包含任何真实账号、Cookie 或密码。
