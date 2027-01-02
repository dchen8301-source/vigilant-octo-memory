# Douyin AI Studio

Cloud-first toolkit for producing original short-video drafts, rendering them with FFmpeg, preparing Douyin publishing requests, and analyzing authorized performance metrics.

## Status

This is the project foundation/specification, not a finished unattended publishing service. No Douyin credentials are included. Publishing stays disabled until an official Douyin Open Platform application is approved, the account owner authorizes the required scopes, and the product makes each publishing action clearly visible to the user.

## Target workflow

1. Create an original topic and script using an AI provider adapter.
2. Generate or supply original/licensed visual assets and voiceover.
3. Render a 9:16 MP4 with FFmpeg, subtitles, title card and cover.
4. Run safety, copyright/provenance, duration, resolution and audio checks.
5. Prepare a publishing draft for the owner's explicit confirmation.
6. Publish through the official Douyin Open API only after approval and authorization.
7. Fetch authorized video metrics and store daily snapshots.
8. Compare retention/engagement metrics and propose the next content experiments. Never optimize on views alone.

## Target operating cadence

Three draft candidates per day. This is a target, not a promise of three successful posts: the account owner must approve publishing actions, and platform rate limits/review/permissions apply.

## Architecture

- planner: topic, script, hook, caption and hashtag plan.
- media: original/licensed assets, TTS and FFmpeg rendering.
- quality: metadata, format, rights/provenance and policy checks.
- douyin: OAuth, publishing and metrics adapters for official endpoints only.
- analytics: daily metric snapshots and experiment recommendations.
- scheduler: GitHub Actions orchestration; heavy generation should use a separate authorized compute/provider service.

## Local development

Windows 7 is not required. Use GitHub/Codex Cloud or a supported Linux runner. Do not store API keys, access tokens, refresh tokens, account passwords, private media, or personal data in Git.

## Required secrets

See config.example.env. Put real values in GitHub Actions Secrets or a secure server secret store. Never commit .env.

## Official references

- Douyin Open Platform: https://open.douyin.com/
- Publishing integration: https://open.douyin.com/platform/resource/docs/ability/content-management/douyin-publish-solution
- Create video API: https://open.douyin.com/platform/resource/docs/openapi/video-management/douyin/create/create-video
- Video play data: https://open.douyin.com/platform/resource/docs/openapi/data-open-service/video-data/get-play-data

## Important

Do not scrape Douyin pages, automate browser clicks to bypass platform controls, repost third-party works without rights, fabricate engagement, or publish without the account owner's informed authorization.
