# 连接 YouTube 频道（一次性设置）

当前 OAuth 服务代码已准备，但**尚未连接频道**。需要频道所有者本人完成 Google 授权。

## 1. 部署 OAuth 服务

在 Render 导入 GitHub 仓库，Root Directory 设为 `youtube-shorts-studio`，使用仓库内 `render.yaml`。记录 Render 分配的 HTTPS 域名。

## 2. 创建 Google OAuth 凭据

在 https://console.cloud.google.com/ 创建/选择项目：
- 启用 YouTube Data API v3。
- 启用 YouTube Analytics API。
- 配置 OAuth consent screen，填写应用名称和联系邮箱。
- 创建 OAuth Client ID，类型选 Web application。
- Authorized redirect URI 填：`https://你的Render域名/oauth2/callback`。
- 将 Client ID、Client Secret 配置到 Render 环境变量，不要提交到 GitHub。

## 3. 连接频道

打开 `https://你的Render域名/connect`，选择正确的 Google 账号，检查授权范围并同意。授权完成后，页面显示 connected。

## 4. 重要安全要求

- 绝不把 Google 密码、Client Secret 或 refresh token 发到聊天里。
- OAuth 服务必须使用 HTTPS。
- 该初始版本只验证授权流程；上线前还必须接入加密的服务端 token 存储、访问控制、撤销/断开连接功能和安全审查。
- YouTube API 项目可能需要验证/审核；未经验证的应用可能显示测试警告或限制用户。
- 上传默认关闭，首批应使用 private 隐私状态测试；启用公开定时发布前需由频道所有者明确配置。
