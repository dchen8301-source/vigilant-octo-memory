# 连接 YouTube 频道（一次性授权，不需在 Windows 7 安装软件）

目前生产草稿成功，真实频道尚未连接。本流程使用 Google 官方 OAuth Playground，不需要另外部署 Render 服务。

## 1. Google Cloud（频道所有者本人操作）

打开 https://console.cloud.google.com/ 使用频道所属账号登录。创建项目（例如 Shorts Studio），启用 **YouTube Data API v3** 与 **YouTube Analytics API**。在 Google Auth Platform 配置应用名称、支持邮箱、受众；若为 External Testing，把自己的账号添加为测试用户。External Testing 的部分 OAuth refresh token 会在7天后失效，稳定部署需按 Google 要求配置发布状态及必要验证，不要规避限制。

创建 OAuth Client，选择 Web application；Authorized redirect URI 使用：

`https://developers.google.com/oauthplayground`

## 2. Google 官方 OAuth Playground

打开 https://developers.google.com/oauthplayground/ 。在右上角配置中启用 Use your own OAuth credentials，直接在该 Google 官方页面填写自己的 client ID 和 client secret，选择 Offline access。使用自己的 OAuth client，不要使用 Playground 默认的临时凭据。

在 Step 1 输入以下三个权限，授权时核对频道：

- https://www.googleapis.com/auth/youtube.readonly （核对授权频道）
- https://www.googleapis.com/auth/youtube.upload （上传视频）
- https://www.googleapis.com/auth/yt-analytics.readonly （读取频道数据）

点击 Authorize APIs，在 Google 正常登录/授权界面完成确认；Step 2 Exchange authorization code for tokens 获取 refresh token。不要把密码或 token 发给聊天，不要截图包含密钥的页面。

## 3. 私有配置

从 YouTube Studio 的频道高级设置或 https://www.youtube.com/account_advanced 获取自己的频道 ID（通常 UC 开头）。只在安全运行环境或 GitHub Actions Secrets 管理下列四项：

- YOUTUBE_CLIENT_ID
- YOUTUBE_CLIENT_SECRET
- YOUTUBE_REFRESH_TOKEN
- YOUTUBE_CHANNEL_ID

在支持 Python 3.11 的云环境安装：`pip install -e '.[youtube]'`。只读连接验证（没有上传）：

`python -m shorts_studio.operations check-channel`

**本仓库是公开仓库，不可把密钥、频道状态、分析报告、私人视频写到仓库、公开日志或公开 Actions artifacts。** GitHub Actions Secrets 存储密钥，但不能作为上传流水账的持久可写存储。调度真实上传前必须配置持久的私有状态路径，或使用私有受控运行环境；当前定时任务只生成草稿。

## 4. 私有上传验证与最终启用

先确认草稿内容、素材与受众设定。在持久私有运行环境配置 PUBLISH_ENABLED=true、YOUTUBE_MADE_FOR_KIDS=false，仅当内容确实属于一般/成人英语学习栏目时使用该受众设置。首次私有上传可用：

```sh
python -m shorts_studio.operations batch --root output/production --state /private/shorts-state.json --execute --approve-batch --initialize --privacy private
```

持久状态路径示例需要换成实际存在的私有存储。重新运行不传 --initialize。程序先核对频道、视频、内容ID和哈希，遇到上传结果不明会保留 pending 状态并停止；需要先在频道核对结果，不能直接重传。首次私有上传并验证实际隐私、频道、配额后，由频道所有者明确同意启用公开发布。公开视频必须额外启用 ALLOW_PUBLIC_UPLOAD=true；该开关目前关闭。

分析仅对已公开并有足够观察时间且数据完整的视频进行比较。没有授权、真实指标或私有持久存储时保持草稿模式。

官方资料：https://developers.google.com/oauthplayground/ 、https://developers.google.com/youtube/data/guides/uploading_a_video 、https://developers.google.com/youtube/analytics/channel_reports
