# YouTube Shorts AI Studio

Cloud-first project for creating original YouTube Shorts, rendering vertical videos, preparing uploads through the official YouTube Data API, and analyzing channel performance.

## Target

- 3 original Shorts draft candidates per day.
- Vertical 9:16 output (1080x1920 target), captions, voiceover, title, description and tags.
- FFmpeg rendering from original or properly licensed assets.
- Official YouTube upload using OAuth 2.0 and resumable uploads.
- Authorized YouTube Analytics reports and experiment recommendations.
- Windows 7 PC is only a browser/control terminal; heavy jobs run on supported cloud runners or compute.

## Important launch limitations

This repository is a starter project, not yet a complete publishing service. You must create a Google Cloud project, enable YouTube Data API v3 and YouTube Analytics API, configure OAuth consent and a Desktop/Web OAuth client, and authorize your own channel. Never commit OAuth secrets or tokens. Use GitHub Actions Secrets or a secure runtime secret store.

YouTube API uploads can be subject to project verification/audit requirements and quota policy. The project starts in draft-only mode. Public publishing should only be enabled after the owner configures OAuth, reviews the generated video/metadata and deliberately enables the publishing workflow. A scheduled workflow must not publish automatically until the channel owner has explicitly enabled that behavior and all applicable YouTube requirements are met.

## Official API

- Upload: https://developers.google.com/youtube/v3/docs/videos/insert
- Upload guide: https://developers.google.com/youtube/v3/guides/uploading_a_video
- Analytics: https://developers.google.com/youtube/analytics
- Audience retention: https://developers.google.com/youtube/analytics/channel_reports

The YouTube Data API supports video uploads through videos.insert and OAuth scope youtube.upload. YouTube Analytics API requires channel-owner authorization and supports viewing and engagement reports. Shorts classification depends on YouTube's current format rules; rendering vertical alone does not guarantee distribution.

## Cost-conscious architecture

- GitHub Actions: tests, planning, scheduled metrics sync; free quota is limited.
- FFmpeg: free open-source rendering.
- AI script/voice/video providers: optional adapters; many have usage charges or limits. Mock mode works without keys.
- Store only metadata and small artifacts in Git; keep video files in external storage/artifact storage, not the repository.

## Safety and rights

Use original or licensed assets and music. Do not scrape YouTube, fake engagement, evade upload limits, or reuse copyrighted works without permission. Add disclosure/labeling when synthetic or altered content policies require it.

## Status

Initial foundation only. No OAuth credentials, channel connection, rendering provider, upload or analytics job has been configured yet.
